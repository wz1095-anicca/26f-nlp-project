"""Summarize and verify completed reader runs. Safe to run while extraction is in progress."""
import argparse
from collections import Counter, defaultdict
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parents[1]))
from passages import Document
from run_batch import read_pdf
from run import write


def load_module(name,path):
    spec=importlib.util.spec_from_file_location(name,path)
    module=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def read(path):
    return json.loads(path.read_text())


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--verify",action="store_true")
    args=parser.parse_args()
    baseline=load_module("prior_audit",ROOT.parent/"expanded-v1/audit.py")
    edges=load_module("prior_edges",ROOT.parent/"batch-04/verify_trace.py")
    baseline.ROOT=ROOT
    Document.read=staticmethod(read_pdf)
    settings=read(ROOT/"design.json")
    groups=defaultdict(Counter)
    state=Counter()
    answers=Counter()
    official=Counter()
    review_rows=[]
    for row in settings["cases"]:
        case=row["case"]
        d=ROOT/case
        f=d/"results.json"
        if not f.exists():
            state["preparation_pending" if (d/"preparation-status.json").exists() else "not_finished"]+=1
            continue
        state["finished"]+=1
        result=read(f)
        audit_file=d/"checked.json"
        if args.verify and not audit_file.exists():
            try:
                stats=baseline.audit(row,settings["reader_source_sha256"])
                links=edges.link_case(d)
                write(d/"steps.json",links)
                write(audit_file,{"verified":True,"methods":stats})
            except Exception as exc:
                write(d/"audit-failure.json",{"type":type(exc).__name__,"reason":str(exc)})
        state["verified"]+=int(audit_file.exists())
        for name,x in result.items():
            if x["status"]=="ok":
                kind="abstention" if x["answer"] is None else "submitted"
            elif "another lookup after" in x.get("reason",""):
                kind="lookup_budget"
            elif "compression made no progress" in x.get("reason",""):
                kind="compression_stall"
            else:
                kind="technical_failure"
            groups[name][kind]+=1
            groups[name]["calls"]+=x["completed_calls"]
        complete=all(x["status"]=="ok" for x in result.values())
        nonempty=complete and all(x["answer"] is not None for x in result.values())
        equivalent=len({json.dumps(x.get("answer"),sort_keys=True) for x in result.values()})==1
        cls="partial_run" if not complete else "all_abstain" if equivalent and not nonempty else "identical" if equivalent else "different_json"
        answers[cls]+=1
        review_rows.append(dict(case=case,domain=row["domain"],class_by_json=cls))
        if (d/"scores.json").exists():official["case_files"]+=1
        if (d/"audit-failure.json").exists() and not audit_file.exists():state["audit_exceptions"]+=1
    out=dict(selected=settings["selected"],case_state=state,methods=dict(groups),json_agreement=answers,scoring=official)
    if args.verify:
        write(ROOT/"progress.json",out)
        write(ROOT/"comparison-index.json",review_rows)
    print(json.dumps(out))
if __name__=="__main__":
    main()
