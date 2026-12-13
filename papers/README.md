# Research this PoC builds on

The PDFs of the six papers below are kept locally in `core/` for offline reading; they are not tracked in git.

| Paper | Use in this project |
|---|---|
| [ExtractBench · Contextual AI](core/01-ContextualAI-ExtractBench.pdf) | Provides the original PDFs, schemas, reference answers and per-field metrics used in this batch. The standard task fills the whole schema; this PoC fills one field at a time, independently. [Accompanying data and evaluator](../sources/extract-bench/) |
| [Thomas & Vince · Schema-Driven Extraction](core/02-Thomas-Vince-Schema-Driven-Extraction.pdf) | The ranking of methods changes between contracts and claims documents. It prompted us to ask how much of that difference the question's requirements can explain. |
| [LaRA](core/03-LaRA.pdf) | Compares RAG and long-context across document and question types; used to delimit the prior work on this project's "what happens with another type of question". |
| [LLM×MapReduce](core/04-LLMxMapReduce.pdf) | Reference for chunking and merging local evidence. This PoC implements free-text map notes, budget-bound recursive collapse and a final supervisor answer. The original paper additionally uses a structured intermediate representation and confidence handling. |
| [Self-Route](core/05-Self-Route.pdf) | Compares retrieval, long-context and selective fallback. We borrow its same-model comparison and keep separate RAG and Full arms so the gap can be measured. |
| [PDFTriage](core/11-PDFTriage.pdf) | Inspired the position-based interface for accessing a PDF. In this PoC's RAG, the model can choose a semantic query, a page number or a character offset, all over the same page text. |

On cost, we also draw on Pre-Meta's comparison of vanilla RAG and full-text input for metadata extraction from scientific papers. Its task, models and cost data are independent of the 222 questions here. Only the publisher page is linked. [Pre-Meta](https://academic.oup.com/bioinformatics/article/41/10/btaf519/8257680)
