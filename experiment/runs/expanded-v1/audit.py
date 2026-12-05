"""Read-only audit of the frozen comparisons. Run with experiment/.venv/bin/python."""
from collections import Counter
import hashlib
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parents[1]))
from passages import Document, Passage
from study import case_request, compact


def read(path):
    return json.loads(path.read_text())


def audit(row, frozen):
    case_path = ROOT / "cases" / (row["case"] + ".json")
    case = read(case_path)
    folder = ROOT / row["case"]
    manifest = read(folder / "manifest.json")
    assert manifest["source_sha256"] == frozen
    pdf = case_path.parent / case["pdf"]
    assert manifest["pdf_sha256"] == hashlib.sha256(pdf.read_bytes()).hexdigest()
    doc = Document.read(pdf)
    assert read(folder / "document.json")["pages"] == doc.pages
    schema = compact(case_request(case_path, case))
    stats = {}
    for method, result in read(folder / "results.json").items():
        arm = folder / method
        trace = read(arm / "trace.json")
        requests = {p.stem: read(p) for p in (arm / "requests").glob("*.json")}
        answers = {}
        for tag, req in requests.items():
            assert schema in req["input"] and req["input_units"] == len(req["input"])
            assert method == "full" or req["input_units"] <= manifest["budget"]
            if tag in trace["calls"]:
                raw = read(arm / "calls" / (tag + ".json"))
                fingerprint = json.dumps([manifest["model"], "low", req["input"], None], ensure_ascii=False)
                assert raw["fingerprint"] == hashlib.sha256(fingerprint.encode()).hexdigest()
                assert raw["model"] == manifest["model"] and raw["tool_actions"] == []
                answers[tag] = raw["values"]
        assert len(answers) == result["completed_calls"]
        if result["status"] == "ok":
            assert len(requests) == len(answers)
        stats[method] = dict(status=result["status"], calls=len(answers), peak=result["max_input_units"])
        if method == "full":
            assert requests["full"]["input"].endswith(doc.render(Passage(0, len(doc.text))))
        if method == "divide":
            maps = trace["map_spans"]
            end = 0
            notes = []
            for i, span in enumerate(maps):
                assert span["start"] <= end < span["end"]
                p = Passage(span["start"], span["end"])
                tag = f"map-{i:03}"
                assert requests[tag]["input"].endswith(doc.render(p))
                end = p.end
                if tag in answers and answers[tag]["notes"].strip():
                    notes.append(answers[tag]["notes"].strip())
            assert end == len(doc.text)
            stats[method]["groups_per_collapse_level"] = trace.get("collapse_groups")
            if result["status"] == "ok" and not trace["collapse_groups"]:
                assert all(n in requests["supervisor"]["input"] for n in notes)
        if method == "rag":
            lookups = trace["lookups"]
            for i, item in enumerate(lookups):
                tag = f"read-{i:02}"
                assert (answers[tag]["tool"], str(answers[tag]["argument"])) == (item["tool"], item["argument"])
                material = item["returned"]
                matches = list(re.finditer(r"^\[offset (\d+):(\d+); next_offset=(\d+)\]\n", material, re.M))
                for j, m in enumerate(matches):
                    a, b, next_pos = map(int, m.groups())
                    assert b == next_pos and 0 <= a < b <= len(doc.text)
                    content = material[m.end():matches[j+1].start()-1 if j+1<len(matches) else None]
                    assert content == doc.render(Passage(a,b))
                    if item["tool"] == "read_page":
                        assert a == doc.page_starts[int(item["argument"])-1]
                    if item["tool"] == "read_offset":
                        assert a == int(item["argument"])
                    if item["tool"] == "search":
                        hit = read(folder / "document.json")["chunks"][item["hits"][j]["id"]]
                        assert a == hit["start"] and b <= hit["end"]
                assert matches or "error" in item
                next_tag = f"read-{i+1:02}"
                if next_tag in requests or result["status"] == "ok":
                    assert material in requests[next_tag]["input"]
            stats[method]["actions"] = dict(Counter(x["tool"] for x in lookups))
            stats[method]["lookup_errors"] = [x["error"] for x in lookups if "error" in x]
    return stats


if __name__ == "__main__":
    design = read(ROOT / "design.json")
    summary = {r["case"]: audit(r, design["reader_source_sha256"]) for r in design["cases"]}
    print(json.dumps(summary, indent=2))
