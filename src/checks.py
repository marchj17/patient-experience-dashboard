"""Automated data checks. Run after every refresh; exits with an error if any check fails.

Usage:  .venv/bin/python src/checks.py data/raw/2026-11-12
(run src/clean.py first)
"""
import sys
from pathlib import Path

import pandas as pd

raw = Path(sys.argv[1])
proc = Path("data/processed")
ids = {"facility_id": str, "footnote": str, "survey_footnote": str}
hosp = pd.read_csv(proc / "hospitals.csv", dtype=ids, keep_default_na=False, na_values=[""])
scores = pd.read_csv(proc / "scores.csv", dtype=ids, keep_default_na=False, na_values=[""])
cms = pd.read_csv(raw / "HCAHPS-Hospital.csv", dtype=str, keep_default_na=False)
gen = pd.read_csv(raw / "Hospital_General_Information.csv", dtype=str, keep_default_na=False)
state_file = pd.read_csv(raw / "HCAHPS-State.csv", dtype=str, keep_default_na=False)

failures = []


def check(ok, name, detail=""):
    print(("PASS  " if ok else "FAIL  ") + name + (f"  ({detail})" if detail else ""))
    if not ok:
        failures.append(name)


# 1. Hospital counts by state are plausible
counts = hosp["state"].value_counts()
check(4000 <= len(hosp) <= 6000, "total hospitals between 4,000 and 6,000", f"{len(hosp):,}")
check(set(counts.index) == set(state_file["State"]), "same states/territories as CMS's state file",
      f"only in hospital file: {sorted(set(counts.index) - set(state_file['State']))}, "
      f"only in state file: {sorted(set(state_file['State']) - set(counts.index))}")
check(counts.max() <= 600, "no state has more than 600 hospitals", f"max {counts.idxmax()} {counts.max()}")

# 2. Scores are within valid ranges
pct = scores[scores["kind"] == "percent"]["value"].dropna()
lin = scores[scores["kind"] == "linear"]["value"].dropna()
star = scores[scores["kind"] == "star"]["value"].dropna()
check(pct.between(0, 100).all(), "answer percents within 0-100", f"min {pct.min()}, max {pct.max()}")
check(lin.between(0, 100).all(), "linear mean scores within 0-100", f"min {lin.min()}, max {lin.max()}")
check(star.isin([1, 2, 3, 4, 5]).all(), "star ratings are whole numbers 1-5", f"{sorted(star.unique())}")
n = hosp["completed_surveys"].dropna()
check((n >= 25).all(), "every hospital with results has at least 25 surveys (CMS's reporting minimum)", f"min {n.min()}")
check(hosp["response_rate_pct"].dropna().between(0, 100).all(), "response rates within 0-100")

# Each question's answer shares (Always/Usually/Sometimes-Never etc.) add up to about 100
p = scores[scores["kind"] == "percent"].copy()
p["question"] = p["measure_id"].str.replace(r"_(A_P|U_P|SN_P|Y_P|N_P|Y_D_P|Y_SW_P|DY|PY|DN|0_6|7_8|9_10)$", "", regex=True)
sums = p.dropna(subset=["value"]).groupby(["facility_id", "question"])["value"].agg(["sum", "size"])
complete = sums[sums["size"] == p.groupby("question")["measure_id"].nunique().reindex(sums.index.get_level_values(1)).values]
bad = complete[~complete["sum"].between(99, 101)]
check(bad.empty, "answer shares for each question add up to 99-101%", f"{len(bad)} exceptions, e.g. {bad.head(3).to_dict('index')}")

# 3. No duplicate hospital-measure rows; every hospital has the full measure set
check(not scores.duplicated(["facility_id", "measure_id"]).any(), "no duplicate hospital-measure rows")
check(not hosp["facility_id"].duplicated().any(), "no duplicate hospitals")
per_hosp = scores.groupby("facility_id").size()
check(per_hosp.nunique() == 1, "every hospital has the same number of measure rows", f"{per_hosp.value_counts().to_dict()}")
check(len(scores) == len(cms), "processed rows = CMS rows", f"{len(scores):,} vs {len(cms):,}")

# 4. Suppressed or footnoted values never become zero, and no footnote is dropped
m = scores.drop_duplicates(["facility_id", "measure_id"]).merge(cms, left_on=["facility_id", "measure_id"], right_on=["Facility ID", "HCAHPS Measure ID"], validate="1:1")
cms_text = m["HCAHPS Answer Percent"].where(m["kind"] == "percent", m["Patient Survey Star Rating"])
cms_text = cms_text.where(m["kind"] != "linear", m["HCAHPS Linear Mean Value"])
not_reported = cms_text.isin(["Not Available", "Not Applicable"])
check(m.loc[not_reported, "value"].isna().all(), "every 'Not Available' value stays empty, not 0",
      f"{not_reported.sum():,} not-available rows")
zeros = m["value"] == 0
check((cms_text[zeros] == "0").all(), "every 0 in our data is a 0 in CMS's file", f"{zeros.sum():,} zeros")
check((pd.to_numeric(cms_text, errors="coerce") == m["value"]).sum() == m["value"].notna().sum(),
      "every numeric value matches CMS's file exactly")
cms_fn = m["HCAHPS Answer Percent Footnote"].where(m["kind"] != "star", m["Patient Survey Star Rating Footnote"])
check((cms_fn.replace("", pd.NA).fillna("") == m["footnote"].fillna("")).all(), "every CMS footnote is kept unchanged")
cms_h = cms.drop_duplicates("Facility ID").set_index("Facility ID")["Number of Completed Surveys Footnote"]
check((hosp.set_index("facility_id")["survey_footnote"].fillna("") == cms_h.reindex(hosp["facility_id"]).values).all(),
      "every hospital-level survey footnote is kept unchanged")

# 5. Every HCAHPS hospital joins to Hospital General Information
missing = sorted(set(cms["Facility ID"]) - set(gen["Facility ID"]))
check(not missing, "every HCAHPS hospital is in Hospital General Information", f"missing: {missing}")

# One reporting period only (the dashboard states it)
periods = cms.groupby(["Start Date", "End Date"]).size()
check(len(periods) == 1, "one reporting period in the file", f"{periods.to_dict()}")

print(f"\n{len(failures)} check(s) failed" if failures else "\nAll checks passed")
sys.exit(1 if failures else 0)
