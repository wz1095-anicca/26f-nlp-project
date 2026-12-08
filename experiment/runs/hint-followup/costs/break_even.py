"""Break-even reuse count: how many questions must share one PDF before Full is cheaper than RAG.

Uses the same cost model as estimate.py and reuse_sensitivity.py (shared-prefix
pricing, cache write amortized over N uses) on the archived batch-05 calls.
Offline; no model calls.

For each question, N* is the smallest number of questions per cached document at
which the Full call costs less than that question's RAG calls. N* = 1 means Full
is cheaper even with no reuse; "never" means Full stays more expensive even with
unlimited reuse (cost floor = cached prefix + variable prompt + output).

Usage (from the repository root):
    TIKTOKEN_CACHE_DIR=experiment/runs/hint-followup/costs/tokenizer-cache \
        python experiment/runs/hint-followup/costs/break_even.py
"""
import json
from collections import Counter, defaultdict
from pathlib import Path

import estimate
from reuse_sensitivity import BATCH, full_cost, read

HERE = Path(__file__).resolve().parent
MAX_N = 1000  # beyond this, treat as "never" (the cost curve is flat long before)


def break_even(row, rag):
    """Smallest N with Full cost < RAG cost under shared-prefix pricing; None if never.
    N = 1 is priced cold (no cache), matching reuse_sensitivity's one-question scenario."""
    if full_cost(row, 1, cold=True) < rag:
        return 1
    for n in range(2, MAX_N + 1):
        if full_cost(row, n, cold=False) < rag:
            return n
    return None


def main():
    # Step 1: the 222 completed batch-05 questions and their scores.
    excluded = read(BATCH / "closure.json")["drawn_but_stopped"]
    cases = sorted(p.parent for p in BATCH.glob("[0-9]*/results.json")
                   if p.parent.name not in excluded)
    outcomes = {c.name: read(c / "scores.json")["outcomes"] for c in cases}
    domains = {r["case"]: r["domain"] for r in read(BATCH / "design.json")["cases"]}

    # Step 2: per-question RAG cost (all its calls; no RAG prefix is cacheable here).
    rag_cost = defaultdict(float)
    for row in estimate.workload(cases, "rag"):
        rag_cost[row["case"]] += estimate.dollars(row["prompt"], row["usage"]["output_tokens"])

    # Step 3: per-question break-even N and the two cohorts reported in the paper:
    # both readers perfect (121) and all questions where RAG submitted and both were scored.
    rows = []
    for row in estimate.workload(cases, "full"):
        case = row["case"]
        g = outcomes[case]
        both_scored = g["full"]["status"] == "scored" and g["rag"]["status"] == "scored"
        # Same cohort as reuse_sensitivity: all three methods scored, Full and RAG both perfect.
        all_scored = all(x["status"] == "scored" for x in g.values())
        rows.append({
            "case": case, "domain": domains[case], "doc": row["doc"],
            "full_prompt_tokens": row["prompt"], "prefix_tokens": row["block"],
            "rag_cost": rag_cost[case], "full_cold_cost": full_cost(row, 1, cold=True),
            "break_even": break_even(row, rag_cost[case]),
            "both_scored": both_scored,
            "both_perfect": all_scored and g["full"]["score"] == 1 and g["rag"]["score"] == 1,
        })

    # Step 4: summarize the distribution per cohort and per domain.
    def bucket(n):
        if n is None:
            return "never"
        return "1" if n == 1 else "2-5" if n <= 5 else "6-20" if n <= 20 else "21+"

    summary = {}
    for name, keep in (("both_perfect", lambda r: r["both_perfect"]),
                       ("both_scored", lambda r: r["both_scored"])):
        sel = [r for r in rows if keep(r)]
        finite = sorted(r["break_even"] for r in sel if r["break_even"] is not None)
        summary[name] = {
            "questions": len(sel),
            "buckets": dict(Counter(bucket(r["break_even"]) for r in sel)),
            "median_finite_break_even": finite[len(finite) // 2] if finite else None,
            "by_domain": {d: dict(Counter(bucket(r["break_even"]) for r in sel if r["domain"] == d))
                          for d in sorted({r["domain"] for r in sel})},
        }
    (HERE / "break_even.json").write_text(json.dumps({"summary": summary, "rows": rows}, indent=1) + "\n")
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main()
