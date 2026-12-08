"""Supplement following the four numeric diagnostics, using the historical full-field request."""
import concurrent.futures
import json
import random
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

from trial import DATA, HERE, ROOT, sha, write

OUT = HERE / "original-field"
ARCHIVE = ROOT / "experiment/runs/hint-variant/full/held_out-mck-income_statement-restructuring_charge/full/requests/full.json"
PERIODS = ("FY2025 Q2", "FY2025 H1")


def prepare():
    if (OUT / "manifest.json").exists():
        raise SystemExit("Original-field design already frozen.")
    archived = json.loads(ARCHIVE.read_text())["input"]
    prefix = archived[:archived.index("[PDF page 1]")]
    def page(n):
        return archived[archived.index(f"[PDF page {n}]"):archived.index(f"[PDF page {n+1}]")].rstrip()
    evidence = archived[archived.index("[PDF page 13]"):archived.index("[PDF page 15]")].rstrip()
    mdna = page(42)
    paragraph = mdna[mdna.index("Restructuring Initiatives\n"):mdna.index("\nDuring the second quarter of fiscal 2025, we approved")]
    competing = "[PDF page 42]\n" + paragraph
    word_count = len(paragraph.split())
    cover = page(1).split("\n",1)[1]
    neutral = "[PDF page 1]\n" + cover[:list(re.finditer(r"\S+",cover))[word_count-1].end()]
    assert len(competing.split()) == len(neutral.split())
    assert "$234 million" in evidence and "$171 million" in competing and "$244 million" in evidence and "$181 million" in competing
    tasks = []
    ground = json.loads((DATA / "mck_10q_fy2025q2.gold.json").read_text())["income_statement"]["restructuring_charge"]
    expected = {r["data_period"]:r["value"] for r in ground if r["segment_type"]=="company" and r["data_period"] in PERIODS}
    assert expected == {"FY2025 Q2":234}
    for arm, extra in (("evidence",None),("competing",competing),("neutral",neutral)):
        for repeat in range(1,5):
            blocks = [evidence] if extra is None else ([extra,evidence] if repeat%2 else [evidence,extra])
            prompt = prefix+"\n\n".join(blocks)
            identifier = f"{arm}-{repeat}"
            file = OUT/"prompts"/(identifier+".txt")
            file.parent.mkdir(parents=True,exist_ok=True)
            file.write_text(prompt)
            tasks.append(dict(id=identifier,arm=arm,repeat=repeat,sha256=sha(prompt.encode()),
                              added_position=("first" if repeat%2 else "last") if extra else "only"))
    random.Random(202612071).shuffle(tasks)
    write(OUT/"manifest.json",dict(frozen_utc=datetime.now(timezone.utc).isoformat(),archived_request=str(ARCHIVE.relative_to(ROOT)),
          archived_sha256=sha(ARCHIVE.read_bytes()), model="gpt-6.2-sol", reasoning="low", hint="original Full, no additional hint",
          evidence_pages=[13,14], competing_page=42, additional_body_words=word_count, gold_rows=ground, expected_in_benchmark=expected, source_reported_half_year=244,
          competing_company_values={"FY2025 Q2":171,"FY2025 H1":181}, schedule=tasks,
          primary="Primary: ExtractBench Q2 company row equals 234 million USD. Supplemental: H1 company total equals source-reported 244 million USD (absent from gold). Retain omissions/conflicts. Descriptive secondary strict matched-record F1 against incomplete gold."))
    print("Frozen",len(tasks),"original-field calls")


def run():
    sys.path.insert(0,str(ROOT/"pilot"))
    import headless
    data=json.loads((OUT/"manifest.json").read_text())
    def one(row):
        p=(OUT/"prompts"/(row["id"]+".txt")).read_text()
        assert sha(p.encode())==row["sha256"]
        trace=headless.invoke(OUT/"calls"/(row["id"]+".json"),p)
        print(row["id"],len(trace["values"]["answer"]),flush=True)
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        list(pool.map(one,data["schedule"]))


def score():
    from collections import Counter
    data=json.loads((OUT/"manifest.json").read_text())
    rows,threads=[],set()
    for row in data["schedule"]:
        trace=json.loads((OUT/"calls"/(row["id"]+".json")).read_text())
        prompt=(OUT/"prompts"/(row["id"]+".txt")).read_text()
        assert trace["fingerprint"]==sha(json.dumps(["gpt-6.2-sol","low",prompt,None],ensure_ascii=False).encode()) and not trace['tool_actions']
        tid,=[e['thread_id'] for e in trace['events'] if e['type']=='thread.started']
        assert tid not in threads
        threads.add(tid)
        answer=trace["values"]["answer"]
        values={}
        raw_amounts={}
        for period in PERIODS:
            raw_amounts[period]=[r.get("value") for r in (answer or []) if (r.get("data_period"),r.get("segment_type"),r.get("unit"),r.get("scale"))==(period,"company","USD",1000000)]
            values[period]=[r.get("value") for r in (answer or []) if (r.get("data_period"),r.get("segment_type"),r.get("unit"),r.get("scale"),r.get("metric_type"))==(period,"company","USD",1000000,"actual")]
        def count(records):
            return Counter(json.dumps(record, ensure_ascii=False, sort_keys=True) for record in records)
        gold=data["gold_rows"]
        matched=sum((count(gold)&count(answer or [])).values())
        f1=2*matched/(len(gold)+len(answer or []))
        rows.append(dict(row,company_values=raw_amounts,company_values_with_actual_metric_type=values,matched=matched,n_gold=len(gold),n_answer=len(answer or []),strict_f1=f1,thread_id=tid))
    for row in sorted(rows,key=lambda r:r["id"]):
        print(row["id"],row["company_values"],row["matched"],row["n_answer"],round(row["strict_f1"],3))
    write(OUT/"scores.json",dict(unique_threads=len(threads),results=rows))


if __name__=="__main__":
    {"prepare":prepare,"run":run,"score":score}[sys.argv[1]]()
