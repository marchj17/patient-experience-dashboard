"""Phase 5 independent numbers check: re-derive the headline numbers from the raw CMS files.

Written without reading the project's own code (see docs/phase5-brief.md).
Run: .venv/bin/python independent-check/derive.py  -> writes independent-check/results.json
"""
import hashlib, json, math, random
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
CUR = ROOT / "data/raw/2026-11-12"
PRIOR = ROOT / "data/raw/archive/2025-11-26/HCAHPS-Hospital.csv"
OUT = Path(__file__).resolve().parent / "results.json"

SHA = {  # from docs/data-sources.md
    CUR / "HCAHPS-Hospital.csv": "c7cc9241c9726f15a00e9e6c44b7fd72ceb16f173a515776faa0fcb50dd71069",
    CUR / "HCAHPS-State.csv": "7e159a3109dff5a62bbd99ec7c1969c5d0c0c7358ed4167c4cdaac40ffded098",
    CUR / "HCAHPS-National.csv": "53d699851fbabd2791c59ae17b4e725d42846cf44f8fb32f094d2194b43b1f73",
    CUR / "Hospital_General_Information.csv": "ff2a82a7149975fb86348e7f901aa3bcd9f3701e8b0ecd0ab34702df193ff559",
    PRIOR: "c11338a55a9ee674566493fe8abde8748d2809163e86de100bc45aaa382d8751",
}
OUTCOMES = ["H_RECMND_DY", "H_HSP_RATING_9_10"]
TOPICS = ["H_COMP_1_A_P", "H_COMP_2_A_P", "H_COMP_3_A_P", "H_COMP_5_A_P", "H_COMP_6_Y_P",
          "H_COMP_8_A_P", "H_COMP_9_A_P", "H_CLEAN_HSP_A_P", "H_SYMP_AFTER_Y_D_P"]
MEASURES = OUTCOMES + TOPICS
TREND = ["H_COMP_1_A_P", "H_COMP_2_A_P", "H_COMP_5_A_P", "H_COMP_6_Y_P", "H_CLEAN_HSP_A_P",
         "H_HSP_RATING_9_10", "H_RECMND_DY"]
FIXED_SAMPLE = ["140010", "241327", "05031F", "370078"]


def half_up(x, nd=0):
    # Brief says "rounded"; Python's round() is banker's. Half-up is the everyday reading.
    f = 10 ** nd
    return math.floor(x * f + 0.5) / f if nd else int(math.floor(x + 0.5))


def pct_rank(value, group):
    """(lower + 0.5 * same) / n * 100, unrounded. The hospital itself is in `group`."""
    lower = (group < value).sum()
    same = (group == value).sum()
    return (lower + 0.5 * same) / len(group) * 100


def band(n):
    return "<100" if n < 100 else ("100-299" if n < 300 else "300+")


def read(path):
    # keep_default_na=False: "Not Available" stays a string, then to_numeric makes it NaN, never 0.
    return pd.read_csv(path, dtype=str, keep_default_na=False)


def wide(df):
    d = df[df["HCAHPS Measure ID"].isin(MEASURES)].copy()
    assert not d.duplicated(["Facility ID", "HCAHPS Measure ID"]).any(), "duplicate hospital-measure rows"
    d["v"] = pd.to_numeric(d["HCAHPS Answer Percent"], errors="coerce")
    bad = d.loc[d["v"].isna(), "HCAHPS Answer Percent"].unique()
    assert set(bad) <= {"Not Available", "Not Applicable"}, bad
    return d.pivot(index="Facility ID", columns="HCAHPS Measure ID", values="v")


# ---- self-checks of the two helpers ----
assert pct_rank(2, pd.Series([1, 2, 2, 3])) == 50.0
assert half_up(2.5) == 3 and half_up(0.45, 1) == 0.5

for p, h in SHA.items():
    assert hashlib.sha256(p.read_bytes()).hexdigest() == h, f"SHA-256 mismatch: {p}"

hosp = read(CUR / "HCAHPS-Hospital.csv")
assert set(zip(hosp["Start Date"], hosp["End Date"])) == {("01/01/2025", "12/31/2025")}
prior_raw = read(PRIOR)
assert set(zip(prior_raw["Start Date"], prior_raw["End Date"])) == {("01/01/2024", "12/31/2024")}

w = wide(hosp)
info = hosp.drop_duplicates("Facility ID").set_index("Facility ID")
assert info.index.is_unique and hosp.groupby("Facility ID")["Number of Completed Surveys"].nunique().max() == 1
gen = read(CUR / "Hospital_General_Information.csv").set_index("Facility ID")
assert gen.index.is_unique

has = w[MEASURES].notna()
assert set(has.sum(axis=1).unique()) <= {0, len(MEASURES)}, "some hospitals have only part of the 11 scores"
res = w[has.all(axis=1)].copy()
res["state"] = info.loc[res.index, "State"]
res["type"] = gen.reindex(res.index)["Hospital Type"]
assert res["type"].notna().all(), "hospital with results missing from general info"
res["surveys"] = pd.to_numeric(info.loc[res.index, "Number of Completed Surveys"], errors="raise").astype(int)
res["band"] = res["surveys"].map(band)

tb_size = res.groupby(["type", "band"]).size()
res["peer_group"] = [f"{t} | {b}" if tb_size[(t, b)] >= 30 else f"{t} | all sizes"
                     for t, b in zip(res["type"], res["band"])]


def members(group):
    """Peer groups overlap: a whole-type group holds every hospital of that type, whatever its band."""
    t, b = group.split(" | ")
    return res[(res["type"] == t) & ((res["band"] == b) | (b == "all sizes"))]


peer_sizes = {g: len(members(g)) for g in res["peer_group"].unique()}

prior = wide(prior_raw)

# ---- percentiles for every hospital (needed for the "no gaps" count) ----
pp = pd.DataFrame(index=res.index, columns=TOPICS, dtype=float)
peer_mean = pd.DataFrame(index=res.index, columns=TOPICS, dtype=float)
for g, sub in res.groupby("peer_group"):
    grp = members(g)
    for m in TOPICS:
        pp.loc[sub.index, m] = [pct_rank(v, grp[m]) for v in sub[m]]
        peer_mean.loc[sub.index, m] = grp[m].mean()
pp_round = pp.map(half_up)
no_gap = int((pp_round >= 50).all(axis=1).sum())
no_gap_unrounded = int((pp >= 50).all(axis=1).sum())


def gaps(fid):
    rows = [(int(pp_round.loc[fid, m]), res.loc[fid, m] - peer_mean.loc[fid, m], m) for m in TOPICS]
    rows = [r for r in rows if r[0] < 50]
    return [m for _, _, m in sorted(rows)[:3]]


# ---- sample hospitals ----
ids = sorted(res.index)
whole_type = sorted(i for i in ids if res.loc[i, "peer_group"].endswith("all sizes"))[0]
random.seed(5)
rand5 = random.sample(ids, 5)
sample = FIXED_SAMPLE + [whole_type] + rand5
assert len(set(sample)) == len(sample) and all(i in res.index for i in sample)


def r1(x):
    return None if pd.isna(x) else half_up(float(x), 1)


hospitals = {}
for fid in sample:
    r = res.loc[fid]
    peers = members(r["peer_group"])
    state = res[res["state"] == r["state"]]
    topics = {}
    for m in MEASURES:
        v = r[m]
        before = prior[m].get(fid) if m in TREND and m in prior.columns else None
        before = None if before is None or pd.isna(before) else float(before)
        p_raw, s_raw, n_raw = pct_rank(v, peers[m]), pct_rank(v, state[m]), pct_rank(v, res[m])
        topics[m] = {
            "score": float(v),
            "peer_avg": r1(peers[m].mean()), "peer_avg_raw": float(peers[m].mean()),
            "peer_pct": half_up(p_raw), "peer_pct_raw": p_raw,
            "state_pct": half_up(s_raw), "state_pct_raw": s_raw,
            "nation_pct": half_up(n_raw), "nation_pct_raw": n_raw,
            "peer_p25": r1(peers[m].quantile(0.25)), "peer_p75": r1(peers[m].quantile(0.75)),
            "prior_2024": before if m in TREND else None,
            "change": (float(v) - before) if (m in TREND and before is not None) else None,
        }
    hospitals[fid] = {
        "why": ("fixed in brief" if fid in FIXED_SAMPLE else
                "first hospital (by ID) in a whole-type peer group" if fid == whole_type else
                "random.sample(sorted ids, 5) after random.seed(5)"),
        "state": r["state"], "type": r["type"], "surveys": int(r["surveys"]),
        "peer_group": r["peer_group"], "peer_n": len(peers), "state_n": len(state),
        "measures": topics, "top_gaps": gaps(fid),
    }

# ---- drivers ----
drivers = {}
for o in OUTCOMES:
    rs = {m: float(res[m].corr(res[o])) for m in TOPICS}
    order = sorted(rs, key=lambda m: -rs[m])
    drivers[o] = {m: {"r": rs[m], "rank": order.index(m) + 1} for m in TOPICS}

# ---- national typical range (for bands.nation) ----
nation_band = {m: [r1(res[m].quantile(0.25)), r1(res[m].quantile(0.75))] for m in MEASURES}

# ---- published averages ----
st = read(CUR / "HCAHPS-State.csv")
na = read(CUR / "HCAHPS-National.csv")
states = sorted({h["state"] for h in hospitals.values()})
st = st[st["State"].isin(states) & st["HCAHPS Measure ID"].isin(MEASURES)]
assert not st.duplicated(["State", "HCAHPS Measure ID"]).any()
state_avg = {s: {m: float(v) for m, v in zip(g["HCAHPS Measure ID"], pd.to_numeric(g["HCAHPS Answer Percent"]))}
             for s, g in st.groupby("State")}
na = na[na["HCAHPS Measure ID"].isin(MEASURES)]
nation_avg = dict(zip(na["HCAHPS Measure ID"], pd.to_numeric(na["HCAHPS Answer Percent"]).astype(float)))
assert len(nation_avg) == len(MEASURES) and all(len(v) == len(MEASURES) for v in state_avg.values())

out = {
    "notes": {
        "rounding": "whole-number percentiles and 1-decimal figures rounded half up; *_raw fields are unrounded",
        "gap_tiebreak": "rank by rounded peer percentile, then (score - unrounded peer mean), then measure ID",
        "no_gap_rule": "count of hospitals whose rounded peer percentile is >= 50 on all 9 care topics",
        "peer_group_names": "'<Hospital Type> | <band>' or '<Hospital Type> | all sizes' (this check's own labels)",
    },
    "counts": {
        "hospitals_in_hcahps_file": int(hosp["Facility ID"].nunique()),
        "hospitals_with_results": len(res),
        "hospitals_without_results": int(len(w) - len(res)),
        "type_band_sizes": {f"{t} | {b}": int(n) for (t, b), n in tb_size.items()},
        "peer_group_sizes": {k: int(v) for k, v in sorted(peer_sizes.items())},
        "hospitals_with_no_topic_below_50th_peer_pct": no_gap,
        "same_using_unrounded_pct": no_gap_unrounded,
    },
    "hospitals": hospitals,
    "drivers": drivers,
    "nation_band": nation_band,
    "state_avg": state_avg,
    "nation_avg": nation_avg,
}
OUT.write_text(json.dumps(out, indent=1, sort_keys=False))
print(f"wrote {OUT}: {len(res)} hospitals with results, sample {sample}")
