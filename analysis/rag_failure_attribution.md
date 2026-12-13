# The 12 questions where RAG scored below Full-document: failure attribution

Scope: all 12 questions in batch 5 where both Full and RAG have a numeric score and RAG scored lower. Only saved records were read; no model was called, and no answer, gold or grade was changed.

Method:

1. For each gold record, `analysis/rag_attribution.py` takes one key piece of evidence (the numeric value for financial reports, the longest text field otherwise) and checks in turn whether it appears in the document, in the text the RAG tools returned to the model, and in RAG's answer. Results are in `outputs/rag_attribution.json`.
2. Then, question by question, RAG's lookups, the pages it read, its final-step notes and the judge's rationale were read by hand and assigned to the categories in the table below.

The text matching is coarse: paraphrased answers or a different author order make "appears in the answer" miss, so the final classification follows the manual reading in step 2.

## Results

| Category | Questions | Count | Total score RAG lost vs. Full |
|---|---|---:|---:|
| A Submitted after finding a partial answer, never retrieved the rest | 044, 053, 195, 198 | 4 | 3.03 (42%) |
| B Saw the evidence and the values were right, but the output convention differed from gold | 180, 190 | 2 | 1.90 (26%) |
| C Wording, judge strictness or problems with the gold itself | 119, 122, 163, 185, 187 | 5 | 1.29 (18%) |
| D Different reading of the field's scope | 073 | 1 | 1.00 (14%) |

## Notes on each category

**A: submitted after finding a partial answer (4 questions, all financial reports).** All four follow exactly the same pattern:

- RAG searches for "line item + consolidated balance sheets / statements of income", reads the main statement page and gets the company total;
- it then submits right away, using only 2–4 of its 8 lookups;
- what it misses are always the per-region or per-segment records. These sit in the segment tables of the notes and in MD&A, and RAG never retrieved them.

| Question | Field | Gold records | Seen by RAG | Lookups |
|---|---|---:|---:|---:|
| 044 | Cisco gross profit | 16 | 4 (company total only) | 2 |
| 053 | revenue | 12 | 4 | 2 |
| 195 | Cisco goodwill | 8 | 2 | 2 |
| 198 | NIKE inventories | 14 | 4 | 4 |

The schema's `segment_type` allows `business_segment` and `geographic_segment`, so "there is also segment data" could in principle be inferred from the question, but the model did not keep searching on that basis. This is a typical failure: a partial answer taken as the complete answer.

**B: saw the evidence, different output convention (2 questions, financial reports).**

- 180 revenue growth: RAG found 9 of the 10 records with all values correct, but filled `scale` with null where the gold has 1. The schema says "fill null when not stated", so RAG's choice is defensible. Strict comparison gives it 0; Full filled in 1 and scored 0.9.
- 190 income tax expense: all four of RAG's values have the right absolute value but the opposite sign (−247 vs. 247), graded 0.

These two are not retrieval problems but convention problems: the unit and sign conventions are not stated clearly, and grading uses strict matching.

**C: wording, judge or gold problems (5 questions).** The evidence was seen in every case and the answers are essentially correct:

- 119: "bank of america" vs. "BANK OF AMERICA, N.A.", 0.83;
- 122, 187: the description was paraphrased and the judge gave only partial credit;
- 163: RAG and Full gave the same author list, which differs from the gold; the gold may be missing authors;
- 185: same research directions, but the judge scored the three methods inconsistently.

**D: field scope (1 question).** On 073 the gold is an empty list; RAG put language skills into the other field, and Full submitted null. This is a disagreement over whether the field should include a certain part.

## Conclusions

- **"Did not retrieve the right chunk" explains only 4/12 questions, but those 4 account for the largest share of the gap (42%).** And they are the same failure: having the total, the model assumes it is done while budget remains. This failure is closer to "not knowing how many parts the answer should have" than to inaccurate retriever ranking.
- **The other 58% of the gap has nothing to do with retrieval**; it comes from output conventions, judge strictness, gold quality and field scope. Looking at scores alone, all of these would be miscounted as "RAG is worse".
- **Every category-A case is in the financial-report domain.** In a financial report the same line item appears once each in the main statements, the segment tables in the notes and MD&A; answering completely requires knowing the structure of a 10-Q first. This can serve as one concrete mechanism for "the domain affects method performance".

Limitations: only 12 questions, with only 4 in category A, from 3 documents (two Cisco questions, one each for Dell and NIKE). The text-matching rules were set after the fact, and the classification was first made by an AI assistant and then reviewed by a team member.
