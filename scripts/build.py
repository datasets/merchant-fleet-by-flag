"""Build data/ from archive/: the world merchant fleet by flag of registration, ship type and year.
    python3 scripts/build.py        (standard library only)
"""
import collections, csv, gzip, pathlib, re

ROOT = pathlib.Path(__file__).resolve().parent.parent
TYPES = {"0": ("Total fleet", "All ships"), "1": ("Oil tankers",) * 2, "2": ("Bulk carriers",) * 2,
         "3": ("General cargo", "General cargo ships"), "4": ("Container ships",) * 2, "5": ("Other types of ships", "Other ships")}
WORLD, UNKNOWN = "0000", "0000u"
DWT, GT, SHIPS, AGE = "Thousands of dead weight tons", "Thousands of gross tonnage", "Number of ships", "Average age of vessels (years)"
SHARE = "Percentage of total world"
HEAD = ["Year", "Economy", "Economy Label", "ShipType", "ShipType Label"] + [
    c + x for c in (DWT, SHARE, "Percentage of total fleet", SHIPS, GT, AGE) for x in ("", " Footnote", " Missing value")]
MISSING = {"", "Not applicable", "No value reported or collected"}
# Everyday names, by UNCTAD's code. Everything else keeps UNCTAD's label.
NAMES = {UNKNOWN: "Flag not specified", "068": "Bolivia", "096": "Brunei", "158": "Taiwan", "180": "Democratic Republic of the Congo",
         "230": "Ethiopia (to 1991)", "238": "Falkland Islands", "278": "East Germany", "280": "West Germany", "344": "Hong Kong",
         "360": "Indonesia", "364": "Iran", "384": "Côte d'Ivoire", "408": "North Korea", "410": "South Korea", "418": "Laos", "446": "Macao",
         "591": "Panama", "498": "Moldova", "528": "Netherlands", "583": "Micronesia", "638": "Réunion", "643": "Russia", "704": "Vietnam",
         "720": "South Yemen", "736": "Sudan (to 2011)", "760": "Syria", "792": "Türkiye", "810": "Soviet Union", "834": "Tanzania",
         "840": "United States", "850": "US Virgin Islands", "862": "Venezuela", "876": "Wallis and Futuna", "886": "North Yemen",
         "890": "Yugoslavia (to 1991)", "960": "Indonesia (to 2002)"}
# UNCTAD gives Panama a separate code for 1980 only ("Panama, excluding Canal Zone"). It is the same flag.
JOIN = {"590": "591"}
# From 2011 UNCTAD counts some Caribbean flags in its regional and world totals without listing them. Curaçao, Aruba and
# Sint Maarten never appear in the file. The gap between the listed flags and the world must be exactly the Caribbean's gap.
CARIBBEAN = "5221"
IN_CARIBBEAN = set("028 044 052 092 136 192 212 214 308 312 332 388 474 500 530 531 533 534 535 630 652 659 660 662 663 670 780 796 850".split())


def stop(msg):
    raise SystemExit("build: " + msg)


def tonnes(thousands):
    return round(float(thousands) * 1000) if thousands else ""


with gzip.open(ROOT / "archive" / "US_MerchantFleet.csv.gz", "rt", encoding="utf-8-sig", newline="") as f:
    reader = csv.DictReader(f)
    if reader.fieldnames != HEAD:
        stop(f"the columns have changed: {reader.fieldnames}")
    source = list(reader)

fleet, world, tonnage, caribbean = {}, {}, {}, {}
for r in source:
    y, code, t = int(r["Year"]), r["Economy"], r["ShipType"]
    if t not in TYPES or TYPES[t][0] != r["ShipType Label"]:
        stop(f"new ship type {t} {r['ShipType Label']}")
    for c in (DWT, SHARE, SHIPS, GT, AGE):
        if r[c + " Missing value"] not in MISSING or r[c + " Footnote"] not in ("", "Break") or (r[c] == "") != (r[c + " Missing value"] != ""):
            stop(f"{y} {code} {t}: new note on {c}")
    if not re.fullmatch(r"\d{3}|\d{4}|0000u", code):
        stop(f"new kind of code: {code}")
    if code == CARIBBEAN:
        caribbean[y, t] = tonnes(r[DWT])
    if r[DWT] == "" or (len(code) == 4 and code != WORLD):  # not a country that year, or a group of countries
        continue
    n, age = r[SHIPS], f"{float(r[AGE]):.1f}" if r[AGE] else ""
    if n and float(n) % 1:
        stop(f"{y} {code}: {n} ships")
    if code == WORLD:
        world[y, t] = [y, TYPES[t][1], tonnes(r[DWT]), None, int(float(n)) if n else "", tonnes(r[GT]), age]
        continue
    code = JOIN.get(code, code)
    if (code, y, t) in fleet:
        stop(f"{code} {y} {t} appears twice")
    tonnage[code, y, t] = tonnes(r[DWT])
    fleet[code, y, t] = [NAMES.get(code, r["Economy Label"]), code, y, TYPES[t][1], tonnes(r[DWT]), f"{float(r[SHARE]):.3f}",
                         int(float(n)) if n else "", tonnes(r[GT]), age, "yes" if r[DWT + " Footnote"] else "no"]

years = sorted({y for y, _ in world})
if years != list(range(1980, years[-1] + 1)) or years[-1] < 2026 or len(world) != 6 * len(years):
    stop("years or ship types are missing from the world total")
names = collections.defaultdict(set)
for v in fleet.values():
    names[v[0]].add(v[1])
if any(len(c) > 1 for c in names.values()):
    stop("one name has two codes: " + str({n: c for n, c in names.items() if len(c) > 1}))
for (y, t), w in world.items():
    unlisted = caribbean[y, t] - sum(v for (c, yy, tt), v in tonnage.items() if (yy, tt) == (y, t) and c in IN_CARIBBEAN)
    total = sum(v for (_, yy, tt), v in tonnage.items() if (yy, tt) == (y, t)) + unlisted
    if abs(total - w[2]) > 1000 or not -1000 < unlisted < 0.03 * w[2]:
        stop(f"{y} {TYPES[t][1]}: the flags add up to {total}, the world is {w[2]}")
    if t == "0" and abs(sum(world[y, k][2] for k in "12345") / w[2] - 1) > 0.003:  # 2006 is out by 0.2% in the source (United Kingdom)
        stop(f"{y}: the ship types don't add up to the world fleet")
    w[3] = f"{100 * w[2] / world[y, '0'][2]:.2f}"
for (code, y, t), v in fleet.items():
    if abs(float(v[5]) - 100 * v[4] / world[y, t][2]) > 0.01:
        stop(f"{v[0]} {y} {v[3]}: the share is {v[5]}, we make it {100 * v[4] / world[y, t][2]:.3f}")

# The largest flags: every flag that was among the ten largest in any year.
total = {(c, y): v for (c, y, t), v in fleet.items() if t == "0" and c != UNKNOWN}
rank = {y: {c: i + 1 for i, c in enumerate(sorted((c for c, yy in total if yy == y), key=lambda c: -total[c, y][4]))} for y in years}
big = {c for y in years for c, n in rank[y].items() if n <= 10}
largest = [[total[c, y][0], c, y, total[c, y][4], total[c, y][5], rank[y][c]]
           for c in sorted(big, key=lambda c: next(v[0] for (cc, _), v in total.items() if cc == c))
           for y in years if (c, y) in total]


def write(name, head, rows):
    with open(ROOT / "data" / name, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(head)
        w.writerows(rows)
    print(name, len(rows), "rows")


(ROOT / "data").mkdir(exist_ok=True)
write("merchant-fleet.csv", ["flag", "code", "year", "ship_type", "deadweight_tonnes", "share_of_world_percent", "ships", "gross_tonnage", "average_age_years", "break_in_series"],
      [fleet[k] for k in sorted(fleet, key=lambda k: (k[0] == UNKNOWN, fleet[k][0], k[1], k[2]))])
write("world-fleet.csv", ["year", "ship_type", "deadweight_tonnes", "share_of_fleet_percent", "ships", "gross_tonnage", "average_age_years"], [world[k] for k in sorted(world)])
write("largest-flags.csv", ["flag", "code", "year", "deadweight_tonnes", "share_of_world_percent", "rank"], largest)
print(len({k[0] for k in fleet}), "flags,", years[0], "to", years[-1])
