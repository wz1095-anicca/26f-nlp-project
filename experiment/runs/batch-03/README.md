# 第三批：三种读法答出的是不是同一个事实

本批用了三份 PDF、六道事先选定的 ExtractBench 原题。每份两题，以同一模型和上一批的代码运行 Full-document、RAG、Divide-and-Conquer。另用总资产题做了一次通用单位指令对照。两道历史题单独用于校验复核方法。[选题与配置](design.json)

## 首轮结果

| 题目 | Full-document | RAG | Divide-and-Conquer | 对照原 PDF 后的判定 |
|---|---:|---:|---:|---|
| [游泳项目的泳姿](swim-category/scores.json) | 1/1 | 1/1 | 1/1 | 三者均答 Breaststroke，匹配项目标题。 |
| [游泳分组成绩](swim-groups/scores.json) | 0/3 | 0/3 | 0/3 | 三者相同。三个年龄组共十条记录，含一位未出赛者。PDF 第 3 页的 45.42 秒旁标有 WR-CR，三者都保留了这两项。标准答案所有选手都省略了 records，judge 为此扣掉三个组。原 schema 允许无纪录时填 null。 |
| [Fan 等人论文作者记录](fan-authors/scores.json) | 7/8 | 7/8 | 7/8 | 三者均给出八人的姓名、邮件和机构。首页 Dawei Yin 名下印着 Baidu Inc, China。标准答案将他列为香港理工大学。 |
| [同一论文的关键词](fan-keywords/scores.json) | 6/6 | 6/6 | 6/6 | 三者相同，与首页 KEYWORDS 明列的六项一致。 |
| [Western Digital 总资产](wdc-assets/scores.json) | 2/2 | 2/2 | 2/2 | 三者相同。第 6 页两期金额为 25,456 和 24,188，单位为百万美元。 |
| [Western Digital 基本每股收益](wdc-eps/scores.json) | 4/4 | 4/4 | 4/4 | 第 7、35 页均列出两年对应季度和上半年的四个值。三者的数值、正负号、财期和单位相同。一个答案按财年排列，其余两个按报表列顺序排列。 |

上表为原始 benchmark metric，用原 ExtractBench 逻辑与独立 headless Codex judge 运行。六道题的 18 个答案中，每题的三路事实都一致并得到 PDF 支持。五题的结构化值直接相等，每股收益一题的数组顺序不同。三份文档中，作者与关键词都在同一篇论文的首页，财务指标也有明确的表。样本适合检验一致性，无法代表全文分散取证场景。[财报](../../../sources/extract-bench/dataset/finance/10kq/pdf+gold/wdc_10q_fy2025q2.pdf) · [作者与关键词原文](<../../../sources/extract-bench/dataset/academic/research/pdf+gold/[fan24] rag survey.pdf>) · [游泳原表](../../../sources/extract-bench/dataset/sport/swimming/pdf+gold/ma_2023_sw_M-table3.pdf)

## 独立复核

每题分别随机打乱方法顺序，评审只看到 A、B、C、原题 schema 和 PDF。主评与独立 GPT-6.2 Astra 在各自的上下文中判断事实是否相同、答案能否由原文支持，以及差异是否仅涉及表示方式。独立评审没有继承聊天历史。判定冻结后才与标准答案、官方分数及方法身份对照。复核者均为 AI。两个评审对六道新题、一个单位对照和两道历史校验的定性判断一致。[匿名答卷](review/packets.json) · [主评记录](review/primary.json) · [独立复核](review/peer.md)

历史校验覆盖两种不同的分歧。ADP 总资产中的 `$` 和 `USD` 在这份美国公司的报表中指向同一货币；数据脱离报表后，USD 更明确。单独从符号无法推出币种。旧手写识别论文的首页明确列出七位作者和共同机构，两路答齐，一路交 null，两位评审均判为实际漏答。[校验答卷](review/calibration.json)

## 单位指令对照

三种方法同时收到相同的通用指令：保留原文单位、数量级和专业术语；schema 明确要求规范格式且原文能确定含义时，使用该格式；避免仅凭歧义符号推断币种。问题、PDF、schema、模型和单次输入预算与初次总资产题相同。每组独立运行一次。额外指令会占用输入预算，因此可能改变分块边界和模型的搜索选择。[对照入口](run_variant.py) · [完整指令](cases/wdc-assets-rule.json)

首次三者都输出 USD。加指令后，Full-document 和 RAG 仍用 USD，Divide-and-Conquer 输出 `$`。关键 map 笔记从“USD millions”变成“表中写了美元符号，片段未明确写出货币代码”。两笔金额、财期和数量级都保持一致。三份答案均通过 JSON Schema 结构检查，原 judge 给 Divide-and-Conquer 判 0/2。该次 RAG 的查询次数也从 2 增至 6。[首次 map](wdc-assets/divide/calls/map-001.json) · [加指令后的 map](wdc-assets-rule/divide/calls/map-001.json) · [对照评分](wdc-assets-rule/scores.json)

对历史 ADP 案例另固定所有 map 笔记，仅在 supervisor 处增加同一句指令，独立重复两次。两次都保留了原来的 `$`。这覆盖了此前发生差异的那一例；对照未发现这句指令能稳定产生 ISO 代码。默认 pipeline 保留初始配置。[固定笔记的两次重放](adp-supervisor-only/answers.json)

## 交付检查与后续批次

初始六题共 111 次 reader 调用；总资产指令对照另有 36 次。逐次核对实际请求指纹、检索片段、页码、全文覆盖和预算。初始与对照共 21 份预测全部返回且通过原题投影后的 JSON Schema 结构检查。[逐题核查](audit.json) · [结构检查](schema-check.json)

下一批优先选答案必须跨页汇集的完整清单，在同一 PDF 上配一道能从单页答完的题。事先写清清单的收录范围、顺序和单位约定；冻结三种答案后继续匿名核对。若出现漏项，沿原 PDF、检索返回、map 笔记、supervisor 最终输入逐项定位。再下一批用另一领域的新文档复验已定位的差异，继续分别报告来源事实、schema 合规性和原始 benchmark 分数。
