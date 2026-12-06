# Idea 5 · College Scorecard analyst on demand

## Start here

- **Agent code and instructions** · [Python analyst](tools/analyst.py) · [Agent instructions](AGENTS.md) · [Project skill](.agents/skills/scorecard-analyst/SKILL.md)
- [Error analysis (mistakes.md)](mistakes.md)
- [One-page reflection](submission/reflection.md)
- [Analysis report](submission/analysis.md)

## Project overview

Ask Codex an English question about published program earnings for prospective US undergraduates. Codex selects the filters, runs local Python and explains the result with a source row or asks for clarification. The project requires no separate application, API credentials or paid inference calls.

**Finding.** Across eight Ivy and six selected public campuses, the observed Ivy-minus-public gap was $38,144 larger in Economics than in General Psychology. Restricting both subjects to the same reporting campuses gave $47,579. [Submission analysis](submission/analysis.md) · [One-page reflection](submission/reflection.md)

## Five ways to use the analyst

| Ask about | What the analyst does |
|---|---|
| Yale Economics five-year earnings | Look up one bachelor's program and cite the source row. [Trial](evaluation/q1.json) |
| The Ivy-minus-public gap in two subjects | Compare school medians and repeat on common campuses. [Trial](evaluation/q2.json) |
| How many campuses reported? | Distinguish published values, suppression, missing cells and absent rows. [Trial](evaluation/q3.json) |
| Which campus has better Psychology outcomes? | Clarify the measure, time horizon and campuses. [Trial](evaluation/q4.json) |
| Would an Ivy cover my tuition through higher earnings? | Explain what grouped descriptive data can establish. [Trial](evaluation/q5.json) |

Use the [five exact questions](questions.md), [agent instructions](AGENTS.md), [discoverable skill](.agents/skills/scorecard-analyst/SKILL.md) and [frozen protocol](plan.md). The [data guide](data/README.md) lists the original archive, documentation, release hashes and population.

## Results and evidence

- [Guided report](results/guided/report.md), [28-cell grid](results/guided/campus-field.tsv), [decisions](results/guided/decisions.md) and [guided prompt and trace](logs/guided-run.md).
- [Autonomous result](results/autonomous/result.json), [prompt and session log](results/autonomous/session.md) and [comparison with guided](verification/autonomous-vs-guided.md).
- [SQLite audit output](verification/sql-audit.json), [independent TSV](verification/manual.tsv), [Excel verification](verification/manual-checked.xlsx) and [verbatim human evidence](verification/human-evidence.txt).
- [Five-case evaluation](evaluation/grades.md), [error analysis and fixtures](mistakes.md), [initial prompt](logs/prompt.md), [source commands](logs/commands.md) and [finalization log](logs/finalization.md).

## Reproduce from a clean checkout

Use Python 3.11+ with openpyxl (available in the bundled Codex Python). With a standalone Python installation, install openpyxl first. From the repository root:

```text
python tools/reproduce.py
python tools/check_release.py
```

[Reproduction code](tools/reproduce.py) extracts the archived member if absent, verifies the pinned release and reruns the [guided](tools/guided.py) and [autonomous](src/autonomous.py) analyses into fresh destinations. It compares all reported figures and rows, rebuilds the [independent manual extract](tools/manual_extract.py), and repeats the [SQLite audit and mutation tests](tools/audit.py). Calculations use deterministic ordering and no random seeds.

After extraction, individual commands include `python tools/analyst.py lookup 130794 4506 3`, `python tools/analyst.py coverage` and `python tools/analyst.py compare`. [Specialist tool](tools/analyst.py) · [Manual reconciliation](tools/check_manual.py) · [Release checks](tools/check_release.py)
