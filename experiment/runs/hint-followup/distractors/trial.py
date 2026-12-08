"""Diagnostic: exact same evidence with authentic competing or neutral context."""
import concurrent.futures
import hashlib
import json
import random
import re
import subprocess
import sys
from collections import Counter
from datetime import datetime, timezone
from decimal import Decimal
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
DATA = ROOT / "sources/extract-bench/dataset/finance/10kq/pdf+gold"
SCHEMA = {"type": "object", "properties": {"answer": {"type": ["number", "null"]}},
          "required": ["answer"], "additionalProperties": False}
SPECS = [
    ("mck", "income_statement.restructuring_charge", "company", "NA", 234, 171,
     "In the three months ended September 30, 2024, how much did McKesson record in total company-wide restructuring, impairment, and related charges, net, across all expense lines? Give the amount in millions of U.S. dollars.",
     13, [(8, 13)], 42, [(30, 33)]),
    ("nke", "balance_sheet.inventories", "geographic_segment", "North America", 3414, 2421,
     "How much inventory did NIKE report for North America as of November 30, 2024? Give the amount in millions of U.S. dollars.",
     22, [(29, 30), (41, 51)], 22, [(29, 40)]),
    ("csco", "income_statement.revenue", "business_segment", "Product", 10234, 4432,
     "For the three months ended January 25, 2025, what was Cisco's total product revenue across all sales arrangements? Give the amount in millions of U.S. dollars.",
     4, [(7, 18)], 12, [(12, 18)]),
    ("tho", "income_statement.gross_profit", "business_segment", "North American Towable", 91646, 204083,
     "For the three months ended January 31, 2025, how much gross profit did THOR report for the North American Towable segment? Give the amount in thousands of U.S. dollars.",
     30, [(1, 4), (25, 35)], 39, [(1, 4), (25, 35)]),
]
INSTRUCTION = ("Answer the question using only the supplied excerpts from one company's filing. "
               "Return the numeric amount in the requested units, or null if the excerpts do not answer the question. "
               "Return only the JSON object and do not use tools.")
SEED = 20261207


def write(path, record):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(record, ensure_ascii=False, indent=2) + "\n")


def sha(data):
    return hashlib.sha256(data).hexdigest()


def excerpt(pdf, page, ranges):
    text = subprocess.check_output(["pdftotext", "-layout", "-f", str(page), "-l", str(page), str(pdf), "-"]).decode().splitlines()
    return "\n[…]\n".join("\n".join(text[first-1:last]).strip() for first, last in ranges)


def prepare():
    if (HERE / "manifest.json").exists():
        raise SystemExit("Design already frozen.")
    cases, rows = {}, []
    for issuer, field, segtype, segment, target, alt, question, ep, er, dp, dr in SPECS:
        stem = issuer + "_10q_fy2025q2"
        pdf, gold = DATA / (stem + ".pdf"), DATA / (stem + ".gold.json")
        registry = json.loads(gold.read_text())
        category, key = field.split(".")
        records = [r for r in registry[category][key] if r["data_period"] == "FY2025 Q2" and
                   r["metric_type"] == "actual" and r["segment_type"] == segtype and r["segment_name"] == segment]
        assert len(records) == 1 and records[0]["value"] == target
        evidence, competing = excerpt(pdf, ep, er), excerpt(pdf, dp, dr)
        assert f"{target:,}" in evidence and f"{alt:,}" in competing
        wordcount = len(competing.split())
        # Prefix cut at a word boundary, preserving the cover page's original whitespace.
        cover = excerpt(pdf, 1, [(1, 150)])
        tokens = list(re.finditer(r"\S+", cover))
        neutral = cover[:tokens[wordcount-1].end()]
        assert len(neutral.split()) == wordcount
        texts = dict(evidence=evidence, competing=competing, neutral=neutral)
        cases[issuer] = dict(question=question, field=field, gold_record=records[0], competitor_value=alt,
                            pdf=pdf.name, pdf_sha256=sha(pdf.read_bytes()), gold_sha256=sha(gold.read_bytes()),
                            evidence_page=ep, evidence_lines=er, competing_page=dp, competing_lines=dr,
                            neutral_page=1, neutral_prefix_words=wordcount, texts=texts)
        for arm in ("evidence", "competing", "neutral"):
            for repeat in range(1,5):
                blocks = [evidence]
                position = "only"
                if arm != "evidence":
                    position = "first" if repeat % 2 else "last"
                    blocks = [texts[arm], evidence] if position == "first" else [evidence, texts[arm]]
                serialized = "\n\n".join("-----\n" + block + "\n-----" for block in blocks)
                prompt = INSTRUCTION + "\n\nQuestion:\n" + question + "\n\nExcerpts:\n" + serialized
                identifier = f"{issuer}-{arm}-{repeat}"
                prompt_file = HERE / "prompts" / (identifier + ".txt")
                prompt_file.parent.mkdir(exist_ok=True)
                prompt_file.write_text(prompt)
                rows.append(dict(id=identifier,issuer=issuer, arm=arm,repeat=repeat,
                                 added_position=position, prompt_sha256=sha(prompt.encode())))
    random.Random(SEED).shuffle(rows)
    write(HERE / "manifest.json",dict(frozen_utc=datetime.now(timezone.utc).isoformat(), seed=SEED, schema=SCHEMA,
          cases=cases, schedule=rows, declared_primary="Per-item raw answers and exact matches by arm. Contrast adding competing text with same-filing neutral text of equal word count.",
          selection="One historical win (McKesson) plus three additional scoped numeric items from distinct issuers and authentic competing disclosures. All four single-record questions are newly worded; all targets are original ExtractBench records."))
    print("Frozen",len(rows),"fresh calls for",len(cases),"questions")


def run():
    sys.path.insert(0, str(ROOT / "pilot"))
    import headless
    manifest = json.loads((HERE / "manifest.json").read_text())
    def one(row):
        prompt = (HERE / "prompts" / (row["id"]+".txt")).read_text()
        assert sha(prompt.encode()) == row["prompt_sha256"]
        res = headless.invoke(HERE / "calls" / (row["id"]+".json"), prompt, manifest["schema"])
        return row["id"], res["values"]
    errors = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        futures = {pool.submit(one,row):row["id"] for row in manifest["schedule"]}
        for fut in concurrent.futures.as_completed(futures):
            try:
                print(*fut.result(), flush=True)
            except Exception as err:
                errors.append((futures[fut],str(err)))
                print("ERROR",errors[-1],flush=True)
    if errors:
        raise SystemExit(1)


def score():
    manifest = json.loads((HERE / "manifest.json").read_text())
    threads, rows, groups = set(), [], {}
    for row in manifest["schedule"]:
        trace = json.loads((HERE/"calls"/(row["id"]+".json")).read_text())
        case = manifest["cases"][row["issuer"]]
        prompt = (HERE/"prompts"/(row["id"]+".txt")).read_text()
        fingerprint = sha(json.dumps(["gpt-6.2-sol","low",prompt,SCHEMA],ensure_ascii=False).encode())
        assert trace["fingerprint"] == fingerprint and trace["tool_actions"] == []
        thread_id, = [event["thread_id"] for event in trace["events"] if event["type"] == "thread.started"]
        assert thread_id not in threads
        threads.add(thread_id)
        value = trace["values"]["answer"]
        numeric = Decimal(str(value)) if isinstance(value,(int,float)) and not isinstance(value,bool) else None
        row = dict(row, value=value, exact=numeric==case["gold_record"]["value"],
                   competitor=numeric==case["competitor_value"], seconds=trace["seconds"],
                   input_tokens=trace["usage"].get("input_tokens"), thread_id=thread_id)
        rows.append(row)
        groups.setdefault((row["issuer"],row["arm"]),[]).append(row)
    print("verified independent threads:",len(threads))
    for key, members in sorted(groups.items()):
        ordered=sorted(members,key=lambda r:r["repeat"])
        print(*key, [r["value"] for r in ordered], sum(r["exact"] for r in ordered))
    write(HERE/"scores.json",dict(unique_threads=len(threads), rows=rows))


if __name__ == "__main__":
    {"prepare":prepare,"run":run,"score":score}[sys.argv[1]]()
