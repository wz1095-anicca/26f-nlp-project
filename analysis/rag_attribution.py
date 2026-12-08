"""Offline evidence check for questions where RAG scored below Full-document.

For each such question in batch-05, this script asks one thing per gold item:
did the item's key evidence ever appear in text that RAG's tools returned to the
model? Combined with how many queries RAG used, that separates "never retrieved"
from "retrieved but not used". No model calls are made.

Usage (from the repository root):
    python analysis/rag_attribution.py [run_dir]
"""
import csv
import json
import re
import sys
from pathlib import Path

RUN = Path(sys.argv[1] if len(sys.argv) > 1 else "experiment/runs/batch-05")
PRED = Path("analysis/outputs/predictions_long.csv")
OUT = Path("analysis/outputs/rag_attribution.json")
MAX_QUERIES = 8  # RAG query budget used in batch-05 (see manifest max_rag_queries)


def norm(text):
    """Lowercase and drop everything except letters and digits, so that
    spacing, punctuation and line breaks in parsed PDF text do not hide a match."""
    return re.sub(r"[^0-9a-z]", "", str(text).lower())


def number_forms(x):
    """A number can be printed with or without thousands separators."""
    if isinstance(x, bool) or not isinstance(x, (int, float)):
        return []
    if float(x).is_integer():
        n = int(x)
        return [f"{n:,}", str(n)]
    return [f"{x:,}", str(x)]


def item_keys(item):
    """Pick the evidence string(s) that must appear in the source for this gold item.
    Financial records: the reported value. Other records: the longest text field,
    truncated to 30 normalized characters so wording tails do not block a match."""
    if isinstance(item, dict):
        if "value" in item and number_forms(item["value"]):
            return [("num", f) for f in number_forms(item["value"])]
        texts = [v for v in item.values() if isinstance(v, str) and len(norm(v)) >= 4]
        if not texts:
            return []
        return [("txt", norm(max(texts, key=len))[:30])]
    if number_forms(item):
        return [("num", f) for f in number_forms(item)]
    if isinstance(item, str) and len(norm(item)) >= 4:
        return [("txt", norm(item)[:30])]
    return []


def found(keys, raw, normed):
    """True if any evidence form of the item occurs in the given text."""
    for kind, k in keys:
        if kind == "num":
            # Require the number not to be part of a longer number, e.g. 9,111 vs 19,111.
            if re.search(r"(?<![\d,.])" + re.escape(k) + r"(?![\d,]*\d)", raw):
                return True
        elif k and k in normed:
            return True
    return False


# Step 1: find questions where both methods were scored and RAG scored lower.
rows = list(csv.DictReader(open(PRED, encoding="utf-8-sig")))
by_case = {}
for r in rows:
    by_case.setdefault(r["case"], {})[r["method"]] = r
cases = [
    c for c, m in sorted(by_case.items())
    if m["full"]["score"] and m["rag"]["score"]
    and float(m["rag"]["score"]) < float(m["full"]["score"])
]

report = []
for case in cases:
    d = RUN / case
    scores = json.load(open(d / "scores.json"))
    trace = json.load(open(d / "rag" / "trace.json"))
    gold = scores["gold"]
    gold_items = gold if isinstance(gold, list) else [gold]
    rag_answer = scores["outcomes"]["rag"].get("extracted_value")

    # Step 2: everything the tools returned to RAG, and the full document text.
    returned = "\n".join(str(l.get("returned", "")) for l in trace["lookups"])
    doc = json.load(open(d / "document.json"))
    pages = [p if isinstance(p, str) else json.dumps(p, ensure_ascii=False) for p in doc["pages"]]
    answer_text = json.dumps(rag_answer, ensure_ascii=False)

    # Step 3: per gold item, is its evidence in the document, in what RAG saw,
    # and in what RAG answered? Items with no checkable key are counted apart.
    items = []
    for it in gold_items:
        keys = item_keys(it)
        if not keys:
            items.append({"checkable": False})
            continue
        doc_pages = [i + 1 for i, p in enumerate(pages) if found(keys, p, norm(p))]
        items.append({
            "checkable": True,
            "in_document": bool(doc_pages),
            "document_pages": doc_pages[:5],
            "seen_by_rag": found(keys, returned, norm(returned)),
            "in_rag_answer": found(keys, answer_text, norm(answer_text)),
        })

    # Step 4: the RAG process facts that matter for attribution.
    lookups = [{"tool": l.get("tool"), "argument": l.get("argument")} for l in trace["lookups"]]
    last_call = sorted((d / "rag" / "calls").glob("*.json"))[-1]
    final_notes = json.load(open(last_call)).get("values", {}).get("notes", "")
    chk = [i for i in items if i["checkable"]]
    report.append({
        "case": case,
        "category": by_case[case]["full"]["category"],
        "full_score": float(by_case[case]["full"]["score"]),
        "rag_score": float(by_case[case]["rag"]["score"]),
        "gold_items": len(gold_items),
        "checkable_items": len(chk),
        "items_in_document": sum(i["in_document"] for i in chk),
        "items_seen_by_rag": sum(i["seen_by_rag"] for i in chk),
        "items_in_rag_answer": sum(i["in_rag_answer"] for i in chk),
        "queries_used": len(lookups),
        "queries_left": MAX_QUERIES - len(lookups),
        "lookups": lookups,
        "final_notes": final_notes,
        "items": items,
    })

# Step 5: save the machine-readable result and print a compact table.
OUT.write_text(json.dumps(report, ensure_ascii=False, indent=1))
print(f"{'case':48s} full  rag  gold chk inDoc seen ans used")
for r in report:
    print(f"{r['case']:48s} {r['full_score']:.2f} {r['rag_score']:.2f} {r['gold_items']:4d} "
          f"{r['checkable_items']:3d} {r['items_in_document']:5d} {r['items_seen_by_rag']:4d} "
          f"{r['items_in_rag_answer']:3d} {r['queries_used']:4d}")
print(f"wrote {OUT}")
