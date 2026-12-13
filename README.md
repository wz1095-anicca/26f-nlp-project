# Long-document extraction · three runnable pipelines

**Research question**　When the same model reads a long document, how do the relative scores of Full-document, RAG and Divide-and-Conquer change with the number of answers a question asks for, the answer form and the output length? Do similar questions in different domains show similar trends?

Each experiment takes one PDF and one field from an ExtractBench schema, for example "which company filed this report". The three pipelines share the same page-by-page text, the same question, the same output schema and the same reader model (`gpt-6.2-sol`, low). Every call starts from a fresh context. The pipelines differ only in which source text or intermediate notes each call can see. The reference answer is used only at grading time. [Single-case entry point](tools/replay.py) · [Implementation of the three pipelines](experiment/reading.py)

## Follow-up experiments

After the comparison on 222 original ExtractBench questions, follow-up experiments study how the number of questions asked about the same PDF changes reader cost, and use financial-report fields to test whether a short hint improves answer coverage. [Experiment and results index](experiment/runs/hint-followup/README.md) · [Hint experiment on 23 held-out questions](experiment/runs/hint-variant/README.md)

## Full-document

The whole document is sent to the model at once. "Full text" here means the page-by-page text extracted from the PDF, with page numbers. The five scanned resumes use the same bundled OCR text.

```mermaid
flowchart LR
    A["Text of all pages"] --> C["Reader reads once"]
    B["Question and output schema"] --> C
    C --> D["Submit JSON answer"]
```

## RAG

The document is indexed in advance. When answering, the model first sees the question, the output schema, the page count and the text length, and decides by itself what to look up, where to read and when to submit. A lookup such as "page 1" can use the page number directly; semantic search returns excerpts from the top five passages ranked by Contriever. [Index and page / character-offset mapping](experiment/passages.py)

```mermaid
flowchart TD
    A["Page-by-page text"] --> B["Chunk and index, keeping page numbers and character offsets"]
    Q["Question, schema, page count and text length"] --> M{"Reader picks next step"}
    M -->|Submit| F["JSON answer"]
    M -->|Gather evidence| G{"8 lookups already used?"}
    G -->|Yes| S["Stop, record as unfinished"]
    G -->|No| T["Run the search, read_page or read_offset the model chose"]
    B --> T
    T --> R["Return source excerpt and location"]
    R --> H["Build next input: question, model notes and the most recent lookup results within budget"]
    H --> M
```

Each complete prompt the application sends is capped at 10,000 Unicode characters. After the eighth lookup, the model can still submit an answer based on what it has already seen.

## Divide-and-Conquer

Each map call reads the same question and one text chunk, and records relevant facts, page numbers and conflicts. A supervisor answers from the notes passed to it. The complete prompts of map, intermediate collapse and supervisor calls are all bound by the same 10,000-character budget.

```mermaid
flowchart TD
    A["Page-by-page text"] --> B["Split into chunks by budget, covering the full text, with 150-character overlap between neighbors"]
    B --> M["Map calls read one chunk each in parallel and write evidence notes"]
    Q["Same question and schema"] --> M
    M --> G{"Do the notes plus question and instructions fit the supervisor budget?"}
    G -->|Yes| F["Supervisor reads question and notes, submits JSON answer"]
    G -->|No| C["Group notes by budget, collapse each group in parallel"]
    C --> P{"Did the total length of the collapsed notes shrink?"}
    P -->|Yes| G
    P -->|No| E["Stop, keep intermediate records, record as unfinished"]
```

## Start with one real question

**Question 014** asks for the name of the company that filed a financial report. All three pipelines submitted `THOR INDUSTRIES, INC.`; Full used 1 model call, RAG used 2 and Divide-and-Conquer used 17. Putting the three answers and every step's input and output side by side separates "answered the same" from "how much work it took". [Question and schema](experiment/runs/batch-05/014-10kq-meta-company/manifest.json) · [The three answers](experiment/runs/batch-05/014-10kq-meta-company/results.json) · [Step-by-step record](experiment/runs/batch-05/014-10kq-meta-company/steps.json) · [Grades](experiment/runs/batch-05/014-10kq-meta-company/scores.json)

From the repository root, the whole batch can be recomputed offline with the Python standard library:

```sh
python3 tools/verify.py
```

To actually rerun question 014, first install the Python dependencies, download the pinned Contriever weights and set up a Codex CLI that can call the model. The command below calls the model, saves every step and grades the result. New results go to `work/company-trial-1/014-10kq-meta-company/`. [Environment setup and rerun instructions](REPRODUCE.md)

```sh
.venv/bin/python tools/replay.py experiment/runs/batch-05/cases/014-10kq-meta-company.json --out work/company-trial-1
```

## Tests and results

Batch 5 completed 222 official ExtractBench field questions over 33 PDFs. Each question is answered independently and graded with the original field's metric; lists can receive partial credit. Concrete answers, null submissions and unfinished runs are recorded separately. On the 208 questions where all three methods have a numeric score, the mean scores are Full **0.685**, RAG **0.674** and Divide **0.643**. Ten preselected questions also received an independent review that read the source first and then looked at anonymized answers. [Testing principles, denominators and interim conclusions](FINDINGS.md) · [13 cases scoring higher than Full](experiment/runs/batch-05/higher-than-full.md)

| What you want to do next | Start here |
|---|---|
| Find out why an answer differs | [Full case study of question 221](CASE-221.md): extracting six keywords from a 144-page paper, comparing the three methods step by step. |
| Try another question or document | [Ready-made case configs](experiment/runs/batch-05/cases/) · [PDFs, schemas and reference answers](sources/extract-bench/dataset/) |
| Check sampling, grading or blind review | [Frozen sampling list](experiment/runs/batch-05/design.json) · [Field grading code](experiment/runs/batch-05/grade_batch.py) · [Blind review record](experiment/runs/batch-05/review/peer.md) |
| Look up where methods and data come from | [Local PDFs of the six reference papers and what each is used for](papers/README.md) |

## What else is in the repository

| Path | Contents |
|---|---|
| `archive/proposal-pilot/` | Early pilot from the proposal stage (parsing, BM25 recall, grader checks), superseded by the current experiments |
| `papers/core/` | Paper PDFs are kept locally only, not in git; links are in [papers/README.md](papers/README.md) |
