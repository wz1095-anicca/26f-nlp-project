"""Evaluation sensitivity and descriptive tables for the paper (offline, no model calls).

1. Domain x cardinality means on jointly scored batch-05 questions (Section 3).
2. Attribution of RAG < Full questions, split into retrieval-related vs. evaluation-related
   (Section 5.1), from the manual classification in rag_failure_attribution.md.
3. Sensitivity of the Full-RAG and Full-Divide gaps to excluding questions with known
   evaluation problems (Section 5.4):
   A. drop the RAG < Full questions classified as evaluation or scope issues
      (asymmetric: only RAG losses were classified, so this is an upper bound on how much
      of the gap is an evaluation artifact);
   B. drop questions whose gold the human audit flagged as suspect or unjudgeable
      (selected independently of method results).

Usage (from the repository root):
    python analysis/eval_sensitivity.py
"""
import csv
import json
import math
import random
from collections import defaultdict
from pathlib import Path

OUT = Path("analysis/outputs")
PRED = OUT / "predictions_long.csv"
REVIEW = OUT / "review_sample_30.csv"
RESULT = OUT / "eval_sensitivity.json"
METHODS = ("full", "rag", "divide")

# Manual classification of the 12 RAG < Full questions (see analysis/rag_failure_attribution.md).
ATTRIBUTION = {
    "044-10kq-income_statement-gross_profit": "partial_answer",
    "053-10kq-income_statement-revenue": "partial_answer",
    "195-10kq-balance_sheet-goodwill": "partial_answer",
    "198-10kq-balance_sheet-inventories": "partial_answer",
    "180-10kq-income_statement-revenue_growth": "output_convention",
    "190-10kq-income_statement-income_tax_expense": "output_convention",
    "119-credit_agreement-parties-administrative_agent": "judge_gold_wording",
    "122-resume-workExperience": "judge_gold_wording",
    "163-resume-publications": "judge_gold_wording",
    "185-resume-other": "judge_gold_wording",
    "187-resume-media": "judge_gold_wording",
    "073-resume-other": "field_scope",
}
RETRIEVAL_RELATED = {"partial_answer"}
# Human-audit question numbers whose gold was flagged suspect (1,2,3,6,25,27) or unjudgeable (23).
GOLD_FLAGGED_QUESTIONS = {"1", "2", "3", "6", "23", "25", "27"}


def mean(xs):
    return sum(xs) / len(xs) if xs else None


def paired_test(deltas_by_case, pdf_of):
    """Mean paired difference with a document-clustered bootstrap CI and an exact sign test.

    Same bootstrap as experiment/runs/hint-followup/full-factorial/analyze.py: resample PDFs
    with replacement (seed 0, 10,000 draws), pool their questions, take the 2.5/97.5 percentiles.
    """
    by_doc = defaultdict(list)
    for case, d in deltas_by_case.items():
        by_doc[pdf_of[case]].append(d)
    docs = sorted(by_doc)
    rng = random.Random(0)
    draws = sorted(mean([d for doc in rng.choices(docs, k=len(docs)) for d in by_doc[doc]])
                   for _ in range(10000))
    deltas = list(deltas_by_case.values())
    wins, losses = sum(d > 1e-9 for d in deltas), sum(d < -1e-9 for d in deltas)
    # Two-sided exact binomial sign test on non-tied questions.
    n, k = wins + losses, min(wins, losses)
    p = min(1.0, 2 * sum(math.comb(n, i) for i in range(k + 1)) / 2 ** n) if n else 1.0
    return {"mean_diff": mean(deltas), "ci95": [draws[250], draws[9750]],
            "wins_losses_ties": [wins, losses, len(deltas) - wins - losses],
            "sign_test_p": p, "questions": len(deltas), "documents": len(docs)}


# Step 1: jointly scored questions (all three methods have a numeric score).
by_case = defaultdict(dict)
for r in csv.DictReader(open(PRED, encoding="utf-8-sig")):
    by_case[r["case"]][r["method"]] = r
joint = {c: m for c, m in by_case.items() if m["full"]["joint_scored"] == "True"}
score = lambda c, m: float(joint[c][m]["score"])
pdf_of = {c: m["full"]["pdf"] for c, m in by_case.items()}

# Step 1b: failure-inclusive set: every question with a reference answer; a reader run that
# ended without a submission (budget exhausted or reader failure) scores 0.
with_gold = {c: m for c, m in by_case.items() if m["full"]["score_status"] != "gold_missing"}
zero_score = lambda c, m: float(with_gold[c][m]["score"] or 0)
assert all(with_gold[c][m]["score_status"] in ("scored", "no_submission")
           for c in with_gold for m in METHODS)
failure_inclusive = {
    "questions": len(with_gold),
    "no_submission": {m: sum(with_gold[c][m]["score_status"] == "no_submission" for c in with_gold)
                      for m in METHODS},
    **{m: mean([zero_score(c, m) for c in with_gold]) for m in METHODS},
    "full_minus_rag": paired_test({c: zero_score(c, "full") - zero_score(c, "rag") for c in with_gold}, pdf_of),
    "full_minus_divide": paired_test({c: zero_score(c, "full") - zero_score(c, "divide") for c in with_gold}, pdf_of),
}

# Step 2: domain x cardinality table.
cells = defaultdict(list)
for c, m in joint.items():
    cells[(m["full"]["category"], m["full"]["cardinality"])].append(c)
domain_cardinality = [
    {"domain": d, "cardinality": k, "questions": len(cs),
     "documents": len({joint[c]["full"]["pdf"] for c in cs}),
     **{meth: mean([score(c, meth) for c in cs]) for meth in METHODS}}
    for (d, k), cs in sorted(cells.items())
]

# Step 3: attribution table, with each category's share of the summed RAG < Full gap.
gaps = {c: score(c, "full") - score(c, "rag") for c in ATTRIBUTION if c in joint}
total_gap = sum(gaps.values())
attribution = []
for cat in ("partial_answer", "output_convention", "judge_gold_wording", "field_scope"):
    cs = [c for c, k in ATTRIBUTION.items() if k == cat and c in gaps]
    attribution.append({"category": cat, "retrieval_related": cat in RETRIEVAL_RELATED,
                        "questions": len(cs), "gap_sum": sum(gaps[c] for c in cs),
                        "gap_share": sum(gaps[c] for c in cs) / total_gap})

# Step 4: sensitivity of the mean gaps to excluding flagged questions.
gold_flagged = {r["case"] for r in csv.DictReader(open(REVIEW, encoding="utf-8-sig"))
                if r["question_number"] in GOLD_FLAGGED_QUESTIONS}
eval_flagged = {c for c, k in ATTRIBUTION.items() if k not in RETRIEVAL_RELATED}
variants = {"all": set(), "A_drop_eval_flagged_rag_losses": eval_flagged,
            "B_drop_gold_flagged_by_audit": gold_flagged,
            "A_and_B": eval_flagged | gold_flagged}
sensitivity = {}
for name, drop in variants.items():
    cs = [c for c in joint if c not in drop]
    means = {m: mean([score(c, m) for c in cs]) for m in METHODS}
    # Document-weighted mean: average within each PDF first, so long schemas do not dominate.
    docs = defaultdict(list)
    for c in cs:
        docs[pdf_of[c]].append(c)
    doc_means = {m: mean([mean([score(c, m) for c in d]) for d in docs.values()]) for m in METHODS}
    sensitivity[name] = {"questions": len(cs), "documents": len(docs), "dropped": len(set(joint) & drop),
                         **means, "document_weighted": doc_means,
                         "full_minus_rag": means["full"] - means["rag"],
                         "full_minus_divide": means["full"] - means["divide"],
                         "tests": {f"full_minus_{m}": paired_test(
                             {c: score(c, "full") - score(c, m) for c in cs}, pdf_of)
                             for m in ("rag", "divide")}}

RESULT.write_text(json.dumps({"domain_cardinality": domain_cardinality,
                              "attribution": attribution, "sensitivity": sensitivity,
                              "failure_inclusive": failure_inclusive,
                              "gold_flagged_cases": sorted(gold_flagged)}, indent=1))
for row in domain_cardinality:
    print(f"{row['domain']:17s}{row['cardinality']:14s}{row['questions']:4d}{row['documents']:3d} "
          + " ".join(f"{row[m]:.3f}" for m in METHODS))
for a in attribution:
    print(f"{a['category']:20s} n={a['questions']} share={a['gap_share']:.0%}")
fmt = lambda t: (f"{t['mean_diff']:+.3f} [{t['ci95'][0]:+.3f},{t['ci95'][1]:+.3f}] "
                 f"W/L/T={t['wins_losses_ties']} p={t['sign_test_p']:.3f}")
for k, v in sensitivity.items():
    print(f"{k:32s} n={v['questions']} full={v['full']:.3f} rag={v['rag']:.3f} divide={v['divide']:.3f}")
    print(f"{'':32s} F-R {fmt(v['tests']['full_minus_rag'])}\n{'':32s} F-D {fmt(v['tests']['full_minus_divide'])}")
fi = failure_inclusive
print(f"failure-inclusive n={fi['questions']} no_sub={fi['no_submission']} full={fi['full']:.3f} "
      f"rag={fi['rag']:.3f} divide={fi['divide']:.3f}")
print(f"{'':32s} F-R {fmt(fi['full_minus_rag'])}\n{'':32s} F-D {fmt(fi['full_minus_divide'])}")
