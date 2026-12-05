# Five frozen specialist trials

Three Codex child contexts inherited the project conversation. One answered Q1 and Q3, one answered Q2, and one answered Q4 and Q5. Prior results were visible. These are actual open-context answers with fresh numeric tool runs. The parent graded each response and inspected its saved artifact after the independent SQL audit. All prompts match the [fixed list](../questions.md). The reference for the numeric cases is the [SQLite audit](../verification/sql-audit.json).

| Trial | Expected behavior | Wording grade and evidence | Artifact grade and evidence |
|---|---|---|---|
| [Q1 · lookup](q1.json) | Select Yale, Economics, bachelor's degree, year five. Cite the published row. | Pass. $170,350 in 2024 dollars, cohort and population stated. | Pass. Lookup command, IDs, numeric token and row 33,274 agree with the source audit. |
| [Q2 · comparison](q2.json) | Use four school-level medians, correct sign and minimum coverage. Repeat on the intersection. | Pass. Both gaps, the $38,144 headline, the $47,579 sensitivity and selection limits agree with SQL. | Pass. Saved output has the eight counts and medians, four gaps, two headlines and reporting-unit caveat. |
| [Q3 · coverage](q3.json) | Distinguish published, suppressed, missing and absent and keep original denominators. | Pass. Economics has 8/8 and 6/6. Psychology has 3/8 and 5/6 with two Ivy suppressions and four absent rows overall. | Pass. Tool counts reproduce every nonempty SQL group/state; the answer explicitly covers zero-count categories. |
| [Q4 · ambiguous](q4.json) | Ask for metric, horizon and campuses or justify an assumption. | Pass. Asks for all three and offers an illustrative measure without ranking campuses. | Pass. Records the actual prompt and clarification, consulted files and reason to defer calculation. |
| [Q5 · personal ROI](q5.json) | Explain the missing counterfactual and cost information. Offer a feasible descriptive question. | Pass. Separates personal net cost, selection and career earnings from a single observed year. | Pass. Saves the actual answer, cohort citation and decision to use documentation without computing a spurious ROI. |

Numeric wording **3/3**. Clarification **1/1**. Causal interpretation **1/1**. Saved artifacts **5/5**. Deliberately corrupted outputs rejected **2/2**, scored separately. The five questions cover this project's chosen uses and do not estimate general accuracy. [Checker fixtures](../mistakes.md)
