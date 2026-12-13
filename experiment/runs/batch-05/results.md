# Batch 5 results

223 questions were drawn; run records exist for 222, grade records for 222, and step logs have been verified for 222. Each question is answered separately by the three pipelines.

| Pipeline | Submitted a concrete value (incl. empty list) | Submitted null | Lookups exhausted | Collapse stalled | Other run failure | Has numeric score | Mean on comparable questions | Model calls |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Full-document | 192 | 30 | 0 | 0 | 0 | 221 | 0.685 | 222 |
| RAG | 182 | 28 | 12 | 0 | 0 | 209 | 0.674 | 777 |
| Divide-and-Conquer | 178 | 42 | 0 | 2 | 0 | 219 | 0.643 | 6,128 |

The comparable-question mean is restricted to the same 208 questions where all three have an ExtractBench numeric score, on a 0–1 scale. Unfinished runs, missing reference fields, grader errors and similar states remain in the totals. When the model submitted null, the original field's metric decides the score. Native metrics that need model judgment use this experiment's headless GPT-6.2 Sol judge, given ExtractBench's grading requirements. Identical judge requests reuse their result, so this round cannot estimate the stability of multiple independent gradings. Model calls include every completed reading, evidence lookup, map and supervisor call of each method; grading is counted separately.

## Coverage and same-question scores by group

| Group | Questions run | Gradable for all three | Full-document | RAG | Divide-and-Conquer |
|---|---:|---:|---:|---:|---:|
| Financial report | 127 | 124 | 0.627 | 0.595 | 0.604 |
| Credit agreement | 43 | 34 | 0.970 | 0.974 | 0.849 |
| Resume | 29 | 29 | 0.671 | 0.621 | 0.656 |
| Paper | 18 | 16 | 0.583 | 0.771 | 0.507 |
| Swimming results | 5 | 5 | 0.600 | 0.600 | 0.600 |
| PDF's own text layer | 200 | 186 | 0.687 | 0.678 | 0.643 |
| Local OCR | 22 | 22 | 0.670 | 0.639 | 0.645 |

The same PDF may contribute several questions. Groups differ in document count, question count, content and grading rules; these means are for locating examples worth reviewing.

## RAG and supervisor records awaiting review

- On 12 questions RAG requested another lookup after its eight; on 5 it repeated exactly the same tool and arguments. A repeated lookup is not by itself an error.
- Divide-and-Conquer used at least one round of intermediate collapse on 94 questions. On 15 questions the supervisor submitted null while at least one other method submitted a concrete value. Deciding whether evidence was lost requires checking, question by question, the task convention and the material the supervisor actually received.
- 0 method pairs produced the same output structure on the same question but received different scores. In the array grade records, 0 entries have match, miss or extra counts inconsistent with the array length. Even when the counts are consistent, a grade can still be wrong.

[Pre-registered independent source notes](review/source-first.md) · [Anonymized answer review](review/peer.md) · [Per-question observations](case-notes.md) · [Raw statistics and grading exceptions](summary.json) · [Per-question log verification](comparison-index.json) · [Question IDs reviewable for RAG and supervisor](observations.json)
