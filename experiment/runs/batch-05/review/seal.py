"""Seal anonymous answers for the prospectively selected source review."""
from pathlib import Path
import json
import random

REVIEW=Path(__file__).resolve().parent
ROOT=REVIEW.parent

def read(path):return json.loads(path.read_text())

def main():
    assignments={}
    packets=[]
    for row in read(REVIEW/"preselected.json"):
        key=row["id"]
        arms=["full","rag","divide"]
        random.Random("batch05/anonymous/2026-12-04/"+key).shuffle(arms)
        assignments[key]=dict(zip("ABC",arms))
        f=ROOT/key/"results.json"
        if not f.is_file():continue
        r=read(f)
        packets.append(dict(id=key,answers={label:{"answer":r[m]["answer"]} if r[m]["status"]=="ok" else {"status":"no submission"} for label,m in assignments[key].items()}))
    for path, data in [(ROOT/"unblind.json",assignments),(REVIEW/"packets.json",packets)]:
        if path.name=="unblind.json" and path.exists():assert read(path)==data
        temp=path.with_suffix('.tmp')
        temp.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n');temp.replace(path)
    print(len(packets),'of',len(assignments),'available')

if __name__=="__main__":main()
