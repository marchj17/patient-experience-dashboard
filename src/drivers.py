"""Phase 3 "What matters most?": how closely each care topic moves with the two global ratings, across hospitals.

Usage:  .venv/bin/python src/drivers.py
(run src/analysis.py first)

Pearson correlation of hospital top-box scores, with a 95% interval (Fisher z).
This is association across hospitals, not cause, and says nothing about individual patients.
Writes data/processed/drivers.csv.
"""
import math
from pathlib import Path

import pandas as pd

OUTCOMES = {"H_HSP_RATING_9_10": "Rated the hospital 9 or 10", "H_RECMND_DY": "Would definitely recommend"}

proc = Path("data/processed")
t = pd.read_csv(proc / "topbox.csv", dtype={"facility_id": str})
wide = t.pivot(index="facility_id", columns="measure_id", values="value")
surveys = t.drop_duplicates("facility_id").set_index("facility_id")["completed_surveys"]
labels = t.drop_duplicates("measure_id").set_index("measure_id")["topic"]
care = [m for m in wide.columns if m not in OUTCOMES]


def corr_table(w, sample):
    rows = []
    for out_id, out_label in OUTCOMES.items():
        for m in care:
            r, n = w[m].corr(w[out_id]), len(w)
            z, se = math.atanh(r), 1 / math.sqrt(n - 3)
            rows.append({"outcome": out_label, "measure_id": m, "topic": labels[m], "sample": sample, "n": n,
                         "r": round(r, 3), "r_low": round(math.tanh(z - 1.96 * se), 3),
                         "r_high": round(math.tanh(z + 1.96 * se), 3)})
    return pd.DataFrame(rows)


res = pd.concat([corr_table(wide, "all hospitals"),
                 corr_table(wide[surveys.reindex(wide.index) >= 100], "100+ surveys (sensitivity check)")])
res["rank"] = res.groupby(["outcome", "sample"])["r"].rank(ascending=False, method="min").astype(int)
res.sort_values(["sample", "outcome", "rank"]).to_csv(proc / "drivers.csv", index=False)

pd.set_option("display.width", 200)
print(res.pivot_table(index="topic", columns=["sample", "outcome"], values="r")
      .sort_values(("all hospitals", "Would definitely recommend"), ascending=False).to_string())
print("\nTopics with each other (all hospitals), lowest pair:",
      wide[care].corr().where(lambda c: c < 1).stack().min().round(3))
