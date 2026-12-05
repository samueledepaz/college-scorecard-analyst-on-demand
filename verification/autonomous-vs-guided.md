# Independent and guided College Scorecard runs

The two runs agree at every compared stage. Local Python checked the 28 requested campus–field keys against the guided grid, including raw token, CSV record number, availability and numeric earnings. Of 28 keys, 22 reported earnings, two were privacy-suppressed and four were absent. All eight group inclusion lists, counts and medians matched, as did the four gaps and both headlines. Neither run required a correction.

| Sample | Field | Ivy reporting | Ivy median | Public reporting | Public median | Ivy minus public |
|---|---|---:|---:|---:|---:|---:|
| All reporting | Economics | 8/8 | $152,186.50 | 6/6 | $90,531.50 | $61,655 |
| All reporting | General Psychology | 3/8 | $85,353 | 5/6 | $61,842 | $23,511 |
| Reporting both fields | Economics | 3/8 | $159,654 | 5/6 | $88,564 | $71,090 |
| Reporting both fields | General Psychology | 3/8 | $85,353 | 5/6 | $61,842 | $23,511 |

The $38,144 primary headline rises to $47,579 on common campuses. The $9,435 increase comes entirely from restricting Economics to campuses with published Psychology earnings. Three Ivy and one public campus lacked a Psychology row, and two more Ivy campuses had suppressed Psychology earnings.

The first implementation difference was how the scripts opened the source. The guided run used the extracted CSV. The independent script streamed the same authenticated bytes from the pinned ZIP and called numeric records “reported.” The guided grid labeled them “numeric.” Both runs counted Ohio State Main Campus once for Psychology. The user's ChatGPT-assisted source check identified OPEID6 003090 and four external campuses sharing it. That figure describes the shared reporting entity.

The October 15, 2026 College Scorecard release pools 2016–17 and 2017–18 completers who received federal aid, survived through the earnings year, worked and were no longer enrolled during it. EARN_MDN_5YR measures annual earnings in 2022 and 2023, expressed in 2024 dollars. Each campus with a published bachelor’s program median contributes equally. These descriptive differences cannot predict an individual student's gain from choosing a college. [Source documentation](../data/README.md)

[Independent result](../results/autonomous/result.json) · [Guided result](../results/guided/analysis.json) · [Independent code](../src/autonomous.py) · [Prompts and commands](../results/autonomous/session.md)
