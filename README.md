# Patient experience scorecard

A one-page dashboard that shows how any U.S. hospital's patients rated it in Medicare's national patient survey (HCAHPS), compared with similar hospitals, its state and the nation. It is built for a hospital leader with five minutes: where the hospital stands, where it trails most, which topics go hand in hand with patients recommending a hospital, and what changed since 2024.

**Live dashboard:** https://marchj17.github.io/patient-experience-dashboard/
**Case study:** [docs/case-study.md](docs/case-study.md)

![The summary screen](docs/screenshots/summary-desktop.png)

## Data

Public CMS data only: "Patient survey (HCAHPS) - Hospital" and "Hospital General Information" from the CMS Provider Data Catalog, release of November 12, 2026 (patients discharged in 2025), plus the 2024 results from CMS's archive. Sources, download dates and checksums: [docs/data-sources.md](docs/data-sources.md).

HCAHPS results used in advertising should go through your own legal and compliance review.

## Documentation

- [docs/measures.md](docs/measures.md): the 11 topics in plain English, with CMS's official names
- [docs/methods.md](docs/methods.md): scores, comparison groups, percentiles, gaps, drivers and the 2025 survey change
- [docs/accuracy-log.md](docs/accuracy-log.md): the four accuracy checks and what they found

## Rebuild it

Requires Python 3.13. The 2024 comparison files come from CMS's archive (links in `docs/data-sources.md`) and go in `data/raw/archive/2025-11-26/`. Run these from the project folder. The download step puts the current CMS release in `data/raw/<release date>/`; if CMS has refreshed since 2026-11-12, use that folder name in the later steps.

```bash
python3 -m venv .venv
```

```bash
.venv/bin/pip install -r requirements.txt
```

```bash
.venv/bin/python src/download.py
```

```bash
.venv/bin/python src/clean.py data/raw/2026-11-12
```

```bash
.venv/bin/python src/checks.py data/raw/2026-11-12
```

```bash
.venv/bin/python src/state_check.py data/raw/2026-11-12
```

```bash
.venv/bin/python src/analysis.py data/raw/2026-11-12 data/raw/archive/2025-11-26
```

```bash
.venv/bin/python src/check_analysis.py data/raw/2026-11-12 data/raw/archive/2025-11-26
```

```bash
.venv/bin/python src/drivers.py
```

```bash
.venv/bin/python src/export.py data/raw/2026-11-12
```

```bash
.venv/bin/python src/check_export.py data/raw/2026-11-12
```

Each `check` script stops with an error if any number is off. To view the dashboard:

```bash
.venv/bin/python -m http.server 8000 --directory site
```

Then open http://localhost:8000.
