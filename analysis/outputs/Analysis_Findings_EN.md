# Full Experiment Analysis

This analysis uses the frozen batch-05 records and the completed 30-question review. The human review is supplementary; original automatic scores remain unchanged.

## Experimental scope

The candidate pool contains 691 questions. This batch selected 223; 222 have completed run records across 33 PDFs. Three methods yield 666 run records, including failed executions and abstentions. The primary paired comparison uses 208 questions scored for all three methods. The failure-as-zero sensitivity denominator is 221 questions with gold.

## Overall automatic evaluation

| Aggregation | Full | RAG | Divide |
|---|---:|---:|---:|
| Question-weighted mean, 208 shared scored cases | 0.685 | 0.674 | 0.643 |
| Document-weighted mean, the same 208 cases / 33 documents | 0.750 | 0.761 | 0.699 |
| Failure-as-zero sensitivity, 221 gold-available cases | 0.688 | 0.639 | 0.631 |

Full is slightly higher under question weighting, while RAG is higher under document weighting. Both must be reported because they answer different aggregation questions. Shared-scored analysis excludes unscored executions; the sensitivity analysis makes their impact visible. No statistical significance is claimed.

## Answer cardinality

| Group | All cases | Shared scored cases | Full | RAG | Divide |
|---|---:|---:|---:|---:|---:|
| single | 65 | 58 | 0.856 | 0.911 | 0.764 |
| list | 155 | 148 | 0.622 | 0.586 | 0.599 |
| mixed_dynamic | 2 | 2 | 0.367 | 0.367 | 0.433 |

## Answer form

| Group | All cases | Shared scored cases | Full | RAG | Divide |
|---|---:|---:|---:|---:|---:|
| name_identifier | 45 | 43 | 0.846 | 0.889 | 0.823 |
| number | 6 | 4 | 1.000 | 1.000 | 0.750 |
| date | 12 | 9 | 0.889 | 1.000 | 0.533 |
| free_text | 22 | 18 | 0.849 | 0.857 | 0.832 |
| mixed_record_list | 134 | 131 | 0.588 | 0.549 | 0.571 |
| mixed_dynamic | 2 | 2 | 0.367 | 0.367 | 0.433 |
| boolean | 1 | 1 | 1.000 | 1.000 | 0.000 |

## Gold-answer token length

| Group | All cases | Shared scored cases | Full | RAG | Divide |
|---|---:|---:|---:|---:|---:|
| short_1_32 | 63 | 56 | 0.864 | 0.915 | 0.753 |
| medium_33_256 | 128 | 124 | 0.593 | 0.590 | 0.589 |
| long_257_plus | 18 | 16 | 0.786 | 0.556 | 0.661 |
| empty | 9 | 9 | 0.667 | 0.556 | 0.667 |
| null | 3 | 3 | 0.667 | 0.667 | 0.667 |
| missing | 1 | 0 | — | — | — |

## Interpretation

- In shared-scored cases, RAG has a higher mean for single-value extraction; Full has a higher mean for lists. These are descriptive associations, not causal effects of cardinality.
- Financial records mix values with period, unit and scope metadata. They remain mixed-record lists rather than being mislabeled as scalar numbers. The scalar-number, date and boolean groups are small and cannot support broad generalizations.
- Full is higher in the long-gold group and RAG in the short-gold group. Cardinality, document category, evidence location and reference quality are confounders. Alternative 64/512-token bins are included in group_results.csv, but the resulting long group has only six shared-scored cases.
- Length bins use compact JSON serialized with sorted keys and cl100k_base tokenization. The 32/256 and 64/512 boundaries are post-hoc exploratory choices, not development-tuned or pre-registered thresholds. Null, empty and missing gold remain separate.
- The 92 field labels were checked by the assistant against schemas but are not all manually validated by the team. Answer-review completion does not validate those taxonomy labels.
- Static checks found no flagged exact-JSON/scoring or explicit judge-count inconsistencies under the implemented rules. This does not establish that the LLM judge or benchmark gold is correct.

## Human-review contribution

The completed audit contains 30 questions and 90 method-output records: Full 22 supported / 5 partially supported / 3 unsupported; RAG 19 / 3 / 8; Divide 20 / 3 / 7. Forty-five judgments were entered directly and 45 carried over from identical outputs. Questions 23 and 24 are AI-assisted. See Human_Review_Summary_EN.md for the item-specific caveats, six suspected-gold flags and one unable-to-judge flag.

Use the audit to illustrate coverage differences, retrieval-budget failures, shared omissions and evaluation ambiguity. Do not pool these labels with automatic scores into a new accuracy metric or claim that the sample proves a method ranking.

## Remaining work

Prepare the course report and select a small number of well-supported examples. Describe evidence/rubric uncertainty rather than silently repairing labels. No additional full-document understanding experiment is required by this analysis design. Confirm taxonomy labels before making strong subgroup claims.
