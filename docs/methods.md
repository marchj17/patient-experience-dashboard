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
- **Who is included:** VA, DoD and footnoted small hospitals are included in every comparison group, as they are in CMS's averages. A hospital's own result carries its CMS footnote ("use with caution" for under 100 surveys).

## Percentile
Percentile = (peers scoring lower + half of peers scoring the same) ÷ peers × 100, with the hospital itself counted in the group.
Ties count as half because top-box scores are whole numbers and ties are common.
Read "72nd percentile among acute care hospitals with 300+ surveys" as: scored higher than about 72% of that group, counting ties as half.

## Biggest gaps (decided 2026-12-06)
- **What's ranked:** only the 9 care topics. "Rated the hospital 9 or 10" and "Would definitely recommend" are headline outcomes, not gaps, because they are results of care rather than something a CMO acts on directly.
- **How they're ranked:** by peer percentile, lowest first (`gap_rank` 1–9 in `topbox.csv`).
  - Ties go to the topic furthest below the peer mean in points, then to measure ID so the order is stable.
- **Wording:** a topic is only called a "gap" if it is below the peer median (peer percentile under 50).
  - In this release, 589 hospitals have no care topic below their peer median. For them the dashboard should say "no topic below peers" rather than list strengths as gaps.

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
