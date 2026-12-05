"""Inventory observable RAG/supervisor behavior, without asserting a failure mechanism."""
from collections import Counter
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parents[1]))
from study import read
from run import write


def main():
    stages=Counter(); labels=Counter(); flagged=[]; subsets={}
    for item in read(ROOT/"design.json")["cases"]:
        d=ROOT/item["case"]
        if not (d/"results.json").exists():
            continue
        outputs=read(d/"results.json")
        rag=outputs["rag"]
        rt=read(d/"rag/trace.json"); queries=rt["lookups"]
        calls=[(q['tool'],q['argument']) for q in queries]
        observations=[]
        if len(calls)!=len(set(calls)):
            observations.append("rag_repeated_identical_tool_and_argument")
        if rag["status"]!="ok" and "another lookup" in rag.get("reason",""):
            observations.append("rag_limit_requested_another_lookup")
        if rag["status"]=="ok" and rag.get("answer") is None:
            observations.append("rag_submitted_null")
        if any(q.get("error") for q in queries):
            observations.append("rag_lookup_returned_error")
        if len(calls)==0:
            observations.append("rag_no_executed_lookup")
        dt=read(d/"divide/trace.json")
        levels=dt.get("collapse_groups",[])
        if levels:observations.append("divide_used_intermediate_compression")
        sup=outputs["divide"]
        nonempty=None
        if sup["status"]=="ok" and sup.get("answer") is None:
            observations.append("supervisor_submitted_null")
            notes=[read(f)["values"].get("notes","").strip() for f in (d/"divide/calls").glob('map-*.json') if not f.name.endswith('.failure.json')]
            nonempty=sum(bool(n) for n in notes)
            if nonempty:
                observations.append("supervisor_null_with_nonempty_map_notes")
            if any(outputs[m]["status"]=="ok" and outputs[m].get("answer") is not None for m in ["full","rag"]):
                observations.append("supervisor_null_other_reader_submitted_value")
        stages["cases"]+=1
        for tag in observations:labels[tag]+=1
        if observations:flagged.append(dict(case=d.name,flags=observations,executed_queries=len(calls),nonempty_map_notes=nonempty,collapse_groups=levels))
    write(ROOT/"observations.json",dict(definition="Each category counts cases, with overlap. Nonempty notes can explicitly say evidence is missing. A null may be correct. These flags are diagnostic leads only.",cases=stages['cases'],counts=dict(labels),flags=flagged))
    print(stages['cases'],dict(labels))

if __name__=="__main__":
    main()
