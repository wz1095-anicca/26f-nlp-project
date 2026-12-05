"""Link exact recorded requests to responses, document spans and earlier model steps."""
import importlib.util
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parents[1]))
from reading import FINAL


def read(path):
    return json.loads(path.read_text())


def checked_merge(inputs, groups):
    """Locate each exact merge payload within the previous level's ordered notes."""
    joined = "\n".join(note for _, note in inputs)
    bounds = []
    offset = 0
    for name, note in inputs:
        bounds.append((offset, offset + len(note), name))
        offset += len(note) + 1
    cursor = 0
    edges = {}
    for group, payload in groups:
        start = joined.find(payload, cursor)
        assert start >= cursor and not joined[cursor:start].strip("\n")
        cursor = start + len(payload)
        edges[group] = [name for left, right, name in bounds if left < cursor and right > start]
    assert not joined[cursor:].strip("\n")
    return edges


def link_case(folder):
    methods = {}
    for method in ("full", "rag", "divide"):
        arm = folder / method
        result = read(arm / "result.json")
        trace = read(arm / "trace.json")
        calls = {}
        for f in sorted((arm / "requests").glob("*.json")):
            tag = f.stem
            out = arm / "calls" / f.name
            failure = out.with_suffix(".failure.json")
            calls[tag] = {"input": str(f.relative_to(folder)),
                          "output": str(out.relative_to(folder)) if out.exists() else None,
                          "input_units": read(f)["input_units"]}
            if failure.exists():
                calls[tag]["failure_event"] = str(failure.relative_to(folder))
        def prompt(tag):
            return read(folder / calls[tag]["input"])["input"]
        def reply(tag):
            return read(folder / calls[tag]["output"])["values"]
        if method == "full":
            calls["full"]["source"] = "All pages in document.json"
        elif method == "divide":
            inputs = []
            for span in trace["map_spans"]:
                tag = f"map-{span['id']:03}"
                calls[tag]["source"] = span
                if calls[tag]["output"] and (note := reply(tag)["notes"].strip()):
                    pages = span["pages"]
                    inputs.append((tag, f"[map {span['id']}; PDF pages {pages[0]}-{pages[-1]}] {note}"))
            for level, size in enumerate(trace.get("collapse_groups", []), 1):
                tags = [f"collapse-{level:02}-{i:03}" for i in range(size)]
                marker = "Use an empty string if there is no relevant information.\n"
                payloads = [(tag, prompt(tag).split(marker, 1)[1]) for tag in tags]
                for tag, sources in checked_merge(inputs, payloads).items():
                    calls[tag]["sources"] = sources
                inputs = [(tag, reply(tag)["notes"].strip()) for tag in tags if calls[tag]["output"] and reply(tag)["notes"].strip()]
            if "supervisor" in calls:
                assert prompt("supervisor").split(FINAL, 1)[1] == "\n".join(n for _, n in inputs)
                calls["supervisor"]["sources"] = [tag for tag, _ in inputs]
        else:
            history = []
            budget = read(folder / "manifest.json")["budget"]
            for i, tag in enumerate(sorted(calls)):
                message = prompt(tag)
                notes = "" if i == 0 else reply(f"read-{i-1:02}").get("notes", "")
                ending = "Reader notes: " + notes + "\n"
                prefix = message[:message.index(ending)+len(ending)]
                kept = []
                for j, text in reversed(history):
                    candidate = [(j, text)] + kept
                    if len(prefix + "\n".join(x for _, x in candidate)) > budget:
                        break
                    kept = candidate
                assert message == prefix + "\n".join(x for _, x in kept)
                calls[tag]["reader_notes_from"] = None if i == 0 else f"read-{i-1:02}"
                calls[tag]["visible_lookups"] = [j for j, _ in kept]
                if i < len(trace["lookups"]):
                    lookup = trace["lookups"][i]
                    calls[tag]["executed_lookup"] = {"index_in_trace": i, "tool": lookup["tool"],
                         "argument": lookup["argument"],
                         "returned_offsets": re.findall(r"(?m)^\[offset (\d+):(\d+);", lookup["returned"])}
                    history.append((i, f"Last lookup {lookup['tool']}({lookup['argument']}):\n" + lookup["returned"]))
        methods[method] = {"status": result["status"], "reason": result.get("reason"), "calls": calls}
    return methods


if __name__ == "__main__":
    spec = importlib.util.spec_from_file_location("baseline_audit", ROOT.parent / "expanded-v1/audit.py")
    baseline = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(baseline)
    baseline.ROOT = ROOT
    design = read(ROOT / "design.json")
    audits = {}
    for case in design["cases"]:
        folder = ROOT / case["case"]
        audits[case["case"]] = baseline.audit(case, design["reader_source_sha256"])
        (folder / "steps.json").write_text(json.dumps(link_case(folder), indent=2) + "\n")
    (ROOT / "audit.json").write_text(json.dumps(audits, indent=2) + "\n")
