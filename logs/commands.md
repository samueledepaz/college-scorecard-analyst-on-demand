# Initial run · 2026-12-03
Codex (GPT-6, session identity). A finer model build was not displayed. No external model calls. All earnings-group calculations deferred.

plan.md was created first. Shell commands below capture the source and validation workflow. Paths use the project root as working directory and python denotes the Codex bundled Python executable.

```powershell
curl.exe -IsS --max-time 20 https://ed-public-download.scorecard.network/downloads/Most-Recent-Cohorts-Field-of-Study_10152026.zip
curl.exe -fLsS --max-time 120 -o Most-Recent-Cohorts-Field-of-Study_10152026.zip https://ed-public-download.scorecard.network/downloads/Most-Recent-Cohorts-Field-of-Study_10152026.zip
tar -tf Most-Recent-Cohorts-Field-of-Study_10152026.zip
New-Item -ItemType Directory data/raw,data/docs,logs,tools
Move-Item -LiteralPath Most-Recent-Cohorts-Field-of-Study_10152026.zip -Destination data/raw
git init
tar -xf data/raw/Most-Recent-Cohorts-Field-of-Study_10152026.zip -C data/raw
curl.exe -fLsS --max-time 60 -o data/docs/dictionary.xlsx https://collegescorecard.ed.gov/files/CollegeScorecardDataDictionary.xlsx
curl.exe -fLsS --max-time 60 -o data/docs/FieldOfStudyDataDocumentation.pdf https://collegescorecard.ed.gov/files/FieldOfStudyDataDocumentation.pdf
Get-FileHash data/raw/*
Get-FileHash data/docs/*
python tools/analyst.py check
```

The sandboxed HEAD failed. The authorized official download succeeded. The catalog also listed an older archive, which was not used. Python openpyxl read the dictionary definition and Most Recent cohort map. Python pypdf checked the guide's population and PS convention. The first check rejected PS until the documented suppression token was supported. The repeated check is saved in source-check.json. A separate local CSV filter on OPEID6 003090, CIP 4201, CREDLEV 3 verified five identical earnings tokens. The full data stayed local.
