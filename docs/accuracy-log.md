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

**Limit.** Every value matched exactly, so this check found nothing to fix. It covers 11 hospitals, so it confirms the pipeline reads CMS's file correctly. The automated checks (Check 3) cover every row.

## Check 4 — Independent numbers check

Not started (Phase 5).
