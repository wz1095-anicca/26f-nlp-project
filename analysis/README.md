# NLP analysis — complete 30-question review

This is a clean replacement for the project's `analysis` folder. It contains one authoritative completed review workbook, the current English findings, necessary experimental tables and offline reproduction scripts. No new model calls or benchmark-score changes were made.

## Start here

- `outputs/Human_Review_Summary_EN.md`: analysis of all 30 reviewed questions and reviewer comments.
- `outputs/Analysis_Findings_EN.md`: full-experiment results, subgroup interpretation and review implications.
- `outputs/Human_Review_Completed.xlsx`: exact uploaded workbook; all original judgments, comments and images preserved. Use its visible sheet named “人工核查30题” (“Human review, 30 questions”; the sheet name is kept in Chinese because `summarize_review.py` reads it by name). Historical hidden sheets are retained inside the original file, not as additional working copies.
- `outputs/human_review_30.csv`: all 90 mapped output records; original labels/comments, direct versus inherited judgments, AI-assistance and adjudication flags.

## Contents

`outputs/` also includes the 30-question sample index, review summary JSON, question features, method-level predictions, grouped automatic results, field taxonomy suggestions, static scoring flags and analysis settings.

`inputs/` contains only what the review importer needs: stable question/answer manifest, 90-row anonymity key, input-cell map, question locations and sampling provenance. Standalone PDF image crops and base64 image duplicates are omitted because the workbook already embeds the evidence. Keep these small JSON/CSV inputs if you want to reimport a later review version.

Old 15-question templates, duplicate review workbooks, superseded progress notes, intermediate previews, old packets and absolute-path image files are not included. Old script names are replaced by the two scripts below. Remove or move aside the previous `analysis` folder before installing this clean folder; merging folders would leave obsolete files behind. The repository's `experiment/` and `sources/` are not included and must remain in place.

## Reproduce review records

From the repository root:

```sh
python analysis/summarize_review.py analysis/outputs/Human_Review_Completed.xlsx
```

This uses only the Python standard library. It restores method identities, retains comments, carries labels over only within exactly identical answer/status/reason groups, and leaves missing judgments pending. Questions 23 and 24 are explicitly tagged AI-assisted. It does not revise the original human labels, gold or automatic scores. The English narrative reports are written analysis and are not automatically rewritten by the importer.

## Reproduce automatic experimental tables

```sh
python -m pip install -r analysis/requirements.txt
python analysis/rebuild_analysis.py
```

The default source is `experiment/runs/batch-05`. An explicit existing run path may be passed as the first argument. This regenerates automatic tables and taxonomy suggestions only; it does not sample new review questions or overwrite the completed workbook or review records. It requires the repository's original frozen run files and tiktoken. No API calls occur.

## Interpretation

All 30 questions have recorded judgments, but that does not remove evidence or rubric uncertainty. The audit has one reviewer, includes assistant-selected evidence, and is not an unbiased accuracy estimator. Forty-five direct judgments supply 90 output records through exact-answer sharing. Two questions received direct AI assistance. The English report preserves these limitations.

Sampling was category/cardinality coverage-oriented. The second set excluded the original 15. Only two swimming cases remained; one extra case was randomly drawn elsewhere. The 200-item citation question was replaced for workload reasons by a randomly selected eligible short research list. Final category counts are 7 financial reports, 6 credit agreements, 6 research papers, 6 resumes and 5 swimming-result questions.

`PACKAGE_MANIFEST.json` records hashes of delivered files, the source workbook identity and verification results. It describes the current deliverable; rerunning scripts may legitimately change generated-file hashes.
