"""Price the existing reader traces. This script runs offline and makes no model calls."""
import hashlib
import json
from collections import Counter, defaultdict
from functools import lru_cache
from pathlib import Path

import tiktoken

HERE = Path(__file__).resolve().parent
RUNS = HERE.parents[1]
ENCODER = tiktoken.get_encoding("o200k_base")
RATES = {"input": 2.0, "cached": 0.1, "write": 2.5, "output": 10.0}
BASE_END = "Do not use external tools or prior knowledge.\n"


@lru_cache(maxsize=512)
def tokens(s):
    return len(ENCODER.encode_ordinary(s))


def dollars(n, out, hit=0, write=0):
    assert hit + write <= n
    ir = 2 if n > 272000 else 1
    orate = 1.5 if n > 272000 else 1
    return (ir * ((n-hit-write)*RATES["input"] + hit*RATES["cached"] +
                  write*RATES["write"]) + orate*out*RATES["output"])/1e6


def workload(roots, method):
    rows = []
    doc_prefixes = {}
    for folder in roots:
        doc = json.loads((folder/"manifest.json").read_text())["pdf_sha256"]
        for path in sorted((folder/method/"calls").glob("*.json")):
            log = json.loads(path.read_text())
            usage = log["usage"]
            s = json.loads((folder/method/"requests"/path.name).read_text())["input"]
            if method == "full":
                before, start, body = s.partition("[PDF page 1]")
                assert start
                common, marker, variable = before.partition(BASE_END)
                assert marker
                prefix = common + marker + start + body
                # Reorder document before variable field for an explicit block boundary.
                optimized = prefix + "\n" + variable
            else:
                before, marker, tail = s.partition("Reader notes: ")
                assert marker
                prefix = before + marker
                optimized = s
            key = hashlib.sha256(prefix.encode()).hexdigest()
            if method == "full":
                assert doc_prefixes.setdefault(doc, key) == key
            rows.append(dict(case=folder.name, doc=doc, prefix_id=key, block=tokens(prefix),
                             prompt=tokens(s), reordered=tokens(optimized), usage=usage))
    assert rows
    return rows


def summarize(rows, is_full):
    totals = Counter()
    repetitions = Counter(r["prefix_id"] for r in rows)
    seen = set()
    for r in rows:
        usage = r["usage"]
        out = usage["output_tokens"]
        raw = usage["input_tokens"]
        hit = usage.get("cached_input_tokens", 0)
        write = usage.get("cache_write_input_tokens", 0)
        totals.update(calls=1, app_input=r["prompt"], cli_input=raw, observed_cache_hits=hit,
                      observed_cache_writes=write, model_output=out)
        totals["cli_repriced_usd"] += dollars(raw,out,hit,write)
        totals["direct_no_cache_usd"] += dollars(r["prompt"],out)
        key, block = r["prefix_id"], r["block"]
        eligible = block >= 1024 and repetitions[key] > 1
        reuse = block if eligible and key in seen else 0
        first = block if eligible and key not in seen else 0
        if eligible:
            seen.add(key)
        totals["written_tokens"] += first
        totals["reused_tokens"] += reuse
        totals["direct_shared_usd"] += dollars(r["reordered"], out, reuse, first)
        # One field question per cache lifetime; RAG's within-question reuse remains available.
        totals["no_cross_question_reuse_usd"] += (dollars(r["prompt"],out) if is_full
                                                    else dollars(r["reordered"],out,reuse,first))
    totals["questions"] = len({r["case"] for r in rows})
    totals["documents"] = len({r["doc"] for r in rows})
    totals["avg_app_tokens_per_call"] = totals["app_input"]/totals["calls"]
    totals["avg_app_tokens_per_question"] = totals["app_input"]/totals["questions"]
    assert not any(totals[x] < 0 for x in totals)
    return dict(totals)


def main():
    b = RUNS/"batch-05"
    prior = RUNS/"hint-variant"
    closure = json.loads((b/"closure.json").read_text())
    cases = sorted(p.parent for p in b.glob("[0-9]*/results.json")
                   if p.parent.name not in closure["drawn_but_stopped"])
    held = sorted(p.parent.name for p in (prior/"rag-domain").glob("held_out-*/results.json"))
    assert len(cases) == 222 and len(held) == 23
    jobs = {"batch222": {"full": (cases,"full"), "rag": (cases,"rag")},
            "heldout23": {a:([prior/a/i for i in held], "full" if a == "full" else "rag")
                          for a in ["full","rag-base","rag-domain"]}}
    paired = RUNS/"hint-followup/full-factorial"
    for label in ("plain","domain"):
        jobs["heldout23"]["paired-full-"+label] = ([paired/(i+"--"+label) for i in held],"full")
    report = {}
    for name, arms in jobs.items():
        report[name] = {}
        for arm,(roots,m) in arms.items():
            rows = workload(roots,m)
            t = report[name][arm] = summarize(rows,m=="full")
            if name == "batch222":
                off = closure["reader_usage_on_completed"][m]
                assert (t["cli_input"],t["observed_cache_hits"],t["model_output"]) == (
                    off["input_tokens"],off["cached_input_tokens"],off["output_tokens"])
            if m == "rag":
                groups = defaultdict(set)
                for r in rows:
                    groups[r["prefix_id"]].add(r["case"])
                assert all(len(c) == 1 for c in groups.values())
    (HERE/"estimates.json").write_text(json.dumps(report,indent=2)+"\n")
    for group,arms in report.items():
        for arm,t in arms.items():
            print(group,arm,{s:round(t[s],3) for s in ["calls","cli_repriced_usd","direct_no_cache_usd","no_cross_question_reuse_usd","direct_shared_usd","avg_app_tokens_per_call","avg_app_tokens_per_question","app_input","model_output","reused_tokens"]})


if __name__ == "__main__":
    main()
