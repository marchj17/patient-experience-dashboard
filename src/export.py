"""Phase 4: pack the checked analysis into one data file for the dashboard page. All numbers are computed here
(or earlier in the pipeline); the page only displays them.

Usage:  .venv/bin/python src/export.py data/raw/2026-11-12
(run src/analysis.py and src/drivers.py first) Writes site/data.json.
"""
import json
import sys
from pathlib import Path

import pandas as pd

raw = Path(sys.argv[1])
proc = Path("data/processed")
h = pd.read_csv(proc / "hospitals.csv", dtype={"facility_id": str, "survey_footnote": str})
s = pd.read_csv(proc / "scores.csv", dtype={"facility_id": str, "footnote": str})
t = pd.read_csv(proc / "topbox.csv", dtype={"facility_id": str, "footnote": str, "prior_footnote": str})
m = pd.read_csv(proc / "measures.csv").set_index("measure_id")
drv = pd.read_csv(proc / "drivers.csv")
fn_text = pd.read_csv(raw / "Footnote_Crosswalk.csv", dtype=str).set_index("Footnote")["Footnote Text"].to_dict()

TOPICS = t.drop_duplicates("measure_id").set_index("measure_id")["topic"]  # plain labels, set in analysis.py
OUTCOMES = set(t.loc[t["gap_rank"].isna(), "measure_id"])  # the 2 global ratings have no gap rank
order = [*sorted(OUTCOMES, reverse=True), *[k for k in TOPICS.index if k not in OUTCOMES]]  # recommend, rating, care
assert OUTCOMES == {"H_HSP_RATING_9_10", "H_RECMND_DY"} and len(order) == 11


def clean(x):
    """NaN -> None so it becomes JSON null; whole numbers stay whole."""
    x = x.item() if hasattr(x, "item") else x  # numpy number -> plain Python number
    if x is None or (isinstance(x, float) and pd.isna(x)):
        return None
    return int(x) if isinstance(x, float) and x.is_integer() else x


# Gap ranks against state and nation, same rule as analysis.py uses for peers:
# lowest percentile first; ties -> furthest below the group's average, then measure ID.
t["vs_state"] = t["value"] - t["state_avg_cms"]
t["vs_nation"] = t["value"] - t["nation_avg_cms"]
care = t[~t["measure_id"].isin(OUTCOMES)]
for pct, vs, out in (("state_pct", "vs_state", "gap_state"), ("nation_pct", "vs_nation", "gap_nation")):
    t[out] = care.sort_values(["facility_id", pct, vs, "measure_id"]).groupby("facility_id").cumcount() + 1

star = s[s["measure_id"] == "H_STAR_RATING"].set_index("facility_id")
by_h = {fid: g.set_index("measure_id").loc[order] for fid, g in t.groupby("facility_id")}

hospitals = []
for r in h.itertuples():
    g = by_h.get(r.facility_id)
    rec = {"id": r.facility_id, "name": r.name, "city": r.city, "state": r.state, "type": r.hospital_type,
           "surveys": clean(r.completed_surveys), "response_rate": clean(r.response_rate_pct),
           "footnote": clean(r.survey_footnote),
           "star": clean(star["value"].get(r.facility_id)), "star_footnote": clean(star["footnote"].get(r.facility_id)),
           "scores": None}
    if g is not None:
        first = g.iloc[0]
        rec.update(peer_group=first["peer_group"], peer_n=clean(first["peer_n"]), state_n=clean(first["state_n"]))
        rec["scores"] = [{
            "value": clean(x["value"]), "footnote": clean(x["footnote"]),
            "peer_pct": clean(x["peer_pct"]), "peer_avg": clean(x["peer_mean"]), "gap_peer": clean(x["gap_rank"]),
            "state_pct": clean(x["state_pct"]), "gap_state": clean(x["gap_state"]),
            "nation_pct": clean(x["nation_pct"]), "gap_nation": clean(x["gap_nation"]),
            "prior": clean(x["prior_value"]), "change": clean(x["change"]),
        } for _, x in g.iterrows()]
    hospitals.append(rec)

st = t.drop_duplicates(["state", "measure_id"]).pivot(index="state", columns="measure_id", values="state_avg_cms")[order]
nat = t.drop_duplicates("measure_id").set_index("measure_id").loc[order]
comparable = t[t["comparable_with_prior"]]


def middle_half(keys):
    """25th and 75th percentile score (pandas' default linear interpolation) for each group and topic."""
    g = t.groupby([*keys, "measure_id"])["value"]
    return pd.DataFrame({"lo": g.quantile(0.25), "hi": g.quantile(0.75)}).round(1)


def as_list(q):
    return [[clean(q.loc[k, "lo"]), clean(q.loc[k, "hi"])] for k in order]


# The typical range of the comparison group. Peers follow analysis.py: an "all sizes" group is the whole type.
t["type"] = t["peer_group"].str.rsplit(", ", n=1).str[0]
by_type, by_peer, by_state = middle_half(["type"]), middle_half(["peer_group"]), middle_half(["state"])
bands = {
    "peer": {pg: as_list(by_type.loc[pg.rsplit(", ", 1)[0]] if pg.endswith(", all sizes") else by_peer.loc[pg])
             for pg in t["peer_group"].unique()},
    "state": {st_: as_list(by_state.loc[st_]) for st_ in t["state"].unique()},
    "nation": as_list(middle_half([])),
}
sd = comparable.groupby("measure_id")["change"].std()
drv_all = drv[drv["sample"] == "all hospitals"].sort_values("rank")

data = {
    "meta": {
        "dataset": "CMS Provider Data Catalog: Patient survey (HCAHPS) - Hospital",
        "release": raw.name,
        "period": f"{m['start_date'].iloc[0]} - {m['end_date'].iloc[0]}",
        "prior_period": comparable["prior_period"].iloc[0],
        "hospitals_with_results": int(t["facility_id"].nunique()),
        "change_sd_range": [round(sd.min(), 1), round(sd.max(), 1)],
    },
    "measures": [{"id": k, "label": TOPICS[k], "official": m.loc[k, "question"], "outcome": k in OUTCOMES,
                  "comparable": bool(nat.loc[k, "comparable_with_prior"])} for k in order],
    "footnotes": fn_text,
    "state_avg": {state: [clean(v) for v in row] for state, row in st.iterrows()},
    "nation_avg": [clean(v) for v in nat["nation_avg_cms"]],
    "bands": bands,
    "drivers": {o: [{"id": x.measure_id, "r": x.r, "r_low": x.r_low, "r_high": x.r_high} for x in g.itertuples()]
                for o, g in drv_all.groupby("outcome")},
    "drivers_n": int(drv_all["n"].iloc[0]),
    "hospitals": hospitals,
}
out = Path("site/data.json")
out.parent.mkdir(exist_ok=True)
out.write_text(json.dumps(data, allow_nan=False, separators=(",", ":")))  # allow_nan=False: a NaN fails loudly
print(f"site/data.json: {out.stat().st_size / 1e6:.1f} MB, {len(hospitals):,} hospitals "
      f"({sum(x['scores'] is not None for x in hospitals):,} with results)")
