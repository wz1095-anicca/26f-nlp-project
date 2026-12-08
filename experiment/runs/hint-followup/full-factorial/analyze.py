"""Compare paired Full runs and align them with the historical RAG conditions."""
import hashlib
import json
import random
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parent
PRIOR = ROOT.parents[1] / "hint-variant"


def load(path):
    return json.loads(path.read_text())


def result(folder, method):
    raw = load(folder / "results.json")[method]
    graded = load(folder / "scores.json")["outcomes"][method]
    if raw["status"] == "ok" and graded["status"] == "scored":
        return {"score": graded["score"], "submission": graded["submission"],
                "count_consistent": graded.get("judge_counts_consistent")}
    if raw["status"] == "failed" and "after 8 queries" in raw["reason"] and graded["status"] == "no_submission":
        return {"score": 0, "submission": "no_submission", "count_consistent": None}
    raise ValueError((str(folder), raw["status"], graded["status"]))


def paired(rows, left, right):
    by_doc = defaultdict(list)
    for r in rows:
        by_doc[r["pdf"]].append(r[right]["score"] - r[left]["score"])
    docs = sorted(by_doc)
    rng = random.Random(0)
    simulated = []
    for _ in range(10000):
        drawn = rng.choices(docs, k=len(docs))
        simulated.append(mean(delta for doc in drawn for delta in by_doc[doc]))
    simulated.sort()
    delta = [v for vals in by_doc.values() for v in vals]
    return {"questions": len(delta), "documents": len(docs), "change": mean(delta),
            "wins_losses_ties": [sum(v > 1e-9 for v in delta), sum(v < -1e-9 for v in delta),
                                  sum(abs(v) <= 1e-9 for v in delta)],
            "cluster_bootstrap_95": [simulated[250], simulated[9750]],
            "per_document_change": {d:mean(by_doc[d]) for d in docs}}


def subset(rows):
    arms = ("old_full", "full_plain", "full_domain", "rag_plain", "rag_domain")
    full = paired(rows, "full_plain", "full_domain")
    rag = paired(rows, "rag_plain", "rag_domain")
    return {"means": {a: mean(r[a]["score"] for r in rows) for a in arms},
            "states": {a: dict(Counter(r[a]["submission"] for r in rows)) for a in arms},
            "full_hint_effect": full, "rag_hint_effect": rag,
            "difference_of_hint_effects_rag_minus_full": rag["change"]-full["change"],
            "plain_full_repeat": paired(rows, "old_full", "full_plain"),
            "hinted_rag_vs_hinted_full": paired(rows, "full_domain", "rag_domain")}


def main():
    rows = []
    for spec in load(PRIOR / "design.json")["held_out"]:
        cid = "held_out-" + spec["pdf"].split("_")[0] + "-" + spec["field"].replace(".", "-")
        record = {"case":cid, "pdf":spec["pdf"]}
        for label, folder, method in (
            ("old_full", PRIOR/"full"/cid,"full"), ("full_plain", ROOT/(cid+"--plain"),"full"),
            ("full_domain",ROOT/(cid+"--domain"),"full"), ("rag_plain",PRIOR/"rag-base"/cid,"rag"),
            ("rag_domain",PRIOR/"rag-domain"/cid,"rag")):
            record[label] = result(folder,method)
        rows.append(record)
    joint = [r for r in rows if all(r[a]["submission"] != "no_submission"
                                    for a in ("full_plain","full_domain","rag_plain","rag_domain"))]
    audit = {"full_reader_sessions": set(), "identical_plain_and_hinted_answers": 0,
             "same_answer_pairs": 0, "same_answer_different_scores": [],
             "count_flags": [], "previous_rag_wins": []}
    for r in rows:
        cid = r["case"]
        arms = {"old_full": (PRIOR/"full"/cid, "full"), "full_plain": (ROOT/(cid+"--plain"), "full"),
                "full_domain": (ROOT/(cid+"--domain"), "full"), "rag_plain": (PRIOR/"rag-base"/cid, "rag"),
                "rag_domain": (PRIOR/"rag-domain"/cid, "rag")}
        answers = {}
        for arm, (folder, method) in arms.items():
            if r[arm]["submission"] == "no_submission":
                continue
            answers[arm] = load(folder/"results.json")[method]["answer"]
            if r[arm]["count_consistent"] is False:
                audit["count_flags"].append([cid, arm])
            if arm in ("full_plain", "full_domain"):
                manifest = load(folder/"manifest.json")
                request = load(folder/"full/requests/full.json")["input"]
                assert hashlib.sha256(request.encode()).hexdigest() == manifest["prompt_sha256"]
                original = load(PRIOR/"full"/cid/"full/requests/full.json")["input"]
                if arm == "full_domain":
                    tag = "\nGuidance: " + manifest["hint"]
                    assert request.count(tag) == 1
                    request = request.replace(tag, "", 1)
                assert request == original
                raw = load(folder/"full/calls/full.json")
                assert raw["tool_actions"] == [] and raw["model"] == "gpt-6.2-sol"
                threads = [e["thread_id"] for e in raw["events"] if e["type"] == "thread.started"]
                assert len(threads) == 1 and threads[0] not in audit["full_reader_sessions"]
                audit["full_reader_sessions"].add(threads[0])
        if answers["full_plain"] == answers["full_domain"]:
            audit["identical_plain_and_hinted_answers"] += 1
        for i, a in enumerate(answers):
            for b in list(answers)[i+1:]:
                if answers[a] == answers[b]:
                    audit["same_answer_pairs"] += 1
                    if abs(r[a]["score"] - r[b]["score"]) > 1e-9:
                        audit["same_answer_different_scores"].append([cid,a,b,r[a]["score"],r[b]["score"]])
        if r["rag_domain"]["score"] > r["old_full"]["score"] + 1e-9:
            audit["previous_rag_wins"].append({ "case": cid, **{a:r[a]["score"] for a in arms} })
    audit["full_reader_sessions"] = len(audit["full_reader_sessions"])
    output = {"audit": audit, "all_questions": subset(rows), "jointly_scored_without_generic_arm": subset(joint),
              "rows": rows}
    (ROOT/"summary.json").write_text(json.dumps(output, indent=2)+"\n")
    print(json.dumps(output["all_questions"], indent=1))


if __name__ == "__main__":
    main()
