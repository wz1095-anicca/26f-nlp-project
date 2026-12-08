# When Does Reading Less Pay? Document Reuse and Answer Coverage in Field Extraction

## Abstract

A strong language model can read many documents in full. Selective retrieval can reduce the input to each call, but the reader may search several times or stop with an incomplete answer. Across 222 document–field questions, we compare the two strategies under different assumptions about how often a document is reused. Among questions both readers answered perfectly, changing reuse alone reverses which method costs less on the majority of questions. We then examine the quality side of that trade-off in financial filings. A short note about where to look for detailed breakdowns raises the observed mean for both readers. The size of that gain and its transfer to other domains remain open.

## 1. Introduction and related work

Consider two customers with the same filing. One wants the issuer's name. The other wants dozens of entries, from the issuer name to income tax expense. An estimate for the first customer's workload can give poor advice to the second. Full-document reading can reuse the same document prefix. A retrieval-based reader instead decides which passages to inspect for each field.

Self-Route already compares cost with quality for retrieval and long-context QA. Pre-Meta already uses domain priors in retrieval for structured extraction and evaluates costs. We build on those results by keeping the model and observed field answers fixed while varying document reuse, then testing what happens to quality when both readers receive a short note about where relevant records typically appear. [Self-Route](https://aclanthology.org/2024.emnlp-industry.66/) · [Pre-Meta](https://academic.oup.com/bioinformatics/article/41/10/btaf519/8257680)

## 2. Questions and experimental design

**RQ1.** For documents that fit in context, how does the estimated reader cost of retrieving passages compare with reading the full document, at the extraction scores the two readers actually achieved? How sensitive is that comparison to the number of questions asked per document?

**RQ2.** On financial fields where an answer can include both company totals and breakdowns, how much does a short note about the reporting structure change the cost and score of each reader?

We sampled ExtractBench tasks across financial reports, credit agreements, résumés, research papers and swimming results. One task is one PDF and one original field with its answer schema. The strategies use the same extracted text, reader model and field grading rule. Full reads the entire text for each field. RAG chooses semantic searches, pages or offsets, up to eight lookups. Divide-and-Conquer reads bounded chunks and merges intermediate answers. Its broad-batch performance provides context. The follow-up experiments focus on Full and RAG. [Sampling and evaluation](../experiment/runs/batch-05/README.md)

## 3. Broad comparison

Among 208 questions with numeric scores for all three methods, Full, RAG and Divide-and-Conquer averaged 0.685, 0.674 and 0.643. A reader that exhausts its budget still incurs cost and leaves the user without an answer. On all 221 questions with a reference score available for the Full–RAG comparison, scoring the 12 RAG budget failures as zero gives 0.688 for Full and 0.639 for RAG. One question lacked a scorable reference. These are mean field scores on a scale from zero to one. Partial credit is possible.

Reader costs cover all 222 attempted questions in the completed batch. Repricing the archived application prompts and outputs gives $20.62 for Full and $3.12 for RAG with cold reads. With same-document questions grouped inside a 30-minute cache window, the estimates become $5.19 and $3.12. About $2.08 of additional net retrieval expense across all 33 documents would absorb that second margin. The projection assumes eligible cache hits, a reordered Full prompt and unchanged outputs. Live bills, index construction, search serving, grading and latency are outside this estimate. [Cost model and saved inputs](../experiment/runs/hint-followup/costs/README.md)

## 4. What changes when the same document answers more questions?

Hold fixed the 121 questions on which Full and RAG both received full credit in the three-way comparison. Reprice exactly those answers as the number of separately requested fields sharing the same PDF changes. Each row counts the same questions.

| Questions sharing the document prefix | RAG costs less | Full costs less |
|---|---:|---:|
| One question per cache window | 107 | 14 |
| The sampled workload, 1–23 questions per PDF | 69 | 52 |
| Every field in the document's schema, 5–55 depending on schema | 48 | 73 |

The last row assigns costs to observed answers under a hypothetical workload. The remaining fields supply the assumed number of prefix uses only. With sampled reuse, seven of the 21 documents with at least two both-perfect fields contained examples in both cost directions. On THOR's filing, issuer name took two RAG calls and favored RAG. Income tax expense took four and favored Full. The change in the majority across rows follows from amortizing a document read while keeping the observed searches fixed. The data quantify how large that effect could be for this workload. [Paired field results and allocation rule](../experiment/runs/hint-followup/costs/paired-field-results.md)

## 5. Can a small change recover some of the quality loss?

The broad comparison counts some RAG answers with missing records. In a financial filing a company-wide figure can be correct while the requested breakdown is still missing. We developed a short note on separate questions, froze it and appended it to each reader prompt. It explains where company totals, segment reports and comparative periods usually appear. The index contains the same filing throughout. Giving Full the same note lets us ask whether the quality change is specific to retrieval.

On the ten questions with common submissions in the preregistered comparison, basic, generic-hint and domain-hint RAG averaged 0.412, 0.570 and 0.588. The filing-level bootstrap interval for the last improvement over basic spans zero (−0.155 to +0.576). Across the 23 held-out fields on seven filings, including a zero for an exhausted budget, RAG moved from 0.380 to 0.525 with the domain note, and matched Full repeats moved from 0.716 to 0.777. Estimated reader expenditure was $0.768 to $0.784 for RAG and $0.990 to $1.043 for Full. With the same note, RAG scored higher on two, tied on eleven and scored lower on ten. The validation fields were held out, while the filings also supplied the development fields. [Preregistered study](../experiment/runs/hint-variant/README.md) · [Matched Full comparison](../experiment/runs/hint-followup/full-factorial/README.md)

Two examples help interpret the score. For McKesson, basic RAG saw the broader $234 million restructuring figure, then submitted a narrower $171 million figure. The hinted RAG run kept both amounts and returned $234 million. For Meta, in an extension to three other issuers, the basic runs returned company revenue alone and the hinted runs added two business segments. In that extension, reference-record coverage on six segment fields moved from 74.3% to 91.0%. Two fields accounted for the gain and estimated reader cost rose from $0.304 to $0.418 across their group of six with two runs per arm. Six balance-sheet controls stayed at full coverage. The extension uses independently transcribed reference records and does not measure precision on extra rows. Its coverage metric is reported separately from the ExtractBench scores. [McKesson trace](../experiment/runs/hint-followup/README.md) · [Three-issuer extension](../experiment/runs/hint-followup/native-issuer-rag/README.md)

## 6. Discussion and conclusion

Two decisions matter to someone deploying a reader. How many fields will share each document read? What counts as a complete answer for each field? Under the cost assumptions studied here, the first decision changes how often a reader wins at equal score. The second changes what some answers contain, even when the model can already see the relevant evidence. A short domain note is a candidate intervention worth testing on both readers. A cross-domain rule for predicting the better reader in advance would require held-out documents, repeated runs and an evaluation of predictions made before seeing answers.

## Reproducing the tables

The [handoff instructions](../README.md#hint-variant-handoff) explain how to restore the data and run the analyses. The [reuse analysis](../experiment/runs/hint-followup/costs/reuse_sensitivity.py) computes the 121-field comparison and the failure-inclusive quality scores directly from the archived calls and grades.
