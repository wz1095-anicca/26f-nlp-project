"""Check the handoff against the individual records, offline and read-only."""
from collections import Counter
from functools import lru_cache
from hashlib import sha256
import json
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parents[1]
BATCH = ROOT / "experiment/runs/batch-05"
METHODS = ("full", "rag", "divide")


def read(path):
    return json.loads(path.read_text())


@lru_cache(maxsize=None)
def file_hash(path):
    return sha256(path.read_bytes()).hexdigest()


def check(condition, detail):
    if not condition:
        raise ValueError(f"Verification failed for {detail}")


def main():
    design = read(BATCH / "design.json")
    closure = read(BATCH / "closure.json")
    summary = read(BATCH / "summary.json")["groups"]["all"]
    for filename, expected in design["reader_source_sha256"].items():
        folder = "pilot" if filename == "headless.py" else "experiment"
        check(file_hash(ROOT / folder / filename) == expected, filename)
    completed, partial, pdfs = [], [], set()
    sums, scores, wins = Counter(), Counter(), Counter()
    shared, winning_cases = [], set()
    for row in design["cases"]:
        name = row["case"]
        folder = BATCH / name
        casefile = BATCH / "cases" / (name + ".json")
        case = read(casefile)
        for key in ("pdf", "schema", "gold"):
            check((casefile.parent / case[key]).is_file(), (name, key))
        manifest = read(folder / "manifest.json")
        check(manifest["pdf_sha256"] == file_hash((casefile.parent / case["pdf"]).resolve()), name)
        check(manifest["source_sha256"] == design["reader_source_sha256"], name)
        if not (folder / "results.json").exists():
            partial.append(name)
            continue
        completed.append(name)
        pdfs.add(manifest["pdf_sha256"])
        results = read(folder / "results.json")
        trace = read(folder / "steps.json")
        grades = read(folder / "scores.json")["outcomes"]
        case_scores = {}
        for method in METHODS:
            result = results[method]
            sums[method] += result["completed_calls"]
            grade = grades[method]
            if grade["status"] == "scored":
                case_scores[method] = grade["score"]
                scores[method] += 1
            for key in grade["judge_calls"]:
                check((BATCH / "judge/requests" / (key + ".json")).is_file(), key)
                check((BATCH / "judge/calls" / (key + ".json")).is_file(), key)
            steps = trace[method]["calls"].values()
            check(sum(bool(step["output"]) for step in steps) == result["completed_calls"], (name, method))
            for step in steps:
                req = read(folder / step["input"])
                check(len(req["input"]) == req["input_units"], step["input"])
                if step["output"]:
                    record = read(folder / step["output"])
                    signature = json.dumps([manifest["model"], manifest["reasoning"], req["input"], None], ensure_ascii=False)
                    check(record["fingerprint"] == sha256(signature.encode()).hexdigest(), (name, step["output"]))
        if len(case_scores) == 3:
            shared.append(case_scores)
        for method in ("rag", "divide"):
            if method in case_scores and "full" in case_scores and case_scores[method] > case_scores["full"] + 1e-9:
                wins[method] += 1
                winning_cases.add(name)
    check(partial == closure["drawn_but_stopped"], partial)
    check(len(completed) == closure["completed"] and len(shared) == summary["shared_scored_cases"], "case counts")
    check(dict(sums) == summary["calls_total"], "call counts")
    check(all(scores[m] == summary["methods"][m]["benchmark_scored"] for m in METHODS), "score coverage")
    means = {m: mean(s[m] for s in shared) for m in METHODS}
    check(all(abs(means[m] - summary["mean_score_on_shared"][m]) < 1e-10 for m in METHODS), "means")
    review = BATCH / "review"
    provenance = read(review / "provenance.json")
    check(file_hash(review / "source-first.md") == provenance["portable_source_first_sha256"], "portable review")
    check(read(review / "peer.json")["source_first_sha256"] == provenance["original_source_first_sha256"], "source review")
    print(f"{len(design['cases'])} selected | {len(completed)} completed | {len(pdfs)} PDFs | {len(shared)} jointly scored")
    for method in METHODS:
        print(f"{method:>6}   scored {scores[method]}   mean {means[method]:.3f}   reader calls {sums[method]:,}")
    print(f"Strict wins over Full: RAG {wins['rag']}, Divide-and-Conquer {wins['divide']}, unique cases {len(winning_cases)}")
    print("Excluded partial case:", ", ".join(partial))


if __name__ == "__main__":
    main()
