# Can adding financial-report knowledge to RAG improve scores on segment-level extraction?

**In this experiment, the financial-report domain hint met all three pre-registered thresholds.** On the 10 held-out questions where all four methods can be graded, RAG with the domain hint raised the mean field score from 0.412 to 0.588, a paired gain of **+0.175** (computed on unrounded scores); the median ratio of application input characters relative to Full is **16.1%**; and the same-question mean on the control group changed by **0.000**. Counting unfinished runs as 0 and including all 23 held-out questions, the mean rose from 0.380 to 0.525. This result supports testing the hint further on similar financial reports. The held-out questions come from 7 financial reports, the main comparison covers only 5 of them, and each condition ran only once. [Pre-registration](PREREG.md) ([English translation](PREREG.en.md)) · [Per-question data for the main analysis](summary.json) · [Per-question data for the supplementary analysis](completion-analysis.json)

## What the experiment compared

The three RAG variants use the same model, retriever, 8-lookup cap and 10,000-character application input budget per call. The base version uses the original task instructions; the generic hint tells the model to treat the schema's optional categories as a checklist; the domain hint explains that the main statements usually give company totals, and that business or regional breakdowns can be found in the notes to the financial statements and in management's discussion. Full was rerun concurrently on the held-out group; the development and control groups reuse batch 5 records. The held-out questions are field questions not drawn in batch 5, and the same financial reports were also used to choose the development questions, so replication across documents and domains remains to be tested. [Original hint texts](hints/) · [Frozen list](design.json)

## Scores and submissions on the held-out group

| Method | Mean on the 10 jointly gradable questions | Paired input characters / Full, median | Unfinished out of 23 | Mean over all 23, unfinished = 0 | Reader calls over 23 |
|---|---:|---:|---:|---:|---:|
| Full-document | 0.655 | 100% | 0 | 0.703 | 23 |
| Base RAG | 0.412 | 20.6% | 3 | 0.380 | 135 |
| RAG + generic hint | 0.570 | 25.6% | 11 | 0.313 | 167 |
| RAG + financial domain hint | 0.588 | 16.1% | 4 | 0.525 | 131 |

The main analysis uses the branch's existing summary program: for each jointly gradable question it computes the ratio of that arm's cumulative application input characters to Full's, then takes the median. This measure cannot be converted directly into API cost. "Unfinished" for every RAG arm means the model still asked to keep searching after the eighth lookup. The domain-hint arm and Full each also submitted one null on the held-out group, graded under the original field rules. "Mean over all 23" is a supplementary analysis outside the pre-registration. [Main analysis code](summarize.py) · [Supplementary analysis code](completion_analysis.py)

The pre-registration requires a gain of at least 0.10 over the base version on the held-out group, an input ratio of at most 25%, and a drop of at most 0.05 on the control group. The generic hint's gain of +0.158 also meets the score threshold, but its input ratio of 25.6% exceeds the cap. On jointly gradable questions the two hints' means differ by only 0.018. In practice the bigger difference is the submission rate: the generic hint exhausted its budget on 11/23 questions, the domain hint on 4/23.

In the main comparison, the domain hint against the base version has **4 wins, 1 loss and 5 ties**, with a 95% bootstrap interval resampled by document of **[−0.155, +0.576]**. The generic hint has 2 wins, 1 loss and 7 ties, with an interval of [−0.024, +0.431]. Both intervals cross zero. The current sample supports an engineering screening result, but there is still considerable uncertainty about the size of the advantage and how far it generalizes.

## What actually improved

- **Cisco revenue**. The base version submitted 4 company-level records, all 4 matching the gold, scoring 0.167. The domain-hint version submitted the same 4 company records plus 12 regional records, all 16 matching, scoring 0.667; the gold has 24 records. This is the held-out example where recovering more breakdown items is directly visible. The generic-hint arm did not finish, so this question enters the supplementary comparison over all 23. [Base grades](rag-base/held_out-csco-income_statement-revenue/scores.json) · [Domain-hint grades](rag-domain/held_out-csco-income_statement-revenue/scores.json)
- **NIKE operating income**. The domain-hint version also submitted business and regional records, but all 32 records lack the metric_type present in the gold. The judge matches whole records and gave 0, while the base version scored 0.929. After the segment evidence is found, field format and convention still decide the score. [Base grades](rag-base/held_out-nke-income_statement-operating_income/scores.json) · [Domain-hint grades](rag-domain/held_out-nke-income_statement-operating_income/scores.json)
- **Over-reporting on the control group**. The reference answers of the 15 questions contain only company totals. The domain-hint arm submitted concrete answers on all 15, and 0 of the actual outputs list business_segment or geographic_segment. The domain hint and the base version both have a mean of 0.733 over all 15 questions. This check looks only at the output segment_type and does not replace record-by-record fact checking. [Per-question control records](completion-analysis.json)

## Running and verification

84 existing run results were kept from the handoff ZIP and 83 "question × method" tasks were resumed, 167 in total, covering 48 distinct field questions. Every task has a final status and grade record: 143 have numeric scores and 24 stopped on the lookup budget. The 84 old results.json files are byte-for-byte identical to the corresponding files in the ZIP; the prompt fingerprint, reader configuration and RAG character budget of every completed call were checked. No numeric grade shows an array match count inconsistent with its length. Among the three RAG arms, 68 pairs of same-question outputs have identical JSON and are both gradable, and every pair received the same score. These checks cover record consistency; semantic grading still depends on the original judge and gold.

Both summaries can be rebuilt offline from the existing grades. Run the two commands from the repo root:

```sh
python3 experiment/runs/hint-variant/summarize.py
python3 experiment/runs/hint-variant/completion_analysis.py
```
