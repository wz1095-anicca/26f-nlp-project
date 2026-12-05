"""Freeze the new batch before generating predictions. Run from any directory."""
import hashlib
import json
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent
EXPERIMENT = ROOT.parents[1]
RUNS = ROOT.parent
DATA = EXPERIMENT.parent / "sources/extract-bench/dataset"
SEED = "ExtractBench-current-readers-round-5-v1"


def dump(path, obj):
    text = json.dumps(obj, indent=2, ensure_ascii=False) + "\n"
    if path.exists() and path.read_text() != text:
        raise ValueError(f"Frozen design differs: {path}")
    path.write_text(text)


def fields(node, path=()):
    if node.get("type") == "object" and node.get("properties") and not node.get("evaluation_config"):
        for k, v in sorted(node["properties"].items()):
            yield from fields(v, (*path, k))
    else:
        yield ".".join(path)


def main():
    seen = set()
    for batch in ["generic-v1", "expanded-v1", "batch-03", "batch-04"]:
        for p in (RUNS / batch).glob("*/manifest.json"):
            meta = json.loads(p.read_text())
            if "field" in meta["request"]:
                seen.add((meta["pdf"], meta["request"]["field"]))
    assert len(seen) == 21
    pool = {}
    for schema in sorted(DATA.rglob("*-schema.json")):
        s = json.loads(schema.read_text())
        domain = schema.parent.name
        tasks = []
        for gold in sorted(schema.parent.rglob("*.gold.json")):
            pdf = gold.with_name(gold.name.removesuffix(".gold.json") + ".pdf")
            assert pdf.is_file()
            for field in fields(s.get("schema_definition", s)):
                if (pdf.name, field) in seen:
                    continue
                rank = hashlib.sha256(f"{SEED}/{pdf.relative_to(DATA)}/{field}".encode()).hexdigest()
                tasks.append((rank, pdf, field, schema, gold))
        pool[domain] = sorted(tasks)
    remaining = sum(map(len, pool.values()))
    assert remaining == 670
    size = 223
    quota = {d: len(v) * size // remaining for d, v in pool.items()}
    residuals = sorted(pool, key=lambda d: (-(len(pool[d])*size % remaining), d))
    for d in residuals[:size - sum(quota.values())]:
        quota[d] += 1
    selected = sorted((rank, domain, pdf, field, schema, gold) for domain, tasks in pool.items()
                      for rank, pdf, field, schema, gold in tasks[:quota[domain]])
    rows = []
    for idx, (rank, domain, pdf, field, schema, gold) in enumerate(selected, 1):
        case = f"{idx:03}-{domain}-{field.replace('.', '-')}"
        case_dir = ROOT / "cases"
        case_dir.mkdir(exist_ok=True)
        dump(case_dir / (case + ".json"), {"pdf":os.path.relpath(pdf,case_dir),
             "schema":os.path.relpath(schema,case_dir),"field":field,"gold":os.path.relpath(gold,case_dir)})
        rows.append(dict(case=case, pdf=pdf.name, field=field, domain=domain, selection_hash=rank))
    hashes = {f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in
              [EXPERIMENT/"study.py",EXPERIMENT/"reading.py",EXPERIMENT/"passages.py",EXPERIMENT.parent/"pilot/headless.py"]}
    assert hashes == json.loads((RUNS/"batch-04/design.json").read_text())["reader_source_sha256"]
    dump(ROOT/"design.json",dict(seed=SEED,selection_method="Stable SHA256 rank per schema, largest-remainder proportional allocation. No gold values inspected.",total=691,prior_original=21,remaining=remaining,selected=size,unsampled=remaining-size,pool_counts={k:len(v) for k,v in pool.items()},sample_counts=quota,reader_source_sha256=hashes,cases=rows))
    print(remaining, size, quota, len(set(r["pdf"] for r in rows)))


if __name__ == "__main__":
    main()
