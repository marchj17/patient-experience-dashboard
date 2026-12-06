"""Accuracy check 1: recalculate state and national averages from hospital data and compare with CMS's published files.

Usage:  .venv/bin/python src/state_check.py data/raw/2026-11-12
(run src/clean.py first)

CMS doesn't document its averaging method. What reproduces it (see docs/accuracy-log.md):
a simple (unweighted) mean of every hospital with published results, VA hospitals included.
Fails if any measure CMS publishes for every hospital is off by more than 1 point (rounding).
Question-level measures are reported but not failed: CMS hides them for hospitals with <50 surveys,
yet its averages still include those hospitals, so we can't reproduce them exactly.
"""
import sys
from pathlib import Path

import pandas as pd

raw = Path(sys.argv[1])
proc = Path("data/processed")
hosp = pd.read_csv(proc / "hospitals.csv", dtype={"facility_id": str})
scores = pd.read_csv(proc / "scores.csv", dtype={"facility_id": str, "footnote": str})
state_f = pd.read_csv(raw / "HCAHPS-State.csv", dtype=str, keep_default_na=False)
nat_f = pd.read_csv(raw / "HCAHPS-National.csv", dtype=str, keep_default_na=False).assign(State="US")
cms = pd.concat([state_f, nat_f]).rename(columns={"State": "state", "HCAHPS Measure ID": "measure_id"})
cms["cms"] = pd.to_numeric(cms["HCAHPS Answer Percent"], errors="coerce")

pct = scores[scores["kind"] == "percent"].dropna(subset=["value"]).merge(
    hosp[["facility_id", "state", "hospital_type"]], on="facility_id")
hospitals_per_measure = pct.groupby("measure_id")["facility_id"].nunique()
everyone = set(hospitals_per_measure[hospitals_per_measure == hospitals_per_measure.max()].index)


def compare(d):
    ours = pd.concat([d.groupby(["state", "measure_id"])["value"].mean().reset_index(),
                      d.groupby("measure_id")["value"].mean().reset_index().assign(state="US")])
    c = cms.merge(ours, on=["state", "measure_id"], how="left")
    c["diff"] = c["value"].round() - c["cms"]  # Python rounds .5 to even; CMS's rule is undocumented
    c["group"] = c["measure_id"].isin(everyone).map({True: "published for all hospitals", False: "question-level"})
    return c


def summary(c, label):
    both = c.dropna(subset=["cms", "value"])
    for g, x in both.groupby("group"):
        print(f"{label:28} {g:28} {len(x):>6,} {(x['diff'] == 0).mean():>7.1%} "
              f"{(x['diff'].abs() <= 1).mean():>9.1%} {x['diff'].abs().max():>5.0f}")


print(f"{'method':28} {'measures':28} {'rows':>6} {'exact':>7} {'within 1':>9} {'max':>5}")
c = compare(pct)
summary(c, "simple mean, all hospitals")
summary(compare(pct[pct["hospital_type"] != "Acute Care - Veterans Administration"]), "simple mean, excluding VA")

print("\nCMS figures with no value (footnote):",
      c[c["cms"].isna()].groupby("state")["Footnote"].first().to_dict())
missing_ours = c[c["cms"].notna() & c["value"].isna()]
print("CMS figures we couldn't recalculate:", len(missing_ours))

core = c[(c["group"] == "published for all hospitals") & c["cms"].notna()]
bad = core[core["diff"].abs() > 1]
if len(bad) or len(missing_ours):
    print("\nFAIL: state/national averages differ from CMS by more than rounding")
    print(bad[["state", "measure_id", "cms", "value"]].to_string(index=False))
    sys.exit(1)
print("\nPASS: every state and national figure for measures published for all hospitals is within 1 point of CMS")
