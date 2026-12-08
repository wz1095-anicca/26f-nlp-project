"""Score frozen company and reportable-segment references, and verify actual reader receipts."""
from collections import Counter, defaultdict
from decimal import Decimal, InvalidOperation
import hashlib
import json
from pathlib import Path
import re
from statistics import mean
import sys

OUT=Path(__file__).resolve().parent
sys.path.insert(0,str(OUT.parent/"costs"))
import estimate

def load(p):
    return json.loads(p.read_text())

def norm(s):
    return re.sub(r"[^a-z0-9]","",str(s or "").lower()).removesuffix("segment")

aliases={norm(alias):norm(k) for k,names in load(OUT/"aliases.json").items() for alias in names}
def period(s,stock):
    s=str(s or "").upper().strip().replace("–","-")
    years=set(re.findall(r"(?:19|20)\d{2}",s))
    if len(years)!=1:
        return None
    y=years.pop()
    q2=bool(re.search(r"Q\s*2|2Q|SECOND QUARTER|THREE MONTHS? ENDED (?:ON )?(?:JUN|06)",s))
    h1=bool(re.search(r"H\s*1|1H|YTD|SIX MONTHS|FIRST (?:FISCAL )?HALF|HALF.YEAR",s))
    if stock:
        if re.search(r"12[-/]31|DEC(?:EMBER)?\.? 31|Q4|4Q|YEAR.ENDED",s) or re.fullmatch(r"(?:FY\s*)?"+y,s):
            return y+"FY"
        if q2 or h1 or re.search(r"06[-/]30|JUN(?:E)?\.? 30",s):
            return y+"Q2"
    if q2!=h1:
        return y+("Q2" if q2 else "H1")
    return None

def entity(row):
    k=norm(row.get("segment_type"))
    if k=="company":return "company"
    if k!="business":return None
    s=norm(row.get("segment_name"))
    return aliases.get(s,s)

def amount(row):
    unit=norm(row.get("unit"))
    if unit not in ("usd","usdollars","usdollar","unitedstatesdollars","dollars") and row.get("unit")!="$":
        return None
    v=str(row.get("value","")).strip().replace(",","").replace("−","-").removeprefix("$").strip()
    if v.startswith("(") and v.endswith(")"):v="-"+v[1:-1]
    scale=row.get("scale")
    if scale is None:scale=1
    scale={"millions":1000000,"million":1000000,"thousand":1000,"thousands":1000,"billion":1000000000,"billions":1000000000}.get(str(scale).lower(),scale)
    try:
        a=Decimal(v)*Decimal(str(scale))/Decimal(1000000)
        return a if a.is_finite() else None
    except (InvalidOperation,ValueError):
        return None

def inspect_answer(answer,reference):
    expected={(r["period"],norm(r["entity"])):r["usd_millions"] for r in reference["records"]}
    assert len(expected)==len(reference["records"])
    candidates=defaultdict(set)
    raw=answer if isinstance(answer,list) else []
    other=0
    for item in raw:
        if not isinstance(item,dict):
            other+=1;continue
        k=period(item.get("data_period"),reference["field"].startswith("balance_sheet.")),entity(item)
        if str(item.get("metric_type","actual")).lower()!="actual" or k not in expected:
            other+=1;continue
        candidates[k].add(amount(item))
    items=[]
    for (per,name),value in expected.items():
        values=candidates[per,name]
        items.append(dict(period=per,entity=name,wanted=value,matched=values=={Decimal(value)},observed=sorted(map(str,values))))
    return dict(matched=sum(r["matched"] for r in items),reference=len(items),predicted_rows=len(raw),
                outside_audited_keys=other,rows=items)

def summarize(scores,questions):
    result={}
    for key,q in questions.items():
        arms={}
        for arm in ("rag","rag-domain"):
            runs=[r for r in scores if r["case"]==key and r["arm"]==arm]
            arms[arm]=[r["matched"]/r["reference"] for r in runs]
        result[key]=arms
    groups={"segmented":[k for k,q in questions.items() if q["request"]["field"].startswith("income_statement.")],
            "balance":[k for k,q in questions.items() if q["request"]["field"].startswith("balance_sheet.")]}
    output={}
    for group,keys in groups.items():
        selected=[r for r in scores if r["case"] in keys]; out={}
        for arm in ("rag","rag-domain"):
            armruns=[r for r in selected if r["arm"]==arm]
            flat=[row for r in armruns for row in r["rows"]]
            def count_where(cond):
                subset=[x for x in flat if cond(x)]
                return [sum(x["matched"] for x in subset),len(subset)]
            out[arm]={"macro_coverage":mean(mean(result[k][arm]) for k in keys),"records":count_where(lambda x:True),
                      "company":count_where(lambda x:x["entity"]=="company"),"segments":count_where(lambda x:x["entity"]!="company"),
                      "statuses":dict(Counter(r["status"] for r in armruns)),"calls":sum(r["calls"] for r in armruns),
                      "reader_estimate_usd":sum(r["estimate_usd"] for r in armruns)}
        output[group]=out
    return result,output

def main():
    questions=load(OUT/"questions.json"); gold=load(OUT/"gold.json");frozen=load(OUT/"frozen.json")
    for k,v in frozen["files"].items():
        assert hashlib.sha256((OUT/k).read_bytes()).hexdigest()==v
    hint=(OUT/"domain.txt").read_text().strip();sessions=set(); scores=[]; first={}
    for p in sorted(OUT.glob("rep-*/results/*/*/result.json")):
        dest=p.parent;rep=dest.parents[2].name;case=dest.parent.name;arm=dest.name
        result=load(p);state=result["status"];man=load(dest/"manifest.json")
        assert state in ("no_submission","ok"),(p,state,result.get("reason"))
        assert state!="no_submission" or "after 8 queries" in result["reason"]
        assert man["request"]==questions[case]["request"] and man["source"]["sha256"]==frozen["pdfs"][questions[case]["issuer"]]
        assert man["hint"]==("" if arm=="rag" else hint)
        trace=load(dest/"trace.json");result_score=inspect_answer(result.get("answer"),gold[case])
        usd=0;input_tokens=0
        files=sorted((dest/"requests").glob("*.json"))
        assert len(files)==result["completed_calls"]==len(trace["calls"])==len(list((dest/"calls").glob("read-??.json")))
        for f in files:
            s=load(f)["input"]; receipt=load(dest/"calls"/f.name)
            assert len(s)<=10000 and bool(("\nGuidance: "+hint) in s)==(arm=="rag-domain")
            fingerprint=hashlib.sha256(json.dumps([man["model"],"low",s,None],ensure_ascii=False).encode()).hexdigest()
            assert receipt["fingerprint"]==fingerprint and receipt["tool_actions"]==[]
            threads=[e["thread_id"] for e in receipt["events"] if e["type"]=="thread.started"]
            assert len(threads)==1 and threads[0] not in sessions
            sessions.add(threads[0]); n=estimate.tokens(s)
            usd+=estimate.dollars(n,receipt["usage"]["output_tokens"]);input_tokens+=n
            if f.stem=="read-00":first[rep,case,arm]=s
        scores.append(dict(repeat=rep,case=case,arm=arm,status=state,calls=len(files),app_tokens=input_tokens,
                           estimate_usd=usd,**result_score))
    assert len(scores)==36
    for rep,case,arm in first:
        if arm=="rag":
            assert first[rep,case,"rag-domain"].replace("\nGuidance: "+hint,"",1)==first[rep,case,arm]
    by_case,summary=summarize(scores,questions)
    obj={"unique_calls":len(sessions),"by_case_coverage":by_case,"summary":summary,"runs":scores}
    (OUT/"scores.json").write_text(json.dumps(obj,indent=2)+"\n")
    print(json.dumps(summary,indent=1))
    print("Verified sessions",len(sessions))
if __name__=="__main__":main()
