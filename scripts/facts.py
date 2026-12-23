"""Print the figures quoted in README.md, the description and the chart titles, from data/.
    python3 scripts/facts.py
"""
import csv, pathlib

DATA = pathlib.Path(__file__).resolve().parent.parent / "data"
num = lambda s: float(s) if s != "" else None
F = {(r["flag"], int(r["year"]), r["ship_type"]): r for r in csv.DictReader(open(DATA / "merchant-fleet.csv"))}
W = {(int(r["year"]), r["ship_type"]): r for r in csv.DictReader(open(DATA / "world-fleet.csv"))}
last = max(y for y, _ in W)
years = range(1980, last + 1)
flags = sorted({k[0] for k in F} - {"Flag not specified"})
dwt = lambda f, y, t="All ships": num(F[f, y, t]["deadweight_tonnes"]) if (f, y, t) in F else 0
share = lambda fs, y, t="All ships": 100 * sum(dwt(f, y, t) for f in fs) / num(W[y, t]["deadweight_tonnes"])
top = lambda y, n: sorted(flags, key=lambda f: -dwt(f, y))[:n]
THREE, FOUR = ["Liberia", "Panama", "Marshall Islands"], ["Japan", "Greece", "United Kingdom", "Norway"]
print("latest year:", last, "| flags with ships that year:", sum(dwt(f, last) > 0 for f in flags), "| flags in the file:", len(flags))
print("world, million dwt:", {y: round(num(W[y, "All ships"]["deadweight_tonnes"]) / 1e6, 1) for y in (1980, 1990, 2010, 2011, last - 1, last)}, "| ships:", W[last, "All ships"]["ships"], "| average age:", W[2011, "All ships"]["average_age_years"], W[last, "All ships"]["average_age_years"])
print("three flags, % of world:", {y: round(share(THREE, y), 1) for y in years})
print("four old nations, % of world:", {y: round(share(FOUR, y), 1) for y in years})
print("top ten", 1980, [(f, round(share([f], 1980), 1)) for f in top(1980, 10)])
print("top ten", last, [(f, round(share([f], last), 1), round(dwt(f, last) / 1e6, 1)) for f in top(last, 10)])
t3 = {y: round(share(top(y, 3), y), 1) for y in years}
print("biggest three of the year, %: 1980", t3[1980], "| lowest", min((v, y) for y, v in t3.items()), "| highest", max((v, y) for y, v in t3.items()), "|", last, t3[last])
print("the biggest flag:", [(y, top(y, 1)[0]) for y in years if y == 1980 or top(y, 1) != top(y - 1, 1)])
print("change on the year before, million dwt:", {f: (round(dwt(f, last - 1) / 1e6, 1), round(dwt(f, last) / 1e6, 1), f"{100 * (dwt(f, last) / dwt(f, last - 1) - 1):.0f}%") for f in ("Hong Kong", "Panama", "Singapore", "Liberia", "Marshall Islands")})
print("ship types, % of world:", {t: {y: W[y, t]["share_of_fleet_percent"] for y in (1980, 2010, 2011, last)} for t in ("Oil tankers", "Bulk carriers", "Container ships", "General cargo ships", "Other ships")})
print("container ships, million dwt:", [round(num(W[y, "Container ships"]["deadweight_tonnes"]) / 1e6, 1) for y in (1980, last)])
S = sorted(((int(F[f, last, "All ships"]["ships"]), f) for f in flags if (f, last, "All ships") in F), reverse=True)
print("most ships:", S[:4], "| Indonesia's share of tonnage:", round(share(["Indonesia"], last), 1))
print("flag not specified, million dwt:", {y: round(dwt("Flag not specified", y) / 1e6, 1) for y in (2007, 2018, 2019, 2024, 2025, last)}, "share", round(share(["Flag not specified"], last), 2))
print("United States and Marshall Islands, million dwt:", {y: (round(dwt("United States", y) / 1e6, 1), round(dwt("Marshall Islands", y) / 1e6, 1)) for y in (2001, 2002)})
print("not listed by name (Caribbean), million dwt:", {y: round((num(W[y, "All ships"]["deadweight_tonnes"]) - sum(dwt(f, y) for f in flags + ["Flag not specified"])) / 1e6, 1) for y in (2010, 2011, 2024, 2025, last)})
print("breaks:", sorted({(k[1], k[0]) for k, r in F.items() if r["break_in_series"] == "yes"}))
