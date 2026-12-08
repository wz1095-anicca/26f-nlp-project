"""Run the pre-registered RAG hint variant (see PREREG.md) and grade it.

Each arm runs one method on the frozen questions in design.json:
    rag-base     RAG exactly as in batch-05
    rag-generic  RAG with hints/generic.txt appended to the request
    rag-domain   RAG with hints/domain.txt appended to the request
    full         Full-document, held-out group only (quality reference)

The batch-05 reader code (study.py, reading.py, passages.py, headless.py) is
imported, not modified, so the archived source fingerprints stay valid.

Usage (from the repository root, with the experiment venv):
    .venv/bin/python experiment/runs/hint-variant/run_variant.py run   [--arms ...] [--groups ...]
    .venv/bin/python experiment/runs/hint-variant/run_variant.py grade [--arms ...]
"""
import argparse
from collections import Counter
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
import json
import os
from pathlib import Path
import sys
import threading

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
EXPERIMENT = REPO / "experiment"
BATCH = EXPERIMENT / "runs/batch-05"
DATA = REPO / "sources/extract-bench/dataset/finance/10kq"
sys.path[:0] = [str(EXPERIMENT), str(BATCH)]

import study                      # noqa: E402  case_request, Budget wiring, manifest fields
import reading                    # noqa: E402  full_read, rag, Budget, compact
from passages import REVISION     # noqa: E402
import run_batch                  # noqa: E402  OCR-aware read_pdf, shared encoder and index cache
from run import write             # noqa: E402

ARMS = ("rag-base", "rag-generic", "rag-domain", "full")
GROUPS = ("dev", "held_out", "control")
CLI_SLOTS = threading.Semaphore(12)   # bound concurrent Codex processes
STOP = threading.Event()              # set on a usage-limit error so no new calls start


def case_id(group, row):
    """Stable, readable folder name: group, company ticker and field path."""
    return f"{group}-{row['pdf'].split('_')[0]}-{row['field'].replace('.', '-')}"


def hint_for(arm):
    """Text appended to the extraction request; empty for the baseline and Full."""
    name = {"rag-generic": "generic.txt", "rag-domain": "domain.txt"}.get(arm)
    return (HERE / "hints" / name).read_text().strip() if name else ""


def jobs(arms, groups):
    """Step 1: expand the frozen design into (arm, group, row) jobs.
    Full runs only on the held-out group; dev and control reuse archived batch-05 Full."""
    design = json.loads((HERE / "design.json").read_text())
    for arm in arms:
        for group in groups:
            if arm == "full" and group != "held_out":
                continue
            for row in design[group]:
                yield arm, group, row


def write_case(arm, group, row):
    """Step 2: write a case file inside the arm folder, in the layout grade_batch expects
    (<arm>/cases/<id>.json next to <arm>/<id>/results.json)."""
    casefile = HERE / arm / "cases" / (case_id(group, row) + ".json")
    casefile.parent.mkdir(parents=True, exist_ok=True)
    rel = lambda p: os.path.relpath(p, casefile.parent)
    case = {"pdf": rel(DATA / "pdf+gold" / row["pdf"]),
            "schema": rel(DATA / "10kq-schema.json"),
            "field": row["field"],
            "gold": rel(DATA / "pdf+gold" / row["pdf"].replace(".pdf", ".gold.json"))}
    write(casefile, case)
    return casefile, case


def invoke(path, prompt):
    """One reader call through the archived headless wrapper, with a concurrency cap
    and a global stop if the account reports a usage limit."""
    if STOP.is_set():
        raise RuntimeError("Stopped after a usage-limit error.")
    with CLI_SLOTS:
        try:
            return study.headless.invoke(path, prompt)
        except (RuntimeError, ValueError) as exc:
            failure = path.with_suffix(".failure.json")
            text = str(exc) + (failure.read_text()[-14000:] if failure.exists() else "")
            if any(k in text.lower() for k in ("usage limit", "usage_limit", "insufficient_quota", "hit your")):
                STOP.set()
            raise


def run_one(job):
    """Step 3: run one method on one case and save the same records as batch-05
    (manifest, requests, calls, trace, result, results)."""
    arm, group, row = job
    casefile, case = write_case(arm, group, row)
    out = HERE / arm / casefile.stem
    if (out / "results.json").exists():
        return casefile.stem, "done"
    pdf = casefile.parent / case["pdf"]
    doc = run_batch.read_pdf(pdf)
    request = study.case_request(casefile, case)
    hint = hint_for(arm)
    # The hint rides after the request so reading.py stays untouched; Full and the baseline get none.
    task = reading.compact(request) + ("\nGuidance: " + hint if hint else "")
    budget = reading.Budget(10000)
    write(out / "manifest.json", {
        "pdf": pdf.name, "pdf_sha256": study.sha(pdf.read_bytes()), "request": request,
        "model": study.headless.MODEL, "reasoning": "low", "encoder": REVISION,
        "budget": budget.size, "unit": "Unicode characters", "max_rag_queries": 8,
        "arm": arm, "group": group, "hint": hint})
    index = run_batch.build_index(doc, run_batch.get_encoder(), EXPERIMENT / ".index")

    method = "full" if arm == "full" else "rag"
    folder, trace, counts = out / method, {}, {}

    def ask(tag, message, limited=True):
        size = budget.count(message)
        if limited:
            budget.check(message)
        write(folder / "requests" / (tag + ".json"), {"input": message, "input_units": size})
        t = invoke(folder / "calls" / (tag + ".json"), message)
        if any("compact" in e.get("type", "") or "compact" in e.get("item", {}).get("type", "")
               for e in t["events"]):
            raise ValueError("Reader reported context compaction.")
        counts[tag] = {"input_units": size, "usage": t["usage"], "seconds": t["seconds"]}
        return t["values"]

    try:
        if method == "full":
            value = reading.full_read(doc, task, ask)
        else:
            value = reading.rag(doc, index, task, ask, budget, 8, trace)
        record = {"status": "ok", "answer": value}
    except Exception as exc:  # keep every failure as a record, as batch-05 does
        record = {"status": "failed", "reason": f"{type(exc).__name__}: {str(exc)[:900]}"}
    record["completed_calls"] = len(counts)
    record["input_units"] = sum(v["input_units"] for v in counts.values())
    record["usage"] = dict(sum((Counter(v["usage"]) for v in counts.values()), Counter()))
    write(folder / "trace.json", {**trace, "calls": counts})
    write(folder / "result.json", record)
    write(out / "results.json", {method: record})
    return casefile.stem, record["status"]


def grade_one(casefile):
    """Step 4: grade with the batch-05 grader (same metric, judge and caching)."""
    from grade_batch import grade_case, silence_logs
    silence_logs()
    return grade_case(Path(casefile))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("run", "grade"))
    parser.add_argument("--arms", nargs="*", default=list(ARMS), choices=ARMS)
    parser.add_argument("--groups", nargs="*", default=list(GROUPS), choices=GROUPS)
    parser.add_argument("--workers", type=int, default=8)
    args = parser.parse_args()
    if args.stage == "run":
        todo = list(jobs(args.arms, args.groups))
        with ThreadPoolExecutor(args.workers) as pool:
            for n, (name, status) in enumerate(pool.map(run_one, todo), 1):
                print(f"{n}/{len(todo)} {name} {status}", flush=True)
        return 1 if STOP.is_set() else 0
    cases = sorted(str(p) for arm in args.arms for p in (HERE / arm / "cases").glob("*.json")
                   if (HERE / arm / p.stem / "results.json").exists())
    with ProcessPoolExecutor(args.workers) as pool:
        for result in pool.map(grade_one, cases):
            print(*result, flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
