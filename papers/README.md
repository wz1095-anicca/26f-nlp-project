# 这个 PoC 用到了哪些研究

下面六篇的 PDF 都在本文件夹，能离线打开。

| 论文 | 在本项目中的用途 |
|---|---|
| [ExtractBench · Contextual AI](core/01-ContextualAI-ExtractBench.pdf) | 提供本批用的原始 PDF、schema、参考答案和原字段 metric。标准任务要求填整张 schema，本 PoC 每次独立填写其中一项。[配套数据与 evaluator](../sources/extract-bench/) |
| [Thomas & Vince · Schema-Driven Extraction](core/02-Thomas-Vince-Schema-Driven-Extraction.pdf) | 合同和理赔文档上不同方法的排名会变。它启发了我们问，题目的要求能解释多少这种差异。 |
| [LaRA](core/03-LaRA.pdf) | 比较 RAG 与 long-context 在不同文档和问题类型上的表现，用于界定本项目“换一类题会怎样”的已有工作。 |
| [LLM×MapReduce](core/04-LLMxMapReduce.pdf) | 分块并合并局部证据的参考。本 PoC 实现自由文本 map 笔记、按预算递归压缩、最终 supervisor 作答。原论文另有结构化中间表示和置信度处理。 |
| [Self-Route](core/05-Self-Route.pdf) | 比较 retrieval、long-context 和选择性回退。我们借用了同模型对照的思路，保留独立的 RAG 和 Full 两组，以便衡量差距。 |
| [PDFTriage](core/11-PDFTriage.pdf) | 启发按位置访问 PDF 的接口。本 PoC 的 RAG 可由模型选语义查询、页码或字符偏移，使用同一份页文本。 |

成本方向另参考 Pre-Meta 在科学论文 metadata extraction 中对 Vanilla RAG 与全文输入的比较。它的任务、模型和费用数据独立于这次的 222 道题。本目录提供出版页链接。[Pre-Meta](https://academic.oup.com/bioinformatics/article/41/10/btaf519/8257680)
