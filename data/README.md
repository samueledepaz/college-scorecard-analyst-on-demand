# Frozen College Scorecard source

Retrieved 2026-12-03. The release date 2026-10-15 comes from the official archive name. The archive contains one CSV with 223,587 data records and 230 columns. The read-only scan found 24 unique target keys among 28 requested combinations. The verified ID, published name, OPEID6 and control for each campus are in [the source check](../logs/source-check.json).

| Local file | Official source | SHA-256 |
|---|---|---|
| raw/Most-Recent-Cohorts-Field-of-Study_10152026.zip | [Field-of-study release](https://ed-public-download.scorecard.network/downloads/Most-Recent-Cohorts-Field-of-Study_10152026.zip) | d42cd9ec5ffb4868e0f87f988fdbe10dc6c78adf427f9f6e5026a706d715be06 |
| raw/Most-Recent-Cohorts-Field-of-Study.csv | Original ZIP member, unchanged | 2559922449453b6cc137c65d1a4e84c3202c89617b955b60c34ea6cefb89c6cc |
| docs/dictionary.xlsx | [Official data dictionary](https://collegescorecard.ed.gov/files/CollegeScorecardDataDictionary.xlsx) | 8d258487f252aedc8c87bace61556446d49245bfe374734548bd861118e5cc4c |
| docs/FieldOfStudyDataDocumentation.pdf | [Official technical guide, October 2026](https://collegescorecard.ed.gov/files/FieldOfStudyDataDocumentation.pdf) | 2afd04a36d884be04082ed450af060cdbe7d3a35d674c07c10c1c5b3dff3ba43 |

On a fresh clone only, extract with `python -m zipfile -e data/raw/Most-Recent-Cohorts-Field-of-Study_10152026.zip data/raw`. The check tool authenticates the extracted CSV against its pinned SHA-256 before every query.

## Entities and validation

| CSV fields | Meaning and checks |
|---|---|
| UNITID, INSTNM, CONTROL | IPEDS campus ID, published name and sector. Check identity and sector against group membership. |
| OPEID6 | Six-digit federal reporting entity, kept as text. Multiple campuses can carry the same published earnings figure. |
| CIPCODE, CIPDESC | Four-digit subject code and label. Economics 4506 and General Psychology 4201. |
| CREDLEV, CREDDESC | Credential code and description. Code 3 means bachelor's degree. |
| EARN_MDN_5YR | Published program median annual earnings five years after completion, whole US dollars. Dictionary FieldOfStudy_Data_Dictionary row 178 and FieldOfStudy_Cohort_Map cell K164. |

Graduates received federal student aid, worked, survived through the measurement year and were not enrolled during it. The dictionary pools award years 2016–17 and 2017–18, measures earnings in calendar years 2022 and 2023 and expresses both in 2024 dollars.

Use (UNITID, CIPCODE, CREDLEV) as the campus key. Reject duplicates in scope, inconsistent campus identities, missing or repeated selected reporting IDs, malformed row widths and unrecognized earnings tokens. A missing key is absent. Blank, NULL or NA in an existing row is missing. PS indicates privacy suppression (older spelling PrivacySuppressed). Numeric zero is reported and enters the median. Preserve original bytes and flag external branches sharing the same field and reporting entity. For Ohio State Psychology the four external branches and selected main campus have identical published earnings tokens. Only the main campus is selected. Individual campus-only earnings cannot be isolated for this record.

Excel addresses assume the complete comma-delimited CSV imported with its original header at A1 and original row order. Import OPEID6 as text to preserve leading zeros.
