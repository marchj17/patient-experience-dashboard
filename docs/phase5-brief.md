# Phase 5 brief: independent numbers check (accuracy check 4)

You are checking a patient-experience dashboard built from CMS HCAHPS data. You have not seen how it was built, and that is the point: re-derive its headline numbers **from the raw CMS files with your own code**, freeze your answers, and only then compare them with what the dashboard ships.

## Rules
1. **Until step 2, do not open** `src/`, `site/`, `data/processed/`, `docs/methods.md`, `docs/accuracy-log.md` or `docs/spot-check.csv`. Do not import or copy code from the project. You may read `CLAUDE.md`, `docs/data-sources.md`, `docs/measures.md` and this brief.
2. Write all your work in a new folder, `independent-check/`. Change no other file except the accuracy log in step 3.
3. Use the project's Python: `.venv/bin/python` (pandas is installed; scipy is not).
4. "Not Available" or "Not Applicable" is missing. Never treat it as 0.
5. Check the raw files' SHA-256 against `docs/data-sources.md` before you start.

## Data
- Current release: `data/raw/2026-11-12/` — `HCAHPS-Hospital.csv` (hospital level, long format), `HCAHPS-State.csv`, `HCAHPS-National.csv`, `Hospital_General_Information.csv`, `Footnote_Crosswalk.csv`. Reporting period: discharges 01/01/2025 – 12/31/2025.
- Prior year: `data/raw/archive/2025-11-26/HCAHPS-Hospital.csv`, discharges 01/01/2024 – 12/31/2024 (confirm the dates in the file).
- Join hospital type from `Hospital_General_Information.csv` ("Hospital Type") on "Facility ID".

## Definitions the dashboard uses
- **Score:** "HCAHPS Answer Percent" for these 11 top-box measure IDs.
  - Outcomes: `H_RECMND_DY` (would definitely recommend), `H_HSP_RATING_9_10` (rated 9 or 10).
  - Care topics: `H_COMP_1_A_P`, `H_COMP_2_A_P`, `H_COMP_3_A_P`, `H_COMP_5_A_P`, `H_COMP_6_Y_P`, `H_COMP_8_A_P`, `H_COMP_9_A_P`, `H_CLEAN_HSP_A_P`, `H_SYMP_AFTER_Y_D_P`.
- **Hospital with results:** has a number for these measures. Completed surveys come from "Number of Completed Surveys".
- **Peer group:** same hospital type and survey band (fewer than 100, 100–299, 300 or more completed surveys). If that type-and-band group has fewer than 30 hospitals with results, the peer group is the whole hospital type (all sizes).
- **Percentile within a group:** (hospitals scoring lower + 0.5 × hospitals scoring the same) ÷ hospitals in the group × 100, rounded to a whole number. The hospital itself counts in the group. Groups: peers, same state, all U.S. hospitals with results.
- **Peer average:** mean score of the peer group, rounded to 1 decimal.
- **Typical range:** 25th and 75th percentile score of the group (linear interpolation, like pandas' default), rounded to 1 decimal.
- **Biggest gaps (vs peers):** rank the 9 care topics by peer percentile, lowest first; ties go to the topic furthest below the peer average, then to measure ID alphabetically. A topic counts as a gap only if its peer percentile is below 50. Report the top 3 gaps (or fewer).
- **What matters most:** across all hospitals with results, Pearson correlation between each care topic and each of the 2 outcomes; rank the 9 topics per outcome.
- **Change since 2024:** only for `H_COMP_1_A_P`, `H_COMP_2_A_P`, `H_COMP_5_A_P`, `H_COMP_6_Y_P`, `H_CLEAN_HSP_A_P`, `H_HSP_RATING_9_10`, `H_RECMND_DY`. Change = 2025 score − 2024 score; missing if either year is missing.
- **State and national averages:** CMS's published figures in the State and National files, read as they are.

## Step 1: derive and freeze
Write `independent-check/derive.py` and run it. Save the results to `independent-check/results.json` (or CSV files) and commit that folder before step 2. Include:
- **Counts:** hospitals in the HCAHPS file; hospitals with results; peer group sizes for every peer group; hospitals with no care topic below the 50th peer percentile.
- **Sample hospitals:** `140010`, `241327`, `05031F`, `370078`, one hospital you find whose peer group is a whole-type "all sizes" group, and 5 more picked at random with `random.seed(5)` from the sorted list of hospitals with results. For each, per topic: score, peer group, peer group size, peer average, peer percentile, state percentile, national percentile, peer typical range, 2024 score and change; plus its top 3 gaps.
- **Drivers:** r for each care topic and outcome, with the rank.
- **Published averages:** the state and national averages for the sample hospitals' states.

## Step 2: compare
Only now open `site/data.json`, the file the dashboard ships. Its structure: `hospitals[]` (each with `id`, `peer_group`, `peer_n`, `state_n`, and `scores[]` in the order of `measures[]`, fields `value`, `peer_pct`, `peer_avg`, `state_pct`, `nation_pct`, `gap_peer`, `prior`, `change`), `bands.peer[peer_group]` and `bands.nation` (pairs of 25th and 75th percentile), `state_avg`, `nation_avg`, `drivers`, `meta`. Write `independent-check/compare.py` to match every number from step 1 against it. Allow 0.05 for rounding on 1-decimal figures; everything else must match exactly.

## Step 3: report
- Add the result under "Check 4 — Independent numbers check" in `docs/accuracy-log.md`: date, what was compared, how many numbers matched, and every difference with its cause.
- For each difference, find out which side is wrong. If the cause is an ambiguity in this brief rather than a bug, say so. Do not change the dashboard's code; report what should change.
- Commit `independent-check/` and the accuracy log. End with a short summary: pass or fail, and the list of differences.
