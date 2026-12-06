"""Re-derive topbox.csv figures the slow way for 200 random rows and compare. Exits with an error on any mismatch.

Usage:  .venv/bin/python src/check_analysis.py data/raw/2026-11-12 data/raw/archive/2025-11-26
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
SAME_QUESTIONS = {"H_COMP_1_A_P", "H_COMP_2_A_P", "H_COMP_5_A_P", "H_COMP_6_Y_P", "H_CLEAN_HSP_A_P",
                  "H_HSP_RATING_9_10", "H_RECMND_DY"}  # written out again on purpose, from docs/methods.md
prior_raw = {(r["Facility ID"], r["HCAHPS Measure ID"]): (r["HCAHPS Answer Percent"], r["HCAHPS Answer Percent Footnote"])
             for r in csv.DictReader(open(Path(sys.argv[2]) / "HCAHPS-Hospital.csv"))
             if r["HCAHPS Measure ID"] in SAME_QUESTIONS}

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
    expected["vs_peer_mean"] = round(v - float(r["peer_mean"]), 1)
    if r["measure_id"] in ("H_HSP_RATING_9_10", "H_RECMND_DY"):
        if r["gap_rank"] != "":
            failures += 1
            print(f"MISMATCH {r['facility_id']} {r['measure_id']}: outcome measure has a gap rank")
    else:
        mine = [x for x in rows if x["facility_id"] == r["facility_id"]
                and x["measure_id"] not in ("H_HSP_RATING_9_10", "H_RECMND_DY")]
        mine.sort(key=lambda x: (float(x["peer_pct"]), float(x["vs_peer_mean"]), x["measure_id"]))
        expected["gap_rank"] = [x["measure_id"] for x in mine].index(r["measure_id"]) + 1
    if r["measure_id"] in SAME_QUESTIONS:
        text, fn = prior_raw.get((r["facility_id"], r["measure_id"]), ("", ""))
        num = text.replace(".", "", 1).isdigit()
        want = (str(r["comparable_with_prior"]), float(text) if num else "", fn, v - float(text) if num else "")
    else:
        want = ("False", "", "", "")
    got = (r["comparable_with_prior"], float(r["prior_value"]) if r["prior_value"] else "", r["prior_footnote"],
           float(r["change"]) if r["change"] else "")
    if r["measure_id"] in SAME_QUESTIONS and r["comparable_with_prior"] != "True" or got != want:
        failures += 1
        print(f"MISMATCH {r['facility_id']} {r['measure_id']} prior/change: file {got}, recomputed {want}")
    for k, want in expected.items():
        got = r[k]
        if k == "state_avg_cms":
            ok = (got == "" and want == "Not Available") or (got != "" and float(got) == float(want))
        else:
            ok = abs(float(got) - want) < 0.051  # rounding of .5 can differ by one in the last digit
        if not ok:
            failures += 1
            print(f"MISMATCH {r['facility_id']} {r['measure_id']} {k}: file {got}, recomputed {want}")

# Full scan, not a sample: a 2024 value CMS didn't publish must never appear as a number (hard rule 4).
for r in rows:
    text = prior_raw.get((r["facility_id"], r["measure_id"]), ("", ""))[0]
    if r["prior_value"] and not text.replace(".", "", 1).isdigit():
        failures += 1
        print(f"MISMATCH {r['facility_id']} {r['measure_id']}: 2024 value {r['prior_value']} but CMS shows '{text}'")

print(f"{failures} mismatches" if failures else "PASS: 200 random rows match a brute-force recount; no unpublished 2024 value became a number")
sys.exit(1 if failures else 0)
