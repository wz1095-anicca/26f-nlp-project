# 放宽答案匹配后重算：长文本按词覆盖、日期转多种写法、金额转 billion/million；只看有文字层的长文档
import math, json, re, sys, collections, statistics as st, datetime as dt
from pathlib import Path
import pymupdf
sys.path.insert(0, str(Path(__file__).parent))
DS = Path(sys.argv[1]); CH = 4000
exec(open(Path(__file__).parent/"parse_check.py").read().split("res = []; fields = []")[0].split("DS = Path(sys.argv[1]); CH = 4000")[1])
def variants(v):
    if isinstance(v, (int, float)):
        out = set(forms(v)); a = abs(v)
        for d, w in ((1e9,"billion"),(1e6,"million")):
            if a >= d and a % (d/10) == 0: out.add(norm(f"{a/d:g}{w}"))
        return out
    s = str(v); out = {norm(s)}
    m = re.fullmatch(r"(\d{4})-(\d{2})-(\d{2})", s)
    if m:
        d = dt.date(*map(int, m.groups())); out |= {norm(d.strftime(f"%B {d.day}, %Y")), norm(d.strftime(f"%b {d.day}, %Y")), norm(f"{d.month}/{d.day}/{d.year}")}
    return out
def hit(v, chunk_norm, chunk_toks):
    # 长字符串改写较多：至少 80% 的词出现在同一段即算定位到
    if any(f and f in chunk_norm for f in variants(v)): return True
    if isinstance(v, str):
        t = set(tok(v))
        if len(t) >= 5: return len(t & chunk_toks)/len(t) >= .8
    return False
rows = []
for sch in sorted(DS.rglob("*-schema.json")):
    schema = json.loads(sch.read_text()); dom = sch.parent.name
    if dom not in ("10kq","credit_agreement","research"): continue
    for g in sorted((sch.parent/"pdf+gold").glob("*.gold.json")):
        gold = json.loads(g.read_text())
        with pymupdf.open(g.with_name(g.name[:-10]+".pdf")) as d: text = "\n".join(p.get_text() for p in d).replace("\xa0"," ")
        chunks = [text[i:i+CH] for i in range(0, len(text), CH)]; nc = [norm(c) for c in chunks]; tc = [set(tok(c)) for c in chunks]; bm = BM25(chunks)
        for key, val in gold.items():
            vs = [v for v in leaves(val) if max(map(len, variants(v))) >= 4]
            if not vs: continue
            sets = [{i for i in range(len(chunks)) if hit(v, nc[i], tc[i])} for v in vs]; loc = [s for s in sets if s]
            if not loc: rows.append(dict(domain=dom, field=key, doc=g.name, n=len(vs), loc=0, chunks=len(chunks), cover=0, r5=None, r10=None, r20=None, rand10=None)); continue
            left = set(range(len(loc))); cover = 0
            while left:
                b = max(range(len(chunks)), key=lambda i: sum(i in loc[j] for j in left)); left = {j for j in left if b not in loc[j]}; cover += 1
            r = bm.rank(schema_text((schema.get("properties") or {}).get(key, {})) or key)
            rec = lambda k: sum(bool(s & set(r[:k])) for s in loc)/len(loc)
            rows.append(dict(domain=dom, field=key, doc=g.name, n=len(vs), loc=len(loc), chunks=len(chunks), cover=cover, r5=rec(5), r10=rec(10), r20=rec(20), rand10=min(1,10/len(chunks))))
G = collections.defaultdict(list); [G[(r["domain"],r["field"])].append(r) for r in rows]
m = lambda xs: st.median(xs) if xs else float("nan")
print("domain field docs vals located% chunks cover | BM25 recall of located values @5 @10 @20 | 10 random chunks share")
for k, v in sorted(G.items()):
    ok=[x for x in v if x["loc"]]
    print(*k, len(v), m([x["n"] for x in v]), f"{100*sum(x['loc'] for x in v)/sum(x['n'] for x in v):.0f}", m([x["chunks"] for x in v]), m([x["cover"] for x in v]), "|", *(f"{m([x[c] for x in ok]):.2f}" for c in ("r5","r10","r20")), "|", f"{m([x['rand10'] for x in ok]):.2f}")
json.dump(rows, open(sys.argv[2],"w"), indent=1)
