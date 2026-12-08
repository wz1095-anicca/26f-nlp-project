"""Post-hoc diagnostics. Exposes sensitivity to segment typing and multiple company figures."""
from collections import defaultdict
from decimal import Decimal
import json
from statistics import mean
from score import OUT, amount, aliases, load, norm, period

def main():
    reference=load(OUT/"gold.json"); primary=load(OUT/"scores.json")
    comparisons=[]
    for run in primary["runs"]:
        case,arm,rep=(run[k] for k in ("case","arm","repeat"))
        is_flow=reference[case]["field"].startswith("income_statement.")
        answer=load(OUT/rep/"results"/case/arm/"result.json").get("answer") or []
        observed=defaultdict(set)
        for record in answer:
            if not isinstance(record,dict) or str(record.get("metric_type","actual")).lower()!="actual":
                continue
            label=norm(record.get("segment_name"))
            key="company" if norm(record.get("segment_type"))=="company" else aliases.get(label,label)
            observed[period(record.get("data_period"),not is_flow),key].add(amount(record))
        totals=[]
        for r in run["rows"]:
            valid=Decimal(r["wanted"])
            typed_present=str(valid) in r["observed"] or any(Decimal(v)==valid for v in r["observed"] if v!="None")
            named_present=valid in observed[r["period"],r["entity"]]
            totals.append({**r,"typed_present":typed_present,"named_amount_present":named_present})
        comparisons.append({"case":case,"arm":arm,"repeat":rep,"flow":is_flow,"rows":totals})
    output={}
    for arm in ("rag","rag-domain"):
        for group in ("segmented","balance"):
            subset=[x for x in comparisons if x["arm"]==arm and x["flow"]==(group=="segmented")]
            summary={}
            for indicator in ("matched","typed_present","named_amount_present"):
                percase=defaultdict(list)
                for x in subset:percase[x["case"]].append(mean(int(r[indicator]) for r in x["rows"]))
                summary[indicator]=mean(mean(r) for r in percase.values())
            output[arm+"/"+group]=summary
    (OUT/"diagnostics.json").write_text(json.dumps({"macro":output,"cases":comparisons},indent=2)+"\n")
    print(output)
if __name__=="__main__":main()
