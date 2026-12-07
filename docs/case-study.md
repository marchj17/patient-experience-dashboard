# Case study: a patient experience scorecard for hospital leaders

![The summary screen for one hospital, compared with similar hospitals](screenshots/summary-desktop.png)

*Live dashboard: https://marchj17.github.io/patient-experience-dashboard/. The page opens on a random hospital; the screenshot shows NorthShore University HealthSystem – Evanston Hospital, picked at random for the accuracy checks.*

## The problem

Every U.S. hospital that takes Medicare reports a patient survey called HCAHPS. CMS publishes the results as one long file: 512,209 rows, one per hospital per survey answer. A hospital's chief medical officer or patient experience lead can look up their own hospital on Medicare's Care Compare site, which shows its scores next to state and national averages. It doesn't rank the hospital against hospitals like it or say where it falls furthest behind.

I designed the dashboard for a leader with five minutes. It answers four questions, in this order:

1. Where do we stand against our state, similar hospitals and the nation?
2. Where are our biggest gaps?
3. Which topics go hand in hand with patients recommending a hospital?
4. What changed since last year?

## The data

- **HCAHPS hospital results** from the CMS Provider Data Catalog, released November 12, 2026, covering patients discharged in calendar 2025. The file lists 4,787 hospitals; 3,940 of them have published results. CMS gives a reason for each of the other 847: too few patients to report (367), results not available for this period (308), or the hospital doesn't take part in the Medicare reporting programs that publish these results (172).
- **Hospital General Information** (same release) for each hospital's location and type.
- **The prior year** (calendar 2024) from CMS's archive, for the "since 2024" column.

Every file, its download date and its SHA-256 are in [data-sources.md](data-sources.md).

## Decisions that shaped the dashboard

**One score everywhere: the share of patients giving the best answer.** CMS publishes three scores per topic: this "top-box" percentage, a 0–100 linear score and a 1–5 star rating. Top-box is the only one CMS publishes for states and the nation, it covers all 3,940 hospitals (linear scores and stars cover only the 3,181 with 100 or more surveys), and it reads in plain English: "70% would definitely recommend." In this release it ranks hospitals almost exactly as the linear score does (rank correlation 0.96 to 0.98), so a second score would add jargon without changing who ranks where. The star rating appears as context only.

**Similar hospitals means same type and similar survey volume.** CMS's files have no bed counts, so the number of completed surveys stands in for size: under 100, 100 to 299, and 300 or more. When a group has fewer than 30 hospitals, the comparison widens to every hospital of that type, and the screen says so.

**Gaps are ranked by percentile among similar hospitals, and the points are shown too.** Ranking by raw points would favor topics where hospitals vary widely. But percentiles exaggerate small differences on topics where hospitals are bunched together: among acute care hospitals with 300 or more surveys, the middle half spans only 5 points on "Doctors communicated well." So each gap shows both numbers ("34 of 100, 1.8 points below average"), and the main chart draws the middle half of similar hospitals as a grey band. A topic counts as a gap only if the hospital is below the middle of its group; 589 hospitals have no gap at all, and the dashboard says that instead of listing strengths as weaknesses.

**The two headline outcomes are not gaps.** "Would definitely recommend" and "Rated the hospital 9 or 10" are results of care, not things a CMO can act on directly, so they lead the page and the gap ranking uses the 9 care topics.

## The 2025 survey change

CMS updated the HCAHPS survey for patients discharged from January 2025. Some questions were added, one topic was revised, and the survey gained a web mode. A naive dashboard would draw a trend line straight through the change.

I checked each topic against CMS's own documents: the question crosswalk on hcahpsonline.org, the Hospital Value-Based Purchasing crosswalk (which names the six dimensions CMS still scores across the change), and CMS's transition-period release, which pooled old and new survey months only for the unchanged topics.

- **7 of the 11 topics are comparable** with 2024 and show a change.
- **4 are not:** "Got help quickly" was revised, and "Staff worked together," "Could rest and recover" and "Family told what symptoms to watch for" are new. These show a "Question changed" label instead of a number.

Two details from this work shaped the screen:

- Same wording doesn't guarantee same results. "Quiet at night" kept identical wording but fell 3 points nationally (62% to 59%) once it sat inside the new block of rest questions. The page says that trends cover the same questions on an updated survey.
- A hospital's score typically moves 3 to 6 points from one year to the next by chance. The page says so next to the "since 2024" column, so a 1-point drop doesn't read as news.

I compared calendar 2024 with calendar 2025 rather than with the previous quarterly release, because the previous release shares 9 of its 12 months with the current one.

## What matters most, and why it isn't a bar chart

Across 3,940 hospitals, I correlated each care topic with the two outcomes. "Staff worked together" (r = 0.84 with the 0–10 rating, 0.72 with recommending) and "Nurses communicated well" (0.82, 0.71) lead for both outcomes, and still lead among hospitals with 100 or more surveys. Cleanliness comes last.

I cut the planned 9-bar chart. Every pair of care topics correlates at 0.47 or more, because hospitals that do well on one topic tend to do well on all of them, so nine bars would make the middle of the ranking look sharper than it is. The dashboard instead lists the top three and shows where the selected hospital ranks on each, with the caption "A pattern across hospitals, not proof of cause."

## Design

The first version worked but put the same small ranking bar on screen eight times, and its most useful chart was the smallest. I rebuilt the page around one main chart: each topic on a shared scale, with the grey band for the middle half of similar hospitals, a tick for their average and a dot for this hospital. The look borrows from a printed quality report in a board packet: warm paper, dark ink and one teal accent for "this hospital."

- When a hospital falls below the band, its dot becomes a hollow brick-red ring with the words "Below the band," so the meaning never depends on color alone. About 22% of hospital-topic results fall below their band.
- Labels are plain English ("Medicines were explained"); the official CMS question appears on hover.
- Every sentence on the page is generated from the data, so it updates when CMS refreshes.
- The page opens on a random hospital so that no real hospital is featured by default, and it carries a note that HCAHPS results used in advertising should go through legal and compliance review.

On a phone, each chart row stacks: the topic, score and rank sit on one line with the band chart below it. The "since 2024" column is hidden at that width to keep the rows readable.

<img src="screenshots/chart-phone.jpg" width="300" alt="The main chart on a phone: each topic with its score, rank and band chart">

**What I cut:** the linear score, the 9-bar driver chart, the repeated ranking bars, and a rule that would have hidden gaps smaller than survey noise (showing the points next to each gap does that job more honestly).

## How I checked the numbers

Every number on the page comes from CMS's files, and four checks had to pass before publishing.

1. **Automated checks on every refresh (20 checks).** They cover hospital counts by state, valid score ranges, no duplicate rows, every "Not Available" kept empty rather than turned into zero, and every hospital joining to the hospital information file. To prove they work, I planted three errors (a suppressed value set to zero, a dropped footnote, a duplicate row): seven checks failed.
2. **Recalculating CMS's state and national averages.** CMS doesn't document its method, so I tested four. For the topic-level figures, a simple average of hospitals reproduces CMS exactly 88.6% of the time and is never more than 1 point off (the 1-point misses come from CMS rounding each hospital's score). Weighting by survey count matches only about 1 in 5. Two findings changed the build:
   - CMS includes VA hospitals in its averages, although one of its own footnotes says it doesn't.
   - Question-level averages can't be reproduced from public data, because CMS hides those results for the 325 hospitals with fewer than 50 surveys but still counts them. So the dashboard shows CMS's published state and national averages, not a recalculation.
3. **Spot-check against Care Compare.** I compared 167 values for 11 hospitals, including a suppressed hospital, a very small one, a footnoted one, a VA hospital and the largest by survey count, against Medicare's Care Compare website. All 167 matched.
4. **An independent recount.** A separate Claude Code session that had never seen the build re-derived 1,163 headline numbers straight from the raw CMS files and saved its answers before looking at the dashboard. 1,159 matched exactly. The other 4 exposed two rules I had never written down: exact halves round to the even digit (78.25 shows as 78.2), and gap ties are broken on the points shown on screen. Neither changes whether a topic counts as a gap. Both are now documented in [methods.md](methods.md).

The full record is in [accuracy-log.md](accuracy-log.md).

## Limits

- Correlations across hospitals describe hospitals, not patients, and they don't show cause.
- The top-box score hides how the remaining patients split between "usually" and "never."
- Survey volume is a rough stand-in for hospital size.
- CMS's scores are adjusted for patient mix and survey mode by CMS; the dashboard uses them as published.

## How it's built

A Python and pandas pipeline reshapes the CMS files, runs the checks and writes one data file (8.2 MB, 0.8 MB compressed). The dashboard is a single static HTML page that reads it, so it runs with no server, no login and no hosting cost. The data loading is kept separate from the page layout so the same approach could be reused for another public dataset.
