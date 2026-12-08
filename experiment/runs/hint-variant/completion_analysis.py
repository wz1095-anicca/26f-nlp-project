"""Supplement the registered comparison with coverage and failure-as-zero results."""
import json
from collections import Counter
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parent
BATCH = ROOT.parent / "batch-05"
ARMS = ("rag-base", "rag-generic", "rag-domain", "full")
SEGMENTS = {"business_segment", "geographic_segment"}


def read(path):
    return json.loads(path.read_text())


def record(folder, method):
    result = read(folder / "results.json")[method]
    score_file = read(folder / "scores.json")
    grade = score_file["outcomes"][method]
    if score_file["benchmark_status"] != "ready":
        raise ValueError(f"{folder}: {score_file['benchmark_status']}")
    if result["status"] == "ok" and grade["status"] == "scored":
        score = grade["score"]
        submission = grade["submission"]
    elif result["status"] == "failed" and grade["status"] == "no_submission":
        if "after 8 queries" not in result.get("reason", ""):
            raise ValueError(f"Review the reader stop before counting it: {folder}: {result.get('reason')}")
        score = 0.0
        submission = "no_submission"
    else:
        raise ValueError(f"Unexpected reader/grade combination: {folder}: {result['status']}/{grade['status']}")
    answer = result.get("answer")
    has_segment = isinstance(answer, list) and any(
        isinstance(item, dict) and item.get("segment_type") in SEGMENTS for item in answer
    )
    return {"score_with_non_submission_zero": score, "submission": submission,
            "calls": result["completed_calls"], "outputs_business_or_geographic_segment": has_segment,
            "judge_count_mismatch": grade.get("judge_counts_consistent") is False}


def main():
    design = read(ROOT / "design.json")
    primary = read(ROOT / "summary.json")["summary"]
    groups = {}
    detail = {}
    for group in ("held_out", "dev", "control"):
        rows = {}
        for case in design[group]:
            ticker = case["pdf"].split("_")[0]
            cid = f"{group}-{ticker}-{case['field'].replace('.', '-')}"
            arms = {}
            for arm in ARMS:
                folder = ROOT / arm / cid
                if arm == "full" and group != "held_out":
                    folder = BATCH / case["batch05_case"]
                arms[arm] = record(folder, "full" if arm == "full" else "rag")
            rows[cid] = arms
        detail[group] = rows
        jointly_scored = sum(all(a["submission"] != "no_submission" for a in arms.values()) for arms in rows.values())
        if jointly_scored != primary[group]["jointly_scored"]:
            raise ValueError(f"{group}: joint score coverage differs from primary comparison")
        by_arm = {}
        for arm in ARMS:
            values = [r[arm] for r in rows.values()]
            diffs = [r[arm]["score_with_non_submission_zero"] - r["rag-base"]["score_with_non_submission_zero"] for r in rows.values()]
            by_arm[arm] = {
                "all_cases": len(values),
                "submissions": dict(Counter(v["submission"] for v in values)),
                "mean_with_non_submission_zero": mean(v["score_with_non_submission_zero"] for v in values),
                "mean_change_vs_base_with_non_submission_zero": mean(diffs),
                "reader_calls": sum(v["calls"] for v in values),
                "cases_with_business_or_geographic_output": sum(v["outputs_business_or_geographic_segment"] for v in values),
                "judge_count_mismatch_cases": sum(v["judge_count_mismatch"] for v in values),
            }
        groups[group] = by_arm
    output = {"scope": "Supplementary coverage analysis. The full arm for dev and control reuses batch-05. "
                       "A submitted null keeps its native score. A query-budget stop receives zero. "
                       "Reported segment presence does not establish correctness or source support.",
              "groups": groups, "cases": detail}
    (ROOT / "completion-analysis.json").write_text(json.dumps(output, indent=2) + "\n")


if __name__ == "__main__":
    main()
