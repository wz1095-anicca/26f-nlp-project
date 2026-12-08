"""Reprice the same full-credit fields under three document reuse assumptions."""
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean

import estimate

BATCH = estimate.RUNS / "batch-05"
sys.path.insert(0, str(BATCH))
from sample import DATA, fields


def read(path):
    return json.loads(path.read_text())


def schema_sizes():
    sizes = {}
    for path in DATA.rglob("*-schema.json"):
        node = read(path)
        sizes[path.parent.name] = len(list(fields(node.get("schema_definition", node))))
    return sizes


def full_cost(row, uses, cold):
    output = row["usage"]["output_tokens"]
    if cold:
        return estimate.dollars(row["prompt"], output)
    prefix = row["block"] if uses > 1 and row["block"] >= 1024 else 0
    write = prefix / uses
    return estimate.dollars(row["reordered"], output, prefix - write, write)


def main():
    excluded = read(BATCH / "closure.json")["drawn_but_stopped"]
    cases = sorted(p.parent for p in BATCH.glob("[0-9]*/results.json")
                   if p.parent.name not in excluded)
    outcomes = {case.name: read(case / "scores.json")["outcomes"] for case in cases}
    complete = {key for key, grades in outcomes.items()
                if all(grade["status"] == "scored" for grade in grades.values())}
    perfect = {key for key in complete
               if all(outcomes[key][arm]["score"] == 1 for arm in ("full", "rag"))}
    eligible = [grades for grades in outcomes.values()
                if grades["full"]["status"] == "scored"
                and grades["rag"]["status"] in ("scored", "no_submission")]
    submissions = Counter(grades["rag"]["status"] for grades in eligible)
    quality = {
        arm: mean(grades[arm]["score"] if grades[arm]["status"] == "scored" else 0
                  for grades in eligible)
        for arm in ("full", "rag")
    }
    domains = {row["case"]: row["domain"] for row in read(BATCH / "design.json")["cases"]}
    sizes = schema_sizes()
    rag_cost = defaultdict(float)
    for row in estimate.workload(cases, "rag"):
        # No repeated RAG prefix qualified for caching in this batch.
        assert row["block"] < 1024
        rag_cost[row["case"]] += estimate.dollars(row["prompt"], row["usage"]["output_tokens"])

    full = estimate.workload(cases, "full")
    uses = Counter(row["doc"] for row in full)
    assert len(full) == len(outcomes) == len({row["case"] for row in full})
    scenarios = {}
    for scenario in ("one_question", "sampled_questions", "all_schema_fields"):
        cheaper = Counter()
        by_doc = defaultdict(list)
        for row in full:
            case = row["case"]
            if case not in perfect:
                continue
            count = {"one_question": 1, "sampled_questions": uses[row["doc"]],
                     "all_schema_fields": sizes[domains[case]]}[scenario]
            cost = full_cost(row, count, cold=scenario == "one_question")
            winner = "tie"
            if rag_cost[case] < cost:
                winner = "rag"
            elif cost < rag_cost[case]:
                winner = "full"
            cheaper[winner] += 1
            by_doc[row["doc"]].append(winner)
        scenarios[scenario] = {
            "cheaper": cheaper,
            "documents_with_two_or_more_perfect_fields": sum(len(v) >= 2 for v in by_doc.values()),
            "documents_with_both_cost_directions": sum("rag" in v and "full" in v for v in by_doc.values()),
        }
    print(json.dumps({"attempted": len(cases), "three_scored": len(complete),
                      "both_perfect": len(perfect), "eligible": len(eligible),
                      "rag_submission_status": submissions, "failure_inclusive_means": quality,
                      "reuse_scenarios": scenarios}, indent=2))


if __name__ == "__main__":
    main()
