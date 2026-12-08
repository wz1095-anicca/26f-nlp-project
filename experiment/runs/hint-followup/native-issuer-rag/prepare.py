import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys

OUT = Path(__file__).resolve().parent
OLD = OUT.parent / "new-issuers"
EXP = OUT.parents[2]
sys.path.insert(0, str(EXP))
import study

def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def write(path, value):
    path.write_text(json.dumps(value, indent=2) + "\n")

# Canonical order for flows is 2023Q2, 2024Q2, 2023H1, 2024H1.
tables = {
 "alphabet": (32,5,{
  "company": ([74604,84742,144391,165281],[21838,27425,39253,52897]),
  "Google Services": ([66285,73928,128246,144326],[23454,29674,45191,57571]),
  "Google Cloud": ([8031,10347,15485,19921],[395,1172,586,2072]),
  "Other Bets": ([285,365,573,860],[-813,-1134,-2038,-2154])},
  [24048,27225],[402392,414770]),
 "amazon": (19,6,{
  "company": ([134383,147977,261741,291290],[7681,14672,12455,29979]),
  "North America": ([82546,90033,159427,176374],[3211,5065,4109,10048]),
  "International": ([29697,31663,58820,63598],[-895,273,-2142,1176]),
  "AWS": ([22140,26281,43494,51318],[5365,9334,10488,18755])},
  [73387,71178],[527854,554818]),
 "meta": (28,6,{
  "company": ([31999,39071,60645,75527],[9392,14847,16619,28665]),
  "Family of Apps": ([31723,38718,60029,74734],[13131,19335,24351,36999]),
  "Reality Labs": ([276,353,616,793],[-3739,-4488,-7732,-8334])},
  [41862,32045],[229623,230238])
}
if __name__ == "__main__":
    if (OUT/"frozen.json").exists():
        raise SystemExit("Design already frozen.")
    schema = EXP.parent/"sources/extract-bench/dataset/finance/10kq/10kq-schema.json"
    questions, gold, docs = {}, {}, {}
    prior_gold=json.loads((OLD/"gold.json").read_text())
    for issuer,(flowpage,stockpage,segments,cash,assets) in tables.items():
        pdf=OLD/"sources"/(issuer+"-2024q2.pdf")
        docs[issuer]=digest(pdf)
        for tag,field,page in [("revenue","income_statement.revenue",flowpage),("operating-income","income_statement.operating_income",flowpage),("cash","balance_sheet.cash",stockpage),("total-assets","balance_sheet.total_assets",stockpage)]:
            key=issuer+"-"+tag
            request=study.case_request(OUT/"unused.json",{"field":field,"schema":str(schema)})
            questions[key]={"issuer":issuer,"request":request}
            text=subprocess.check_output(["pdftotext","-f",str(page),"-l",str(page),"-layout",str(pdf),"-"]).decode()
            assert (OLD/"evidence"/f"{issuer}-p{page}.txt").read_text()==text
            flow=field.startswith("income_statement.")
            periods=["2023Q2","2024Q2","2023H1","2024H1"] if flow else ["2023FY","2024Q2"]
            amounts={s:v[int(tag=="operating-income")] for s,v in segments.items()} if flow else {"company":cash if tag=="cash" else assets}
            rows=[]
            for name,values in amounts.items():
                source_values=values if issuer!="meta" else ([values[1],values[0],values[3],values[2]] if flow else list(reversed(values)))
                encoded=[f"({-v:,})" if v<0 else f"{v:,}" for v in source_values]
                numrow=r"(?<![\d,])"+r"\s+\$?\s*".join(re.escape(v) for v in encoded)+r"(?![\d,])"
                assert any(re.search(numrow,line) for line in text.splitlines()),(key,name,encoded)
                for period,value in zip(periods,values):
                    rows.append(dict(entity=name,period=period,usd_millions=value))
            if key in prior_gold:
                prior={(r["business"].replace("Consolidated","company"),r["period_end"][:4]+"Q2",r["usd_millions"]) for r in prior_gold[key]["records"]}
                assert prior <= {(r["entity"],r["period"],r["usd_millions"]) for r in rows}
            gold[key]={"page":page,"field":field,"records":rows}
    assert len(questions)==12 and sum(len(v["records"]) for v in gold.values())==100
    for f in (EXP/"runs/hint-variant/full").glob("held_out-*/manifest.json"):
        prior=json.loads(f.read_text())["request"]
        for field in [q["request"] for q in questions.values() if q["request"]["field"]==prior.get("field")]:
            assert field==prior
    write(OUT/"questions.json",questions);write(OUT/"gold.json",gold)
    (OUT/"domain.txt").write_bytes((EXP/"runs/hint-variant/hints/domain.txt").read_bytes())
    (OUT/"aliases.json").write_bytes((OLD/"aliases.json").read_bytes())
    write(OUT/"frozen.json",{"pdfs":docs,"schema_sha256":digest(schema),"files":{f:digest(OUT/f) for f in ("questions.json","gold.json","domain.txt","aliases.json","protocol.md")} })
    print("Frozen",len(questions),"questions,",sum(len(v["records"])for v in gold.values()),"reference rows.")
