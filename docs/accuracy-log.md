# Accuracy log

## Check 3 — Automated data checks (`src/checks.py`)

**2026-12-06, CMS release 2026-11-12 (discharges 01/01/2025 – 12/31/2025): all 20 checks pass.**

- Covers: hospital counts by state, valid score ranges, answer shares adding up to 100%, no duplicates, every "Not Available" kept empty (124,986 rows), every 0 traced to a 0 in CMS's file (1,846), every value and footnote identical to CMS's file, every hospital joining to Hospital General Information.
- **Proof the checks catch errors:** we planted three errors in the processed data: a suppressed value turned into 0, a dropped footnote and a duplicate row. Seven checks failed and the script exited with an error. After rebuilding the data, all checks passed again.

## Check 1 — State and national averages vs. CMS (`src/state_check.py`)

**2026-12-06, CMS release 2026-11-12: PASS.**

**Method.** CMS doesn't document how it calculates its state averages.
- *What CMS says:* the CMS data dictionary, the Care Compare VA page, and hcahpsonline.org's technical specifications and October 2026 summary report say nothing about weighting.
- *The closest CMS comes:* the summary report describes the figures as the "Average 'top box' score for participating, publicly reported hospitals in this state." It counts 3,940 hospitals nationally, which matches our 3,940 hospitals with results.
- *What we did:* we tested four ways of averaging and kept the one that reproduces CMS's numbers.

| Method | Measures published for every hospital (1,696 state/national figures) | | Question-level measures (2,756) | |
|---|---|---|---|---|
| | exact | within 1 pt | exact | within 1 pt |
| **Simple mean, all hospitals with results** | **88.6%** | **100%** (max diff 1) | 63.1% | 94.7% (max 5) |
| Simple mean, excluding VA | 77.9% | 99.3% (max 2) | 56.2% | 93.3% (max 5) |
| Weighted by completed surveys, all hospitals | 22.6% of all figures | 56.1% of all figures (max 12) | | |
| Weighted by completed surveys, excluding VA | 20.8% of all figures | 53.4% of all figures (max 13) | | |

**Conclusions and mismatches explained**

1. **CMS uses a simple average of hospitals, not weighted by survey count.** Weighting gets only about 1 in 5 figures exactly right.
2. **VA hospitals are included in CMS's state and national averages in this release.** Including them matches better, and excluding them creates 2-point misses.
   - CMS footnote 21 says VA results "are not included in state and national averages", but that footnote isn't attached to any row in this release.
   - We follow what the numbers show and recheck on each refresh. The state check prints both versions.
3. **The 1-point differences are rounding.** CMS publishes each hospital's score as a whole number, and averaging those rounded numbers can land 1 point off CMS's own figure.
4. **Question-level measures (e.g. "nurses listened carefully") differ by up to 5 points.**
   - *Why:* CMS hides these for the 325 hospitals with fewer than 50 surveys (footnote 10), but still counts those hospitals in its averages.
   - *Why CMS runs higher:* those small hospitals score higher (77.6% "Always" on topic measures vs. 69.0% for the rest).
   - *Where it shows most:* rural states with many small hospitals: SD, NE, WY, MT and ND.
   - *Consequence:* we can't reproduce these figures from public hospital data. **For the dashboard, use CMS's published state and national figures, not our recalculation.**
5. **No CMS figures for AS, GU, MP and VI.** CMS footnote 5 says "Results are not available for this reporting period."

## Check 2 — Care Compare spot-check

**2026-12-06, CMS release 2026-11-12: PASS. All 167 items match Care Compare (11 hospitals).** John checked each item on Care Compare; the comparison with our values was scripted.

**The sample.** `src/spot_check_sample.py` picks 11 hospitals with a fixed random seed. The fill-in sheet is [spot-check.csv](spot-check.csv): 167 items, with our value next to a blank for Care Compare's value.
- **Edge cases:**
  - a hospital with fewer than 50 surveys (footnote 10)
  - a hospital with data-collection discrepancies (footnote 11)
  - a suppressed hospital (footnote 1, no scores)
  - the hospital with the most completed surveys (a stand-in for a large academic center, because the CMS files don't flag teaching status)
  - a VA hospital
- **Random:** 6 hospitals. Each one also includes one state average and one national average to check.

**How to check.** Open each link and click "View Inpatient Survey Results".
- Care Compare's page must say "Data last updated: November 12, 2026". If CMS has refreshed since then, the numbers won't match, and we re-download first.
- Fill in `care_compare_value` and `match_yes_no` for each item. Note anything odd in `notes`.

**Results.** [spot-check.csv](spot-check.csv) holds both columns side by side.

| | Items | Match |
|---|---|---|
| Hospital percentages (11 topics × 10 hospitals) | 110 | 110 |
| Completed surveys, response rate, star rating | 33 | 33 |
| Survey footnote | 11 | 11 (4 footnoted: Care Compare value recorded as the footnote number; 7 with no footnote on either side) |
| State and national averages | 12 | 12 |
| Suppressed hospital shows no percentages | 1 | 1 |
| **Total** | **167** | **167** |

**What this confirms about the edge cases**
- **Small hospital (footnote 10):** Care Compare shows its topic scores and no star rating, as our data does.
- **Footnote 11 hospital:** scores and star rating shown; the footnote matches.
- **Suppressed hospital (footnote 1):** no surveys, response rate or percentages on Care Compare. Our data keeps these empty, not zero.
- **VA hospitals (2):** shown with scores, as in our data.
- **State and national averages:** CMS's published figures match what Care Compare displays, which supports using them on the dashboard (see Check 1).

**Data date confirmed.** John confirmed that Care Compare showed "Data last updated: November 12, 2026" during the check, the same release as our files.

**Limit.** Every value matched exactly, so this check found nothing to fix. It covers 11 hospitals, so it confirms the pipeline reads CMS's file correctly. The automated checks (Check 3) cover every row.

## Check 4 — Independent numbers check

**Date:** 2026-12-06. **Result: PASS. The check found no calculation errors.** 1,159 of 1,163 numbers matched. The 4 differences come from two points the brief (`docs/phase5-brief.md`) leaves open, and the dashboard's answer to each is defensible.

**How:** a fresh Claude Code session that had not seen the build wrote `independent-check/derive.py` from the brief alone. It read the raw CMS files after checking their SHA-256 against `docs/data-sources.md`, and it froze its answers in `independent-check/results.json` (commit `254c7f9`) before it opened anything the dashboard produced. `independent-check/compare.py` then matched them against `site/data.json`. Tolerances: 0.05 on 1-decimal figures, 0.0005 on r (shipped at 3 decimals), exact on everything else.

**What was compared (1,163 numbers):**
- Counts: 4,787 hospitals in the HCAHPS file, 3,940 with results, the size of each of the 9 peer groups and their names, and 589 hospitals with no care topic below the 50th peer percentile.
- 10 sample hospitals: `140010`, `241327`, `05031F`, `370078`, `01019F` (the first hospital by ID in a whole-type "all sizes" peer group), and 5 picked with `random.seed(5)`: `340155`, `140182`, `391316`, `180149`, `450039`. For each: state, type, surveys, peer group, peer and state group sizes, and for all 11 measures the score, peer, state and national percentiles, peer average, peer typical range, 2024 score and change. Also each hospital's top 3 gaps.
- Drivers: r and rank for 9 topics × 2 outcomes. National typical range for 11 measures. CMS state averages for the 9 sample states and the national averages.

**Differences and causes:**

| # | Number | Independent | Dashboard | Cause | Which side is wrong |
|---|---|---|---|---|---|
| 1–3 | `05031F` peer typical range, 25th percentile, for `H_COMP_1_A_P`, `H_COMP_2_A_P`, `H_SYMP_AFTER_Y_D_P` (peer group: VA hospitals with 300+ surveys, n = 98) | 78.3, 80.3, 74.3 | 78.2, 80.2, 74.2 | The exact values are 78.25, 80.25 and 74.25: position 24.25 lies between 78 and 79, and likewise for the others. The independent check rounds half up. The dashboard uses pandas `.round(1)`, which rounds exact halves to even. | Neither. The brief says "rounded" without a rule. |
| 4 | `140182` top 3 gaps | Restfulness, symptoms info, doctors | Restfulness, doctors, symptoms info | Doctors and symptoms info tie on peer percentile (39). The brief breaks ties by distance below the peer average. Unrounded, symptoms info is slightly further below (−0.880 vs −0.876). The dashboard uses the displayed 1-decimal distance, where both are −0.9, so it falls through to measure ID and puts doctors first. | Neither. The brief doesn't say rounded or unrounded. The dashboard's order matches what a reader sees on screen. On unrounded percentiles (38.9 vs 39.1) doctors would also come first. |

**Wider look at rounding (beyond the sample):** the dashboard rounds every percentile half to even. Across all 3,940 hospitals, 66 peer percentiles and 160 state percentiles fall exactly on a half (for example 48.5). Those would show 1 point higher under half-up rounding. No national percentile does. None crosses the 50th-percentile line (49.5 rounds to 50 either way), so no gap call changes.

**What should change (not done here; no dashboard code was edited):**
- Add one line to `docs/methods.md` saying that all rounding is half to even (pandas/numpy). This matters most for percentiles and typical ranges that land on exact halves. Alternatively, switch to half-up if the displayed numbers should follow everyday rounding. Either is fine; it just needs to be stated.
- Say in `docs/methods.md` that gap ties are broken on the displayed (1-decimal) distance from the peer average, then measure ID.
- No change to the numbers is needed.

**Resolved (2026-12-06):** John chose to keep the dashboard's rounding as it is. Both rules are now stated in `docs/methods.md` (the "Rounding" note under Percentile, and the tie-break line under Biggest gaps).

**Re-run against the deployed site (2026-12-06):** `derive.py` was run again. The raw files' SHA-256 still matched and `results.json` came out byte-identical. The `data.json` served at https://marchj17.github.io/patient-experience-dashboard/data.json was downloaded (SHA-256 `49f1fea5…c9e8d`). It is byte-identical to `site/data.json` in the repo. `compare.py <downloaded file>` gave the same result: 1,159 of 1,163 matched, plus the same 4 known differences from rounding and the tie-break (rows 1–4 above). **Still PASS.**
