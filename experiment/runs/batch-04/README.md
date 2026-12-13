# Batch 4 · single-page vs. cross-page evidence

This batch has 8 questions. **The 6 figure-caption questions are diagnostic questions written for this project**, using two paper PDFs included in ExtractBench. **The other 2 come from the original ExtractBench schema**: the race distance and the results by group from the same swimming results table, each extracted and answered on its own. The full official benchmark task requires generating the entire structured record. [Questions, sources and scoring rules locked before the run](design.json)

## Six self-written figure-caption questions

Three per PDF. The first two each ask for the numbers and short descriptions of two specified figures; in one the two captions are on the same page, in the other they are far apart. The third asks for every numbered figure, including appendices. The model does not see the target page numbers or the total number of figures. Correctness is judged by the figure number and depicted topic in the source, allowing paraphrase and ordering differences. The table below is a human-style AI check against the original PDF, not an official ExtractBench score.

| PDF and task | Physical page of captions | Full-document | RAG | Divide-and-Conquer |
|---|---|---:|---:|---:|
| FlashAttention-3, two figures on the same page | 6 | 2/2 | 2/2 | 2/2 |
| FlashAttention-3, two figures on different pages | 6, 22 | 2/2 | 2/2 | 2/2 |
| FlashAttention-3, all numbered figures | 6–22, non-contiguous | 9/9 | 9/9 | 9/9 |
| Dimensionality-reduction survey, two figures on the same page | 28 | 2/2 | 2/2 | 2/2 |
| Dimensionality-reduction survey, two figures on different pages | 3, 28 | 2/2 | 2/2 | 2/2 |
| Dimensionality-reduction survey, all numbered figures | 3–30, non-contiguous | 19/19 | Lookups exhausted, unfinished | 19/19 |

[Anonymized answer sheets](review/packets.json) · [Index of source captions](review/source-captions.json) · [Primary review](review/primary.json) · [Independent review](review/peer.md)

On the two fixed-count questions, RAG's lookups for FlashAttention-3 went from 2 (same page) to 6 (different pages), and for the dimensionality-reduction survey from 2 to 8. Although all submitted answers were correct, the number of calls spent gathering evidence already differs. Each setting ran only once, and changing position also changed the figure numbers and content. The list-all questions change answer length, evidence count and stopping condition at the same time.

**A failure that can be located from the logs.** On the list-all question for the dimensionality-reduction survey, RAG ran five semantic searches and three page reads. Across the eight returns it got, the material covered the complete first line of 9 of the 19 captions. The eighth read was page 28; in the next reader call, that was the only retrieval result kept verbatim, along with the notes the model had written earlier. It then requested a ninth lookup, and the framework stopped at the preset cap without producing a final answer. "Saw the complete first line of 9 captions" is a retrieval-coverage measure and cannot be converted into 9 correct answers. Paragraphs elsewhere may also mention a figure. [Step-by-step input/output index for this question](dr-all/steps.json) · [Actual output of the ninth request](dr-all/rag/calls/read-08.json) · [Source locations and coverage per lookup](caption-coverage.json)

## Two original ExtractBench fields

All three methods answered 50m for the race distance, and the official field score is 1 for each. The three answers for results by group are identical, each covering 1, 4 and 12 competitors in three age groups, 17 people in total. The independent review checked every result, the non-starters and two meet records. The original grading gave 0 to all three groups. The reference answer omits records, and the judge treated the two CRs in the predictions and the nulls in other rows as extra fields. There is also a precision-format difference between 49.70 and 49.7, and the original table's DSQ versus the DQ the original schema specifies as output. The three age groups are on different PDF pages, but the whole parsed text can be read in one pass; this is a multi-page layout, not long-context pressure. [Official distance grades](sw-distance/scores.json) · [Official group grades](sw-groups/scores.json) · [Original PDF](../../../sources/extract-bench/dataset/sport/swimming/pdf+gold/ma_2023_sw_M-table4.pdf)

## How far the logs can be traced

The 8 questions recorded and checked 130 reader calls: 8 for Full-document, 43 for RAG and 79 for Divide-and-Conquer. Each question's `steps.json` links each call to its input file, output file and data source. RAG records the notes used at each step, the raw lookup results still visible and their character ranges; Divide-and-Conquer records map page numbers, character ranges and the intermediate output passed to the supervisor. In this batch all intermediate notes could be combined in one pass, so the real runs never triggered multi-level collapse. The logs describe observable requests, returns and stopping conditions. Both reviews are by AI. [Checking code](verify_trace.py) · [Batch-level audit](audit.json)
