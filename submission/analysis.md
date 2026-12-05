# Does the earnings gap differ by subject?

Among the selected campuses, the Ivy-minus-public gap in published median annual earnings five years after a bachelor's degree was **$38,144 larger in Economics** than in General Psychology. Comparing only campuses that published both figures increased that difference to **$47,579**. [SQLite audit](../verification/sql-audit.json) · [Guided run](../results/guided/analysis.json) · [Autonomous run](../results/autonomous/result.json)

## Who and what the figures describe

The focus was chosen after a feasibility check of subject coverage. The protocol fixed eight Ivies and six named public campuses, Economics (4506), General Psychology (4201), bachelor's degrees (3) and five-year earnings (EARN_MDN_5YR). Each campus contributes one published school median per subject. Within each group, the middle school median counts, or the midpoint of the two middle medians for an even count. A gap requires three reporting campuses on each side. The headline subtracts the Psychology gap from the Economics gap. [Campus identities](../logs/source-check.json) · [Decision rules](../plan.md)

The October 15, 2026 College Scorecard release pools federally aided graduates from award years 2016–17 and 2017–18. Treasury measured their earnings in 2022 and 2023 and adjusted them to 2024 dollars. The population covers graduates who survived through the measurement year, worked and were out of school during that year. Each dollar figure below describes one year of earnings. [Source files, hashes and documentation](../data/README.md) · [Dictionary audit](../tools/audit.py)

| Campuses used | Subject | Ivy reporting | Ivy median | Public reporting | Public median | Ivy minus public |
|---|---|---:|---:|---:|---:|---:|
| All reporting | Economics | 8/8 | $152,186.50 | 6/6 | $90,531.50 | $61,655 |
| All reporting | General Psychology | 3/8 | $85,353 | 5/6 | $61,842 | $23,511 |
| Reporting both | Economics | 3/8 | $159,654 | 5/6 | $88,564 | $71,090 |
| Reporting both | General Psychology | 3/8 | $85,353 | 5/6 | $61,842 | $23,511 |

The primary subtraction is $61,655 − $23,511 = **$38,144**, which matches the user's independent Excel result. Both Python implementations and the separate SQLite ranking calculation reproduce every median and gap in the table. [Guided code](../tools/guided.py) · [Autonomous code](../src/autonomous.py) · [Audit output](../verification/sql-audit.json) · [Excel workbook](../verification/manual-checked.xlsx)

## What changes on the same campuses?

Every selected campus reported Economics. Among Ivy Psychology programs, two values were suppressed and three campus–field rows were absent. One public Psychology row was absent. There were no missing earnings cells or numeric zeros among the matching rows. The intersection therefore keeps all Psychology reporters and removes five Ivies and one public campus from Economics. Among the remaining campuses the Ivy Economics median rises by $7,467.50 and the public median falls by $1,967.50. Together these changes widen the Economics gap by $9,435. The Psychology gap stays at $23,511, giving $71,090 − $23,511 = **$47,579**. [Campus-level grid](../results/guided/campus-field.tsv) · [Intersection IDs and medians](../verification/sql-audit.json)

For an applicant, the reporting pattern matters as much as the threshold. Only three of eight Ivies enter the Psychology comparison. The earnings of graduates in the other five programs cannot be recovered from these cells. Ohio State Psychology also shares a reporting entity with four external branches, while the selected main campus counts once. The sample describes these campuses and graduates. Admissions, program choice and subsequent work are selective, and the data provide neither individual counterfactual earnings nor personal net tuition. The observed difference alone cannot tell a student which choice would pay for itself. [Reporting-unit investigation](../data/README.md) · [Run comparison](../verification/autonomous-vs-guided.md)
