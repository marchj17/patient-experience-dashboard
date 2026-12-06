"""Accuracy check 2: pick ~10 hospitals and write a fill-in sheet for comparing our numbers with Care Compare.

Usage:  .venv/bin/python src/spot_check_sample.py data/raw/2026-11-12
(run src/analysis.py first) Writes docs/spot-check.csv. Fixed random seed, so the sample is reproducible.
"""
import sys
from pathlib import Path

import pandas as pd

SEED = 2026
proc = Path("data/processed")
h = pd.read_csv(proc / "hospitals.csv", dtype={"facility_id": str, "survey_footnote": str})
s = pd.read_csv(proc / "scores.csv", dtype={"facility_id": str, "footnote": str})
t = pd.read_csv(proc / "topbox.csv", dtype={"facility_id": str})
q = pd.read_csv(proc / "measures.csv").set_index("measure_id")["question"]
fn = h["survey_footnote"].fillna("")
fn_text = pd.read_csv(Path(sys.argv[1]) / "Footnote_Crosswalk.csv", dtype=str).set_index("Footnote")["Footnote Text"]


def footnote(codes):
    return " | ".join(f"{c}: {fn_text[c]}" for c in str(codes).split(", ")) if pd.notna(codes) and codes else ""


has = h["completed_surveys"].notna()

edge = [
    (h[fn == "10"].sample(1, random_state=SEED), "edge: small hospital, fewer than 50 surveys (footnote 10)"),
    (h[fn == "11"].sample(1, random_state=SEED), "edge: footnoted, data-collection discrepancies (footnote 11)"),
    (h[fn == "1"].sample(1, random_state=SEED), "edge: suppressed, too few patients to report (footnote 1)"),
    (h[has].nlargest(1, "completed_surveys"),
     "edge: largest by completed surveys (stand-in for a large academic center; CMS files don't flag teaching status)"),
    (h[has & h["hospital_type"].str.contains("Veterans")].sample(1, random_state=SEED), "edge: VA hospital"),
]
picked = pd.concat([d.assign(why=w) for d, w in edge])
rest = h[has & ~h["facility_id"].isin(picked["facility_id"])].sample(6, random_state=SEED).assign(why="random")
picked = pd.concat([picked, rest])

rows = []
for _, p in picked.iterrows():
    base = {"facility_id": p["facility_id"], "hospital": p["name"], "city": p["city"], "state": p["state"],
            "why_chosen": p["why"],
            "care_compare_link": f"https://www.medicare.gov/care-compare/details/hospital/{p['facility_id']}"}
    info = [("Number of completed surveys", p["completed_surveys"]), ("Survey response rate (%)", p["response_rate_pct"]),
            ("Survey footnote (Care Compare shows the text)", footnote(p["survey_footnote"]))]
    star = s[(s["facility_id"] == p["facility_id"]) & (s["measure_id"] == "H_STAR_RATING")].iloc[0]
    info.append(("Patient survey summary star rating", star["value"] if pd.notna(star["value"]) else f"Not Available ({footnote(star['footnote'])})"))
    mine = t[t["facility_id"] == p["facility_id"]]
    if mine.empty:  # suppressed hospital: confirm Care Compare also shows no scores
        info.append(("Any patient survey percentages shown?", "No (not available)"))
    for _, m in mine.iterrows():
        info.append((q[m["measure_id"]], m["value"]))
    if p["why"] == "random" and not mine.empty:
        r0 = mine.iloc[0]  # also check one state and national average per random hospital
        info += [(f"{p['state']} average: {q[r0['measure_id']]}", r0["state_avg_cms"]),
                 (f"National average: {q[r0['measure_id']]}", r0["nation_avg_cms"])]
    for item, val in info:
        val = "" if pd.isna(val) else (int(val) if isinstance(val, float) and val.is_integer() else val)
        rows.append({**base, "item": item, "our_value": val, "care_compare_value": "", "match_yes_no": "", "notes": ""})

out = pd.DataFrame(rows)
out.to_csv("docs/spot-check.csv", index=False)
print(f"{picked.shape[0]} hospitals, {len(out)} items to check -> docs/spot-check.csv")
print(picked[["facility_id", "name", "state", "hospital_type", "completed_surveys", "why"]].to_string(index=False))
