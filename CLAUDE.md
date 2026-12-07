# Patient Experience Dashboard (HCAHPS) — project brief

## What this is
A portfolio project. It shows John can take a large public dataset and turn it into a fast, decision-ready view for a busy stakeholder.

**Data:** CMS's HCAHPS patient experience survey results for every U.S. hospital that reports them, from the CMS Provider Data Catalog (dataset "Patient survey (HCAHPS) - Hospital"), joined with hospital details (location, type, ownership) from CMS's hospital general information dataset.

**The stakeholder:** a health system CMO or patient experience leader with five minutes. The dashboard answers, in this order:
1. **Where do we stand?** A selected hospital's results against its state, chosen peers and the nation.
2. **Where are the biggest gaps?** The measures furthest below peers.
3. **What matters most?** Across all hospitals, which measures move together most closely with "overall rating" and "would recommend." This is association, not cause, and the dashboard must say so.
4. **What changed?** Movement since the previous reporting period, only where the measures are comparable (see "The survey changed in 2025").

**Later:** John may rebuild the same approach on the CFPB Consumer Complaint Database. Keep the data loading separate from the dashboard layout so a second dataset could reuse the layout, but don't build anything for CFPB now.

## Who I'm working with
- John: brand strategist, B.A. in Mathematical Economics. He has finished Python projects (a marketing mix model, a search-lift tool) and is still a beginner programmer.
- Before each step, explain in 2–3 plain sentences what we're doing and why. Give exact terminal commands one at a time.
- Keep steps small and commit after each working step.
- He wants direct, honest feedback, especially on whether a chart actually earns its place.
- Builds on his **personal computer and accounts**. No employer data or systems.

## Hard rules
1. **Public CMS data only.** Download from the official CMS Provider Data Catalog. Record the dataset name, download date and refresh period for every file in `docs/data-sources.md`.
2. **Never fabricate statistics.** Every number on the dashboard comes from the data, with its source and reporting period visible.
3. **Verify data details in CMS's own documentation** (the data dictionary, hcahpsonline.org, Care Compare technical notes) before building on them. Measure names, columns and footnotes change between refreshes.
4. **Respect CMS footnotes and suppression.** Some hospitals have too few surveys, or footnotes that limit how their scores should be read. Honor these; never quietly treat a suppressed value as zero or drop footnotes.
5. **Keep commentary neutral about real hospitals.** This dashboard names real hospitals, including John's employer. On-screen insights describe what the data shows. No editorializing about any hospital, and no featuring of his employer by default.
6. **Not marketing claims.** Add a note that HCAHPS results used in advertising should go through the user's own legal/compliance review.

## Coding principles
Adapted from the Karpathy guidelines (https://github.com/multica-ai/andrej-karpathy-skills; MIT license). Follow them throughout:
1. **Think before coding.** State your assumptions, point out tradeoffs and ask John when something is unclear, instead of guessing.
2. **Simplicity first.** Write the least code that does the job. No features nobody asked for. Never simplify away a validation check from this brief, though.
3. **Surgical changes.** Change only what the task needs. Don't refactor or "tidy" unrelated code.
4. **Define how you'll check it, then check it.** Before each step, say how we'll know it worked (a test, a count, a match against a CMS figure). Don't call a step done until that check passes.

## Accuracy checks (required before anything is published)
1. **Check against CMS's state averages.** CMS publishes a separate HCAHPS state-level file. Recalculate state results from the hospital-level data and compare them with CMS's published state figures. Investigate and explain every mismatch. CMS's state numbers may weight results differently, so confirm the method in CMS's documentation before treating a difference as an error.
2. **Spot-check hospitals against Care Compare.** About 10 hospitals: most chosen at random, plus edge cases (a small hospital, a hospital with footnoted or suppressed scores, a large academic medical center). John compares the dashboard's numbers with Medicare's Care Compare website and records the results in `docs/accuracy-log.md`.
3. **Automated checks that fail loudly.** Run on every data refresh: hospital counts by state are in a plausible range; scores are within valid ranges; no duplicate hospital-measure rows; suppressed or footnoted values never become zero; every hospital in the HCAHPS file joins to the hospital information file (or the mismatch is listed).
4. **Independent numbers check.** Before publishing, John opens a **fresh Claude Code session** that hasn't seen the build. It re-derives the headline numbers (for example, a sample hospital's percentiles, the top three gaps, the driver ranking) straight from the raw CMS files using its own code, and compares. Differences get resolved before launch. Record results in `docs/accuracy-log.md`.

## The survey changed in 2025 (design around this)
CMS updated the HCAHPS survey for patients discharged from January 2025: new questions, some removed, new measures (such as care coordination, restfulness and information about symptoms), and changes to how it's administered. Public reporting moved through a transition, with fewer measures shown for a few refreshes, then the updated measure set.

What this means for the dashboard:
- **The default view uses the latest refresh only,** with its reporting period stated clearly.
- **Comparisons over time only for measures CMS treats as comparable** across the change. Check CMS's documentation (including its crosswalk of updated survey questions to measures) before showing any trend across 2024 → 2025. Where a measure isn't comparable, show a visible "survey changed" marker rather than a misleading line.
- This is a strength for the case study: it shows judgment about data that a naive dashboard would get wrong.

## Design principles
- **Summary first, detail second.** One screen gives the headline: rank, the three biggest gaps, the strongest drivers. Detail views come after.
- **Every chart answers a question a CMO would ask.** If it doesn't, cut it.
- Plain-English labels instead of CMS jargon, with the official measure name available on hover or in a footnote.
- Clear comparisons (hospital vs. state vs. peers vs. nation) and honest scales.
- Each insight sentence is generated from the data, not hand-written, so it updates when the data refreshes.
- Accessible: readable contrast, color isn't the only signal, works on a laptop screen.

## Analysis notes
- **Peers:** let the user choose peers (for example, same state, similar size or type). Define the default peer group transparently.
- **"What matters most":** correlation or a simple regression across hospitals between each measure and the global ratings. Report it as association. Note that hospital-level correlations don't describe individual patients.
- **Sample size:** show each hospital's number of completed surveys and response rate where CMS provides them, and flag hospitals with small samples.
- **Ranks:** show percentiles with the comparison group named ("72nd percentile among Virginia hospitals").

## Tech plan (confirm with John)
- Python with pandas for the data pipeline: download, clean, reshape from CMS's long format to one row per hospital, and join hospital details.
- Dashboard: propose 2–3 options with tradeoffs (for example, a static HTML page that can be hosted free on GitHub Pages, or Streamlit). The final portfolio version should open from a link with no login and no server costs if possible.
- Keep the processed data small enough to ship with the dashboard.

## Phases
**Phase 0: Setup.** Folder, virtual environment, Git, GitHub repo.

**Phase 1: Get and understand the data.** Download the latest HCAHPS hospital file and the hospital general information file, plus their data dictionaries. Summarize for John: number of hospitals, measures, footnotes and the reporting period. Write `docs/data-sources.md` and `docs/measures.md` (each measure in plain English, with its official name).

**Phase 2: Clean and reshape.** One tidy table per hospital per measure, with footnotes kept. Build the automated checks (accuracy check 3) and run the state-average comparison (accuracy check 1).

**Phase 3: Analysis.** Percentiles, peer comparisons, gap ranking, driver analysis, and changes over time where measures are comparable. Then the Care Compare spot-check (accuracy check 2).

**Phase 4: Dashboard.** The summary screen first, then detail views. John reviews each chart: does it answer a stakeholder question?

**Phase 5: Independent numbers check** (accuracy check 4) in a fresh session. Nothing is published until it passes.

**Phase 6: Case study and README.** Include the accuracy checks and what they caught. Problem, data, the 2025 survey-change decision, design choices (what was cut and why), screenshots and a link.

## Current status
All phases (0–6) are done. All four accuracy checks pass (docs/accuracy-log.md). The dashboard is live at https://marchj17.github.io/patient-experience-dashboard/, published with GitHub Pages from `site/` (.github/workflows/pages.yml), with the README and case study (docs/case-study.md) in the repo. `src/download.py` re-downloads the data on each CMS refresh.
