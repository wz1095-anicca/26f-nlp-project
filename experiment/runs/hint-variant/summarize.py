"""Summarize the RAG hint variant against the pre-registered criteria (PREREG.md).

Offline only: reads results.json, scores.json and request sizes. Full-document
reference for dev and control comes from the archived batch-05 runs; for the
held-out group it comes from this variant's own `full` arm.

Usage (from the repository root):
    python experiment/runs/hint-variant/summarize.py
"""
import json
import random
import statistics as st
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
BATCH = HERE.parents[0] / "batch-05"
ARMS = ("rag-base", "rag-generic", "rag-domain")


def case_id(group, row):
    """Must match run_variant.case_id."""
    return f"{group}-{row['pdf'].split('_')[0]}-{row['field'].replace('.', '-')}"


def units(folder):
    """Application-level input: sum of input_units over every saved request."""
    req = folder / "requests"
    return sum(json.loads(p.read_text())["input_units"] for p in req.glob("*.json")) if req.exists() else None


def outcome(case_dir, method):
    """Score (None if not scored), whether it was submitted, and input size for one method."""
    s = case_dir / "scores.json"
    if not s.exists():
        return None
    o = json.loads(s.read_text())["outcomes"][method]
    return {"score": o.get("score") if o.get("status") == "scored" else None,
            "submitted": o.get("submission") != "no_submission",
            "units": units(case_dir / method)}


# Step 1: collect per-question records for every arm plus the Full reference.
design = json.loads((HERE / "design.json").read_text())
rows = []
for group in ("dev", "held_out", "control"):
    for row in design[group]:
        cid = case_id(group, row)
        if group == "held_out":
            full = outcome(HERE / "full" / cid, "full")
        else:
            full = outcome(BATCH / row["batch05_case"], "full")
        rec = {"group": group, "case": cid, "pdf": row["pdf"], "full": full}
        for arm in ARMS:
            rec[arm] = outcome(HERE / arm / cid, "rag")
        rows.append(rec)


def mean(xs):
    return sum(xs) / len(xs) if xs else None


def doc_bootstrap(pairs, seed=0, n=10000):
    """95% interval of the mean paired difference, resampling documents (not questions)."""
    by_doc = defaultdict(list)
    for doc, d in pairs:
        by_doc[doc].append(d)
    docs, rng, means = list(by_doc), random.Random(seed), []
    for _ in range(n):
        sample = [x for doc in rng.choices(docs, k=len(docs)) for x in by_doc[doc]]
        means.append(sum(sample) / len(sample))
    means.sort()
    return means[int(0.025 * n)], means[int(0.975 * n)]


# Step 2: per group, compare each arm with the baseline and with Full on questions
# where every compared method has a score.
summary = {}
for group in ("held_out", "dev", "control"):
    g = [r for r in rows if r["group"] == group]
    ok = [r for r in g if r["full"] and r["full"]["score"] is not None
          and all(r[a] and r[a]["score"] is not None for a in ARMS)]
    full_mean = mean([r["full"]["score"] for r in ok])
    full_units = st.median([r["full"]["units"] for r in ok if r["full"]["units"]]) if ok else None
    summary[group] = {"questions": len(g), "jointly_scored": len(ok), "full_mean": full_mean,
                      "full_median_units": full_units, "arms": {}}
    for arm in ARMS:
        scores = [r[arm]["score"] for r in ok]
        diffs = [(r["pdf"], r[arm]["score"] - r["rag-base"]["score"]) for r in ok]
        ratio = [r[arm]["units"] / r["full"]["units"] for r in ok if r[arm]["units"] and r["full"]["units"]]
        summary[group]["arms"][arm] = {
            "mean": mean(scores),
            "retention_vs_full": mean(scores) / full_mean if full_mean else None,
            "median_input_ratio_vs_full": st.median(ratio) if ratio else None,
            "no_submission": sum(1 for r in g if r[arm] and not r[arm]["submitted"]),
            "vs_base_wins_losses_ties": [sum(d > 0 for _, d in diffs), sum(d < 0 for _, d in diffs),
                                         sum(d == 0 for _, d in diffs)],
            "vs_base_mean_diff": mean([d for _, d in diffs]),
            "vs_base_doc_bootstrap_95": doc_bootstrap(diffs) if diffs and arm != "rag-base" else None,
        }

# Step 3: apply the pre-registered decision rules to the held-out group.
H, C = summary["held_out"]["arms"], summary["control"]["arms"]
def effective(arm):
    return (H[arm]["vs_base_mean_diff"] >= 0.10
            and H[arm]["median_input_ratio_vs_full"] <= 0.25
            and C[arm]["vs_base_mean_diff"] >= -0.05)
eff = {arm: effective(arm) for arm in ("rag-generic", "rag-domain")}
if all(eff.values()) and abs(H["rag-generic"]["mean"] - H["rag-domain"]["mean"]) < 0.05:
    verdict = "both hints effective; effect not domain-specific"
elif eff["rag-domain"] and (not eff["rag-generic"] or H["rag-domain"]["mean"] - H["rag-generic"]["mean"] >= 0.05):
    verdict = "domain knowledge needed"
elif eff["rag-generic"]:
    verdict = "generic hint effective; domain hint not better"
else:
    verdict = "hints ineffective under the pre-registered criteria"
summary["effective"], summary["verdict"] = eff, verdict

(HERE / "summary.json").write_text(json.dumps({"summary": summary, "rows": rows}, indent=1))
for group, s in summary.items():
    if not isinstance(s, dict) or "arms" not in s:
        continue
    print(f"\n[{group}] questions={s['questions']} jointly scored={s['jointly_scored']} "
          f"Full mean={s['full_mean']:.3f}")
    for arm, a in s["arms"].items():
        ci = a["vs_base_doc_bootstrap_95"]
        print(f"  {arm:12s} mean={a['mean']:.3f} retention={a['retention_vs_full']:.2f} "
              f"input/Full={a['median_input_ratio_vs_full']:.3f} noSubmit={a['no_submission']} "
              f"vsBase W/L/T={a['vs_base_wins_losses_ties']} diff={a['vs_base_mean_diff']:+.3f}"
              + (f" CI=[{ci[0]:+.3f},{ci[1]:+.3f}]" if ci else ""))
print("\neffective:", eff, "\nverdict:", verdict)
