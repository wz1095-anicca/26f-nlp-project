# Human Review of 30 Document-Extraction Questions

## Scope and procedure

A team member completed a review of 30 questions from the existing Full, RAG and Divide experiments. The questions cover 7 financial-report, 6 credit-agreement, 6 research-paper, 6 resume and 5 swimming-result tasks. There are 16 single-value and 14 list questions. No new model runs were performed.

Each question presented the original extraction requirement, assistant-selected source-PDF screenshots, anonymous method outputs and benchmark reference (gold). Method identities were restored using the saved question-specific A/B/C mapping. The uploaded completed workbook is preserved byte-for-byte as the primary audit record.

The workbook contains 45 explicitly entered answer judgments. Another 45 outputs inherit a judgment only because their answer, execution status and failure reason exactly match an explicitly reviewed output for the same question. These are 90 evaluated method-output records, not 90 independent annotations. All 30 questions have recorded labels; some labels remain qualified by uncertainty in the reviewer’s comments.

Questions 23 and 24 received direct AI assistance during judgment. All questions used assistant-prepared evidence, so the review was neither an independent full-document re-annotation nor a blind comparison against unseen references.

## Recorded results

| Method | Supported | Partially supported | Unsupported | Total |
|---|---:|---:|---:|---:|
| Full | 22 | 5 | 3 | 30 |
| RAG | 19 | 3 | 8 | 30 |
| Divide | 20 | 3 | 7 | 30 |

These are the reviewer’s recorded labels, preserved without retrospective correction. They are not population accuracy estimates. Full has the highest supported count in this sample, but sample selection, shared documents, ambiguous items and rubric changes prevent a reliable general ranking.

## Findings

**Agreement on direct fields.** The methods often agreed on company name, currency, paper titles, author information, candidate name, reporting-period end date, event sex and income-tax expense. This suggests that many straightforward extraction examples do not separate the methods in this small audit.

**Completeness and omissions.** In question 2, RAG returned two shareholders’ equity records while Full and Divide returned six; the reviewer marked RAG partially supported but questioned the reference scope. In question 11, the reviewer reported five missing publication entries in RAG’s answer. In question 18, Full returned four period-specific share-repurchase counts, whereas RAG and Divide returned null. In question 26, Full and RAG returned the scanned CV’s telephone number, whereas Divide returned null. These are concrete output differences; they do not by themselves prove which internal processing step caused them.

**Failures to complete within the retrieval budget.** For questions 5, 6 and 19, the saved RAG records state that another lookup was requested after eight queries. The reviewer marked those outputs unsupported. They should be described as incomplete executions within the configured budget, not as fabricated factual answers. A returned null with status `ok`, by contrast, is an abstention and must not be conflated with such execution failures.

**Shared omissions and input handling.** All methods returned null for both championship-name questions (13 and 28), although the original PDF banners contain the event name. This is consistent with an upstream parsing limitation, but no controlled ablation was performed to establish causality. All methods also returned null for question 24. With AI assistance, the reviewer treated the PDF’s arXiv identifier as evidence of its publication platform; this is distinct from establishing a formal conference or journal venue.

**Reference and evaluation ambiguity.** The reviewer flagged gold as potentially problematic for six questions (1, 2, 3, 6, 25 and 27) and selected unable to judge for question 23. The other 23 were marked as having no gold issue. These are review flags, not six confirmed annotation errors or proof that the remaining references are correct. Examples include an abbreviated company name, equity scope and periods, potentially incomplete lender lists, a shortened personal statement and the scope of professional credentials.

## Qualifications that must remain attached to the labels

- **Absence is not established by a crop:** questions 3, 17 and 20 were marked supported, but comments explicitly question whether the relevant information is absent from the document or merely absent from the supplied evidence. Treat these as qualified judgments, not confirmed true negatives.
- **Surface form versus substance:** the Full answer’s PLC/Plc difference in question 6 is a capitalization issue. Missing the arXiv version suffix in question 9 loses version precision but does not identify a different base paper. These should not be pooled indiscriminately with factual errors.
- **Publication-list scope:** question 11 was not exhaustively checked. Missing volume/issue numbers is not automatically a violation because the schema does not define separate fields for them. The questioned extra entry has a possible thesis source; its inclusion is a scope issue, not confirmed hallucination.
- **Open-ended topics (question 23):** all methods were ultimately marked partially supported with AI assistance, after the discussion shifted from topical support to exhaustive coverage. The schema specifies topics/tags but supplies no exhaustive list or granularity rule. Preserve these labels as recorded, but flag the item for adjudication; do not use it as firm evidence that all three methods omitted mandatory keywords.
- **Publication platform (question 24):** the original field permits a publication location without explicitly requiring a formal venue. arXiv is supported as the platform in this PDF. The helper wording about formal conferences could have confused the task interpretation. This item was AI-assisted and should be interpreted accordingly.
- **Maturity-date conditions:** question 21’s support for 2004-11-19 follows the recorded review, while the evidence also describes extension and term-loan-conversion conditions. It is not confirmation that this is the unique final date under every contract scenario.
- **Credentials (question 27):** all outputs were marked partially supported, but the reviewer stated uncertainty about descriptions and evidence completeness. Do not claim that all differences are mere ordering changes, or that every alleged mismatch was conclusively established.

## Selection and limitations

The original 15 questions used fixed-seed category and single/list/any coverage. The additional set excluded those questions and followed the same approach, with two documented exceptions: only two unused swimming cases remained, so one extra case was randomly selected from the other eligible cases; a 200-reference citation-list question was replaced for workload reasons by a random eligible research-list question with at most 30 gold entries. No model-performance criterion was used for these choices. This is a coverage-oriented convenience audit, not an unbiased random sample of the full experiment.

Thirty questions represent approximately 13.5% of the 222 completed question records. Questions share documents, and identical outputs share judgments. One reviewer, selected evidence, visible references, direct AI assistance on two items and an evolving interpretation of completeness limit independent validity. No significance test, reliability study or corrected-gold rescoring was conducted.

## Report-ready conclusion

The review identifies useful examples of list-coverage differences, omissions and retrieval-budget failures, while exposing uncertainty in reference scope and evaluation rules. It supplements the full automatic evaluation rather than replacing it. The strongest defensible conclusion concerns document information extraction; the audit does not establish general full-document comprehension, reasoning or summarization ability. Original model outputs, benchmark gold and automatic scores remain unchanged.
