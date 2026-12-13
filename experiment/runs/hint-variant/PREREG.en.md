# Pre-registration (English translation): can a hint help RAG recover segment records in financial reports?

> This is an English translation of [PREREG.md](PREREG.md), added on 2026-12-12. The original Chinese file was written on 2026-12-07 before any model was run and is left unchanged so its git history still shows it predates the runs. If the two differ, the original governs.

Written on 2026-12-07, before running any model. This file is not modified after the run; any deviation is recorded separately, with reasons, in `README.md`.

## Question

Among the questions where RAG scored below Full, the category with the largest gap is "submitted after finding the company total, missing the per-region or per-segment records" (see the [attribution](../../../analysis/rag_failure_attribution.md)). This experiment tests:

1. Can a one-sentence hint to RAG recover these records at very small extra cost, bringing the score close to Full?
2. Is what helps domain knowledge (the structure of a 10-Q), or a domain-independent completeness check?
3. Will the hint make RAG add spurious segment data on fields that have only company totals?

## Questions (`design.json`, frozen before the run)

| Group | Source | Count | Purpose |
|---|---|---:|---|
| Development D | Financial-report list fields in batch 5 whose gold contains segment records | 10 | The questions that inspired the idea; reported separately, not primary evidence |
| Held-out H | Fields of the same kind not drawn in batch 5 | 23 | Primary evidence, covering 7 financial reports |
| Control C | Financial-report list fields in batch 5 whose gold has only company totals; the first 15 after SHA-256 ordering with fixed seed `hint-variant-2026-12-07` (candidate pool of 108) | 15 | Check for side effects |

"Contains segment records" means at least one gold record has a `segment_type` other than `company`. Questions are selected by gold in order to delimit the kind of field we want to study, not to pick questions with good results.

## Arms

The three arms run RAG only, with the same model, budget, retriever and 8-lookup cap as batch 5; only a hint is appended after the request.

| Arm | Appended content |
|---|---|
| `rag-base` | None (rerun as a concurrent baseline) |
| `rag-generic` | Generic completeness hint, see `hints/generic.txt` |
| `rag-domain` | Explanation of 10-Q structure, see `hints/domain.txt` |

`full` is also run once on held-out group H as a quality reference; D and C reuse the archived batch 5 Full results.

The hint is implemented by appending it to the request text, without changing `experiment/reading.py` or `study.py`, so batch 5's source fingerprints and `tools/verify.py` are unaffected.

## Metrics

- **Primary metric:** each arm's mean field score on held-out group H, with the same grader, metric and judge as batch 5. Retention = the arm's mean ÷ Full's mean.
- **Secondary metrics:** application-level input characters (sum of `input_units`, compared with Full by median); number of model calls; number of unfinished runs; change in mean score on control group C.

## Decision criteria (written before the run)

- **Hint effective:** a hint arm scores at least 0.10 higher than `rag-base` on H, its median input is at most 25% of Full's, and its mean on control group C drops by at most 0.05.
- **Domain-independent:** both hint arms are effective, and their means on H differ by less than 0.05.
- **Needs domain knowledge:** only `rag-domain` is effective, or it scores at least 0.05 higher than `rag-generic`.
- **Ineffective:** neither hint arm meets the "effective" criterion.

The thresholds 0.10 and 0.05 are rough bounds set in advance from the gap between RAG and Full on this kind of field in batch 5 (about 0.6); they are not statistical tests.

## Known limitations

- Each arm runs only once, and both the model and the judge are stochastic; in batch 5 the judge gave inconsistent results for the same request. Reports will give both per-question wins and losses and a bootstrap interval resampled by document (seed 0, 10,000 resamples).
- There are only 7 financial reports, and questions from the same document are not independent.
- The domain hint was written after seeing the failure cases; the held-out H questions' answers were not seen when writing the hint, but they come from the same 7 documents.
