"""Download the current CMS release into data/raw/<release date>/ and print each file's SHA-256.

Usage:  .venv/bin/python src/download.py [output folder, default data/raw]

CMS changes the download links with every refresh, so the links come from the catalog API, looked up by dataset ID.
The folder is named after the HCAHPS hospital file's release date. Existing files are never overwritten:
if one is already there, the script only reports whether the new download is identical.
After a new release: run this, record the printed dates and checksums in docs/data-sources.md, then rerun the
pipeline (README, "Rebuild it") with the new folder.
"""
import hashlib
import sys
from pathlib import Path

import requests

API = "https://data.cms.gov/provider-data/api/1/metastore/schemas/dataset/items/"
DATASETS = {  # CMS dataset ID -> file name the pipeline expects
    "dgck-syfz": "HCAHPS-Hospital.csv",
    "84jm-wiui": "HCAHPS-State.csv",
    "99ue-w85f": "HCAHPS-National.csv",
    "xubh-q36u": "Hospital_General_Information.csv",
    "y9us-9xdf": "Footnote_Crosswalk.csv",
}
DICTIONARY = "HOSPITAL_Data_Dictionary.pdf"

root = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("data/raw")
recorded = Path("docs/data-sources.md").read_text()


def download(url, path):
    """Stream url to path (via a .part file) and return its SHA-256."""
    sha = hashlib.sha256()
    part = path.with_suffix(path.suffix + ".part")
    with requests.get(url, stream=True, timeout=120) as r:
        r.raise_for_status()
        with open(part, "wb") as f:
            for chunk in r.iter_content(1 << 20):
                f.write(chunk)
                sha.update(chunk)
    if path.exists():
        same = hashlib.sha256(path.read_bytes()).hexdigest() == sha.hexdigest()
        part.unlink()
        print(f"  {path.name} already exists; new download is {'identical' if same else 'DIFFERENT (kept the old file)'}")
    else:
        part.rename(path)
    return sha.hexdigest()


meta = {}
for ds in DATASETS:
    r = requests.get(API + ds, timeout=60)
    r.raise_for_status()
    meta[ds] = r.json()
    urls = [d["downloadURL"] for d in meta[ds]["distribution"] if d.get("mediaType") == "text/csv"]
    if len(urls) != 1:
        sys.exit(f"{ds}: expected one CSV download link, found {len(urls)}")
    meta[ds]["csv"] = urls[0]

release = meta["dgck-syfz"]["released"]
out = root / release
out.mkdir(parents=True, exist_ok=True)
print(f"CMS release {release} -> {out}/\n")
print("| File | CMS dataset (ID) | Modified / released | SHA-256 | Already in data-sources.md |")
print("|---|---|---|---|---|")
for ds, name in DATASETS.items():
    m = meta[ds]
    sha = download(m["csv"], out / name)
    print(f"| `{name}` | {m['title']} (`{ds}`) | {m['modified']} / {m['released']} | `{sha}` | {'yes' if sha in recorded else 'no'} |")
dict_url = meta["dgck-syfz"]["distribution"][0]["describedBy"]
sha = download(dict_url, out / DICTIONARY)
print(f"| `{DICTIONARY}` | Hospital data dictionary | — | `{sha}` | {'yes' if sha in recorded else 'no'} |")

print("\nDownload links used:")
for ds, name in DATASETS.items():
    print(f"- {name}: {meta[ds]['csv']}")
print(f"- {DICTIONARY}: {dict_url}")
