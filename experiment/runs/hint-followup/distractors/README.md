# Does competing evidence change the reader's submitted answer?

The motivating McKesson filing reports $234 million in total company restructuring charges for FY2025 Q2. It includes $171 million on the named operating-expense line and another $63 million in cost of sales. On the original extraction field, Full, RAG-base and RAG-generic each returned 171 for the company in that quarter. RAG-domain returned 234. Both amounts appear in the original filing. A pipeline can choose an amount with the wrong scope even when it quotes a real figure. [Historical answers](../../hint-variant/) · [Source PDFs and benchmark gold](../../../../sources/extract-bench/dataset/finance/10kq/pdf+gold/)

## Short, explicit questions

Each question asks for one actual record in the benchmark gold. The four questions were written for this diagnostic. Each evidence passage includes the table headers or narrative needed to identify the requested scope. The competing passage is an authentic excerpt from the same filing with a plausible answer for a different scope. The neutral passage is a prefix of the same filing's cover, cut to the competing excerpt's whitespace word count. Original wording and layout whitespace were retained. Gaps between noncontiguous lines are marked with an ellipsis. Model-visible passages have identical unlabelled separators. Each question has four fresh sessions per condition. In the two-passage conditions the added passage comes first in two sessions and last in two. Reader, instruction, question and response schema stay fixed within each question. Schedule order was randomized with a recorded seed, and the prompts, source ranges, hashes, gold and schedule were frozen before any call. [Frozen design](manifest.json) · [Exact prompts](prompts/) · [Headless call traces](calls/) · [Answer-level scores](scores.json)

| Original ExtractBench field narrowed to one row | Requested scope | Other passage and competing value | Evidence only | Plus competing passage | Plus neutral passage |
|---|---|---|---:|---:|---:|
| McKesson restructuring charges | All lines, company, FY2025 Q2, $234m | Named expense line, $171m | 4/4 | 4/4 | 4/4 |
| NIKE inventories | North America, November 30, 2024, $3,414m | North America accounts receivable on the same date, $2,421m | 4/4 | 4/4 | 4/4 |
| Cisco revenue | All product sales arrangements, FY2025 Q2, $10,234m | Product subscriptions, same period, $4,432m | 4/4 | 4/4 | 4/4 |
| THOR gross profit | North American Towable, three months ending January 31, 2025, $91,646k | Same segment and end date over six months, $204,083k | 4/4 | 4/4 | 4/4 |

All 48 submitted the exact reference number and all have unique headless session IDs. Moving the competing passage ahead of the evidence produced 8/8 exact answers, as did placing it after the evidence. This ceiling provides no estimate of a benefit from removing one short competitor in these examples. Four selected document–question pairs are the units for generalization. Replicates measure response variation. The added passages match in word count and vary in table structure, density, character count and tokenization. Reader attention was never measured. Retrieval, long-context burden, multi-record answer construction and end-to-end cost require separate evidence.

## Original McKesson benchmark field

After the four short questions reached ceiling, a separate follow-up restored the exact archived Full instruction and answer schema. The reader had to produce the original array of period and segment records. Every call received the identical text of PDF pages 13–14 from the original Full request. Those pages include all four period tables and explicitly state both 234 and 171. One condition added the authentic 61-word paragraph from page 42 that restates 171. The neutral control added 61 words from the same filing's cover. We kept the original page markers and counterbalanced the additional passage order. The field prompt, source ranges and outcome definitions were frozen before these twelve calls. [Frozen design](original-field/manifest.json) · [Original prompts](original-field/prompts/) · [Twelve call traces](original-field/calls/) · [Scores and all submitted company amounts](original-field/scores.json)

| Original field inputs | FY2025 Q2 company amounts in repeat order, $m | Amount equals 234 | Complete FY2025 Q2 company row matches gold |
|---|---|---:|---:|
| Financial notes only | 171, 171, 171, 234 | 1/4 | 0/4 |
| Notes plus competing MD&A passage | 171, 171, 171, 171 | 0/4 | 0/4 |
| Notes plus equally long cover passage in words | 171, 171, 234, 234 | 2/4 | 2/4 |

The 234 in the notes-only run came in a 24-record answer with omitted `metric_type`, explaining the difference between amount and complete-row scoring. All nine runs choosing 171 returned four company records each and selected the corresponding 181 for FY2025 H1. Each of the three runs choosing 234 submitted the source-supported H1 total of 244. The two neutral runs selecting 234 produced 25 records each and matched all 13 benchmark gold records exactly. The H1 company total of 244 is present in the filing and absent from that gold array, so additional rows need source review before counting them as incorrect. The two neutral runs selecting 234 had opposite passage orders.

Removing the extra page-42 paragraph still left the operating-expense figure in the main evidence. The Q2 error reappeared even with the two-page note alone. This small experiment reproduces the wrong-scope reading of 171 and shows a ceiling on a narrowly scoped question. Both task scope and evidence representation differ between the single-record and complete-field trials. More documents, repeated original fields and controlled lengths would be needed to claim a general filtering benefit or attribute the historical RAG win to one passage. Each run measures observable answer behavior.

## Running or verifying the comparisons

Run these commands from the repository root. The experiment's existing Python environment must be able to import the dependencies of `pilot/headless.py`; fresh inference also requires the existing headless CLI authentication. The runs record `gpt-6.2-sol` at low reasoning effort. `score` only reads local model calls and frozen prompts.

```sh
python3 experiment/runs/hint-followup/distractors/trial.py score
python3 experiment/runs/hint-followup/distractors/filing_field.py score
```

`trial.py prepare` creates the main design in an empty output directory, and `filing_field.py prepare` creates the supplementary design. The corresponding `run` commands use the frozen prompts and the existing headless wrapper. A repeated run in the same folder reuses matching persisted calls. To run independent replications, copy these scripts into a sibling of this directory at the same path depth (without copying manifests or calls), then run prepare, run and score. [Single-record runner](trial.py) · [Original-field runner](filing_field.py)
