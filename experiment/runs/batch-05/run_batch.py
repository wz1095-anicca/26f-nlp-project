"""Run frozen, separate questions through the existing readers with bounded concurrency."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import fcntl
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import sys
import threading
import time
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parent
EXPERIMENT = ROOT.parents[1]
sys.path.insert(0, str(EXPERIMENT))
import study
from passages import Document, SearchIndex, DenseEncoder
from run import write

lock = threading.RLock()
encoder = None
index_cache = {}
native_read = Document.read
native_build = SearchIndex.build
native_invoke = study.headless.invoke
pause = threading.Event()
cli_slots = threading.Semaphore(16)


def read_pdf(path):
    try:
        return native_read(path)
    except ValueError as exc:
        if "no extractable text" not in str(exc).lower():
            raise
        ocr = ROOT / "ocr" / (path.stem + ".json")
        if not ocr.exists():
            raise FileNotFoundError("Pending shared OCR input: " + path.name) from exc
        data = study.read(ocr)
        assert data["source_sha256"] == hashlib.sha256(path.read_bytes()).hexdigest()
        assert data["pages"] and all(isinstance(p, str) and p.strip() for p in data["pages"])
        return Document(data["pages"])


def get_encoder():
    global encoder
    with lock:
        if encoder is None:
            encoder = DenseEncoder()
        return encoder


def build_index(doc, model, cache):
    key = hashlib.sha256(doc.text.encode()).hexdigest()
    with lock:
        if key not in index_cache:
            index = native_build(doc, model, cache=cache)
            original_rank = index.rank
            def rank(query):
                with lock:
                    return original_rank(query)
            index.rank = rank
            index_cache[key] = index
        return index_cache[key]


class Paused(BaseException):
    pass


def model_call(path, prompt, schema=None):
    with cli_slots:
        if pause.is_set():
            raise Paused()
        try:
            return native_invoke(path, prompt, schema)
        except (RuntimeError, ValueError) as exc:
            failure = path.with_suffix(".failure.json")
            recorded = failure.read_text() if failure.exists() else ""
            service = str(exc) + recorded[-14000:]
            capacity = re.search(r"usage limit|usage_limit_reached|insufficient_quota|out of credits|hit your.*limit", service, re.I)
            if capacity:
                with lock:
                    if not pause.is_set():
                        write(ROOT/"service-pause.json",{"failure":str(failure.relative_to(ROOT)), "trigger":capacity.group(0),"time":time.time()})
                    pause.set()
                raise Paused() from exc
            raise


def run_item(row):
    if pause.is_set():
        return
    name = row["case"]
    folder = ROOT / name
    folder.mkdir(exist_ok=True)
    with (folder/".lock").open("a") as guard:
        fcntl.flock(guard, fcntl.LOCK_EX)
        if (folder/"results.json").exists():
            return
        if shutil.disk_usage(ROOT).free < 3 * 1024**3:
            pause.set()
            raise Paused()
        args = SimpleNamespace(case=ROOT/"cases"/(name+".json"),out=folder,input_budget=10000,
                               overlap=150,workers=3,max_queries=8,tokenizer=None,prepare_only=False)
        try:
            study.run_case(args)
        except Paused:
            return
        except Exception as exc:
            write(folder/"preparation-status.json",dict(stage="case preparation or runner",error=type(exc).__name__,reason=str(exc)[:700]))
            return


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--case-workers",type=int,default=7)
    opts=parser.parse_args()
    study.Document.read=staticmethod(read_pdf)
    study.DenseEncoder=get_encoder
    study.SearchIndex.build=staticmethod(build_index)
    study.headless.invoke=model_call
    rows=study.read(ROOT/"design.json")["cases"]
    with (ROOT/".batch.lock").open("a") as guard:
        fcntl.flock(guard, fcntl.LOCK_EX | fcntl.LOCK_NB)
        with ThreadPoolExecutor(opts.case_workers) as pool:
            list(pool.map(run_item, rows))
    return int(pause.is_set())


if __name__=="__main__":
    raise SystemExit(main())
