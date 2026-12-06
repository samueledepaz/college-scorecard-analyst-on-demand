# Error analysis

## Verification at a glance

- I recalculated the headline in Excel. My result of **$38,144** matched the analysis. [Excel workbook, cell L2](verification/manual-checked.xlsx) · [My recorded result](verification/human-evidence.txt)
- The SQLite audit checked all **28 campus–subject entries** against the original release. The guided and autonomous runs agreed on the group medians, gaps and common-campus comparison. [Audit code](tools/audit.py) · [Audit results](verification/sql-audit.json) · [Run comparison](verification/autonomous-vs-guided.md)
- The agent passed **five selected trials**. Prior results were visible, so the grades describe how it handled those five examples. [Trial answers and grades](evaluation/grades.md)
- The checker caught **both deliberate errors**. It detected a suppressed value changed to zero and a reversed subtraction that changed the headline to −$38,144. [Recorded mismatches](verification/sql-audit.json)

## Issues encountered during the project

| What went wrong | How it was found | What changed | What the rerun showed |
|---|---|---|---|
| The guided parser recognized the older suppression label `PrivacySuppressed` and rejected `PS`. | The first source check stopped on `PS`. The October 2026 technical guide confirmed that the token means privacy suppression. | The parser accepts both spellings and keeps suppression distinct from zero. | The check passed with 24 matching records. The final grid retained both suppressed Ivy Psychology cells. [Command log](logs/commands.md) · [Parser](tools/analyst.py) · [Source check](logs/source-check.json) · [Grid](results/guided/campus-field.tsv) |
| The autonomous run assumed the wrong encoding for campus sector. | Its first sector check stopped. Inspecting the Yale and Illinois source records showed the literal labels `Private, nonprofit` and `Public`. | The sector check was changed to match those labels. | All 14 campus identities passed. The completed run matched the guided counts, medians, gaps and headlines. [Session and diagnostic command](results/autonomous/session.md) · [Run comparison](verification/autonomous-vs-guided.md) |
| The first Excel export called an unavailable `arrayBuffer()` method on the exporter. | The call failed before it wrote the workbook. | The next export used the exporter's `save()` method. | A read-back check confirmed nine rows, ten columns, numeric cell types, blank missing cells and an empty L2. The user later entered the formula. The audit read its saved result of 38,144. [Source TSV](verification/manual.tsv) · [Completed workbook](verification/manual-checked.xlsx) · [Audit of L2](verification/sql-audit.json) |

Both source checks caught an assumption about how the release encoded a category. The [specialist instructions](.agents/skills/scorecard-analyst/SKILL.md) now require inspecting literal sector and suppression values before coding a filter. Both preflight checks stopped before producing earnings summaries.

## Errors introduced on purpose to test the checker

The audit introduced each error in memory and ran the same comparison used on the genuine output. It caught **2 of 2** deliberate errors. [Test code](tools/audit.py) · [Recorded mismatches](verification/sql-audit.json)

| Deliberate change | How the checker caught it |
|---|---|
| Replace a suppressed Psychology value with a reported zero. | At original CSV row 156990 (UNITID 217156, CIP 4201), the source contained `PS` and no numeric earnings. The checker rejected the substituted zero and its reporting status. |
| Reverse the headline subtraction. | The altered headline was −$38,144. Subtracting the Psychology gap from the Economics gap in the independent audit gave +$38,144, so the signed comparison failed. |
