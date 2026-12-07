# Methods

## Score
Top-box % for each of the 11 topics. See [measures.md](measures.md) for the IDs and the reasons.

## Comparison groups
Every hospital with published results (3,940 in the 2026-11-12 release) is compared four ways:

| Comparison | Average shown | Percentile among |
|---|---|---|
| State | CMS's published state figure | Hospitals in the same state |
| Peers (default) | Simple mean of the peer group | Peer group |
| Nation | CMS's published national figure | All hospitals with results |

- **Default peer group (decided 2026-12-06):** same CMS hospital type, same survey-volume band, nationwide.
  - Bands: fewer than 100 completed surveys, 100–299, and 300+. The 100 cutoff is CMS's threshold for star ratings.
  - Survey volume stands in for hospital size. These CMS files have no bed counts.
- **Fallback:** if a type + band group has fewer than 30 hospitals, the default uses all hospitals of that type. In this release, that applies to:
  - DoD hospitals under 300 surveys
  - VA hospitals under 300 surveys
  - critical access hospitals with 300+ surveys

  The group actually used is always named on screen.
- **Peer averages are simple means of hospitals**, the same method that reproduces CMS's state figures (see [accuracy-log.md](accuracy-log.md)).
- **State and national averages are CMS's published figures**, not our recalculation. We can't reproduce CMS's question-level figures exactly (accuracy-log.md, check 1).
- **Which hospitals appear (checked 2026-12-06):** every hospital in CMS's HCAHPS file, 4,787 in all, including the 847 with no published results for this period. CMS's hospital list has 5,435 hospitals; the other 648 aren't in the HCAHPS file: 632 psychiatric hospitals, 11 cancer hospitals and 5 long-term care hospitals. CMS publishes the cancer hospitals' survey results in a separate dataset ("Patient Survey (PCH - HCAHPS) PPS-Exempt Cancer Hospital"), which the dashboard doesn't use. HCAHPS surveys adult patients only.
- **Names are CMS's legal names,** which can differ from the brand people know. For example, VCU Medical Center in Richmond is listed as "Medical College of Virginia Hospitals" (490032). CMS's files have no health-system field, so searching for a system name finds only hospitals with that name in their legal name.
- **Who is included:** VA, DoD and footnoted small hospitals are included in every comparison group, as they are in CMS's averages. A hospital's own result carries its CMS footnote ("use with caution" for under 100 surveys).

## Percentile
Percentile = (peers scoring lower + half of peers scoring the same) ÷ peers × 100, with the hospital itself counted in the group.
Ties count as half because top-box scores are whole numbers and ties are common.

**Rounding (stated 2026-12-06, after check 4).** Percentiles are rounded to whole numbers, and averages and typical ranges to 0.1. All of this uses pandas/numpy's default, which rounds an exact half to the even digit: 48.5 shows as 48 and 78.25 as 78.2. Everyday half-up rounding would show 66 peer and 160 state percentiles 1 point higher, and none of those changes a gap call.
Read "72nd percentile among acute care hospitals with 300+ surveys" as: scored higher than about 72% of that group, counting ties as half.

## Typical range (the dashboard's grey band, added 2026-12-06)
- **What it is:** the 25th to 75th percentile score of the comparison group for each topic, from hospital-level top-box scores (pandas' default linear interpolation, rounded to 0.1). Peer "all sizes" groups use the whole hospital type, as the peer statistics do. Computed in `src/export.py` and recounted in `src/check_export.py`.
- **Why:** a rank alone overstates small differences. The band shows how tightly hospitals are bunched, so a reader can see when a low rank is only a point or two from the middle.
- **On screen:** a hospital below its band is drawn as a hollow brick-red ring with the words "Below the band", so the meaning never rests on color alone. In this release about 22% of hospital-topic results sit below their peer band.

## Biggest gaps (decided 2026-12-06)
- **What's ranked:** only the 9 care topics. "Rated the hospital 9 or 10" and "Would definitely recommend" are headline outcomes, not gaps, because they are results of care rather than something a CMO acts on directly.
- **How they're ranked:** by peer percentile, lowest first (`gap_rank` 1–9 in `topbox.csv`).
  - Ties go to the topic furthest below the peer mean in points, then to measure ID so the order is stable. The points are the displayed 1-decimal figure, so two topics that both show "0.9 below" count as tied, and their order follows measure ID.
- **Wording:** a topic is only called a "gap" if it is below the peer median (peer percentile under 50).
  - In this release, 589 hospitals have no care topic below their peer median. For them the dashboard should say "no topic below peers" rather than list strengths as gaps.
- **Other comparison groups:** the dashboard's "Compare with" menu also offers the hospital's state and all U.S. hospitals. These use the same rule, with state or national percentiles, and points measured against CMS's published state or national average (`src/export.py`). Hospitals with no care topic below the middle: 760 against their state and 784 nationally.

**Known limit: small differences on narrow topics.** Most hospitals sit within a few points of each other on some topics.
- *Example:* among acute care hospitals with 300+ surveys, the middle half of hospitals spans only 5 points on "Doctors communicated well" and "Got discharge information".
- *Effect:* near the median, one score point is worth 6–12 percentile points depending on the topic.
- *Why it matters:* a hospital 2 points below its peers can rank 20–25 percentiles lower, and 2 points is within normal survey noise for a few hundred surveys.
- **Decision (2026-12-06):** no noise rule. Every gap shows its points difference from the peer average next to the percentile (`vs_peer_mean` in `topbox.csv`), e.g. "31st percentile, 2 points below peers", so the reader can judge the size.

## What matters most (driver analysis)
**Method.**
- For each of the 9 care topics, we take the Pearson correlation between hospitals' top-box score on that topic and their score on each outcome ("Rated the hospital 9 or 10", "Would definitely recommend").
- The sample is all 3,940 hospitals with results. Each figure has a 95% interval (Fisher z).
- Output: `drivers.csv`, from `src/drivers.py`.

**How to describe it (required on screen).**
- This is association across hospitals, not cause.
- Hospitals that score well on one topic tend to score well on the others: every pair of care topics correlates at 0.47 or more. So no single topic can be read as the one to fix.
- Hospital-level correlations don't describe individual patients.

**What the 2026-11-12 release shows.**

| Correlation with... | Rated 9–10 | Would definitely recommend |
|---|---|---|
| Staff worked together | 0.84 | 0.72 |
| Nurses communicated well | 0.82 | 0.71 |
| Family told what symptoms to watch for | 0.75 | 0.67 |
| Doctors communicated well | 0.75 | 0.66 |
| Got help quickly | 0.75 | 0.63 |
| Could rest and recover | 0.73 | 0.62 |
| Medicines were explained | 0.71 | 0.61 |
| Got discharge information | 0.66 | 0.61 |
| Room and bathroom were clean | 0.66 | 0.57 |

- **Robust:** "Staff worked together" and "Nurses communicated well" lead for both outcomes. That holds in a sensitivity check restricted to the 3,181 hospitals with 100+ surveys.
- **Middle topics:** they are close together, and their order changes between outcomes and samples. Present them as a group, not as exact ranks.
- **Cleanliness:** weakest for both outcomes.
- **Recommend vs. rating:** "Would definitely recommend" correlates less with every topic than "Rated 9–10". Recommendation likely reflects things the survey doesn't ask about.
- **Verified:** all 18 all-hospital correlations match an independent hand calculation from `scores.csv`.

## What changed: which topics can be compared with 2024 (checked 2026-12-06)

**Comparable across the 2025 survey update (7 topics):**
- Nurses communicated well
- Doctors communicated well
- Medicines were explained
- Got discharge information
- Room and bathroom were clean
- Rated the hospital 9 or 10
- Would definitely recommend

**Not comparable (show a "survey changed" marker, no trend line):**
- Got help quickly: revised. The call-button question was removed and a "help right away" question was added.
- Could rest and recover: new in 2025.
- Staff worked together: new in 2025.
- Family told what symptoms to watch for: new in 2025.

**Evidence, all from CMS:**
1. **Question crosswalk** (hcahpsonline.org). The questions behind the 7 comparable topics are worded the same in the old and updated surveys. The one exception is a single word in a discharge question ("when" → "after").
2. **Hospital VBP program.** For FY 2027–2029, CMS will "only score on the six unchanged dimensions of the survey" (CMS FY 2025 IPPS final rule fact sheet). The VBP crosswalk names those six: nurses, doctors, cleanliness (with quietness), medicines, discharge information and overall rating. Responsiveness is excluded until FY 2030.
3. **CMS's own transition reporting.** The 2026-08-13 release covers discharges from Oct 2024 to Sep 2025.
   - In it, CMS pooled old-survey and new-survey months for exactly the unchanged topics: the 7 above, plus quietness.
   - It withheld responsiveness and the new topics.
   - "Would definitely recommend" isn't a VBP dimension, so this is the main evidence that CMS treats it as comparable.
4. **Sanity check on national figures, 2024 → 2025.**
   - Each unchanged topic moved 0–1 point.
   - Revised responsiveness dropped 3 points (67 → 64).

**Caveat.** Same wording doesn't guarantee same results.
- What else changed in 2025:
  - questions moved position
  - a web-first survey mode was added
  - CMS updated its patient-mix adjustment model
- *Example:* "Quiet at night" kept identical wording but fell 3 points nationally (62 → 59) once it sat inside the new restfulness block.
- The dashboard should say that trends cover the same questions on an updated survey.

**Which periods to compare (decided 2026-12-06).** Compare calendar 2024 (release 2025-11-26) with calendar 2025 (release 2026-11-12), year over year. Output columns in `topbox.csv`: `prior_value`, `prior_footnote`, `change`; the 4 non-comparable topics have `comparable_with_prior` = False and no change.
- *Why not the previous refresh:* the brief says "since the previous reporting period", but the previous refresh (2026-08-13) shares 9 of its 12 months with the current one. Any change from it would be mostly overlap.
- *Coverage:* 3,837 hospitals have results in both years.
- *Typical movement:* hospital-level year-to-year changes on these topics have a standard deviation of 3–6 points. The dashboard should give that context so ordinary noise doesn't read as news.
