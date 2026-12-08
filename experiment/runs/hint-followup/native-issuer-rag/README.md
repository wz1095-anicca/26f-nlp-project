# Basic and prompt-enhanced RAG on original field schemas

Three Q2 2024 filings from Alphabet, Amazon and Meta were reused from the earlier explicit-question test. These issuers were outside the seven-issuer financial hint study. The reader received only the original ExtractBench field identifier and projected schema. Both conditions used the same Contriever index of PDF text, 8 lookups and 10,000 application-input characters per call. Enhanced RAG appended the unchanged [domain note](domain.txt) to every reader task. Both variants ran headless with gpt-6.2-sol and low reasoning effort.

The six segment questions were each run twice per arm. The six balance-sheet questions were each run once per arm. Each score below measures the fraction of prespecified reference records that appeared with an unambiguous correct period, level, entity and amount. Unsupported or additional rows outside the designated source tables are not graded for precision. The local gold covers 100 distinct records, 88 from segment tables and 12 from balance sheets. The earlier custom questions covered 47 records under different wording, schema and grading. Results here use local gold and are not official ExtractBench scores.

| Field | Basic coverage by run | Enhanced coverage by run | Basic reader calls | Enhanced reader calls |
|---|---|---|---:|---:|
| alphabet-revenue | 14/16; 14/16 | 12/16; 16/16 | 5 + 5 | 6 + 6 |
| alphabet-operating-income | 16/16; 16/16 | 16/16; 16/16 | 4 + 5 | 2 + 2 |
| alphabet-cash | 2/2 | 2/2 | 3 | 3 |
| alphabet-total-assets | 2/2 | 2/2 | 4 | 5 |
| amazon-revenue | 8/16; 16/16 | 8/16; 16/16 | 3 + 4 | 9 + 6 |
| amazon-operating-income | 8/16; 8/16 | 16/16; 16/16 | 3 + 5 | 6 + 3 |
| amazon-cash | 2/2 | 2/2 | 2 | 2 |
| amazon-total-assets | 2/2 | 2/2 | 3 | 3 |
| meta-revenue | 4/12; 4/12 | 10/12; 10/12 | 2 + 2 | 5 + 6 |
| meta-operating-income | 12/12; 12/12 | 12/12; 12/12 | 5 + 5 | 5 + 4 |
| meta-cash | 2/2 | 2/2 | 3 | 3 |
| meta-total-assets | 2/2 | 2/2 | 3 | 5 |

| Group and arm | Equal-weight question coverage | Matched / reference rows across runs | Company | Business groupings | Calls | Estimated direct reader USD |
|---|---:|---:|---:|---:|---:|---:|
| segmented, rag | 74.3% | 132/176 | 44/48 | 88/128 | 48 | 0.304 |
| segmented, rag-domain | 91.0% | 160/176 | 40/48 | 120/128 | 60 | 0.418 |
| balance, rag | 100.0% | 12/12 | 12/12 | — | 18 | 0.073 |
| balance, rag-domain | 100.0% | 12/12 | 12/12 | — | 21 | 0.090 |

## Which questions changed?

Two of the six income-statement questions account for the entire gain in mean strict coverage; four tied after averaging their repeats. On Meta revenue, basic RAG returned only company totals on both runs (4/12). Enhanced RAG recovered Family of Apps and Reality Labs in both runs (10/12). For two company periods it returned both reported and constant-currency revenue as actuals under the same key. For example, FY2024 Q2 included $39,071m and $39.44bn. The score requires an unambiguous company amount. [Meta enhanced final input](rep-1/results/meta-revenue/rag-domain/requests/read-04.json)

On Amazon operating income, both versions returned the expected figures and periods. The Amazon filing names North America and International as operating segments. On both runs basic RAG labeled these rows as geographic segments; enhanced RAG labeled them as business segments, moving coverage from 8/16 to 16/16. [Original segment table](../new-issuers/evidence/amazon-p19.txt)

On the two comparative quarters alone (the periods included in the earlier clear-wording study) the six segment questions recover 66/88 basic and 80/88 enhanced typed, unambiguous reference rows across both repeats. The earlier clear-wording study used a simpler company/business-name schema. Both task wording and output schema changed, so the observed difference cannot be attributed to wording alone.

## Effect of scoring conventions

As a post-hoc sensitivity check, the second column below accepts the correct typed record even when another amount appears for the same key; the third additionally accepts a correctly named business reported with the wrong segment type. All refer to the six income-statement questions. Correctly normalized dollar amounts and periods are still required.

| Arm | Primary unambiguous | Correct typed amount present | Named amount present |
|---|---:|---:|---:|
| rag | 74.3% | 76.4% | 88.9% |
| rag-domain | 91.0% | 95.8% | 100.0% |

The reader-cost projection uses the previously specified direct API text assumptions with unchanged outputs. It excludes indexing, grading and infrastructure. It is not an observed bill. Both arms used the existing PDF index. No separately indexed knowledge document was tested.

The verification matched 147 distinct headless sessions to the exact logged prompts, checked each prompt budget and hint, and checked each matched pair's initial prompt. Full prompts, retrieval traces and responses are stored in [first runs](rep-1/results/) and [repeats](rep-2/results/). See the [frozen protocol](protocol.md), [new source-table references](gold.json), [scores](scores.json), [sensitivity scores](diagnostics.json), and [earlier explicit-scope study](../new-issuers/README.md).

For offline scoring run `python score.py`, `python diagnose.py`, then `python report.py` in the existing experiment environment. The live launcher `python run_native.py` uses completed receipts on resume. A new independent run requires a clean destination for reader receipts.
