# How often does RAG cost less on the same field without losing score?

Use the original 208-question comparison cohort, where Full, RAG and Divide all received a numeric ExtractBench field score. Compute costs across all 222 completed questions before filtering to the 208, so the number of queries sharing each PDF agrees with the original cost model. The table uses reader costs estimated from the archived calls; there was no new inference. Each cell counts field questions.

| Relative estimated RAG reader cost | RAG score higher | Scores equal | RAG score lower | All |
|---|---:|---:|---:|---:|
| Lower than Full | 7 | 96 | 5 | 108 |
| Higher than Full | 2 | 91 | 7 | 100 |
| All | 9 | 187 | 12 | 208 |

Among the 96 cheaper ties, both received full credit on 69, partial credit on 9, and zero on 18. Among the 91 more expensive ties, both received full credit on 52, partial credit on 2, and zero on 37. Twelve of the 14 cases outside this quality comparison had no RAG submission. The whole-workload cost includes them.

**Allocation.** Use the [shared-prefix estimate](estimate.py) and [archived field scores](../../batch-05/). For each eligible document prefix of B tokens used on N questions, charge each question B/N cache-write tokens and B(N−1)/N cache-read tokens. Charge the variable prompt and output to the field that generated them. Sum all calls within each RAG question. These allocations reproduce the original 222-case shared-prefix cost totals without charging an arbitrary first question the entire cache setup. Reordered prompts and API bills were not measured live. Pricing, indexing exclusions, tokenization and cache-window assumptions are detailed in the [cost model](README.md).

**Same-document check.** On THOR's Q2 filing, both readers received full credit on issuer name and income tax expense. For issuer name, RAG made 2 calls and was estimated at $0.0027 versus $0.0107 for Full. For income tax expense, RAG made 4 calls and was estimated at $0.0188 versus $0.0145 for Full. Costs are USD per question. These examples demonstrate a reversal within one document; they do not establish a general rule about either field. [Issuer name](../../batch-05/014-10kq-meta-company/results.json) · [Income tax expense](../../batch-05/025-10kq-income_statement-income_tax_expense/results.json)

## Exploratory follow-up on the 23 financial-report fields

Use the repeated unhinted Full reader as a fixed reference. Identify fields by their original RAG cost and score before examining the hinted RAG output. This is a retrospective analysis on seven filings. The 23 field questions were held out from the original 222-case batch; the hint study used different fields from these filings for development. Price the two RAG answers as alternative deployments. An actual second attempt after a failed first run would pay for both.

| Original RAG case selection | Fields | Full cost | Original RAG cost | Hinted RAG cost | Hinted RAG vs original Full score |
|---|---:|---:|---:|---:|---|
| Original RAG scored below Full | 10 | $0.43601 | $0.31902 | $0.38848 | Five matched, two partially recovered, three unchanged |
| Subset also cheaper than Full | 6 | $0.27552 | $0.12005 | $0.17307 | Four matched, one partially recovered, one unchanged |

Three of the six both matched the reference score and stayed cheaper than Full after guidance: Cisco revenue, McKesson operating margin and Western Digital gross margin. THOR goodwill matched Full but cost slightly more in this estimate. Western Digital revenue growth improved from 0 to 0.833 against Full's 1.000. NIKE accounts receivable stayed at 0.125 against Full's 1.000. In the full 23, hinted RAG improved on ten questions, declined on four and tied on nine. Results depend on this model realization, field scoring and amortization convention. [Scores and reference selection](../full-factorial/summary.json) · [Reader cost model](estimate.py)
