# Batch 5 · scaling up on original fields

**As required, this batch closed at 222 questions.** Question 217 stopped while merging notes; its existing calls are kept, and it is excluded from method comparisons and resource statistics. Logs and grade records for all 222 questions have been verified. From the 691 PDF × original-field combinations, we excluded the 21 already tested in the current version and drew 223 in advance from the remaining 670, covering 33 PDFs; the other 447 were not selected. The whole batch uses official original fields, allocated in proportion to the remaining question count per document type and then ordered by SHA-256 with a fixed seed. Each question runs the three pipelines independently. First-round raw predictions are kept; model responses, model abstentions, exhausted lookup budgets, limited input extraction and service errors are counted separately.

| Schema | Questions drawn |
|---|---:|
| Financial report | 127 |
| Credit agreement | 43 |
| Resume | 29 |
| Academic paper | 19 |
| Swimming results | 5 |

[Interim results](results.md) · [The 13 questions above Full-document, with all raw answers](higher-than-full.md) · [Frozen list](design.json) · [Sampling program](sample.py) · [Run entry point](run_batch.py)

## Stage record

| Stage | Stored evidence |
|---|---|
| Sampling frozen | 223 questions drawn in proportion to the five schemas, deduplicated against the earlier 21 original questions. Two blind-review questions were also preselected per schema. |
| Input preparation | Five purely scanned resumes went through the same local OCR, covering 22 questions. All three methods read exactly the same page text. The other 201 questions use the PDF's own text layer. |
| Independent source review | Before seeing model outputs or the benchmark gold, the reviewer wrote down answers and evidence pages for 10 questions and noted ambiguous conventions. [Source review](review/source-first.md) |
| Spot checks during the run | Looked at the source, actual input or retrieval records for two event-name questions and one total-commitment question. [Per-question observations](case-notes.md) |

## Assessment of this batch

On the 208 questions where all three have a numeric score, the mean scores of Full-document, RAG and Divide-and-Conquer are 0.685, 0.674 and 0.643. Full-document beats Divide-and-Conquer on 18 questions, ties on 185 and loses on 5. Across all 222 closed questions, the three made 222, 777 and 6,128 model calls, with cumulative input of about 14.90M, 17.99M and 145.9M tokens (including CLI context and cache) and output of about 35.9K, 59.4K and 663.0K tokens. Budgets, context and parallelism differ by method; standalone run time and actual billed price were not measured.

We recommend Full-document, when the complete text fits, as the default method for this set of questions. RAG is kept as an active evidence-seeking comparison, and Divide-and-Conquer as the method for constrained context. 94 questions needed intermediate collapse and 2 stalled in collapse. The 15 questions where the supervisor submitted null while at least one other method submitted a concrete value are flagged; whether the source supports those answers still needs to be checked.

The comparison paper LLM×MapReduce uses Llama3-70B-Instruct, trained with an 8K context, on InfiniteBench tasks with average input over 100K tokens, and separately reports a resource experiment with 128K input. This PoC uses GPT-6.2 Sol, and Full-document returned on all 222 questions; the chunking method also has a per-call budget of 10,000 characters and merges free-text notes. The paper additionally uses structured intermediate information and confidence calibration. The two experiments study different constraints. [Section 4 of the paper](../../../papers/core/04-LLMxMapReduce.pdf) · [Closure and resource statistics](closure.json)

## Scope and results of the independent review

10 questions selected in advance, two per schema. The reviewer first wrote answers and evidence independently from the original PDF, then reviewed answers under A/B/C labels shuffled separately for each question, receiving 29 answer sheets in total. Among the 9 questions with three answer sheets, the three meant the same thing on 6 and differed in substance on 3. The remaining question, 219, has only two submitted answer sheets, both null; the contract states the date of the signed text, but its effectiveness depends on separate conditions. The joint abstention on the two swimming results tables also counts as three-way agreement. The denominator of this spot check is 10; for the remaining questions, identical text, differences and original field scores are each recorded.

The venue of one survey is a typical example: all three methods gave a conference name supported by the source. The original field's gold uses the arXiv version convention, and all three scored 0. The per-question review can also tell apart skill lists with the same score but different completeness, and the different meanings of an empty list and null. [Blind review](review/peer.md) · [Source and first-prediction examples](case-notes.md)

## Questions awaiting more evidence

- Within the lookup cap, can RAG find a complete list, keep all supporting material and know when to submit? Record each question's actual lookups, the returned material visible at the user level and the final action, and count answered, abstained and exhausted runs separately.
- After Divide-and-Conquer sends correct evidence to the supervisor, on which questions does it still abstain or change the facts? Keep map notes, intermediate summaries and the final input. This batch first collects independent questions and does not change the prompt because of a single anomaly.
- Do original-field grades agree with the source? Repeated judge results for identical answers are known to differ. The independent check covers agreeing answers, wording differences and substantive disagreements alike; questions not reviewed are marked by scope.
