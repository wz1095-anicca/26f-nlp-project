"""Offline exact-multiset scoring of the experiment. Never used by the live readers."""
from collections import Counter,defaultdict
from decimal import Decimal, InvalidOperation
import json
from pathlib import Path
import re
from statistics import mean
HERE=Path(__file__).resolve().parent
read=lambda name: json.loads((HERE/name).read_text())
ARMS=("full","full-domain","rag","rag-domain")
def normalize(b):
    b=re.sub(r"[^a-z0-9]", "", b.lower())
    return b.removesuffix("segment")
aliases={normalize(s):normalize(name) for name,group in read("aliases.json").items() for s in group}
def record_tuple(row):
    if not isinstance(row,dict) or not isinstance(row.get("business"),str) or not isinstance(row.get("period_end"),str):
        return None
    s=str(row.get("usd_millions")).strip().replace(",","")
    if re.fullmatch(r"\([0-9.]+\)",s):
        s="-"+s[1:-1]
    try:
        v=Decimal(s)
        if not v.is_finite(): return None
    except InvalidOperation:
        return None
    label=normalize(row["business"])
    return aliases.get(label,label),row["period_end"].strip(),v
def score(answer,gold):
    predicted=answer if isinstance(answer,list) else ([] if answer is None else [None])
    keys=Counter(record_tuple(r) for r in predicted)
    targets=Counter(record_tuple(r) for r in gold)
    common=(keys & targets).total()
    matched=keys & targets
    extra=keys-matched
    missing=targets-matched
    fmt=lambda t: list(t[:2])+[str(t[2])] if t else None
    return dict(correct=common,predicted=len(predicted),gold=len(gold),precision=common/len(predicted) if predicted else 0,
                recall=common/len(gold),f1=2*common/(len(predicted)+len(gold)),missing=[fmt(t) for t in missing.elements()],extra=[fmt(t) for t in extra.elements()])
def main():
    gold=read("gold.json")
    scores={}
    for k,item in gold.items():
        scores[k]={}
        for arm in ARMS:
            result=read(f"results/{k}/{arm}/result.json")
            entry=dict(status=result["status"],usage=result["usage"],calls=result["completed_calls"])
            if entry["status"]!="technical_error":
                entry.update(score(result.get("answer"),item["records"]))
            else:
                entry["reason"]=result["reason"]
            scores[k][arm]=entry
    groups={"segment":[k for k in gold if not k.endswith("-cash")],"cash":[k for k in gold if k.endswith("-cash")],"all":list(gold)}
    summary={}
    for group,keys in groups.items():
        summary[group]={}
        for arm in ARMS:
            rows=[scores[k][arm] for k in keys]
            valid=[r for r in rows if "f1" in r]
            summary[group][arm]={"n":len(valid),"statuses":dict(Counter(r["status"] for r in rows)),
                                 **{v:mean(r[v] for r in valid) if valid else None for v in ["precision","recall","f1"]},
                                 "calls":sum(r["calls"] for r in rows),
                                 "usage":dict(sum((Counter(r["usage"]) for r in rows),Counter()))}
        for before,after in [("full","full-domain"),("rag","rag-domain"),("full","rag"),("full-domain","rag-domain")]:
            diffs=[scores[k][after]["f1"]-scores[k][before]["f1"] for k in keys if "f1" in scores[k][after] and "f1" in scores[k][before]]
            summary[group][after+" vs "+before]=dict(wins=sum(d>0 for d in diffs),ties=diffs.count(0),losses=sum(d<0 for d in diffs))
    (HERE/"scores.json").write_text(json.dumps({"by_case":scores,"summary":summary},indent=2)+"\n")
    for k,arms in scores.items():
        print(k,*(f'{v["f1"]:.3f} ({v["correct"]}/{v["gold"]}; {v["predicted"]} ret.)' if "f1" in v else v["status"] for v in arms.values()))
    for k,arms in summary.items():
        print(k,*(f"{v['f1']:.4f}" if v['f1'] is not None else "missing" for a,v in arms.items() if a in ARMS))
if __name__=="__main__":
    main()
