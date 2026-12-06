"""Check site/data.json against the checked pipeline files and CMS's raw files. Exits with an error on any mismatch.

Usage:  .venv/bin/python src/check_export.py data/raw/2026-11-12
(run src/export.py first)
"""
import csv
import json
import random
import sys
from pathlib import Path

raw = Path(sys.argv[1])
proc = Path("data/processed")
data = json.load(open("site/data.json"))
topbox = {(r["facility_id"], r["measure_id"]): r for r in csv.DictReader(open(proc / "topbox.csv"))}
hosp_csv = list(csv.DictReader(open(proc / "hospitals.csv")))
ids = [m["id"] for m in data["measures"]]
failures = []


def num(text):
    return float(text) if text not in ("", "Not Available", "Not Applicable") else None


def same(a, b):
    return (a is None and b is None) or (a is not None and b is not None and abs(a - b) < 1e-9)


# 1. Every hospital present once; scores exactly for those with results; none invented for the rest.
if sorted(h["id"] for h in data["hospitals"]) != sorted(r["facility_id"] for r in hosp_csv):
    failures.append("hospital list differs from hospitals.csv")
with_results = {f for f, _ in topbox}
for h in data["hospitals"]:
    if (h["scores"] is not None) != (h["id"] in with_results):
        failures.append(f"{h['id']}: has scores = {h['scores'] is not None}, in topbox = {h['id'] in with_results}")

# 2. Every number for every hospital and topic equals topbox.csv (full scan, not a sample).
fields = {"value": "value", "peer_pct": "peer_pct", "peer_avg": "peer_mean", "gap_peer": "gap_rank",
          "state_pct": "state_pct", "nation_pct": "nation_pct", "prior": "prior_value", "change": "change"}
for h in data["hospitals"]:
    if h["id"] not in with_results:  # already reported in step 1
        continue
    for mid, sc in zip(ids, h["scores"] or []):
        row = topbox[(h["id"], mid)]
        for k, col in fields.items():
            if not same(sc[k], num(row[col])):
                failures.append(f"{h['id']} {mid} {k}: data.json {sc[k]}, topbox {row[col]}")
        if (sc["footnote"] or "") != row["footnote"]:
            failures.append(f"{h['id']} {mid} footnote: data.json {sc['footnote']}, topbox {row['footnote']}")
    if h["scores"]:
        row = topbox[(h["id"], ids[0])]
        if (h["peer_group"], h["peer_n"], h["state_n"]) != (row["peer_group"], float(row["peer_n"]), float(row["state_n"])):
            failures.append(f"{h['id']}: peer group / counts differ from topbox")

# 3. State and national averages equal CMS's own files.
cms_state = {(r["State"], r["HCAHPS Measure ID"]): num(r["HCAHPS Answer Percent"])
             for r in csv.DictReader(open(raw / "HCAHPS-State.csv"))}
cms_nat = {r["HCAHPS Measure ID"]: num(r["HCAHPS Answer Percent"]) for r in csv.DictReader(open(raw / "HCAHPS-National.csv"))}
for state, vals in data["state_avg"].items():
    for mid, v in zip(ids, vals):
        if not same(v, cms_state.get((state, mid))):
            failures.append(f"state avg {state} {mid}: data.json {v}, CMS {cms_state.get((state, mid))}")
for mid, v in zip(ids, data["nation_avg"]):
    if not same(v, cms_nat[mid]):
        failures.append(f"national avg {mid}: data.json {v}, CMS {cms_nat[mid]}")

# 4. State and national gap ranks, recounted the slow way for 200 random hospitals.
care = [i for i, m in enumerate(data["measures"]) if not m["outcome"]]
random.seed(1)
for h in random.sample([h for h in data["hospitals"] if h["scores"]], 200):
    for pct, gap, avg in (("state_pct", "gap_state", data["state_avg"][h["state"]]), ("nation_pct", "gap_nation", data["nation_avg"])):
        def key(i):
            below = h["scores"][i]["value"] - avg[i] if avg[i] is not None else float("inf")
            return (h["scores"][i][pct], below, ids[i])
        ranked = sorted(care, key=key)
        for i in care:
            if h["scores"][i][gap] != ranked.index(i) + 1:
                failures.append(f"{h['id']} {ids[i]} {gap}: data.json {h['scores'][i][gap]}, recount {ranked.index(i) + 1}")
        for i, m in enumerate(data["measures"]):
            if m["outcome"] and h["scores"][i][gap] is not None:
                failures.append(f"{h['id']} {ids[i]}: outcome measure has a {gap}")

# 5. Drivers equal drivers.csv.
drv = {(r["outcome"], r["measure_id"]): float(r["r"]) for r in csv.DictReader(open(proc / "drivers.csv"))
       if r["sample"] == "all hospitals"}
got = {(o, d["id"]): d["r"] for o, lst in data["drivers"].items() for d in lst}
if got != drv:
    failures.append("drivers differ from drivers.csv")

# 6. Typical-range bands (25th-75th percentile), recounted from topbox.csv with plain Python, every group.
def quantile(vals, p):  # linear interpolation between closest ranks
    v = sorted(vals)
    pos = (len(v) - 1) * p
    lo = int(pos)
    return v[lo] + (v[min(lo + 1, len(v) - 1)] - v[lo]) * (pos - lo)


types = {r["facility_id"]: r["hospital_type"] for r in hosp_csv}
rows = list(topbox.values())
groups = {("nation", None): lambda r: True}
for st in data["bands"]["state"]:
    groups[("state", st)] = lambda r, st=st: r["state"] == st
for pg in data["bands"]["peer"]:
    if pg.endswith(", all sizes"):
        groups[("peer", pg)] = lambda r, ty=pg.rsplit(", ", 1)[0]: types[r["facility_id"]] == ty
    else:
        groups[("peer", pg)] = lambda r, pg=pg: r["peer_group"] == pg
for (kind, key), member in groups.items():
    got = data["bands"][kind] if key is None else data["bands"][kind][key]
    for mid, (lo, hi) in zip(ids, got):
        vals = [float(r["value"]) for r in rows if r["measure_id"] == mid and member(r)]
        want = (round(quantile(vals, 0.25), 1), round(quantile(vals, 0.75), 1))
        if abs(lo - want[0]) > 0.051 or abs(hi - want[1]) > 0.051:
            failures.append(f"band {kind} {key} {mid}: data.json {lo}-{hi}, recount {want[0]}-{want[1]}")
if set(data["bands"]["peer"]) != {r["peer_group"] for r in rows} or set(data["bands"]["state"]) != {r["state"] for r in rows}:
    failures.append("a peer group or state is missing its band")

for f in failures[:30]:
    print("MISMATCH", f)
print(f"{len(failures)} mismatches" if failures else
      f"PASS: {len(data['hospitals']):,} hospitals; every score, percentile, peer average, gap rank and 2024 change matches "
      "topbox.csv; state and national averages match CMS; state/nation gap ranks match a recount for 200 hospitals; every typical-range band matches a recount")
sys.exit(1 if failures else 0)
