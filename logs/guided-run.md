# Guided run · 2026-12-03

## User request

My three source checks: everything matched. Record that literally. Follow the agreed plan in guided mode. Write and run the specialist’s Python analysis. Save the 28-cell campus × field grid, missingness and filter counts, field medians, gaps, headline, and common-campus sensitivity, with script/source references in results/guided/. Save decisions I approved and choices you made. Never overwrite evidence on a correction.

Prepare verification/manual.xlsx (or a small Excel-readable TSV) directly from a second extraction of the raw source, independent of the analysis output. Include four labelled columns of published school earnings, school IDs, blanks for unavailable cells and raw row references. Tell me the EXACT one-line Excel formula to type into one empty cell to recompute the headline from the four columns, applying the minimum-coverage rule. Give English and Italian formula versions. Show me how to save it. Keep the answer hidden in this reply. Save the log. Stop.

## Execution

Codex, GPT-6 session identity. Used the bundled local Python executable. Commands from the project root:

```text
python tools/guided.py results/guided
python tools/analyst.py compare   (invoked by guided.py)
python tools/manual_extract.py verification/manual.tsv
python tools/check_manual.py
```

All commands succeeded. Source counts: 223,587 records, 230 columns, 24 matched program rows, 28 requested cells. All 28 verification cells reconciled by campus, field, value/blank and source row. The verification columns independently reproduce the stored primary headline. See [decisions](../results/guided/decisions.md) and [full filter counts](../results/guided/analysis.json).

## Visible response

Recorded verbatim: “My three source checks: everything matched.” The guided analysis is complete. All 28 campus–field entries and their raw row references matched the independent extraction. [Guided results](<C:/Users/samue/OneDrive/Documenti/ChatGPT/AI project/results/guided/>) · [Run log](<C:/Users/samue/OneDrive/Documenti/ChatGPT/AI project/logs/guided-run.md>)

Open the [manual verification TSV](<C:/Users/samue/OneDrive/Documenti/ChatGPT/AI project/verification/manual.tsv>) in Excel. If it opens in one column, import it with **Data → From Text/CSV**, choose **Tab**, and load at **A1**. Enter the formula for your Excel language in **L2**.

**English Excel**
```excel
=IF(MIN(COUNT(A2:A9),COUNT(B2:B9),COUNT(C2:C9),COUNT(D2:D9))>=3,(MEDIAN(A2:A9)-MEDIAN(B2:B9))-(MEDIAN(C2:C9)-MEDIAN(D2:D9)),"Unavailable")
```

**Italian Excel**
```excel
=SE(MIN(CONTA.NUMERI(A2:A9);CONTA.NUMERI(B2:B9);CONTA.NUMERI(C2:C9);CONTA.NUMERI(D2:D9))>=3;(MEDIANA(A2:A9)-MEDIANA(B2:B9))-(MEDIANA(C2:C9)-MEDIANA(D2:D9));"Non disponibile")
```

Press **Enter**, then choose **File → Save As → Excel Workbook (.xlsx)** and save as **manual-checked.xlsx** to preserve your formula and the original TSV.
