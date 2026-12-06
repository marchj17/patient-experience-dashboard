"""Reshape CMS's HCAHPS hospital file into tidy tables.

Usage:  .venv/bin/python src/clean.py data/raw/2026-11-12

Writes to data/processed/:
  hospitals.csv  one row per hospital: details from Hospital General Information + survey count and response rate
  scores.csv     one row per hospital per measure: one numeric value, its kind, and CMS's footnote
  measures.csv   one row per measure: CMS question and answer text, reporting period

"Not Available" stays empty (NaN), never 0. Footnotes are kept exactly as CMS wrote them (e.g. "6, 11").
"""
import sys
from pathlib import Path

import pandas as pd

raw = Path(sys.argv[1])
out = Path("data/processed")
out.mkdir(parents=True, exist_ok=True)

h = pd.read_csv(raw / "HCAHPS-Hospital.csv", dtype=str, keep_default_na=False)
g = pd.read_csv(raw / "Hospital_General_Information.csv", dtype=str, keep_default_na=False)


def num(s):
    # CMS uses the words "Not Available" / "Not Applicable" for missing values; both become NaN, never 0.
    return pd.to_numeric(s.where(~s.isin(["Not Available", "Not Applicable"])), errors="raise")


mid = h["HCAHPS Measure ID"]
kind = pd.Series("percent", index=h.index)
kind[mid.str.endswith("_STAR_RATING")] = "star"
kind[mid.str.endswith("_LINEAR_SCORE")] = "linear"

value = num(h["HCAHPS Answer Percent"])
value[kind == "star"] = num(h["Patient Survey Star Rating"])[kind == "star"]
value[kind == "linear"] = num(h["HCAHPS Linear Mean Value"])[kind == "linear"]

raw_value = h["HCAHPS Answer Percent"].where(kind == "percent", h["Patient Survey Star Rating"])
raw_value = raw_value.where(kind != "linear", h["HCAHPS Linear Mean Value"])

scores = pd.DataFrame({
    "facility_id": h["Facility ID"],
    "measure_id": mid,
    "kind": kind,
    "value": value,
    "cms_value_text": raw_value.where(value.isna(), ""),  # keeps "Not Available" visible
    # Linear-score rows carry no footnote of their own; their reason is the hospital-level survey footnote.
    "footnote": h["HCAHPS Answer Percent Footnote"].where(kind != "star", h["Patient Survey Star Rating Footnote"]),
})

measures = pd.DataFrame({
    "measure_id": mid, "kind": kind, "question": h["HCAHPS Question"], "answer": h["HCAHPS Answer Description"],
    "start_date": h["Start Date"], "end_date": h["End Date"],
}).drop_duplicates()
assert measures["measure_id"].is_unique, "a measure has more than one question text or reporting period"

survey = h.drop_duplicates("Facility ID")[[
    "Facility ID", "Number of Completed Surveys", "Number of Completed Surveys Footnote",
    "Survey Response Rate Percent",
]]
hospitals = g.merge(survey, on="Facility ID", how="right")[[
    "Facility ID", "Facility Name", "City/Town", "State", "ZIP Code", "County/Parish",
    "Hospital Type", "Hospital Ownership", "Emergency Services",
    "Number of Completed Surveys", "Number of Completed Surveys Footnote", "Survey Response Rate Percent",
]]
hospitals.columns = [
    "facility_id", "name", "city", "state", "zip", "county", "hospital_type", "ownership", "emergency_services",
    "completed_surveys", "survey_footnote", "response_rate_pct",
]
hospitals["completed_surveys"] = num(hospitals["completed_surveys"])
hospitals["response_rate_pct"] = num(hospitals["response_rate_pct"])

hospitals.to_csv(out / "hospitals.csv", index=False)
scores.to_csv(out / "scores.csv", index=False)
measures.to_csv(out / "measures.csv", index=False)
print(f"hospitals.csv: {len(hospitals):,} rows | scores.csv: {len(scores):,} rows | measures.csv: {len(measures)} rows")
