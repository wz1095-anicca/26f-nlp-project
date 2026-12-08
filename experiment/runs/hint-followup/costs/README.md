# Reader cost estimates from saved requests

Across the 222 completed ExtractBench questions, plain RAG averaged 3.5 model calls per question. Its application prompts totaled 5,679 estimated input tokens per question, compared with 45,641 for Full. Including the logged output tokens, the estimated cost saving is 85% for direct API calls with no prompt reuse and 40% when Full can reuse each PDF across questions in the same 30-minute cache window.

| 222-question reader workload | Full | RAG | RAG saving |
|---|---:|---:|---:|
| Archived CLI usage, repriced with its recorded cache hits | $22.17 | $8.59 | 61% |
| Direct API text prompts, no cache | $20.62 | $3.12 | 85% |
| Direct API text prompts, shared prefixes | $5.19 | $3.12 | 40% |

The first row prices the archived model usage categories, including CLI context. The second and third rows approximate the actual application prompt text with o200k_base and keep the observed output token count, including intermediate reader responses. They assume the same sequence of queries and answers on a direct API port. Model behavior after changing prompt order has not been remeasured. Rounding is applied after accumulation.

In the shared-prefix scenario, Full places the common instructions and PDF text before the question, groups questions by document, and pays for one eligible cache write and all subsequent cache reads per reused PDF. RAG puts its instructions and per-question schema before the changing notes and retrieval observations. None of those repeated RAG prefixes reached the 1,024-token threshold in these workloads. Only those explicit stable prefixes are modeled. Routing and cache hits for eligible prefixes are assumed perfect. These assumptions represent a grouped workload; the experiment did not test a production cache.

On the 23 separately tested financial-report fields, plain RAG and domain-hinted RAG cost an estimated $0.768 and $0.784, with mean native field scores of 0.380 and 0.525. On the matched repeat, Full without and with the same hint costs $0.990 and $1.043 under document reuse, with scores 0.716 and 0.777. Cost covers reader inference. Embedding and index construction, search serving, storage, grading and unlogged transport retries are excluded. Across 33 PDFs in the broad batch, total extra retrieval expenses of about $2.08 would absorb the modeled grouped-workload saving.

Standard GPT-6.2 Sol rates checked December 7, 2026 were $2 per million ordinary short-context input tokens, $0.10 for reads from cache, $2.50 for 30-minute cache writes and $10 for output. The script applies the documented long-context multipliers when applicable. No API charges or live cache hits were measured in the direct API projection. [Model pricing](https://developers.openai.com/api/docs/models/gpt-6.2-sol) · [Prompt caching](https://developers.openai.com/api/docs/guides/prompt-caching)

Run `python experiment/runs/hint-followup/costs/estimate.py` with tiktoken and the o200k_base vocabulary available. The script verifies the broad batch's observed usage totals against its closure record and generates [the estimates](estimates.json). [Batch score denominators](../../batch-05/README.md) · [Hint comparison](../full-factorial/README.md)
