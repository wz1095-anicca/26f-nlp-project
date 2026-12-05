# 阶段结论与下一轮实验

**对这批放得进模型窗口的文本，Full-document 是最合适的起始 baseline。** 在同一组 208 道可评分题上，它的均分最高，且每题只用一次 reader call。仍有 13 道题由另外至少一种方法取得更高字段分，值得逐个检查它们多保留了什么信息。[逐题对照](experiment/runs/batch-05/higher-than-full.md)

| Pipeline | 具体答案（含空列表） | 提交 null | 未交卷 | 有数值评分 | 同一组 208 题均分 | 222 题 reader calls |
|---|---:|---:|---:|---:|---:|---:|
| Full-document | 192 | 30 | 0 | 221 | 0.685 | 222 |
| RAG | 182 | 28 | 12 | 209 | 0.674 | 777 |
| Divide-and-Conquer | 178 | 42 | 2 | 219 | 0.643 | 6,128 |

12 次 RAG 未交卷都发生在模型用完 8 次工具查询后又要求继续查。2 次 Divide-and-Conquer 未交卷都是中间压缩无法继续缩短。另有 1 道题缺少官方参考字段。主表的覆盖列保留这些差别，同题均分只比较三种方法都实际得到数值分的题。[各领域结果](experiment/runs/batch-05/results.md) · [机器可读汇总](experiment/runs/batch-05/summary.json)

### 这些题怎么选出来的

前四批用于校准 reader、评分与日志，去重后覆盖 21 道官方字段题和 6 道自拟图注诊断题。第五批从 35 份 PDF 可组合的 691 个“文档 × 官方字段”中扣除已测的 21 道原题，从剩余 670 道里按五种 schema 的题量比例和固定种子抽取 223 道。第 217 题在合并阶段中止，其部分记录单独保留。主表中的 222 道包括财报 127 道、信贷协议 43 道、简历 29 道、学术论文 18 道、游泳成绩 5 道。整个 PoC 共完成 243 道官方题和 6 道自拟诊断题。[前期诊断案例](experiment/runs/batch-04/README.md) · [抽样清单](experiment/runs/batch-05/design.json) · [结案记录](experiment/runs/batch-05/closure.json)

### Evaluation

1. 从 ExtractBench 原 schema 取一道字段题，例如提交论文的 keywords 列表。每个 pipeline 都先独立作答。原 benchmark 一次填整套 schema，这次每次只问其中一个字段。
2. 评分阶段才读取该字段的参考答案（gold）。沿用字段指定的 ExtractBench metric 和评分规则。需要语义判断的规则通过一次独立的同型号 headless judge 调用打分，相同评分请求按指纹复用结果。null 属于提交答案，按原字段规则评分。未交卷单列。[评分实现](experiment/runs/batch-05/grade_batch.py) · [原版 evaluator](sources/extract-bench/src/extract_bench/evaluation/)
3. 预先按五种 schema 各选两道。独立 AI reviewer 先读原 PDF 与 schema 写下依据，再看每题单独打乱的 A/B/C 答案。十道共 29 份答卷。九道三份都交卷的题里，六道在语义上等价，三道存在实质差异。剩下一题只有两份答卷。两份游泳成绩表的回答都一致地漏掉了同一信息，可见“一致”和“正确”是两个问题。[先读原文的判断](experiment/runs/batch-05/review/source-first.md) · [盲审记录](experiment/runs/batch-05/review/peer.md)

### 哪些差异值得继续追

- **对长清单，三者差距可能变大。** 按参考答案里有几项分组。2–5 项组有 95 道，其中 94 道可同题评分，均分为 0.711 / 0.704 / 0.704（Full / RAG / Divide）。6 项以上组有 19 道，14 道可同题评分，均分为 0.804 / 0.539 / 0.677。长清单组样本少，而且更换字段时，证据的分布、领域和 metric 也可能一起变。下一步宜在同一 PDF、同类字段上配对改变所要的答案个数，然后到另一个领域复测。[分组结果](experiment/runs/batch-05/summary.json)
- **RAG 或 Divide 得分更高的案例值得回到原文。** 分别在与 Full 都可评分的题中比较，RAG 胜 9/209，Divide 胜 7/219，重叠 3 道。两道 arXiv ID 题中 RAG 保留了与 gold 一致的版本后缀。另一些得分变化涉及日期口径或 judge 对额外属性的处理。在扩大样本前，可让 reviewer 对这 13 题先判原文支持情况，再归纳为取证、答案口径或评分差异。[13 题及答案](experiment/runs/batch-05/higher-than-full.md)
- **调用次数能解释某些代价。** 单个数字也可能很难找。3M 题中 Full 和 Divide 都交了 12.5 亿美元，RAG 八次返回的片段里都没有完整金额。另一方面，Divide 有 94 道需要至少一轮中间压缩，有 15 道最后交 null、同时至少另一路交了具体答案。需要对照 supervisor 实际收到的笔记才能判断证据在哪一步消失。[3M 的八次查询](experiment/runs/batch-05/case-notes.md) · [15 道待核对案例的索引](experiment/runs/batch-05/observations.json)
- **成本假设留给新实验。** CLI 记录的累计输入约为 14.90M / 17.99M / 145.88M tokens，含缓存和运行时开销。这个 PoC 没有测实付价格、各方法独占运行时的延迟，或较小模型的能力。要考察省钱，可固定这批题、并发度和质量门槛，分别记录模型、计费输入与输出、缓存和端到端延迟。[用量记录](experiment/runs/batch-05/closure.json)

**Parking lot · 输入边界。** 第 001、004 题的赛事名在 PDF 横幅上可见，在三条方法共用的解析文本中消失。团队要决定正式研究的输入是经过核验的逐页文本，还是 PDF 本身。若选择文本，应事先标记共同输入中缺失证据的题，再分别报告覆盖率与 reader 表现。本批保留原记录和原评分。[两张成绩表与逐步记录](experiment/runs/batch-05/case-notes.md)
