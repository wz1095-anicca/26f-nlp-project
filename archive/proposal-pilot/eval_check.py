# 用标准答案、{} 和扰动答案验证评分器；LLM 判分被替换为只记录请求的桩，不产生任何 API 调用
import asyncio, collections, copy, json, sys, hashlib, random
from pathlib import Path
import litellm
from loguru import logger
logger.remove()
DS = Path(sys.argv[1])
prompts = {}
async def stub(model=None, messages=None, **kw):
    # 记录 judge 的 prompt，用于估算判分成本，然后显式失败
    txt = "".join(m["content"] for m in messages)
    prompts[hashlib.md5(txt.encode()).hexdigest()] = len(txt)
    raise RuntimeError("no judge in this check")
litellm.acompletion = stub
from extract_bench import ReportBuilder, ReportConfig
# 桩判分必定失败，关掉重试等待，否则每个字段都要 sleep
import extract_bench.evaluation.structured_evaluator as se
_orig = se.run_asyncio_task_with_retry
async def _once(task_factory, n_max_retries, sleep_base_seconds_for_retry, max_sleep_time_seconds, timeout_seconds):
    return await _orig(task_factory, 1, 0, 0, timeout_seconds)
se.run_asyncio_task_with_retry = _once
LLM = {"string_semantic", "string_llm", "array_llm", "llm_judge"}

def perturb(v, rng):
    # 递归修改数字和短标识，验证确定性指标确实会掉分
    if isinstance(v, bool): return not v
    if isinstance(v, (int, float)): return v * 1.5 + 7
    if isinstance(v, dict): return {k: perturb(x, rng) for k, x in v.items()}
    if isinstance(v, list): return [perturb(x, rng) for x in v]
    if isinstance(v, str): return v + "_WRONG"
    return v

def run(schema, gold, pred):
    rep = ReportBuilder(ReportConfig(output_dir=Path("/tmp/none"))).build(schema, gold, pred)
    det = [f for f in rep.field_outcomes if f.metric_id not in LLM]
    llm = [f for f in rep.field_outcomes if f.metric_id in LLM]
    return det, llm, rep

rows = []
for sch in sorted(DS.rglob("*-schema.json")):
    schema = json.loads(sch.read_text())
    for g in sorted((sch.parent / "pdf+gold").glob("*.gold.json")):
        gold = json.loads(g.read_text())
        prompts.clear()
        try:
            d, l, rep = run(schema, gold, gold)
        except Exception as e:
            print("GOLD RUN FAILED", sch.name, g.name, type(e).__name__, str(e)[:120]); continue
        size = sum(prompts.values()); calls = len(prompts)
        # 空输出：评分器可能因缺必填字段直接报错，这本身是要记录的行为
        try:
            d2, _, _ = run(schema, gold, {}); empty_err = None
        except Exception as e:
            d2 = []; empty_err = f"{type(e).__name__}: {str(e)[:70]}"
        # 只保留必填字段的残缺输出，模拟分段或检索漏掉整块内容
        partial = {k: gold[k] for k in schema.get("required", []) if k in gold}
        try:
            d4, _, _ = run(schema, gold, partial); partial_err = None
        except Exception as e:
            d4 = []; partial_err = f"{type(e).__name__}: {str(e)[:70]}"
        try:
            d3, _, _ = run(schema, gold, perturb(gold, random.Random(0))); wrong_err = None
        except Exception as e:
            d3 = []; wrong_err = f"{type(e).__name__}: {str(e)[:70]}"
        ok = lambda xs: sum(x.passed for x in xs)
        rows.append(dict(domain=sch.parent.name, doc=g.name[:-10], det=len(d), det_gold=ok(d), det_empty=ok(d2), det_wrong=ok(d3), det_partial=ok(d4), n_wrong=len(d3), n_partial=len(d4), empty_err=empty_err, partial_err=partial_err, wrong_err=wrong_err, req=len(schema.get("required", [])), llm=len(l), judge_calls=calls, judge_chars=size,
            metrics=dict(collections.Counter(f.metric_id for f in rep.field_outcomes)), bad=[(f.path, f.metric_id, str(f.reason)[:80]) for f in d if not f.passed][:4], empty_pass=[f.path for f in d2 if f.passed][:4]))
agg = collections.defaultdict(lambda: collections.Counter())
for r in rows:
    for k in ("det","det_gold","det_wrong","n_wrong","det_partial","n_partial","llm","judge_calls","judge_chars"): agg[r["domain"]][k]+=r[k]
    agg[r["domain"]]["docs"]+=1
print(json.dumps({k:dict(v) for k,v in agg.items()}, indent=1))
tot=collections.Counter(); [tot.update(r["metrics"]) for r in rows]; print("metric totals", dict(tot))
print("gold-vs-gold deterministic failures:")
for r in rows:
    if r["bad"]: print(r["domain"], r["doc"], r["det"]-r["det_gold"], r["bad"])
print("errors by domain:")
for k in ("empty_err","partial_err","wrong_err"):
    print(k, collections.Counter((r["domain"], r[k]) for r in rows))
json.dump(rows, open(sys.argv[2],"w"), indent=1)
