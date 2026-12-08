# Does the domain hint help on filings from three more issuers?

All four conditions returned exactly the same 47 correct records with zero extras. Plain RAG already found all 44 requested business and consolidated figures on the six segment questions. There was no room for the hint to improve accuracy on these questions.

| Frozen question | Questions | Reference records per arm | Full | Full + domain | RAG | RAG + domain |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Revenue or net sales | 3 | 22 | 22/22 | 22/22 | 22/22 | 22/22 |
| Operating income or loss | 3 | 22 | 22/22 | 22/22 | 22/22 | 22/22 |
| Consolidated cash and cash equivalents | 3 | 3 | 3/3 | 3/3 | 3/3 | 3/3 |

Each condition submitted answers to all nine questions. Exact-record precision, recall, and F1 were all 1.000. Within each pipeline the hint produced zero wins, nine ties, and zero losses. Counts in the table refer to unique reference records for that row of questions. The records are clustered in three filings. [Question-level scores and call totals](scores.json)

## Filings, questions, and reference answers

The issuer-hosted Q2 2024 Forms 10-Q run to 52 physical pages for Alphabet, 51 for Amazon, and 112 for Meta. The segment questions ask for reported dollar amounts for the quarters ended June 30, 2023 and June 30, 2024. Each quarter requires a consolidated figure and each named business grouping. The balance-sheet control requests one figure as of June 30, 2024. Alphabet's Other Bets is a combined business grouping. Alphabet-level activities and hedging items fall outside the defined scope.

| Issuer | Business groupings | Physical pages for reference, segment / cash | Original filing |
| --- | --- | --- | --- |
| Alphabet | Google Services, Google Cloud, Other Bets | [32](evidence/alphabet-p32.txt) / [5](evidence/alphabet-p5.txt) | [Form 10-Q](https://s206.q4cdn.com/479360582/files/doc_financials/2024/q2/goog-10-q-q2-2024.pdf) |
| Amazon | North America, International, AWS | [19](evidence/amazon-p19.txt) / [6](evidence/amazon-p6.txt) | [Form 10-Q](https://s2.q4cdn.com/299287126/files/doc_financials/2024/q2/AMAZON-10Q-20240208.pdf) |
| Meta | Family of Apps, Reality Labs | [28](evidence/meta-p28.txt) / [6](evidence/meta-p6.txt) | [Form 10-Q](https://d18rn0p25nwr6d.cloudfront.net/CIK-0001326801/861663ba-3a4b-4e3a-bdba-5ad0b7e6b2e3.pdf) |

Each issuer is new to the seven-issuer hint study. The local project already had these PDFs from a different pilot on locating the issuer's formal name on the cover. These new questions and reference answers were created for this extension. Before inference, the amounts were transcribed from the filings, the comparative values checked in their original row and year order using Poppler, and the signed values checked in the actual PyMuPDF input. The Meta source prints the 2024 quarter first. Alphabet and Amazon print 2023 first. Gold, question text, scoring rules and source fingerprints were frozen before the first model call. [Questions](questions.json) · [Reference records](gold.json) · [Frozen design](PREREG.md) · [Input hashes](frozen.json)

## What the comparison establishes

The six segment questions explicitly say to include the consolidated company and each named business grouping. Their records are short, use the same dollar unit, and appear together in an issuer's segment table. This is a ceiling result for a clearly scoped, readily located extraction task. The existing held-out ExtractBench questions used their own field descriptions, reporting periods, gold and judge. These scores cannot be combined into a benchmark mean or used to isolate which task difference produced the ceiling.

For example, plain RAG's first Alphabet revenue search surfaced management discussion containing segment-level results. The reader then searched for the segment note by name. The second response contained physical page 32, and the reader returned the two consolidated amounts plus six business-level amounts. The hinted reader also made two lookups. Exact request text, returned material and model actions are recorded under the two arms. [Plain trace](results/alphabet-revenue/rag/trace.json) · [Hinted trace](results/alphabet-revenue/rag-domain/trace.json)

## Pipeline and verification

The four conditions used the same source text per filing and the same headless reader, `gpt-6.2-sol` with low reasoning. Full received the complete document text. The original RAG implementation used the pinned Contriever, a limit of eight lookups, a 10,000 Unicode character per-call budget, and model-chosen search, page and offset actions. Full and Full + domain each used 9 model calls. RAG and RAG + domain each used 22. All 62 successful call receipts matched the prompts' fingerprints. No unexpected tool action, context compaction, lookup exhaustion or infrastructure failure was recorded. The two hinted conditions used the original financial domain note verbatim. [Hint](domain.txt) · [Runner](run_new.py) · [Verification](verify.py)

The custom offline scorer compares a multiset of (business, quarter or balance-sheet date, exact signed USD millions) triples using fixed business aliases and numeric normalization. A duplicate or spurious record lowers precision. An omitted record lowers recall. The primary metric averages per-question F1. [Score implementation](score.py) · [Aliases](aliases.json)

From this directory, `python3 score.py` and `python3 verify.py` reproduce and check the saved results offline. Use the project's experiment Python with PyMuPDF, transformers and CPU PyTorch for `python run_new.py --workers 5`. Existing completed outputs resume from disk. To obtain independent new draws, use a fresh copy of the directory in the same repository layout without its results or index cache, and ensure the project model weights and authenticated Codex CLI are available. [Audited per-question requests, answers and retrieval observations](results/)

An exploratory repeat on the same three revenue questions replaced the explicit list of required entities with “all applicable revenue records.” Both RAG conditions again returned 22/22. The remaining label instruction and schema still cue the existence of business-level records. [Wording sensitivity](sensitivity/README.md)
