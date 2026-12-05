# 第五批逐题观察

本页保留可以从原始记录核对的观察。每次运行保留首次答题结果，若以后复现则另记试次。

## 两张游泳成绩表都漏掉了同一个横幅

001 和 004 问的是比赛名称。独立 reviewer 在两份 PDF 第 1 页的横幅都读到了完整赛事名称。三种方法在两道题上全部交了 `null`。两份解析文本都有选手和成绩，但整份文本都搜不到 “WORLD AQUATICS”。001 第 4 页出现 “KYUSHU UNIVERSITY MASTERS”，是队名。原 schema 中作为例子给出的赛事名碰巧等于 gold，单靠示例无法判断它是不是这次赛事。这两例说明，即使 PDF 有大量可提取文字，读者共同依赖的文本仍可能漏掉要答的内容。

[001 输入和输出](001-swimming-championship/) · [004 输入和输出](004-swimming-championship/) · [独立原文笔记](review/source-first.md)

## 一道只需要一个数字的 RAG 题用尽了查询次数

015 问 3M 信贷协议的承诺总额。Full-document 和 Divide-and-Conquer 都交了 1,250,000,000，与原字段 gold 一致。RAG 做了五次语义搜索和三次指定页读取，读的是第 10、9、3 页，接着请求第九次查询，未交卷。解析文本第 1 和第 101 页直接出现 1,250,000,000；八次返回材料中均未找到该数字的完整写法或 “1.25 billion”。这题只需要一个数字，检索仍有成本。其他间接线索能否推出金额有待核对。

[RAG 查询和每次返回](015-credit_agreement-terms-loan_commitment-amount/rag/trace.json) · [三份结果](015-credit_agreement-terms-loan_commitment-amount/results.json)

## 3M 协议的八次查询与向量排名

原字段问所有 facilities 合计可借的本金。第 1 页在协议标题附近列出金额，并在摘要说给 3M 提供一笔 364 天的 12.5 亿美元 credit facility。第 101 页是各家银行承诺金额清单，末行列出总计。金额落在两个不同的 chunk。每次语义检索在 90 个块中取前五。下表数字为事后对原查询的重复排名，五次都核对了当时保存的前五个 chunk ID。

| 轮次 | 实际动作或 query | 首页块排名 | 银行清单块排名 |
|---:|---|---:|---:|
| 1 | `search(aggregate principal amount of the Facilities total commitments made available term loan revolving facility)` | 47 | 37 |
| 2 | `search("Aggregate Commitment Amount" means)` | 88 | 66 |
| 3 | `read_page(10)` | — | — |
| 4 | `read_page(9)` | — | — |
| 5 | `search(Schedule 1.1 Commitments Bank Total Aggregate Commitment Amount)` | 65 | 35 |
| 6 | `search("SCHEDULE I" "COMMITMENTS" "TOTAL")` | 63 | 51 |
| 7 | `read_page(3)` | — | — |
| 8 | `search(Schedule I commitments total aggregate principal amount revolving credit facility)` | 41 | 30 |

第九次请求重复第 6 轮的 query；记录了请求，没有执行。事后用同一索引做两次离线对照，未调用 reader 或更改首次预测。两句问法都在读过原文后选定。

- How much can 3M borrow under this credit agreement? → 首页块第 3，银行清单块第 42。
- What is the size of 3M's 364-day credit facility? → 首页块第 2，银行清单块第 19。

再去掉题里原本没有的名字作对照。原样搜索 schema 描述，首页块第 57、表尾块第 51；问 “How much can the borrower borrow under this credit agreement?” 分别第 34、第 67。reader 的初始输入没有 3M，公司名在第一次返回材料里就已出现。这几个对照提示可以研究 reader 是否利用已取回的实体名改写下一次 query。

**后续候选对照**：固定八次查询总预算。对照版第一轮由模型自由决定；候选版用 schema 的原始问题描述进行一次检索，让模型看到前五个 chunk，再自主决定交卷、改写查询或直接读页。首次检索计入八次预算。应记录被救回的题、仍未找到证据的题和原本可直接读页却多耗一次的题。此项尚未进行正式比较。

[冻结的原始轨迹](015-credit_agreement-terms-loan_commitment-amount/rag/trace.json) · [事后重算的全部排名](3m-diagnostic.json)

## 笔记里有数字，仍可能缺少适用条件

005 问 Cisco 回购并注销的股票数量。一份进入 supervisor 的笔记明确给出季度回购计划买入 2,100 万股，并指出这段原文没有确认全部已注销。Full-document 和 RAG 给了多个期间的数值；supervisor 交了 `null`。Gold 的四个期间都没有填写数值。记录这个例子是为了给后续复查留下一个区分：原文里有一个数字，与该数字能否回答这个口径的问题，需要分别核对。

[实际交给 supervisor 的材料](005-10kq-cash_flow_statement-shares_repurchased/divide/requests/supervisor.json) · [首次输出](005-10kq-cash_flow_statement-shares_repurchased/results.json)

## 一篇综述的引用清单让两条 pipeline 都耗尽了预算

038 问 Fan 等人 RAG 综述里的 citations。RAG 八次查证后仍想查询。Divide-and-Conquer 在 10,000 字符的单次输入预算内反复压缩笔记；第 12 轮之后，笔记合起来已没有变短，程序按既定规则停止，最终 supervisor 调用没有发生。这个案例应和“supervisor 收到材料后交 null”分别计数。两类结束状态都保留首次预测。

[RAG 查证](038-research-citations/rag/trace.json) · [分块与中间压缩](038-research-citations/divide/trace.json) · [运行状态](038-research-citations/results.json)

## 只问题页数时，RAG 可以零查询交卷

192 问一篇综述有多少页。RAG 的通用起始上下文写着 “PDF pages: 35”，它零查询答对 35；全文同样答对。Divide-and-Conquer 的最后一个 map 只确认“至少 35 页”，并把证据不足以确认这是最后一页的保留意见交给了 supervisor，后者交 null。这个案例说明了两点。若第一步强制检索原题，这道题会多花一次查询。三种方法得到的文档级 metadata 也会影响题目是否直接可答，属于接口差异，尚不能据此判断模型的推理能力。

[RAG 的初始输入](192-research-number_of_pages/rag/requests/read-00.json) · [最终交给 supervisor 的笔记](192-research-number_of_pages/divide/requests/supervisor.json) · [独立原文核对](review/source-first.md)

## 三种方法同得零分，独立 reviewer 却支持它们的答案

181 问 RAG 综述的 venue。三种方法分别给出 KDD 2024 的简称或全称，原字段 gold 是 arXiv，三个答案都得 0。独立 reviewer 在只看原文和 schema 时，读到第 1 页脚注将论文明确标作 KDD 2024 综述的长版，第 15 页有同题同作者的会议条目；PDF 同时确实是 arXiv 的长版。需要先界定是在问论文的正式发表 venue，还是所给版本的发布平台。这个例子无法凭评分确认三种方法同时读错。

[原字段评分](181-research-venue/scores.json) · [独立原文笔记](review/source-first.md) · [匿名复核](review/peer.md)

## 六个关键词也会让合并停滞

221 的原题只要一篇 144 页综述的关键词。Full-document 和 RAG 的六个词与 gold 一致，两者分别用 1 次和 3 次模型调用。Divide-and-Conquer 在 93 次 map 后，又用了 47 次中间压缩调用，11 轮后笔记不再缩短，未到达最终 supervisor。它和 038 的共同点是中间笔记无法压到预算内，所需的最终答案长度却截然不同。

[关键词题的首次结果](221-research-keywords/results.json) · [压缩过程](221-research-keywords/divide/trace.json)
