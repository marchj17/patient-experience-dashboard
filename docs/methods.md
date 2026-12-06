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
