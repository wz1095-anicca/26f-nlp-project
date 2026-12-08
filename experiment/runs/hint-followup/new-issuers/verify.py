"""Verify all persisted paired inputs, outputs, budget limits, call receipts and scoring."""
import hashlib
import json
from pathlib import Path
from score import ARMS
HERE=Path(__file__).resolve().parent
read=lambda path:json.loads(path.read_text())
digest=lambda value:hashlib.sha256(value).hexdigest()
frozen=read(HERE/"frozen.json")
for path,checksum in frozen["hashes"].items():
    assert digest((HERE/path).read_bytes())==checksum,path
for data in frozen["inputs"].values():
    assert digest((HERE/data["file"]).read_bytes())==data["sha256"]
questions=read(HERE/"questions.json")
scores=read(HERE/"scores.json")
cases=calls=0
for key,task in questions.items():
    cases+=1
    text_hashes=set()
    for arm in ARMS:
        out=HERE/"results"/key/arm
        manifest=read(out/"manifest.json")
        result=read(out/"result.json")
        trace=read(out/"trace.json")
        text_hashes.add(manifest["text_sha256"])
        assert task["request"]==manifest["request"] and result["status"]=="ok"
        assert result["completed_calls"]==len(list((out/"requests").glob("*.json")))==len(trace["calls"])
        assert len(trace.get("lookups",[]))<=8
        for request in (out/"requests").glob("*.json"):
            prompt=read(request)["input"]
            receipt=read(out/"calls"/request.name)
            fingerprint=digest(json.dumps([manifest["model"],"low",prompt,None],ensure_ascii=False).encode())
            assert receipt["fingerprint"]==fingerprint and receipt["tool_actions"]==[]
            assert not any("compact" in e.get("type","") or "compact" in e.get("item",{}).get("type","") for e in receipt["events"])
            assert not arm.startswith("rag") or len(prompt)<=10000
            calls+=1
        assert scores["by_case"][key][arm]["f1"]==1
    assert len(text_hashes)==1
    for arm,start in [("rag","read-00"),("full","full")]:
        p=HERE/"results"/key; suffix=Path("requests")/(start+".json")
        plain=read(p/arm/suffix)["input"]; hinted=read(p/(arm+"-domain")/suffix)["input"]
        added="\nGuidance: "+(HERE/"domain.txt").read_text().strip()
        assert hinted.count(added)==1 and hinted.replace(added,"",1)==plain
print(f"{cases} cases × {len(ARMS)} arms verified; {calls} call receipts matched to exact request fingerprints.")
