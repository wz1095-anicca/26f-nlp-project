"""Use the same two readers and headless wrapper as the prior issuer extension."""
import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
import hashlib
import json
import os
from pathlib import Path
import random
import sys

OUT=Path(__file__).resolve().parent
OLD=OUT.parent/"new-issuers"
sys.path.insert(0,str(OLD))
# run_new imports the original pilot module named run. Keep this entrypoint's directory
# out of the import path during that import to avoid shadowing the pilot module.
sys.path=[s for s in sys.path if Path(s or ".").resolve()!=OUT]
import run_new as reader

def load(path):
    return json.loads(path.read_text())

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--workers",type=int,default=6)
    args=parser.parse_args()
    frozen=load(OUT/"frozen.json")
    for file,expected in frozen["files"].items():
        assert hashlib.sha256((OUT/file).read_bytes()).hexdigest()==expected
    for issuer,expected in frozen["pdfs"].items():
        assert expected==reader.frozen["inputs"][issuer]["sha256"]
    reader.design=load(OUT/"questions.json")
    for rep in (1,2):
        reader.HERE=OUT/f"rep-{rep}"
        reader.HERE.mkdir(exist_ok=True)
        for name,target in (("domain.txt",OUT/"domain.txt"),("sources",OLD/"sources"),("index",OLD/"index")):
            link=reader.HERE/name
            if not link.exists():
                link.symlink_to(os.path.relpath(target,link.parent))
            assert link.resolve()==target.resolve()
        jobs=[(arm,key) for key,question in reader.design.items()
              if rep==1 or question["request"]["field"].startswith("income_statement.")
              for arm in ("rag","rag-domain")]
        random.Random(20261208+rep).shuffle(jobs)
        with ThreadPoolExecutor(args.workers) as pool:
            tasks=[pool.submit(reader.run,arm,key) for arm,key in jobs]
            for task in as_completed(tasks):
                print(rep,*task.result(),flush=True)
        if reader.stop.is_set():
            raise SystemExit("Service limit reported; completed traces retained.")
    statuses=[load(f)["status"] for f in OUT.glob("rep-*/results/*/*/result.json")]
    assert len(statuses)==36 and all(s in ("ok","no_submission") for s in statuses),statuses
if __name__=="__main__":
    main()
