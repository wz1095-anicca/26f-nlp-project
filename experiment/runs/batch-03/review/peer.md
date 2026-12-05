# Independent blind review of the PDF extractions

All three answers to each of the seven new items preserve the facts in the source. Five items have identical structured answers. F2 changes the order of four EPS entries. F3 uses two ways to express the reporting currency. F1 and F3 revisit the same balance sheet, so the seven items cover six distinct document/field combinations across three PDFs.

I reviewed the designated PDFs and original field definitions and recorded my source readings before opening the corresponding anonymous answers. I compared the submitted fields with the text and page images. The labels A, B and C refer to answers within each item. Method identities, benchmark labels, scores, run logs and the primary reader’s conclusions were outside this reading.

## New items

### S1 · Swimming event category

A, B and C all return `Breaststroke`. All three physical pages identify Event 37 as MEN, 50m, Breaststroke. The schema has its own fields for sex and distance. [Swimming results, PDF pp. 1–3](<../../../../sources/extract-bench/dataset/sport/swimming/pdf+gold/ma_2023_sw_M-table3.pdf>) · [Swimming schema](<../../../../sources/extract-bench/dataset/sport/swimming/swimming-schema.json>)

### S2 · Swimming results by age group

A, B and C give the same complete list. Each physical PDF page covers one age group and its footer reads “Page 1.” The tenth entry is a nonstarter. The schema assigns it rank `NA` and time `DNS`. The header lists standing records for each age group. The only record flags printed alongside a performance are Tony GOODWIN’s `WR-CR`, represented as two entries. All other results have `null` for records. [Swimming results, PDF pp. 1–3](<../../../../sources/extract-bench/dataset/sport/swimming/pdf+gold/ma_2023_sw_M-table3.pdf>)

| PDF page, age group | Rank | Athlete | Country | Birth year | Team | Time |
| --- | --- | --- | --- | --- | --- | --- |
| 1, 95–99 | 1 | Kazuo YASUIKE | JPN | 1928 | OISO MSC | 1:29.46 |
| 2, 90–94 | 1 | Yoichiro ARAI | JPN | 1931 | BIG S SENDAIIZUMI | 1:09.12 |
| 2, 90–94 | 2 | Kiyoshi FUJII | JPN | 1931 | RED SHAKE | 1:16.36 |
| 3, 85–89 | 1 | Tony GOODWIN | AUS | 1937 | Manly Masters Swimming Club | 45.42 |
| 3, 85–89 | 2 | Hirofumi HOSOTANI | JPN | 1935 | UP SIDE | 50.85 |
| 3, 85–89 | 3 | Yoshikatsu OSHIKAWA | JPN | 1934 | RN MIYAZAKI | 55.88 |
| 3, 85–89 | 4 | Shigeru INOUE | JPN | 1936 | HIROSHIMA SEIFU SHINTO | 1:00.78 |
| 3, 85–89 | 5 | Lieh Yung CHI | HKG | 1934 | Sword Fish Club | 1:08.78 |
| 3, 85–89 | 6 | Iuliu Eugen Lehel FOLLERT | ROU | 1938 | Tribeach Brasov | 1:13.97 |
| 3, 85–89 | NA | Kazuo HOSOYAMADA | JPN | 1938 | RE-S AC | DNS |

### F1 · Western Digital total assets

A, B and C agree on both reported consolidated balances. At December 27, 2024 (FY2025 Q2), assets totaled USD 25,456 million. At June 28, 2024 (FY2024 year-end), they totaled USD 24,188 million. All three retain the reported figures and supply a scale of 1,000,000, `company` for segment type, `NA` for segment name and `actual` for metric type. The two dates are balance-sheet snapshots. Note 1 confirms the fiscal calendar. [Western Digital 10-Q, pp. 6 and 12](<../../../../sources/extract-bench/dataset/finance/10kq/pdf+gold/wdc_10q_fy2025q2.pdf>) · [Financial schema](<../../../../sources/extract-bench/dataset/finance/10kq/10kq-schema.json>)

### F2 · Western Digital basic EPS

All three answers give the same four actual consolidated figures, unit `USD` and scale 1. The field and source row identify each figure as net income or loss per common share on a basic basis. The operations statement expressly excludes per-share amounts from its millions scale. Note 13 identifies weighted-average basic common shares as the denominator. A and B follow the printed column order. C groups the entries by fiscal year. Each number remains attached to its period, and the field definition leaves row order open. [Western Digital 10-Q, pp. 7, 12 and 35](<../../../../sources/extract-bench/dataset/finance/10kq/pdf+gold/wdc_10q_fy2025q2.pdf>)

| Reporting period | Period ended | Length | Basic EPS, USD per common share |
| --- | --- | --- | ---: |
| FY2025 Q2 | December 27, 2024 | Three months | 1.68 |
| FY2024 Q2 | December 29, 2023 | Three months | −0.93 |
| FY2025 H1 | December 27, 2024 | Six months | 3.08 |
| FY2024 H1 | December 29, 2023 | Six months | −3.09 |

### F3 · Western Digital total assets, repeated item

A uses `$` for both periods. B and C use `USD`. All three preserve both asset balances, periods, scales and reporting levels listed under F1. The balance sheet prints the symbol, and the filing uses U.S. dollars. `USD` identifies the currency explicitly for a downstream reader. The original schema illustrates currency codes and accepts a string. The symbol and the code are different strings with the same meaning in this filing. [Western Digital 10-Q, pp. 6 and 26](<../../../../sources/extract-bench/dataset/finance/10kq/pdf+gold/wdc_10q_fy2025q2.pdf>) · [Financial schema](<../../../../sources/extract-bench/dataset/finance/10kq/10kq-schema.json>)

### P1 · Survey authors

A, B and C reproduce all eight byline entries in order, with the correct name, printed email and associated institution for each author. The asterisk on Yujuan Ding points to the corresponding-author footnote. [Survey, PDF p. 1, byline and footnote](<../../../../sources/extract-bench/dataset/academic/research/pdf+gold/[fan24] rag survey.pdf>) · [Research schema](<../../../../sources/extract-bench/dataset/academic/research/research-schema.json>)

| Author | Printed email | Affiliation |
| --- | --- | --- |
| Wenqi Fan | `wenqifan03@gmail.com` | The Hong Kong Polytechnic University, HK SAR |
| Yujuan Ding | `dingyujuan385@gmail.com` | The Hong Kong Polytechnic University, HK SAR |
| Liangbo Ning | `BigLemon1123@gmail.com` | The Hong Kong Polytechnic University, HK SAR |
| Shijie Wang | `shijie.wang@connect.polyu.hk` | The Hong Kong Polytechnic University, HK SAR |
| Hengyun Li | `neilhengyun.li@polyu.edu.hk` | The Hong Kong Polytechnic University, HK SAR |
| Dawei Yin | `yindawei@acm.org` | Baidu Inc, China |
| Tat-Seng Chua | `dcscts@nus.edu.sg` | National University of Singapore, Singapore |
| Qing Li | `csqli@comp.polyu.edu.hk` | The Hong Kong Polytechnic University, HK SAR |

### P2 · Survey keywords

A, B and C reproduce the six author-supplied keywords in order. They are **Retrieval-Augmented Generation (RAG)**, **Large Language Model (LLM)**, **Pre-training**, **Fine-tuning**, **In-context Learning** and **Prompting**. The keyword list on page 1 uses the singular “Model” and ends with a sentence period. Omitting that terminal punctuation from the last array element preserves the term. [Survey, PDF p. 1, Keywords](<../../../../sources/extract-bench/dataset/academic/research/pdf+gold/[fan24] rag survey.pdf>)

## Archival calibration

### R1 · ADP total assets

All three answers correctly report the two consolidated, actual balances at a scale of 1,000,000. Assets totaled USD 64,096.7 million on December 31, 2024 (FY2025 Q2), and USD 54,362.7 million on June 30, 2024 (FY2024 year-end). A and C supply `USD`. B transcribes the printed `$`. The financial content agrees, with the same currency representation difference as F3. Page 7 identifies June 30 as the FY2024 year-end. [ADP 10-Q, pp. 5 and 7](<../../../../sources/extract-bench/dataset/finance/10kq/pdf+gold/adp_10q_fy2025q2.pdf>)

### R2 · Handwritten digit recognition authors

A and C give all seven printed names, in order, with their common institution, **AT&T Bell Laboratories**. The byline reads Y. Le Cun, B. Boser, J. S. Denker, D. Henderson, R. E. Howard, W. Hubbard and L. D. Jackel. The following line supplies the institution and its postal location, Holmdel, N. J. 07733. The institution alone identifies the requested affiliation. The source gives initials and the byline supplies no emails. B returns `null` for the field and therefore omits seven source-supported authors. The packet establishes the missing answer and leaves its cause undetermined. [Digit recognition paper, PDF p. 1, printed p. 396](<../../../../sources/extract-bench/dataset/academic/research/pdf+gold/NIPS-1989-handwritten-digit-recognition-with-a-back-propagation-network-Paper.pdf>)
