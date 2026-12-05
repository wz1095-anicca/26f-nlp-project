# 看一道真题 · 从 144 页的综述中抽取 keywords

**题目**　论文是 *A Survey of Large Language Models*。从 ExtractBench 的 research schema 取出 keywords 项，要求交一个字符串列表。论文第 1 页印着六个 index terms。三条 pipeline 看到的字段描述相同。[原始 PDF](<sources/extract-bench/dataset/academic/research/pdf+gold/[zhao25] a survey of LLMs.pdf>) · [作答时实际收到的 schema](experiment/runs/batch-05/221-research-keywords/manifest.json)

| Reader | 这次如何答题 | 交卷结果 |
|---|---|---|
| Full-document | 同时读取 144 页的解析文本和字段描述，1 次调用。 | 交出 6 项，得 1。 |
| RAG | 第一次要求搜索 keywords 等词。随后主动读第 1 页，最后提交。合计 2 次查询、3 次模型调用。 | 与 Full 提交的 6 项完全相同，得 1。 |
| Divide-and-Conquer | 全文覆盖产生 93 份 map 调用，接着用了 47 次中间压缩。一轮压缩后笔记长度没有下降，触发停止条件。 | 140 次调用，未进入最后的 supervisor 作答，未交卷。 |

六项依次是 **Large Language Models、Emergent Abilities、Adaptation Tuning、Utilization、Alignment、Capacity Evaluation**。一个输出只有六项的问题，仍能让需要遍历全文的 pipeline 做很多次中间调用。这题展示了一条具体的失败路径。[三份结果](experiment/runs/batch-05/221-research-keywords/results.json) · [gold 和分数](experiment/runs/batch-05/221-research-keywords/scores.json)

**跟一次实际调用**　先看 RAG 搜索后的输入，再打开它在这一步给应用的回答，可以看到模型自己选了 read_page 和页码 1。下一步的输入记录里才有第 1 页返回的内容。[搜索后的输入](experiment/runs/batch-05/221-research-keywords/rag/requests/read-01.json) · [模型的动作](experiment/runs/batch-05/221-research-keywords/rag/calls/read-01.json) · [读页后的输入](experiment/runs/batch-05/221-research-keywords/rag/requests/read-02.json)

**跟一次分块合并**　steps.json 的 divide → calls 中，每个 collapse 节点的 sources 指向它实际接收的上游笔记；input 与 output 指向该步完整 prompt 和返回值。可以从第一组一路查到停止的那轮。[第一次压缩的输入](experiment/runs/batch-05/221-research-keywords/divide/requests/collapse-01-000.json) · [输出](experiment/runs/batch-05/221-research-keywords/divide/calls/collapse-01-000.json) · [全部步骤](experiment/runs/batch-05/221-research-keywords/steps.json)
