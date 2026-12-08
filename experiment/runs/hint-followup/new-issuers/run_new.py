"""Run the frozen paired new-issuer experiment. Raw runner inputs exclude gold."""
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed
import hashlib
import json
from pathlib import Path
import sys
from threading import Event

HERE = Path(__file__).resolve().parent
EXPERIMENT = HERE.parents[2]
sys.path[:0] = [str(EXPERIMENT), str(EXPERIMENT/"runs"/"batch-05")]
import study, reading, run_batch
from passages import REVISION
from run import write
read = lambda p: json.loads(p.read_text())
digest = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
design = read(HERE/"questions.json")
frozen = read(HERE/"frozen.json")
for filename in ["questions.json","domain.txt","PREREG.md"]:
    assert digest(HERE/filename) == frozen["hashes"][filename]
assert (HERE/"domain.txt").read_bytes() == (EXPERIMENT/"runs"/"hint-variant"/"hints"/"domain.txt").read_bytes()
documents = {}
for issuer, item in frozen["inputs"].items():
    pdf = HERE/item["file"]
    assert digest(pdf) == item["sha256"]
    documents[issuer] = run_batch.read_pdf(pdf)
stop = Event()
def run(arm, key):
    if stop.is_set():
        return key,arm,"paused"
    dest = HERE / "results" / key / arm
    if (dest/"result.json").is_file():
        past = read(dest/"result.json")
        if past["status"] != "technical_error":
            return key,arm,past["status"]
    item = design[key]
    doc = documents[item["issuer"]]
    task = reading.compact(item["request"])
    hint = (HERE/"domain.txt").read_text().strip() if arm.endswith("domain") else ""
    if hint:
        task += "\nGuidance: "+hint
    budget = reading.Budget(10000)
    manifest = dict(arm=arm, case=key, model=study.headless.MODEL,reasoning="low",max_rag_queries=8,
                    budget=10000,unit="Unicode characters",encoder=REVISION,request=item["request"],hint=hint,
                    source=frozen["inputs"][item["issuer"]],text_sha256=hashlib.sha256(doc.text.encode()).hexdigest())
    write(dest/"manifest.json",manifest)
    counts, trace = {}, {}
    def ask(tag,message,limited=True):
        if stop.is_set():
            raise RuntimeError("Paused after service error")
        if limited:
            budget.check(message)
        write(dest/"requests"/(tag+".json"), {"input":message,"input_units":budget.count(message)})
        response = study.headless.invoke(dest/"calls"/(tag+".json"), message)
        if any("compact" in ev.get("type","") or "compact" in ev.get("item",{}).get("type","") for ev in response["events"]):
            raise RuntimeError("Reader reported context compaction")
        counts[tag]={"input_units":budget.count(message),"seconds":response["seconds"],"usage":response["usage"]}
        return response["values"]
    try:
        if arm.startswith("full"):
            answer=reading.full_read(doc,task,ask)
        else:
            index=run_batch.build_index(doc,run_batch.get_encoder(),HERE/"index")
            answer=reading.rag(doc,index,task,ask,budget,8,trace)
        record={"status":"ok","answer":answer}
    except reading.BudgetError as exc:
        record={"status":"no_submission","reason":str(exc)}
    except Exception as exc:
        text=str(exc)
        for f in dest.glob("calls/*.failure.json"):
            text+=(f.read_text()[-16000:])
        if any(x in text.lower() for x in ["usage_limit","insufficient_quota","hit your","usage limit"]):
            stop.set()
        record={"status":"technical_error","reason":str(exc)}
    record["usage"]=dict(sum((Counter(x["usage"]) for x in counts.values()),Counter()))
    record["completed_calls"]=len(counts)
    write(dest/"trace.json",{**trace,"calls":counts})
    write(dest/"result.json",record)
    return key,arm,record["status"]
if __name__=="__main__":
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument("--workers",type=int,default=5)
    args=parser.parse_args()
    jobs=[(arm,key) for key in design for arm in ("full","rag","full-domain","rag-domain")]
    with ThreadPoolExecutor(args.workers) as ex:
        fs=[ex.submit(run,*job) for job in jobs]
        for i,f in enumerate(as_completed(fs),1):
            print(i,len(jobs),*f.result(),flush=True)
