"""Reproduce the paired Full-document follow-up and the native field grading."""
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from pathlib import Path
import argparse
import json
import os
import random
import sys

ROOT = Path(__file__).resolve().parent
EXPERIMENT = ROOT.parents[2]
PRIOR = EXPERIMENT / "runs/hint-variant"
sys.path[:0] = [str(EXPERIMENT), str(EXPERIMENT / "runs/batch-05")]
import study
import reading
import run_batch
from grade_batch import grade_case, silence_logs


def read(path):
    return json.loads(path.read_text())


def cases():
    jobs = []
    for row in read(PRIOR / "design.json")["held_out"]:
        cid = f"held_out-{row['pdf'].split('_')[0]}-{row['field'].replace('.', '-')}"
        jobs.extend((cid, arm) for arm in ("plain", "domain"))
    random.Random(20261207).shuffle(jobs)
    return jobs


def execute(job):
    cid, arm = job
    name = cid + "--" + arm
    out = ROOT / name
    original = PRIOR / "full" / cid
    case_path = PRIOR / "full/cases" / (cid + ".json")
    case = read(case_path)
    pdf = (case_path.parent / case["pdf"]).resolve()
    casefile = ROOT / "cases" / (name + ".json")
    relocated = dict(case)
    for key in ("pdf", "schema", "gold"):
        relocated[key] = os.path.relpath((case_path.parent / case[key]).resolve(), casefile.parent)
    study.write(casefile, relocated)
    manifest = read(original / "manifest.json")
    req = study.case_request(case_path, case)
    assert manifest["request"] == req and manifest["pdf_sha256"] == study.sha(pdf.read_bytes())
    hint = (PRIOR / "hints/domain.txt").read_text().strip() if arm == "domain" else ""
    archived = read(original / "full/requests/full.json")["input"]
    task = reading.compact(req)
    expected_prefix = reading.BASE + reading.target(task)
    assert archived.startswith(expected_prefix)
    if hint:
        task += "\nGuidance: " + hint
    expected = reading.BASE + reading.target(task) + archived[len(expected_prefix):]
    study.write(out / "manifest.json", {**manifest, "arm": "full-" + arm, "hint": hint,
                                        "parent_case": cid, "prompt_sha256": study.sha(expected.encode())})

    def ask(tag, message, limited):
        assert not limited and message == expected
        study.write(out / "full/requests/full.json", {"input": message, "input_units": len(message)})
        raw = study.headless.invoke(out / "full/calls/full.json", message)
        assert not raw["tool_actions"] and not any("compact" in event.get("type", "") or
                    "compact" in event.get("item",{}).get("type","") for event in raw["events"])
        return raw["values"]

    answer = reading.full_read(run_batch.read_pdf(pdf), task, ask)
    raw = read(out / "full/calls/full.json")
    result = {"status": "ok", "answer": answer, "completed_calls": 1,
              "input_units": len(expected), "usage": raw["usage"]}
    study.write(out / "full/result.json", result)
    study.write(out / "results.json", {"full": result})
    return name


def grade(job):
    cid, arm = job
    silence_logs()
    return grade_case(ROOT / "cases" / (cid + "--" + arm + ".json"))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("stage", choices=("run", "grade"))
    parser.add_argument("--workers", type=int, default=5)
    args = parser.parse_args()
    work = cases()
    Pool = ThreadPoolExecutor if args.stage == "run" else ProcessPoolExecutor
    operation = execute if args.stage == "run" else grade
    with Pool(args.workers) as pool:
        for item in pool.map(operation, work):
            print(item, flush=True)
