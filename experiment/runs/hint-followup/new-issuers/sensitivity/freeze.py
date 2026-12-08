"""Freeze the one-sentence scope-wording change and reference the original frozen targets."""
import hashlib
import json
from pathlib import Path
HERE=Path(__file__).resolve().parent
BASE=HERE.parent
digest=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
old=json.loads((BASE/"questions.json").read_text())
explicit="For each period give the consolidated company and each named business grouping in the issuer's operating segment results, including any group of other businesses."
implicit="For each period give all applicable revenue records."
jobs={}
for key,data in old.items():
    if key.endswith("-revenue"):
        q=data["request"]["question"]
        assert q.count(explicit)==1
        data["request"]["question"]=q.replace(explicit,implicit)
        jobs[key]=data
(HERE/"questions.json").write_text(json.dumps(jobs,indent=2)+"\n")
assert digest(HERE/"domain.txt")==digest(BASE/"domain.txt")
(HERE/"manifest.json").write_text(json.dumps({"changed_from":explicit,"changed_to":implicit,
   "unchanged_label_instruction":'Use "Consolidated" for the company and the printed names for businesses.',
   "arms":["rag","rag-domain"],"cases":list(jobs),"original_input_hashes":{n:digest(BASE/n) for n in ["gold.json","aliases.json","domain.txt","questions.json","score.py","run_new.py","frozen.json"]},
   "sensitivity_input_hashes":{n:digest(HERE/n) for n in ["questions.json","domain.txt","PREREG.md"]}},indent=2)+"\n")
