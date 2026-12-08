# 长文档 extraction · 三条可以直接运行的 pipeline

**研究问题**　同一个模型读长文档时，Full-document、RAG 和 Divide-and-Conquer 的相对得分，怎样随题目要求的答案个数、答案形式和输出长度变化？在不同领域问相似的题，还会看到相似的趋势吗？

一次实验给定一份 PDF 和 ExtractBench schema 里的一个字段，例如“这份财报是哪家公司提交的”。三条 pipeline 共用同一份逐页文本、同一道题、同一个输出 schema 和同一型号的 reader（`gpt-6.2-sol`，low）。每次调用都从新上下文开始。三条路径分别决定本次调用能看到哪些原文或中间笔记。参考答案只进入评分阶段。[单题入口](tools/replay.py) · [三条 pipeline 的实现](experiment/reading.py)

## Hint variant handoff

[英文论文提纲](docs/paper-outline.md)从 222 道 ExtractBench 原题的比较出发，讨论同一份 PDF 被问几次怎样改变 reader 成本，再用财报字段检验一段短提示能否改善答案覆盖。[实验与结果索引](experiment/runs/hint-followup/README.md) · [23 道留出题](experiment/runs/hint-variant/README.md)

在一份干净的 `feature/hint-variant` checkout 根目录解压配套的 `hint-variant-data-handoff.zip`。ZIP 内的 `hint-variant-handoff-manifest.json` 记录对应的完整 commit 和各文件的 SHA-256。早期 222 题的记录随 Git 分发，后续实验的逐题输入、原始回答、评分和参考记录随 ZIP 分发。只复算下列表格时，Python 环境安装 `tiktoken==0.14.0` 即可，ZIP 提供该实验使用的词表。

```sh
unzip -n /path/to/hint-variant-data-handoff.zip
export TIKTOKEN_CACHE_DIR="$PWD/experiment/runs/hint-followup/costs/tokenizer-cache"
python experiment/runs/hint-followup/costs/reuse_sensitivity.py
python experiment/runs/hint-followup/costs/estimate.py
python experiment/runs/hint-variant/summarize.py
python experiment/runs/hint-variant/completion_analysis.py
python experiment/runs/hint-followup/full-factorial/analyze.py
python experiment/runs/hint-followup/native-issuer-rag/score.py
```

这些命令读取已有记录。第一条 Python 命令输出 121 道两边都满分的题在三种复用条件下的成本比较，以及将未交卷计零后的 221 题均分。其余脚本分别复算 reader 费用、提示实验、Full 对照和三个新增发行人的参考记录覆盖率。重新调用模型的环境见 [REPRODUCE.md](REPRODUCE.md)。

## Full-document

整个文档一次送给模型。这里的“全文”是从 PDF 提取的逐页文本，包含页码。五份扫描版简历使用随包提供的同一套 OCR 文本。

```mermaid
flowchart LR
    A["全部页文本"] --> C["Reader 一次读取"]
    B["题目与输出 schema"] --> C
    C --> D["提交 JSON 答案"]
```

## RAG

文档先独立建索引。答题时模型先看到题目、输出 schema、页数和文本长度，自行决定查什么、从哪里读、何时提交。查“第 1 页”可以直接用页码，语义搜索则由 Contriever 返回排名前五的片段摘录。[索引及页码、字符偏移映射](experiment/passages.py)

```mermaid
flowchart TD
    A["逐页文本"] --> B["分块建索引，保留页码和字符偏移"]
    Q["题目、schema、页数和文本长度"] --> M{"Reader 选择下一步"}
    M -->|提交| F["JSON 答案"]
    M -->|取证| G{"已执行 8 次查询？"}
    G -->|是| S["停止，记录未交卷"]
    G -->|否| T["执行模型选的 search、read_page 或 read_offset"]
    B --> T
    T --> R["返回原文摘录和位置"]
    R --> H["组装下一次输入：题目、模型笔记和预算内的最近查询结果"]
    H --> M
```

每次应用传入的完整 prompt 上限是 10,000 个 Unicode 字符。完成第八次查询后，模型仍可依据已看到的材料交卷。

## Divide-and-Conquer

每个 map 读取同一道题和一个文本块，记下相关事实、页码和冲突。supervisor 根据传到它手里的笔记答题。map、中间压缩和 supervisor 的完整 prompt 都受同一个 10,000 字符预算约束。

```mermaid
flowchart TD
    A["逐页文本"] --> B["按预算切块，覆盖全文，相邻块重叠 150 字符"]
    B --> M["各 map 并行读取一块，写证据笔记"]
    Q["同一道题与 schema"] --> M
    M --> G{"笔记加上题目和指令，能放进 supervisor 的预算吗？"}
    G -->|能| F["Supervisor 读题目和笔记，提交 JSON 答案"]
    G -->|不能| C["按预算给笔记分组，各组并行压缩"]
    C --> P{"压缩后的笔记总长度变短了吗？"}
    P -->|是| G
    P -->|否| E["停止，保留中间记录，记为未交卷"]
```

## 从一道真题开始

**第 014 题**问一份财报的申报公司名称。三条 pipeline 都提交了 `THOR INDUSTRIES, INC.`，Full 用了 1 次模型调用，RAG 用了 2 次，Divide-and-Conquer 用了 17 次。把三份答案和每一步的输入输出并排看，就能区分“答得相同”和“用了多少功夫”。[题目与 schema](experiment/runs/batch-05/014-10kq-meta-company/manifest.json) · [三份答案](experiment/runs/batch-05/014-10kq-meta-company/results.json) · [逐步记录](experiment/runs/batch-05/014-10kq-meta-company/steps.json) · [评分](experiment/runs/batch-05/014-10kq-meta-company/scores.json)

在文件夹根目录可直接用 Python 标准库离线复算整批结果：

```sh
python3 tools/verify.py
```

要实际重跑第 014 题，先安装 Python 依赖、下载固定版本的 Contriever 权重，并准备能调用该模型的 Codex CLI。以下命令会调用模型、保存各步记录并评分。新结果写入 `work/company-trial-1/014-10kq-meta-company/`。[环境设置与重跑说明](REPRODUCE.md)

```sh
.venv/bin/python tools/replay.py experiment/runs/batch-05/cases/014-10kq-meta-company.json --out work/company-trial-1
```

## 测试与结果

第五批在 33 份 PDF 上完成 222 道 ExtractBench 官方字段题。每题独立作答，按原字段的 metric 评分，列表可有部分得分；分别记录具体答案、交 null 和未交卷。208 道题三种方法都有数值评分，同题平均分为 Full **0.685**、RAG **0.674**、Divide **0.643**。另有 10 道预选题做了先读原文、再看匿名答案的独立复核。[测试原则、分母与阶段结论](FINDINGS.md) · [13 道得分高于 Full 的案例](experiment/runs/batch-05/higher-than-full.md)

| 接下来想做什么 | 从这里开始 |
|---|---|
| 查一个答案为什么不同 | [第 221 题完整案例](CASE-221.md)，从 144 页论文中抽取六个关键词，逐步对照三种方法。 |
| 换一道原题或一份文档 | [现成的 case 配置](experiment/runs/batch-05/cases/) · [PDF、schema 和参考答案](sources/extract-bench/dataset/) |
| 核查抽样、评分或盲审 | [冻结的抽样清单](experiment/runs/batch-05/design.json) · [字段评分代码](experiment/runs/batch-05/grade_batch.py) · [盲审记录](experiment/runs/batch-05/review/peer.md) |
| 查方法和数据的出处 | [六篇参考论文的本地 PDF 和各自用途](papers/README.md) |

## 当前进度与下一步（2026-12-05）

范围以 [调整稿](docs/NLP_Project_Scope_Adjustment.md) 为准：保留三种方法，只分析三个字段维度（答案个数、答案形式、输出长度），跨领域只比较趋势，额外实验最多一个。较早的完整方案见 [题型而非领域](docs/方向调整说明%20-%20题型而非领域.md)。

| 阶段 | 状态 |
|---|---|
| A–E 模型、三条 pipeline、开发批次、正式运行 | 已完成：第五批 222 道题，可用 `tools/verify.py` 离线复算 |
| F 分析 | 部分完成，待办见下 |
| G 报告 | 未开始；正文由组员自己写 |

F 阶段待办：

1. **三维度标签表。** 答案形式细分为数字、日期、名字或标识符、自由文本，`string` 字段按字段人工确认一次；输出长度用固定 tokenizer 统计 gold token 数，并记录短、中、长切分规则；嵌套子字段保留父列表信息。
2. **分组结果。** 每个维度单独出表，同时给出字段数和文档数，并补充按文档平均的结果（财报占 124/222，避免主导汇总）；跨领域只比较共同题型的趋势。
3. **30–50 条判分抽查。** 覆盖三种方法、多个领域、单值和列表、判对和判错。已知同一 judge 请求会给出不同分数，发现系统性问题要先修正再重算。
4. **错误归因。** 从 [13 道高于 Full 的题](experiment/runs/batch-05/higher-than-full.md) 和 [15 道 supervisor 交 null 的题](experiment/runs/batch-05/observations.json) 中选 6–10 个案例，按检索遗漏、错值或漏项、合并丢失、格式、截断、gold 或评分问题、不确定归类。
5. **可选变体。** 有序列表字段（如论文 citations、authors）分别要求前 1 条、前 5 条、全部。

报告中需要写明的实现细节：

- 每次只问一个字段，不是一次填整张 schema。
- RAG 是由模型自选 search、read_page、read_offset 的工具式检索，上限 8 次查询，不是固定 top-k。
- Divide-and-Conquer 由 LLM 压缩笔记、supervisor 作答，不是规则合并。
- 第五批按“文档 × 字段”去重抽样，部分 PDF 在开发批次中出现过。
- 部分证据（如横幅上的赛事名）在解析文本中丢失，相关题先查解析阶段。

## 仓库里还有什么

| 路径 | 内容 |
|---|---|
| `docs/` | 方向说明、调整稿；`docs/proposal/` 是已提交的 proposal 和课程项目要求 |
| `archive/proposal-pilot/` | 写 proposal 时的早期 pilot（解析、BM25 召回、评分器校验），已被现有实验取代 |
| `papers/core/` | 论文 PDF 只保存在本地，不进 git；链接见 [papers/README.md](papers/README.md) |
