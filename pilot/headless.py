"""Run the previously fixed pilot inputs through fresh, event-audited Codex sessions."""
import concurrent.futures as cf
import hashlib
import json
import os
import subprocess
import tempfile
import time
from pathlib import Path

import run

ROOT = run.HERE / "headless-results"
MODEL = "gpt-6.2-sol"
NULL_STRING = {"type":["string","null"]}


def digest(text):
    return hashlib.sha256(text.encode()).hexdigest()


def strict_object(properties):
    return {"type":"object","properties":properties,"required":list(properties),"additionalProperties":False}


def output_schema(fields):
    properties = {}
    for k, field in fields.items():
        if field.get("type") != "array":
            properties[k] = NULL_STRING
        elif field["items"]["type"] == "object":
            props = {k:({"type":"string"} if k=="name" else NULL_STRING) for k in field["items"]["properties"]}
            properties[k] = {"type":"array","items":strict_object(props)}
        else:
            properties[k] = {"type":"array","items":{"type":"string"}}
    return strict_object(properties)


def transport_notice(item):
    return item["type"]=="error" and item.get("message","").startswith("Falling back from WebSockets to HTTPS transport.")


def completed_trace(events, returncode, fingerprint, elapsed):
    items = [v["item"] for v in events if "item" in v]
    unexpected = [it["type"] for it in items if it["type"] not in {"agent_message","reasoning"} and not transport_notice(it)]
    finished = [v for v in events if v["type"]=="turn.completed"]
    messages = [it["text"] for it in items if it["type"]=="agent_message"]
    if returncode or unexpected or len(finished)!=1 or not messages or events[-1]["type"]!="turn.completed":
        raise RuntimeError(f"exit {returncode}, unexpected items {unexpected}, {str(events[-1:])[:240]}")
    raw = messages[-1]
    if raw.lstrip().startswith("```"):
        raw = raw.strip().split("\n",1)[1].rsplit("```",1)[0].strip()
    return dict(model=MODEL,fingerprint=fingerprint,events=events,seconds=round(elapsed,2),
                usage=finished[0]["usage"],values=json.loads(raw),tool_actions=unexpected)


def invoke(path, prompt, schema=None):
    fingerprint = digest(json.dumps([MODEL,"low",prompt,schema],ensure_ascii=False))
    if path.exists():
        old = json.loads(path.read_text())
        if old["fingerprint"] != fingerprint:
            raise ValueError("Mismatched cached input at " + str(path))
        return old
    with tempfile.TemporaryDirectory(prefix="codex-field-") as scratch:
        cmd = ["codex","-a","never","exec","--ephemeral","--ignore-user-config","--skip-git-repo-check",
               "-s","read-only","-m",MODEL,"-c",'model_reasoning_effort="low"',"-C",scratch,"--json"]
        if schema:
            sp = Path(scratch)/"output-schema.json"
            sp.write_text(json.dumps(schema))
            cmd.extend(["--output-schema",str(sp)])
        begin = time.monotonic()
        call = subprocess.run(cmd+["-"],input=prompt,text=True,capture_output=True,timeout=150,cwd=scratch)
        elapsed = time.monotonic()-begin
    events = [json.loads(l) for l in call.stdout.splitlines() if l.strip()]
    try:
        trace=completed_trace(events,call.returncode,fingerprint,elapsed)
    except (RuntimeError, ValueError):
        run.write(path.with_suffix(".failure.json"),{"events":events,"exit":call.returncode,
                  "fingerprint":fingerprint,"stderr_tail":call.stderr[-1000:],"seconds":elapsed})
        raise
    run.write(path,trace)
    return trace


def extract(task):
    folder,tag,fields,text = task
    prompt = (run.SYSTEM+" Return JSON only. Answer directly without using tools.\nFields:\n"+
              json.dumps(run.for_model(fields),ensure_ascii=False)+"\n\nDocument text:\n"+text)
    trace = invoke(folder/"calls"/(tag+".json"),prompt,output_schema(fields))
    return folder.name,tag,trace["seconds"]


def main():
    start = time.time()
    design = json.loads((run.OUT/"design.json").read_text())
    for key in ["model_digest","context","seed","temperature","max_output"]:
        design.pop(key,None)
    design.update(model=MODEL,reasoning_effort="low",tokenizer_for_chunks_and_gold=run.MODEL,
                  backend="codex exec, ephemeral, no session resume, no tools admitted in event log")
    run.write(ROOT/"design.json",design)
    jobs = []
    for relative in design["selected"]:
        pdf=run.DATA/relative
        folder=ROOT/pdf.stem
        inp=json.loads((run.OUT/pdf.stem/"inputs.json").read_text())
        text,pages=run.read_pdf(pdf)
        assert digest(text)==inp["parsed_sha256"] and pages==inp["pages"]
        run.write(folder/"inputs.json",inp)
        fields=inp["schema"]
        chunks=[text[a:b] for a,b in inp["spans"]]
        jobs.append((folder,"full",fields,text))
        jobs.extend((folder,"rag-"+k,{k:fields[k]},chunks[i]) for k,i in inp["rag_selection"].items())
        jobs.extend((folder,f"chunk-{i:02}",fields,chunk) for i,chunk in enumerate(chunks))
    full=[j for j in jobs if j[1]=="full"]
    probes=[min(full,key=lambda j:len(j[3])),max(full,key=lambda j:len(j[3]))]
    with cf.ThreadPoolExecutor(2) as pool:
        seconds=[v[2] for v in pool.map(extract,probes)]
    workers=6 if max(seconds)<60 else 4
    print("Short and long full-document probes (s):",seconds,"workers:",workers,flush=True)
    remaining=[j for j in jobs if (j[0],j[1]) not in {(p[0],p[1]) for p in probes}]
    with cf.ThreadPoolExecutor(workers) as pool:
        pending=[pool.submit(extract,j) for j in remaining]
        for n,f in enumerate(cf.as_completed(pending),3):
            name,tag,sec=f.result()
            if n%10==0 or n==len(jobs):
                print(n,"/",len(jobs),name,tag,sec,flush=True)
    for relative in design["selected"]:
        folder=ROOT/Path(relative).stem
        inp=json.loads((folder/"inputs.json").read_text())
        def value(tag):
            return json.loads((folder/"calls"/(tag+".json")).read_text())["values"]
        rag={k:value("rag-"+k)[k] for k in inp["schema"]}
        parts=[value(f"chunk-{i:02}") for i in range(len(inp["spans"]))]
        run.write(folder/"predictions.json",{"full":value("full"),"rag":rag,"merge":run.merge(parts,inp["schema"])})
    run.write(ROOT/"timing.json",{"launch_unix":start,"finish_unix":time.time(),"workers":workers,"calls":len(jobs)})


if __name__=="__main__":
    main()
