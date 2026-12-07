"""Phase 5 step 2: compare the frozen independent results with what the dashboard ships (site/data.json).

Run: .venv/bin/python independent-check/compare.py [path/to/data.json]   (exit code 1 if any number differs)
1-decimal figures may differ by 0.05 (rounding); r values by 0.0005 (shipped at 3 decimals); all else exact.
"""
import json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
mine = json.loads((ROOT / "independent-check/results.json").read_text())
site = json.loads(Path(sys.argv[1] if len(sys.argv) > 1 else ROOT / "site/data.json").read_text())

ids = [m["id"] for m in site["measures"]]
TOPICS = [m["id"] for m in site["measures"] if not m["outcome"]]
BAND_NAME = {"<100": "fewer than 100 surveys", "100-299": "100-299 surveys", "300+": "300+ surveys",
             "all sizes": "all sizes"}
OUTCOME_LABEL = {m["id"]: m["label"] for m in site["measures"] if m["outcome"]}
hosp = {h["id"]: h for h in site["hospitals"]}

ok, diffs = 0, []


def check(what, a, b, tol=0.0):
    """a = independent, b = dashboard. Pairs where both are missing are not counted."""
    global ok
    if a is None and b is None:
        return
    same = (a == b) if (a is None or b is None or isinstance(a, (str, list))) else abs(a - b) <= tol + 1e-9
    if same:
        ok += 1
    else:
        diffs.append(f"{what}: independent={a!r} dashboard={b!r}")


def site_group(g):
    t, b = g.split(" | ")
    return f"{t}, {BAND_NAME[b]}"


# ---- counts ----
c = mine["counts"]
check("count: hospitals in HCAHPS file", c["hospitals_in_hcahps_file"], len(site["hospitals"]))
check("count: hospitals with results", c["hospitals_with_results"], site["meta"]["hospitals_with_results"])
check("count: drivers_n", c["hospitals_with_results"], site["drivers_n"])
with_results = [h for h in site["hospitals"] if h.get("peer_group")]
check("count: hospitals with a peer group", c["hospitals_with_results"], len(with_results))
site_sizes = {}
for h in with_results:
    site_sizes.setdefault(h["peer_group"], set()).add(h["peer_n"])
for g, n in c["peer_group_sizes"].items():
    s = site_sizes.get(site_group(g), {None})
    check(f"peer group size: {site_group(g)}", n, s.pop() if len(s) == 1 else sorted(s))
check("peer groups: names", sorted(map(site_group, c["peer_group_sizes"])), sorted(site_sizes))
ti = [ids.index(m) for m in TOPICS]
no_gap = sum(all(h["scores"][i]["peer_pct"] >= 50 for i in ti) for h in with_results)
check("count: hospitals with no topic below 50th peer percentile",
      c["hospitals_with_no_topic_below_50th_peer_pct"], no_gap)

# ---- sample hospitals ----
for fid, me in mine["hospitals"].items():
    s = hosp[fid]
    g = site_group(me["peer_group"])
    for k, v in [("state", me["state"]), ("type", me["type"]), ("surveys", me["surveys"]), ("peer_group", g),
                 ("peer_n", me["peer_n"]), ("state_n", me["state_n"])]:
        check(f"{fid} {k}", v, s[k])
    for m, x in me["measures"].items():
        i = ids.index(m)
        y = s["scores"][i]
        check(f"{fid} {m} score", x["score"], y["value"])
        for k in ["peer_pct", "state_pct", "nation_pct"]:
            check(f"{fid} {m} {k}", x[k], y[k])
        check(f"{fid} {m} peer_avg", x["peer_avg"], y["peer_avg"], 0.05)
        lo, hi = site["bands"]["peer"][g][i]
        check(f"{fid} {m} peer p25", x["peer_p25"], lo, 0.05)
        check(f"{fid} {m} peer p75", x["peer_p75"], hi, 0.05)
        check(f"{fid} {m} prior 2024", x["prior_2024"], y["prior"])
        check(f"{fid} {m} change", x["change"], y["change"])
    site_gaps = sorted((y["gap_peer"], ids[i]) for i, y in enumerate(s["scores"])
                       if y["gap_peer"] is not None and y["gap_peer"] <= 3 and y["peer_pct"] < 50)
    check(f"{fid} top gaps", me["top_gaps"], [m for _, m in site_gaps])

# ---- drivers ----
for o, topics in mine["drivers"].items():
    lst = site["drivers"][OUTCOME_LABEL[o]]
    for m, x in topics.items():
        pos = [j for j, d in enumerate(lst) if d["id"] == m][0]
        check(f"driver {o} {m} r", x["r"], lst[pos]["r"], 0.0005)
        check(f"driver {o} {m} rank", x["rank"], pos + 1)

# ---- typical range, nation ----
for m, (lo, hi) in mine["nation_band"].items():
    slo, shi = site["bands"]["nation"][ids.index(m)]
    check(f"nation band {m} p25", lo, slo, 0.05)
    check(f"nation band {m} p75", hi, shi, 0.05)

# ---- published averages ----
for st, avg in mine["state_avg"].items():
    for m, v in avg.items():
        check(f"state avg {st} {m}", v, site["state_avg"][st][ids.index(m)])
for m, v in mine["nation_avg"].items():
    check(f"nation avg {m}", v, site["nation_avg"][ids.index(m)])

print(f"{ok} matched, {len(diffs)} differ")
for d in diffs:
    print("  DIFF", d)
sys.exit(1 if diffs else 0)
