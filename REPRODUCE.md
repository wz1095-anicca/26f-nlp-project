# Verification record and rerunning one question

Run the commands below from the repository root. Existing answers and grades can be opened directly. Inspecting records and recomputing numbers can both be done offline.

## Recompute the main table offline

```sh
python3 tools/verify.py
```

Only the Python standard library is needed. The script recomputes, from each question's results.json and scores.json, the same-question means, each method's numeric-score coverage, all reader call counts and the number of questions strictly above Full. It also checks the hashes of the four reader source files actually used and of the PDFs, the prompt fingerprint of every completed reader call, the step input and output files, and whether every referenced judge call exists. The expected summary is 223 preselected, 222 completed, 33 PDFs and 208 gradable for all three methods. Reader calls are 222, 777 and 6,128 respectively.

## Set up a fresh runtime environment

The experiments ran on macOS with Python 3.12; the runner uses POSIX file locks. The project bundles the ExtractBench source and data, pinned at commit `ca817638852a23bb17ca9aaeb82ccdd29e9af9ca`. First install the reader and evaluator dependencies, then download the pinned public Contriever weights to the directory the runner reads. The tokenizer and config are already in place. The first dependency install and weight download need network access. [ExtractBench source version](https://github.com/ContextualAI/extract-bench/tree/ca817638852a23bb17ca9aaeb82ccdd29e9af9ca) · [Contriever model version](https://huggingface.co/facebook/contriever/tree/2bd46a25019aeea091fd42d1f0fd4801675cf699)

```sh
python3.12 -m venv .venv
.venv/bin/python -m pip install -r experiment/requirements.txt -c tools/evaluation-versions.txt ./sources/extract-bench
curl --fail --location --output sources/contriever/pytorch_model.bin \
  https://huggingface.co/facebook/contriever/resolve/2bd46a25019aeea091fd42d1f0fd4801675cf699/pytorch_model.bin
.venv/bin/python -c "from hashlib import file_digest; f=open('sources/contriever/pytorch_model.bin','rb'); assert file_digest(f,'sha256').hexdigest() == 'd0b6e2516913f812360475154323f50e2b1e1da0ce6a435175e08f218784c6fb'"
```

## Prepare the inputs first, then decide whether to call the model

Example question 001 comes from a swimming results table. The first command below only parses the text and builds the retrieval index and manifest, and can run offline. Scanned resumes work with the same command: switch the case to `021-resume-languages.json` and it reads the verified shared OCR text.

```sh
.venv/bin/python tools/replay.py experiment/runs/batch-05/cases/001-swimming-championship.json --prepare-only --out work/swim-prepare
```

To redo an answer, use an environment that can run headless `codex exec`, is logged in and can call `gpt-6.2-sol`. The command below calls the model and grades once all three pipelines have finished. The judge used for grading relies on the same account's model access. Choose a new output directory so the new predictions can be compared with the archived originals. A new case JSON can reuse the four settings in the example: give the PDF, schema and gold as paths relative to the case file, then name the field to ask about.

```sh
.venv/bin/python tools/replay.py experiment/runs/batch-05/cases/014-10kq-meta-company.json --out work/company-trial-1
```

Output goes to a case-named subdirectory of the new directory, containing manifest, document, per-method requests / calls / trace, results and scores. Even if one method runs out of budget, the other methods' answers and grades are still written. The reader algorithm and input budgets match the original experiment. The archived steps.json is an index produced by a separate audit after the run. [Audit program](experiment/runs/batch-05/audit_batch.py)

## How the files map

| File | Contents |
|---|---|
| cases/&lt;id&gt;.json, manifest.json | Locations of the source PDF, schema and gold, plus the field requirements actually visible when answering, the model, config and version hashes. |
| document.json | The page text shared by the three methods, plus character ranges and page numbers of retrieval chunks. |
| steps.json, &lt;method&gt;/trace.json | Input and output paths of each step. RAG includes the text, page numbers and offsets actually retrieved; Divide includes map ranges and the sources of each merge round. |
| &lt;method&gt;/requests, &lt;method&gt;/calls | The complete application-level prompt, the structured value returned to the application, input fingerprint, step duration and reported usage. Exported call records drop the raw CLI event envelope. |
| scores.json, judge/ | Each question's original reference answer, metric, submission status, and each answer's score and rationale. Fingerprints in judge_calls point to files in this batch's judge/requests and judge/calls. |
| review/, unblind.json | The ten preselected review questions, source-first records, anonymized answer sheets, per-question judgments and the unblinding map. |

You can start with small tests to check the reader's boundaries and the judge interface.

```sh
.venv/bin/python -m unittest discover -s experiment -p 'test_generic.py'
.venv/bin/python -m unittest discover -s experiment/runs/batch-05 -p 'test_grade_batch.py'
```

### What this handoff verified

Recomputing question by question from this copy reproduced the numbers in the main table, and the reader call counts and same-question means were checked. In a temporary directory, with the same dependency versions and locally verified weights, the inputs of 001 (PDF text layer) and 021 (shared OCR) were rebuilt; for both cases the manifest, page text and retrieval-chunk ranges match the archived records. Regrading with the saved judge responses gave scores.json files for 001, 014 and 221 identical to the originals. The 4 generic reader tests and 5 grader tests pass. All of these checks ran offline; a fresh dependency install and actually calling the model again depend on the receiving party's environment and access.
