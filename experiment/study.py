"""Run three generic readers on one case. The inference process never opens the answer key."""
import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import fcntl
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import threading

from passages import Document, DenseEncoder, SearchIndex, REVISION
from reading import Budget, compact, full_read, divide, rag

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "pilot"))
import headless
from run import write


def read(p):
    return json.loads(p.read_text())


def sha(data):
    return hashlib.sha256(data).hexdigest()


def clean_schema(node):
    if isinstance(node, list):
        return [clean_schema(v) for v in node]
    if isinstance(node, dict):
        return {k: clean_schema(v) for k, v in node.items() if k != "evaluation_config"}
    return node


def case_request(path, case):
    if "field" not in case:
        return {"question": case["question"], "answer_schema": case["answer_schema"]}
    schema = read(path.parent / case["schema"])
    schema = schema.get("schema_definition", schema)
    node = schema
    for component in case["field"].split("."):
        while "$ref" in node:
            ref = node["$ref"]
            if not ref.startswith("#/"):
                raise ValueError("Only local schema references are supported.")
            node = schema
            for part in ref[2:].split("/"):
                node = node[part.replace("~1", "/").replace("~0", "~")]
        node = node["properties"][component]
    projected = clean_schema(node)
    if '"$ref"' in compact(projected):
        projected = {**projected, **{k: clean_schema(schema[k]) for k in ("$defs", "definitions") if k in schema}}
    return {"field": case["field"], "answer_schema": projected}


def run_case(args):
    case_path = args.case.resolve()
    case = read(case_path)
    pdf = case_path.parent / case["pdf"]
    doc = Document.read(pdf)
    task = compact(case_request(case_path, case))
    tokenizer = None
    if args.tokenizer:
        from tokenizers import Tokenizer
        tokenizer = Tokenizer.from_file(str(args.tokenizer))
    budget = Budget(args.input_budget, tokenizer)
    manifest = {"pdf": pdf.name, "pdf_sha256": sha(pdf.read_bytes()), "request": json.loads(task),
                "model": headless.MODEL, "reasoning": "low", "encoder": REVISION,
                "budget": budget.size, "unit": "tokenizer tokens" if tokenizer else "Unicode characters",
                "tokenizer_sha256": sha(args.tokenizer.read_bytes()) if tokenizer else None,
                "map_overlap_chars": args.overlap, "max_rag_queries": args.max_queries,
                "source_sha256": {p.name: sha(p.read_bytes()) for p in
                                  [Path(__file__), HERE/"reading.py", HERE/"passages.py", Path(headless.__file__)]}}
    out = args.out
    manifest_path = out / "manifest.json"
    if manifest_path.exists() and read(manifest_path) != manifest:
        raise ValueError("Run settings changed. Use a new output folder.")
    write(manifest_path, manifest)
    index = SearchIndex.build(doc, DenseEncoder(), cache=HERE / ".index")
    write(out / "document.json", {"pages": doc.pages, "chunks": doc.describe(index.chunks),
                                  "empty_text_pages": [i for i,p in enumerate(doc.pages,1) if not p.strip()]})
    if args.prepare_only:
        print("Document indexed locally;", len(index.chunks), "query-independent chunks.")
        return True

    def method(name):
        folder = out / name
        trace = {}
        counts = {}
        records_lock = threading.Lock()
        def ask(tag, message, limited=True):
            size = budget.count(message)
            if limited:
                budget.check(message)
            write(folder / "requests" / (tag + ".json"), {"input": message, "input_units": size})
            t = headless.invoke(folder/"calls"/(tag+".json"), message)
            if any("compact" in e.get("type", "") or "compact" in e.get("item", {}).get("type", "")
                   for e in t["events"]):
                raise ValueError("Reader reported context compaction.")
            with records_lock:
                counts[tag] = {"input_units": size, "usage": t["usage"], "seconds": t["seconds"]}
            return t["values"]
        try:
            if name == "full":
                value = full_read(doc, task, ask)
            elif name == "rag":
                value = rag(doc, index, task, ask, budget, args.max_queries, trace)
            else:
                value = divide(doc, task, ask, budget, args.overlap, args.workers, trace)
            record = {"status": "ok", "answer": value}
        except (OSError, RuntimeError, KeyError, TypeError, ValueError, subprocess.TimeoutExpired) as exc:
            record = {"status": "failed", "reason": str(exc)[:900]}
        record["completed_calls"] = len(counts)
        record["max_input_units"] = max((v["input_units"] for v in counts.values()), default=0)
        record["usage"] = dict(sum((Counter(v["usage"]) for v in counts.values()), Counter()))
        write(folder / "trace.json", {**trace, "calls": counts})
        write(folder / "result.json", record)
        print(name, record["status"], "calls", len(counts), "peak", record["max_input_units"],
              record.get("reason", ""), flush=True)
        return name, record

    with ThreadPoolExecutor(max_workers=3) as pool:
        results = dict(pool.map(method, ("full", "rag", "divide")))
    write(out / "results.json", results)
    return all(v["status"] == "ok" for v in results.values())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--input-budget", type=int, default=10000)
    parser.add_argument("--tokenizer", type=Path, help="count units with this tokenizer.json; default: characters")
    parser.add_argument("--overlap", type=int, default=150, help="map overlap in source characters")
    parser.add_argument("--max-queries", type=int, default=8)
    parser.add_argument("--workers", type=int, default=3)
    parser.add_argument("--prepare-only", action="store_true")
    args = parser.parse_args()
    if args.max_queries < 1 or args.workers < 1:
        parser.error("max-queries and workers must be positive")
    args.out.mkdir(parents=True, exist_ok=True)
    with (args.out / ".lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        return 0 if run_case(args) else 1


if __name__ == "__main__":
    raise SystemExit(main())

