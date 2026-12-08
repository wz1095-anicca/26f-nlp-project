# Does the financial-report hint also help Full-document?

Each of the 23 held-out ExtractBench field questions received two new Full-document runs. The plain call received exactly its archived prompt. The other call received the same prompt with the previously frozen SEC guidance added. The reader, parsed filing, schema and scorer were fixed. The RAG columns below reuse the two archived RAG runs. These are field-level averages, with a zero for an exhausted query budget.

| Condition | Mean score | No submission due to budget |
|---|---:|---:|
| Full-document | 0.716 | 0/23 |
| Full-document + domain hint | 0.777 | 0/23 |
| RAG | 0.380 | 3/23 |
| RAG + domain hint | 0.525 | 4/23 |

Full gained 0.060, winning three questions and tying twenty. The three gains occurred on Cisco revenue, McKesson revenue and McKesson restructuring charges. The 95% interval from resampling seven filings was [0.000, 0.173]. The RAG gain was 0.145 (ten wins, four losses, nine ties), interval [−0.065, 0.358]. The observed difference between gains was +0.084 in favor of RAG. The small number of filings and one RAG realization per condition limit interpretation of that difference.

With identical guidance, RAG beat Full twice, tied eleven times and scored lower ten times. Both head-to-head means still favor Full among the 18 cases where all four arms returned a scorable response (0.788 vs 0.629 with guidance). The earlier ten-case analysis also required a generic-hint RAG submission, which uses a different denominator. Both new Full arms and archived RAG + hint submitted one null, scored under the native field rule.

## What happened to the four previous RAG wins?

| Field | Earlier plain Full | Repeated plain Full | Full + hint | RAG + hint |
|---|---:|---:|---:|---:|
| McKesson operating margin | 0.706 | 0.941 | 0.941 | 0.941 |
| McKesson revenue | 0.870 | 0.870 | 1.000 | 1.000 |
| McKesson restructuring charges | 0.000 | 0.000 | 0.923 | 1.000 |
| THOR revenue growth | 0.750 | 0.750 | 0.750 | 1.000 |

In the operating-margin case the same plain prompt caught up on the repeat. In the revenue case the hinted Full result caught up. For restructuring charges, hinted Full matched 12 of 13 reference records. It returned the $171 million income-statement line for the current quarter instead of the $234 million total. The $63 million difference is reported in cost of sales. In the THOR case the two reference rows marked missing by the native judge have the right percentages in the Full answer under the longer label “European Recreational Vehicles.” The native array field score rewards reference recall, so a score of 1.000 can coexist with extra records.

## Verification

46 distinct headless reader sessions completed without tool actions. Fourteen of 23 Full pairs returned identical JSON. Across all five conditions (including the historical Full run), 90 same-question arm pairs returned identical parsed answers and all received equal scores. Every checked native judge count was internally consistent. Independent semantic adjudication of every unequal answer remains outside these checks.

The [protocol](protocol.md), [archived-prompt verification and reader](run_full.py), [offline analysis](analyze.py), and [per-question scores](summary.json) are in this directory. To rebuild the summary from existing results, run `python3 experiment/runs/hint-followup/full-factorial/analyze.py` from the project root.
