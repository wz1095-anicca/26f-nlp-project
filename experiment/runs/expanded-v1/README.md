# 三种读法的第二轮核查

本轮检验在同一个模型、同一份 PDF 和同一个 ExtractBench 字段下，观察到的分差能否追溯到具体证据。运行前锁定 6 份 PDF、10 道题，核对 reader 代码指纹与上一轮一致。两份简历均为学术简历，两个成绩表出自同一场赛事，财报按解析文本长度选了最短两份。这是有目的的抽样。五份其他简历在现有解析器里没有文本层，未进入三方法比较。[选题与参数](design.json)

## 首次预测与原始评分

分数是匹配记录数占标准答案记录数的比例。比赛距离按字符串直接匹配。每行链接通向原始评分；同目录的 `results.json` 保存原始答案。LLM judge 与 reader 是同一型号、独立调用。

| 文档 | 原题 | Full-document | RAG | Divide-and-Conquer |
|---|---|---:|---:|---:|
| 简历 1 | [education](cv01-education/scores.json) | 0/3 | 2/3 | 1/3 |
| 简历 2 | [education](cv02-education/scores.json) | 0/3 | 0/3 | 0/3 |
| 简历 1 | [workExperience](cv01-work/scores.json) | 4/18 | 8 次查询用尽 | 4/18 |
| 简历 2 | [workExperience](cv02-work/scores.json) | 0/7 | 0/7 | 0/7 |
| 游泳表 2 | [比赛距离](swim2-distance/scores.json) | 1 | 1 | 1 |
| 游泳表 5 | [比赛距离](swim5-distance/scores.json) | 0 | 0 | 0 |
| 游泳表 2 | [分组成绩](swim2-groups/scores.json) | 2/3 | 2/3 | 2/3 |
| 游泳表 5 | [分组成绩](swim5-groups/scores.json) | 0/4 | 0/4 | 0/4 |
| ADP 财报 | [总资产](adp-assets/scores.json) | 2/2 | 2/2 | 0/2 |
| NIKE 财报 | [总资产](nke-assets/scores.json) | 0/3 | 0/3 | 0/3 |

## 核对分差

- **简历 1 的教育经历。** 三份答案都包含三段学历和相同年份。原始 judge 对年份字符串与数字、院校地名和文本改写的处理有差异。给 Full-document 同一份预测原样重判两次，均为 0/3。原始 judge prompt 列出了 metric 定义，但只给出 education 数组的总体描述。诊断时附上原始 schema 中每个子字段对应的 metric，三份原预测均得 3/3。简历 2 用同一对照，三个结果从均为 0/3 变为 1/3、1/3、3/3。新判法的一次结果也不足以充当最终裁决。[原始 judge 请求](cv01-education/judge/requests/) · [补上 schema 后的重判](diagnostics/education-judge-schema/results.json)
- **简历 1 的工作经历。** RAG 在 8 次查询后请求第 9 次，实验程序停止。诊断保留最初 9 次 reader 调用的输入与输出，单独把查询上限改成 16。模型在第 15 次查询后交卷，给出 32 项，标准答案有 18 项。补跑的 RAG 官方判分为 0/18。此次复核还对原封不动的 Divide-and-Conquer 工作经历答案重新判了分，核对两个 judge 请求逐字节相同，首次 4/18，复判 0/18。Full-document 对照两次均为 4/18。交卷、提取事实和判分的稳定性是三个可分别检查的结果。[对照评分](diagnostics/cv01-work-cap16/scores.json)[首次 RAG 轨迹](cv01-work/rag/trace.json) · [放宽上限后的原始答案](diagnostics/cv01-work-cap16/rag/result.json)
- **ADP 的总资产。** 三条路径均读出 64,096.7 和 54,362.7，均记录为百万。Full-document 和 RAG 返回的单位为 USD。Divide-and-Conquer 的 map 保留了两笔资产和美元符号，并记录表中未显式写出货币代码。Supervisor 输出单位为 `$`。单位按大小写不敏感字符串比较，因此两个完整记录都未匹配。用相同输入再跑两次 supervisor，都返回了 `$`。[关键 map 笔记](adp-assets/divide/calls/map-001.json) · [supervisor 输入](adp-assets/divide/requests/supervisor.json) · [重放](diagnostics/replay/)
- **游泳表。** 表 5 的项目标题是男子 200m 混合泳，50m 出现在分段计时表头。三条路径都输出 200m，参考答案为 50m。表 2 中三路均将一名运动员原表的 DSQ 写作 DQ。复查原 schema 后确认，time 字段明确用 DQ 表示被取消资格，参考答案保留 DSQ，judge 因此扣掉整个年龄组。此前将其称作转录错误的解释已更正。表 5 的分组题中，三个原始 JSON 相同；judge 找齐四个年龄组和 23 名运动员，但对 `records` 等子项的差异使四组都未获得分数。[表 5 原 PDF](../../../sources/extract-bench/dataset/sport/swimming/pdf+gold/ma_2023_sw_M-table5.pdf) · [表 2 原 PDF](../../../sources/extract-bench/dataset/sport/swimming/pdf+gold/ma_2023_sw_M-table2.pdf)
- **NIKE 的总资产。** 三种方法输出相同。第 5 页资产负债表按 2024 年 11 月 30 日、5 月 31 日两列，金额分别为 37,959 和 38,110。三种方法给出的财期标签是 FY2025 Q2 与 FY2024，参考答案包含三个不同财期条目。金额读取与财期归类需要分开核对。[NIKE 原 PDF](../../../sources/extract-bench/dataset/finance/10kq/pdf+gold/nke_10q_fy2025q2.pdf) · [标准答案与评分](nke-assets/scores.json)

## Pipeline 与评分器核查

核对了 106 次初始 reader 调用，含 Full-document 10 次、RAG 35 次、Divide-and-Conquer 61 次。RAG 在 8 道题自主使用语义搜索。检查覆盖全文请求、逐块与 PDF 文本的对应、分块连续覆盖、实际查询与返回片段、片段传入下一轮、非空 map 笔记传递到 supervisor，以及每次实际应用输入受 10,000 字符限制。Full-document 按设计保留完整输入。所有完成调用的指纹与保存的请求一致，事件记录中没有额外工具调用。这批真实输入均未触发多层中间汇总，该分支只有已有离线测试覆盖。[核查代码](audit.py) · [逐题核查结果](audit.json)

财报的原始 schema 用 `$defs` 引用金额、单位等定义。字段评分适配器原先在投影字段时丢掉了这部分，使官方评分器报错。在一个独立的构造样例上复现后，已让适配器传入原始定义，再给财报判卷。这个修复只作用于评分；reader 的四个源码指纹与上一轮一致。
