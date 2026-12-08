# Revenue wording sensitivity

Plain RAG and RAG with the financial-domain hint each returned all 22 correct revenue records across Alphabet, Amazon and Meta, with zero extra records. All six runs submitted successfully. Each arm made eight model calls, and all 16 call receipts matched the exact saved requests.

| Issuer | Plain RAG | RAG + domain | Gold per arm |
| --- | ---: | ---: | ---: |
| Alphabet | 8/8 | 8/8 | 8 |
| Amazon | 8/8 | 8/8 | 8 |
| Meta | 6/6 | 6/6 | 6 |

Exact-record F1 was 1.000 for each of the six results. The equivalent six explicit-scope revenue results also had F1 of 1.000. These were repeat draws on the same three questions and PDFs. [Scores](scores.json) · [Verbatim questions](questions.json) · [Call and retrieval traces](results/)

The original instruction said “For each period give the consolidated company and each named business grouping in the issuer's operating segment results, including any group of other businesses.” The replacement said “For each period give all applicable revenue records.” The filing, model, two quarters, units, gold, scorer, exclusion of corporate and reconciliation items, and JSON schema were unchanged. [Frozen change](manifest.json)

Removing this sentence left the observed scores unchanged on these three particular tables. The remaining instruction still says “Use \"Consolidated\" for the company and the printed names for businesses.” The schema also requires a business label in each record. Both provide a cue that records can include businesses. The test does not identify whether those cues, the small number of records, the location of all values in a single segment table, or model familiarity produced the ceiling. It was designed after observing the first extension's results. [Exploratory design](PREREG.md)

Run `python3 score_sensitivity.py` here to independently rescore the saved answers. The live entry point is `python run_sensitivity.py` in the same experiment environment as the parent extension. It checks all frozen inputs and reuses the original reader, parser, gold and label aliases. Completed runs resume from disk.
