"""Phase 3: top-box scores with state, peer and national comparisons and percentiles. Method: docs/methods.md.

Usage:  .venv/bin/python src/analysis.py data/raw/2026-11-12 data/raw/archive/2025-11-26
(run src/clean.py first; the second folder is the prior year's release, for change on comparable topics)

Writes data/processed/topbox.csv: one row per hospital per topic (11 topics x hospitals with results).
"""
import sys
from pathlib import Path

import pandas as pd

TOPICS = {  # top-box measure ID -> plain-English label (official names in docs/measures.md)
    "H_COMP_1_A_P": "Nurses communicated well",
    "H_COMP_2_A_P": "Doctors communicated well",
    "H_COMP_3_A_P": "Got help quickly",
    "H_COMP_5_A_P": "Medicines were explained",
    "H_COMP_6_Y_P": "Got discharge information",
    "H_COMP_8_A_P": "Could rest and recover",
    "H_COMP_9_A_P": "Staff worked together",
    "H_CLEAN_HSP_A_P": "Room and bathroom were clean",
    "H_SYMP_AFTER_Y_D_P": "Family told what symptoms to watch for",
    "H_HSP_RATING_9_10": "Rated the hospital 9 or 10",
    "H_RECMND_DY": "Would definitely recommend",
}
OUTCOMES = {"H_HSP_RATING_9_10", "H_RECMND_DY"}  # headline outcomes, not ranked as gaps
# Topics with unchanged questions across the 2025 survey update (evidence: docs/methods.md, "What changed")
COMPARABLE = {"H_COMP_1_A_P", "H_COMP_2_A_P", "H_COMP_5_A_P", "H_COMP_6_Y_P", "H_CLEAN_HSP_A_P", "H_HSP_RATING_9_10",
              "H_RECMND_DY"}
PRIOR_PERIOD = ("01/01/2024", "12/31/2024")
MIN_PEERS = 30
BANDS = ([0, 99, 299, float("inf")], ["fewer than 100 surveys", "100-299 surveys", "300+ surveys"])

raw = Path(sys.argv[1])
proc = Path("data/processed")
hosp = pd.read_csv(proc / "hospitals.csv", dtype={"facility_id": str, "survey_footnote": str})
scores = pd.read_csv(proc / "scores.csv", dtype={"facility_id": str, "footnote": str})
cms_state = pd.read_csv(raw / "HCAHPS-State.csv", dtype=str, keep_default_na=False)
cms_nat = pd.read_csv(raw / "HCAHPS-National.csv", dtype=str, keep_default_na=False)

hosp = hosp[hosp["completed_surveys"].notna()].copy()
hosp["band"] = pd.cut(hosp["completed_surveys"], BANDS[0], labels=BANDS[1]).astype(str)
type_band_size = hosp.groupby(["hospital_type", "band"])["facility_id"].transform("size")
hosp["peer_group"] = hosp["hospital_type"] + ", " + hosp["band"]
hosp.loc[type_band_size < MIN_PEERS, "peer_group"] = hosp["hospital_type"] + ", all sizes"

d = scores[scores["measure_id"].isin(TOPICS)].merge(
    hosp[["facility_id", "state", "hospital_type", "band", "peer_group", "completed_surveys", "survey_footnote"]],
    on="facility_id")
assert d["value"].notna().all(), "a hospital with results is missing a top-box score"
assert len(d) == len(hosp) * len(TOPICS)
d["topic"] = d["measure_id"].map(TOPICS)


def percentile(group_cols):
    g = d.groupby(group_cols)["value"]
    below = g.rank(method="min") - 1
    equal = g.rank(method="max") - below
    return ((below + 0.5 * equal) / g.transform("size") * 100).round(0)


# Peer stats for both group definitions; fallback hospitals take the whole-type figures.
fallback = d["peer_group"].str.endswith(", all sizes")
for cols, use in ((["hospital_type", "band", "measure_id"], ~fallback), (["hospital_type", "measure_id"], fallback)):
    g = d.groupby(cols)["value"]
    d.loc[use, "peer_n"] = g.transform("size")[use]
    d.loc[use, "peer_mean"] = g.transform("mean").round(1)[use]
    d.loc[use, "peer_pct"] = percentile(cols)[use]
d["state_n"] = d.groupby(["state", "measure_id"])["value"].transform("size")
d["state_pct"] = percentile(["state", "measure_id"])
d["nation_pct"] = percentile(["measure_id"])

# Gap rank among the 9 care topics: lowest peer percentile first; ties -> furthest below peer mean, then measure ID.
d["vs_peer_mean"] = (d["value"] - d["peer_mean"]).round(1)
care = d[~d["measure_id"].isin(OUTCOMES)].sort_values(["facility_id", "peer_pct", "vs_peer_mean", "measure_id"])
d["gap_rank"] = care.groupby("facility_id").cumcount() + 1  # aligns on index; outcomes stay empty

# Change since the prior year, only for comparable topics. "Not Available" stays empty, never 0.
prior = pd.read_csv(Path(sys.argv[2]) / "HCAHPS-Hospital.csv", dtype=str, keep_default_na=False,
                    usecols=["Facility ID", "HCAHPS Measure ID", "HCAHPS Answer Percent",
                             "HCAHPS Answer Percent Footnote", "Start Date", "End Date"])
assert set(zip(prior["Start Date"], prior["End Date"])) == {PRIOR_PERIOD}, "prior file is not calendar 2024"
prior = prior[prior["HCAHPS Measure ID"].isin(COMPARABLE)]
assert set(prior["HCAHPS Measure ID"]) == COMPARABLE, "a comparable topic is missing from the prior file"
assert not prior.duplicated(["Facility ID", "HCAHPS Measure ID"]).any()
pv = prior["HCAHPS Answer Percent"]
prior = pd.DataFrame({"facility_id": prior["Facility ID"], "measure_id": prior["HCAHPS Measure ID"],
                      "prior_value": pd.to_numeric(pv.where(~pv.isin(["Not Available", "Not Applicable"]))),
                      "prior_footnote": prior["HCAHPS Answer Percent Footnote"]})
d = d.merge(prior, on=["facility_id", "measure_id"], how="left", validate="1:1")
d["comparable_with_prior"] = d["measure_id"].isin(COMPARABLE)
d["prior_period"] = d["comparable_with_prior"].map({True: " - ".join(PRIOR_PERIOD), False: ""})
d["change"] = d["value"] - d["prior_value"]

state_avg = cms_state.set_index(["State", "HCAHPS Measure ID"])["HCAHPS Answer Percent"]
d["state_avg_cms"] = pd.to_numeric(state_avg.reindex(pd.MultiIndex.from_frame(d[["state", "measure_id"]])).values,
                                   errors="coerce")
d["nation_avg_cms"] = pd.to_numeric(d["measure_id"].map(cms_nat.set_index("HCAHPS Measure ID")["HCAHPS Answer Percent"]))

cols = ["facility_id", "measure_id", "topic", "value", "footnote", "survey_footnote", "completed_surveys",
        "state", "state_avg_cms", "state_n", "state_pct", "peer_group", "peer_n", "peer_mean", "peer_pct",
        "vs_peer_mean", "gap_rank", "nation_avg_cms", "nation_pct",
        "comparable_with_prior", "prior_period", "prior_value", "prior_footnote", "change"]
d[cols].to_csv(proc / "topbox.csv", index=False)
print(f"topbox.csv: {len(d):,} rows ({len(hosp):,} hospitals x {len(TOPICS)} topics)")
c = d[d["comparable_with_prior"]]
print(f"change vs 2024: {c['change'].notna().sum():,} of {len(c):,} comparable rows "
      f"({c.loc[c['change'].notna(), 'facility_id'].nunique():,} hospitals); "
      f"no 2024 hospital row: {c['facility_id'].isin(prior['facility_id']).eq(False).sum():,}, "
      f"2024 value not available: {(c['facility_id'].isin(prior['facility_id']) & c['prior_value'].isna()).sum():,}")
print("peer groups used:\n" + hosp["peer_group"].value_counts().to_string())
