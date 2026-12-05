# Error analysis

| Actual incident | Diagnosis | Remedy and rerun evidence |
|---|---|---|
| The first guided source check stopped on `PS`. | Its parser expected the older suppression spelling. Treating PS as zero or excluding it silently would break the missingness audit. | The October 2026 technical guide confirmed PS. The parser accepts both spellings and still rejects unknown values. The rerun found 24 target records and the final grid retained the two suppressed cells. [Original command log](logs/commands.md) · [Source check](logs/source-check.json) · [Grid](results/guided/campus-field.tsv) |
| The autonomous preflight stopped on the sector check. | The implementation assumed another sector encoding. This release uses the literal labels Public and Private, nonprofit. | The agent inspected the source labels, corrected the filter and reran check before compare. All 14 campus identities passed. [Original session](results/autonomous/session.md) · [Independent output](results/autonomous/result.json) |
| First attempt to export the manual workbook called an unavailable arrayBuffer method. | The spreadsheet exporter supplies a save method. | The attempted export produced no workbook. The next attempt used save, then verified the nine rows, ten columns, numeric types and initially empty L2. The current workbook contains the subsequent Excel formula. [Workbook](verification/manual-checked.xlsx) |

The two source-check failures share one cause: assuming a categorical encoding before inspecting this release. The specialist skill now requires checking literal suppression and sector tokens. The historical records retain the preflight failures. No failed preflight produced an earnings summary to restore. The two saved analyses needed no numeric correction. For future reruns the autonomous writer now requires a fresh output path and uses exclusive creation, as the guided writer already did. [Skill](.agents/skills/scorecard-analyst/SKILL.md) · [Run reconciliation](verification/autonomous-vs-guided.md)

## Deliberate checker fixtures

The SQLite audit altered temporary copies in memory. It replaced a real suppression token and its state/value with a reported zero, and supplied a headline with the subtraction reversed. The same row and headline comparators used for the genuine outputs rejected both mutations (2/2). Exact observed and expected values are recorded in the audit JSON. These fixtures did not alter student evidence or represent actual model-answer failures. [Audit implementation](tools/audit.py) · [Detection evidence](verification/sql-audit.json)
