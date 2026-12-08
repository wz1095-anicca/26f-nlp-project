"""Score the six paired RAG conditions plus verify that only the frozen instruction changed."""
from pathlib import Path
import json
import sys
import hashlib
from statistics import mean
HERE=Path(__file__).resolve().parent
BASE=HERE.parent
sys.path.insert(0,str(BASE))
from score import score
def read(p):
    return json.loads(p.read_text())
def main():
    cases=read(HERE/"questions.json")
    gold=read(BASE/"gold.json")
    old_cases=read(BASE/"questions.json")
    old_scores=read(BASE/"scores.json")["by_case"]
    manifest=read(HERE/"manifest.json")
    scores={}
    total_calls=0
    for k,item in cases.items():
        assert item["request"]["answer_schema"]==old_cases[k]["request"]["answer_schema"]
        oldq=old_cases[k]["request"]["question"]
        assert item["request"]["question"]==oldq.replace(manifest["changed_from"],manifest["changed_to"])
        scores[k]={}
        for arm in manifest["arms"]:
            dest=HERE/"results"/k/arm
            new=read(dest/"result.json")
            m=read(dest/"manifest.json")
            assert m["text_sha256"]==read(BASE/"results"/k/arm/"manifest.json")["text_sha256"]
            entry=dict(status=new["status"],baseline_explicit_f1=old_scores[k][arm]["f1"],calls=new["completed_calls"],usage=new["usage"])
            if new["status"]!="technical_error":
                entry.update(score(new.get("answer"),gold[k]["records"]))
            else:
                entry["reason"]=new["reason"]
            scores[k][arm]=entry
            for q in (dest/"requests").glob("*.json"):
                prompt=read(q)["input"]
                assert len(prompt)<=10000
                call=read(dest/"calls"/q.name)
                sig=hashlib.sha256(json.dumps([m["model"],"low",prompt,None],ensure_ascii=False).encode()).hexdigest()
                assert sig==call["fingerprint"] and not call["tool_actions"]
                total_calls+=1
    summary={}
    for arm in manifest["arms"]:
        rows=[v[arm] for v in scores.values()]
        scored=[v for v in rows if "f1" in v]
        summary[arm]=dict(macro_f1=mean(r["f1"] for r in scored),correct=sum(r["correct"] for r in scored),predicted=sum(r["predicted"] for r in scored),gold=sum(r["gold"] for r in scored),calls=sum(r["calls"] for r in rows))
    (HERE/"scores.json").write_text(json.dumps(dict(by_case=scores,summary=summary,verified_calls=total_calls),indent=2)+"\n")
    print(summary)
    for k,v in scores.items(): print(k,[(a,x["f1"],x["missing"],x["extra"]) for a,x in v.items()])
if __name__=="__main__":main()
