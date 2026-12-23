"""Download UNCTADstat's table of the world merchant fleet by flag of registration (US.MerchantFleet).
    python3 scripts/fetch.py        (standard library, plus 7z, 7zz or bsdtar to open the download)

UNCTAD only offers the whole table as a 7z archive, which Python can't open by itself. The file inside is
kept as archive/US_MerchantFleet.csv.gz, so scripts/build.py needs nothing but Python. Also writes archive/sources.json.
"""
import datetime, gzip, hashlib, json, pathlib, shutil, subprocess, tempfile, time, urllib.request

ARCHIVE = pathlib.Path(__file__).resolve().parent.parent / "archive"
UA = "datahub-commons-refresh/1.0 (+https://github.com/datasets)"
URL = "https://unctadstat-api.unctad.org/bulkdownload/US.MerchantFleet/US_MerchantFleet"
INSIDE = "US_MerchantFleet.csv"
TOOLS = {"7z": ["e", "-so"], "7zz": ["e", "-so"], "bsdtar": ["-xOf"]}  # each prints the file to standard output


def get(url):
    for attempt in range(1, 6):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=120) as r:
                return r.read()
        except Exception as e:  # noqa: BLE001 - retry network errors, then fail loudly
            if attempt == 5:
                raise SystemExit(f"fetch: {url}: {e}")
            time.sleep(10 * attempt)


tool = next((t for t in TOOLS if shutil.which(t)), None)
if not tool:
    raise SystemExit("fetch: install 7z (p7zip-full), 7zz or bsdtar")
packed = get(URL)
if packed[:6] != b"7z\xbc\xaf\x27\x1c":
    raise SystemExit("fetch: UNCTAD's download is no longer a 7z archive")
with tempfile.TemporaryDirectory() as tmp:
    p = pathlib.Path(tmp) / "fleet.7z"
    p.write_bytes(packed)
    body = subprocess.run([tool, *TOOLS[tool], str(p), INSIDE], check=True, stdout=subprocess.PIPE).stdout
if not body.lstrip(b"\xef\xbb\xbf").startswith(b"Year,Economy,") or len(body) < 5_000_000:
    raise SystemExit(f"fetch: {INSIDE} is not what we expect ({len(body)} bytes)")
ARCHIVE.mkdir(exist_ok=True)
(ARCHIVE / (INSIDE + ".gz")).write_bytes(gzip.compress(body, 9, mtime=0))
sha = lambda b: hashlib.sha256(b).hexdigest()
(ARCHIVE / "sources.json").write_text(json.dumps({"retrieved": datetime.date.today().isoformat(), "userAgent": UA, "files": [
    {"name": "US_MerchantFleet.csv.7z", "url": URL, "bytes": len(packed), "sha256": sha(packed)},
    {"name": INSIDE, "from": "US_MerchantFleet.csv.7z", "keptAs": INSIDE + ".gz", "bytes": len(body), "sha256": sha(body)}]}, indent=2) + "\n")
print(len(packed), "bytes downloaded,", len(body), "bytes inside, opened with", tool)
