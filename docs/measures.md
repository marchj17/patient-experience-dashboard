# HCAHPS measures (CMS release 2026-11-12, patients discharged 01/01/2025 – 12/31/2025)

Source: `HCAHPS-Hospital.csv` measure IDs, checked against Appendix B of CMS's Hospital Downloadable Database Dictionary (October 2026, pp. 93–94).
This refresh uses the **updated 2025 survey** only. Plain-English labels are drafts for John to review.

## The 11 reported topics

Each topic has a 1–5 star rating (`<ID>_STAR_RATING`) and a 0–100 linear mean score (`<ID>_LINEAR_SCORE`) in the hospital file only,
plus the share of patients giving each answer (hospital, state and national files).

| Plain-English label (draft) | Official CMS name | Survey questions | Topic ID | Question-level IDs |
|---|---|---|---|---|
| Nurses communicated well | Composite 1: Communication with Nurses | Q1–Q3 | `H_COMP_1` | `H_NURSE_RESPECT`, `H_NURSE_LISTEN`, `H_NURSE_EXPLAIN` |
| Doctors communicated well | Composite 2: Communication with Doctors | Q4–Q6 | `H_COMP_2` | `H_DOCTOR_RESPECT`, `H_DOCTOR_LISTEN`, `H_DOCTOR_EXPLAIN` |
| Got help quickly | Composite 3: Responsiveness of Hospital Staff | Q13, Q14 | `H_COMP_3` | `H_BATH_HELP`, `H_RIGHT_AWAY` |
| Medicines were explained | Composite 5: Communication about Medicines | Q16, Q17 | `H_COMP_5` | `H_MED_FOR`, `H_SIDE_EFFECTS` |
| Got discharge information | Composite 6: Discharge Information | Q22, Q23 | `H_COMP_6` | `H_DISCH_HELP`, `H_SYMPTOMS` |
| Could rest and recover | Composite 8: Restfulness of Hospital Environment (new in 2025*) | Q8, Q9, Q18 | `H_COMP_8` | `H_REST_ENV`, `H_REST_QUIET_HSP`, `H_REST_REC` |
| Staff worked together | Composite 9: Care Coordination (new in 2025*) | Q10, Q11, Q19 | `H_COMP_9` | `H_INFORM_STAY`, `H_HSP_STAFF`, `H_CARE_STAY` |
| Room and bathroom were clean | Q7 Cleanliness of room and bathroom | Q7 | `H_CLEAN` | `H_CLEAN_HSP` |
| Family told what symptoms to watch for | Q20 Information on Symptoms during recovery at home (new in 2025*) | Q20 | `H_SYMP` | `H_SYMP_AFTER` |
| Rated the hospital 9 or 10 | Q24 Patients' Rating of the Facility (global) | Q24 | `H_HSP_RATING` | `H_HSP_RATING_9_10`, `_7_8`, `_0_6` |
| Would definitely recommend | Q25 Patients Recommending the Facility (global) | Q25 | `H_RECMND` | `H_RECMND_DY`, `_PY`, `_DN` |

\* "New in 2025" comes from the project brief; confirm against CMS's crosswalk of updated survey questions on hcahpsonline.org before using it on the dashboard.

Plus **`H_STAR_RATING`**: the HCAHPS summary star rating (1–5), one per hospital.

## Answer suffixes

| Suffix | Meaning |
|---|---|
| `_A_P`, `_U_P`, `_SN_P` | % answering "Always", "Usually", "Sometimes or Never" |
| `_Y_P`, `_N_P` | % answering "Yes", "No" |
| `_Y_D_P`, `_Y_SW_P`, `_N_P` | % answering "Yes, definitely", "Yes, somewhat", "No" |
| `_9_10`, `_7_8`, `_0_6` | % rating the hospital 9–10, 7–8, 0–6 |
| `_DY`, `_PY`, `_DN` | % who would definitely / probably / not recommend |
| `_LINEAR_SCORE` | 0–100 linear mean score (hospital file only) |
| `_STAR_RATING` | 1–5 stars (hospital file only) |

Counts: 84 answer-percent IDs + 11 linear scores + 11 star ratings + 1 summary star = 107 IDs per hospital.

## Quirks in CMS's own text (keep official names as-is in hover text)

- `H_CLEAN_HSP_A_P` reads "Room and room and bathroom were "Always" clean" (repeated words in CMS's label).
- Several labels contain double spaces (e.g. "courtesy and  respect").
- Restfulness (`H_COMP_8`) and Care Coordination (`H_COMP_9`) composites mix "Always/Usually" questions with "Yes, definitely/somewhat" questions; CMS reports their combined answer shares under the A/U/SN suffixes.
