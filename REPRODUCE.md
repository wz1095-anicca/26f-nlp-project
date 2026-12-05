# 验证记录与重跑一题

以下命令从交接文件夹的根目录执行。已有的答案与评分可以直接打开。查看记录、复算数字均可离线进行。

## 离线复算主表

```sh
python3 tools/verify.py
```

只需 Python 标准库。脚本从逐题 results.json 和 scores.json 重算同题均分、每种方法的数值评分覆盖、全部 reader 调用数、严格高于 Full 的题数。它还检查实际使用的四个 reader 源文件和 PDF 的哈希，每个已完成 reader call 的 prompt 指纹、step 输入输出文件，以及每个被引用的 judge call 是否存在。预期摘要是 223 道预选、222 道完成、33 份 PDF、208 道可同题评分。reader 调用依次为 222、777、6,128。

## 搭建一套新的运行环境

实验在 macOS 和 Python 3.12 上运行，runner 用到 POSIX 文件锁。项目附带 ExtractBench 源码和数据，固定在 commit `ca817638852a23bb17ca9aaeb82ccdd29e9af9ca`。先安装 reader 和 evaluator 的依赖，随后把固定版本的公开 Contriever 权重下载到 runner 读取的目录。tokenizer 和配置已经放好。第一次安装依赖和下载权重需要联网。[ExtractBench 源码版本](https://github.com/ContextualAI/extract-bench/tree/ca817638852a23bb17ca9aaeb82ccdd29e9af9ca) · [Contriever 模型版本](https://huggingface.co/facebook/contriever/tree/2bd46a25019aeea091fd42d1f0fd4801675cf699)

```sh
python3.12 -m venv .venv
.venv/bin/python -m pip install -r experiment/requirements.txt -c tools/evaluation-versions.txt ./sources/extract-bench
curl --fail --location --output sources/contriever/pytorch_model.bin \
  https://huggingface.co/facebook/contriever/resolve/2bd46a25019aeea091fd42d1f0fd4801675cf699/pytorch_model.bin
.venv/bin/python -c "from hashlib import file_digest; f=open('sources/contriever/pytorch_model.bin','rb'); assert file_digest(f,'sha256').hexdigest() == 'd0b6e2516913f812360475154323f50e2b1e1da0ce6a435175e08f218784c6fb'"
```

## 先准备输入，再决定是否实际调用模型

例题 001 来自一张游泳成绩表。下面第一条命令只解析文本、生成检索索引和 manifest，可在离线环境运行。扫描简历可用同样命令，把 case 换为 `021-resume-languages.json`，会读取校验过的共享 OCR 文本。

```sh
.venv/bin/python tools/replay.py experiment/runs/batch-05/cases/001-swimming-championship.json --prepare-only --out work/swim-prepare
```

要重做一次作答，使用能运行 headless `codex exec`、已登录并可调用 `gpt-6.2-sol` 的环境。下面的命令会调用模型，三条 pipeline 都跑完后再评分。评分所需的 judge 也用同一账号的模型访问权。选择一个新的输出目录，便于将新预测与封存的原始预测对照。新的 case JSON 可以沿用示例的四项配置，用相对于 case 文件的路径指定 PDF、schema、gold，再指定要问的 field。

```sh
.venv/bin/python tools/replay.py experiment/runs/batch-05/cases/014-10kq-meta-company.json --out work/company-trial-1
```

输出位于新目录的同名 case 子目录，包含 manifest、document、按方法存放的 requests / calls / trace、results 和 scores。即使某种方法用完预算，其他方法的答案和评分仍会写入。reader 算法、输入预算和原实验一致。已归档的 steps.json 是运行后另做审计产生的索引。[审计程序](experiment/runs/batch-05/audit_batch.py)

## 文件怎么对应

| 文件 | 内容 |
|---|---|
| cases/题号.json、manifest.json | 源 PDF、schema、gold 的位置，以及作答时实际可见的字段要求、模型、配置、版本哈希。 |
| document.json | 三种方法共享的各页输入文本，以及检索块的字符区间和页码。 |
| steps.json、方法名/trace.json | 每步输入、输出路径。RAG 包含实际查到的文字、页码、偏移量；Divide 包含 map 区间及每轮合并的来源。 |
| 方法名/requests、方法名/calls | 应用层完整 prompt、返回给应用的结构化值、输入指纹、该步用时与 reported usage。导出的 call 记录去掉了原始 CLI event 封包。 |
| scores.json、judge/ | 每题原参考答案、metric、提交状态、各答案的得分与理由。judge_calls 中的指纹对应本批 judge/requests 与 judge/calls 中的文件。 |
| review/、unblind.json | 十道预先抽中的复核题、先读原文的记录、匿名答卷、逐题判断、揭盲映射。 |

可以从小范围的测试开始核对 reader 的边界和 judge 接口。

```sh
.venv/bin/python -m unittest discover -s experiment -p 'test_generic.py'
.venv/bin/python -m unittest discover -s experiment/runs/batch-05 -p 'test_grade_batch.py'
```

### 本次交接验证了什么

从这个副本逐题复算得到了主表的数字，并核对了 reader 调用数与同题均分。在临时目录用同版本依赖与本地已校验的权重重建了 001（PDF 文本层）和 021（共享 OCR）的输入；两个案例的 manifest、逐页文本与检索块区间均和封存记录一致。使用保存的 judge 回答重新评分，001、014、221 的 scores.json 内容均与原记录相同。4 个通用 reader 测试和 5 个 grader 测试通过。以上检查全程离线；新安装依赖和实际再次调用模型会取决于接手方的环境与访问权。
