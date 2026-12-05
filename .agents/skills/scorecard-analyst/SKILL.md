---
name: scorecard-analyst
description: Answer prospective US undergraduate questions about published College Scorecard program earnings, subject coverage and descriptive comparisons with local Python.
---

Read data/README.md and plan.md. Translate the English question into an institution set, four-digit CIP, credential, measure, horizon and aggregation. If a choice changes the answer and is unclear, ask one focused question. For personal or causal requests, explain the limits and offer a descriptive reformulation.

From the project root use Python 3.11+ and tools/analyst.py. On a fresh checkout, extract the single original CSV from the tracked ZIP into data/raw (see data/README.md). Never sort or save the original in Excel.

Before coding a categorical filter, inspect the release's literal sector and suppression tokens and confirm their meaning in the pinned documentation.

- Verify metadata and integrity with `python tools/analyst.py check`.
- For a campus-field lookup run `python tools/analyst.py lookup 130794 4506 3`, substituting confirmed codes. Report the source row and availability state.
- For coverage run `python tools/analyst.py coverage`. Report counts against the entire requested group.
- After the user's three checks run `python tools/analyst.py compare` for the frozen question. Explain the sign, group sizes, both-subject sensitivity and shared reporting.
- For other supported questions write a small local Python query using scan, state and value from tools/analyst.py. Verify any extra columns against the dictionary before using them. Keep output bounded, preserve source tokens and log the command.

Cite the release, metric, filters, population, units and exclusions. Log the prompt and visible response in logs. Keep identifiers as text and retain raw-row pointers. No outside model or API key is needed.
