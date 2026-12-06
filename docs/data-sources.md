# Data sources

All files come from the CMS Provider Data Catalog (https://data.cms.gov/provider-data/).
Raw files are kept in `data/raw/<CMS release date>/` and are not committed to Git (the HCAHPS file is 173 MB).
To re-download, use the URLs below; the SHA-256 lets you confirm you have the exact same file.

**Download date:** 2026-12-06
**CMS refresh period:** Hospital Care Compare data is refreshed quarterly (January, April, July, October). HCAHPS uses a 12-month collection period, refreshed quarterly (CMS Downloadable Database Dictionary, October 2026, p. 31).

| File | CMS dataset (ID) | CMS modified / released | Reporting period in file | Rows | SHA-256 |
|---|---|---|---|---|---|
| `HCAHPS-Hospital.csv` | Patient survey (HCAHPS) - Hospital (`dgck-syfz`) | 2026-10-19 / 2026-11-12 | 01/01/2025 – 12/31/2025 | 512,209 | `c7cc9241c9726f15a00e9e6c44b7fd72ceb16f173a515776faa0fcb50dd71069` |
| `HCAHPS-State.csv` | Patient survey (HCAHPS) - State (`84jm-wiui`) | 2026-10-19 / 2026-11-12 | 01/01/2025 – 12/31/2025 | 4,704 | `7e159a3109dff5a62bbd99ec7c1969c5d0c0c7358ed4167c4cdaac40ffded098` |
| `HCAHPS-National.csv` | Patient survey (HCAHPS) - National (`99ue-w85f`) | 2026-10-19 / 2026-11-12 | 01/01/2025 – 12/31/2025 | 84 | `53d699851fbabd2791c59ae17b4e725d42846cf44f8fb32f094d2194b43b1f73` |
| `Hospital_General_Information.csv` | Hospital General Information (`xubh-q36u`) | 2026-10-26 / 2026-11-12 | n/a | 5,435 | `ff2a82a7149975fb86348e7f901aa3bcd9f3701e8b0ecd0ab34702df193ff559` |
| `Footnote_Crosswalk.csv` | Footnote Crosswalk (`y9us-9xdf`) | 2025-09-18 | n/a | 32 | `5214e1468fb04c5cdeac8920f2c446cccaa65e2f6f929424cd228042a52d963e` |
| `HOSPITAL_Data_Dictionary.pdf` | Hospital Downloadable Database Dictionary, October 2026 | — | — | 100 pages | `9688c69950c0052ff3b0e1af05065c563aeb3dcc626a116b6dff4e70d31ee962` |

## Download URLs

- HCAHPS Hospital: https://data.cms.gov/provider-data/sites/default/files/resources/78a50346fbe828ea0ce2837847af6a7c_1792599592/HCAHPS-Hospital.csv
- HCAHPS State: https://data.cms.gov/provider-data/sites/default/files/resources/e4ca53701c73500a3188874f2bbd2854_1792599605/HCAHPS-State.csv
- HCAHPS National: https://data.cms.gov/provider-data/sites/default/files/resources/08eefc5ab7c6cce7b3555fd79b0d8eec_1792599600/HCAHPS-National.csv
- Hospital General Information: https://data.cms.gov/provider-data/sites/default/files/resources/d3bf87c5505155f549d603688414f3c6_1793059553/Hospital_General_Information_2.csv (saved as `Hospital_General_Information.csv`)
- Footnote Crosswalk: https://data.cms.gov/provider-data/sites/default/files/resources/f29bb7c812e242f6edfef0a4b7d0eaca_1760630713/Footnote_Crosswalk.csv
- Data dictionary: https://data.cms.gov/provider-data/sites/default/files/data_dictionaries/hospital/HOSPITAL_Data_Dictionary.pdf

Dataset pages: https://data.cms.gov/provider-data/dataset/dgck-syfz (swap in the other IDs above).
URLs change with each CMS refresh; the dataset ID stays the same. The catalog API at
`https://data.cms.gov/provider-data/api/1/metastore/schemas/dataset/items/<ID>` gives the current download link.

## Notes on the documentation

- The dictionary's general HCAHPS description (p. 31) still lists "quietness" and "transition of care" as topics. The file itself and the dictionary's Appendix B (pp. 93–94) use the updated 2025 survey: restfulness (which now includes quietness), care coordination and information about symptoms, with no care transition measure. Appendix B matches the file, so we follow it.
