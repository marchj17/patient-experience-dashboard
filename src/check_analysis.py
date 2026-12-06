"""Re-derive topbox.csv figures the slow way for 200 random rows and compare. Exits with an error on any mismatch.

Usage:  .venv/bin/python src/check_analysis.py data/raw/2026-11-12
(run src/analysis.py first)
"""
import csv
import random
import sys
from pathlib import Path

raw = Path(sys.argv[1])
proc = Path("data/processed")
rows = list(csv.DictReader(open(proc / "topbox.csv")))
state_cms = {(r["State"], r["HCAHPS Measure ID"]): r["HCAHPS Answer Percent"]
             for r in csv.DictReader(open(raw / "HCAHPS-State.csv"))}
types = {r["facility_id"]: r["hospital_type"] for r in csv.DictReader(open(proc / "hospitals.csv"))}

failures = 0
random.seed(1)
for r in random.sample(rows, 200):
    same_topic = [x for x in rows if x["measure_id"] == r["measure_id"]]
    if r["peer_group"].endswith(", all sizes"):
        peers = [x for x in same_topic if types[x["facility_id"]] == types[r["facility_id"]]]
    else:
        peers = [x for x in same_topic if x["peer_group"] == r["peer_group"]]
    v = float(r["value"])

    def pct(group):
        vals = [float(x["value"]) for x in group]
        return round((sum(a < v for a in vals) + 0.5 * sum(a == v for a in vals)) / len(vals) * 100)

    expected = {
        "peer_n": len(peers),
        "peer_mean": round(sum(float(x["value"]) for x in peers) / len(peers), 1),
        "peer_pct": pct(peers),
        "state_pct": pct([x for x in same_topic if x["state"] == r["state"]]),
        "nation_pct": pct(same_topic),
        "state_avg_cms": state_cms[(r["state"], r["measure_id"])],
    }
    for k, want in expected.items():
        got = r[k]
        if k == "state_avg_cms":
            ok = (got == "" and want == "Not Available") or (got != "" and float(got) == float(want))
        else:
            ok = abs(float(got) - want) < 0.051  # rounding of .5 can differ by one in the last digit
        if not ok:
            failures += 1
            print(f"MISMATCH {r['facility_id']} {r['measure_id']} {k}: file {got}, recomputed {want}")

print(f"{failures} mismatches in 200 random rows" if failures else "PASS: 200 random rows match a brute-force recount")
sys.exit(1 if failures else 0)
