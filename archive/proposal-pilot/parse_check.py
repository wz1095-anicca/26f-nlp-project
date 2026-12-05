# 不调用任何 LLM：解析 PDF，统计答案保留率、证据分散度和 BM25 检索召回
import json, math, re, sys, collections, statistics as st
from pathlib import Path
import pymupdf
DS = Path(sys.argv[1]); CH = 4000  # 约 1000 token 一段
norm = lambda s: re.sub(r"[^a-z0-9]+", "", s.lower())
def leaves(v):
    if isinstance(v, dict):
        for x in v.values(): yield from leaves(x)
    elif isinstance(v, list):
        for x in v: yield from leaves(x)
    elif v is not None and not isinstance(v, bool): yield v
def forms(v):
    # 数字允许常见写法：1234567、去小数；财报常以百万/千为单位，也试缩放
    if isinstance(v, (int, float)):
        a = abs(v); out = {norm(str(v)), norm(str(a))}
        if float(a).is_integer():
            a = int(a); out |= {str(a)}
            for d in (1000, 1000000):
                if a % d == 0 and a: out.add(str(a // d))
        else: out.add(norm(f"{a:.2f}"))
        return out
    return {norm(str(v))}
def schema_text(s):
    # 把字段名和描述拼成 BM25 查询
    out = []
    def w(n, name=""):
        if isinstance(n, dict):
            if name: out.append(name.replace("_", " "))
            if isinstance(n.get("description"), str): out.append(n["description"])
            for k, x in (n.get("properties") or {}).items(): w(x, k)
            w(n.get("items"))
            for x in n.get("anyOf") or []: w(x)
    w(s); return " ".join(out)
tok = lambda s: re.findall(r"[a-z0-9]+", s.lower())
class BM25:
    def __init__(self, docs, k1=1.5, b=.75):
        self.d = [collections.Counter(tok(x)) for x in docs]; self.l = [sum(c.values()) for c in self.d]
        self.av = sum(self.l)/max(len(self.l),1); self.df = collections.Counter(t for c in self.d for t in c); self.k1, self.b, self.N = k1, b, len(docs)
    def rank(self, q):
        qs = set(tok(q)); sc = []
        for i, c in enumerate(self.d):
            x = 0
            for t in qs:
                if c[t]:
                    idf = math.log(1+(self.N-self.df[t]+.5)/(self.df[t]+.5))
                    x += idf*c[t]*(self.k1+1)/(c[t]+self.k1*(1-self.b+self.b*self.l[i]/self.av))
            sc.append(x)
        return sorted(range(self.N), key=lambda i: -sc[i])
res = []; fields = []
for sch in sorted(DS.rglob("*-schema.json")):
    schema = json.loads(sch.read_text()); dom = sch.parent.name
    for g in sorted((sch.parent/"pdf+gold").glob("*.gold.json")):
        gold = json.loads(g.read_text()); pdf = g.with_name(g.name[:-10]+".pdf")
        with pymupdf.open(pdf) as d: pages = [p.get_text() for p in d]
        text = "\n".join(pages); chunks = [text[i:i+CH] for i in range(0, max(len(text),1), CH)]
        nt, nc = norm(text), [norm(c) for c in chunks]
        vals = [(v, forms(v)) for v in leaves(gold)]
        found = [any(f and f in nt for f in fs) for v, fs in vals]
        for key, val in gold.items():
            vs = [forms(v) for v in leaves(val)]
            vs = [f for f in vs if max(map(len, f), default=0) >= 4]  # 过短的值到处都能匹配
            if not vs: continue
            sets = [{i for i, c in enumerate(nc) if any(x and x in c for x in f)} for f in vs]
            sets = [s for s in sets if s]
            miss = len(vs)-len(sets)
            left = set(range(len(sets))); cover = 0
            while left:  # 贪心：覆盖全部可定位值至少要读多少段
                best = max(range(len(nc)), key=lambda i: sum(i in sets[j] for j in left)); left = {j for j in left if best not in sets[j]}; cover += 1
            q = schema_text((schema.get("properties") or {}).get(key, {})) or key
            r = BM25(chunks).rank(q) if len(chunks)>1 else [0]
            rec = {k: (sum(bool(s & set(r[:k])) for s in sets)/len(vs) if vs else None) for k in (3,5,10)}
            fields.append(dict(domain=dom, doc=g.name[:-10], field=key, n=len(vs), located=len(sets), cover=cover, chunks=len(chunks), **{f"r{k}":x for k,x in rec.items()}))
        res.append(dict(domain=dom, doc=g.name[:-10], pages=len(pages), chars=len(text), chunks=len(chunks), leaves=len(vals), found=sum(found), gold_chars=len(json.dumps(gold,separators=(',',':'))), schema_chars=len(json.dumps(schema,separators=(',',':'))), empty_pages=sum(len(p.strip())<50 for p in pages), notfound=[str(v)[:45] for (v,_),f in zip(vals,found) if not f][:5]))
json.dump(dict(docs=res, fields=fields), open(sys.argv[2],"w"), indent=1)
D = collections.defaultdict(list); [D[r["domain"]].append(r) for r in res]
print("domain docs pages chars/1k est_input_tok leaves found% empty_pg")
for k, v in D.items():
    a=lambda x: sum(r[x] for r in v)
    print(k, len(v), a("pages"), a("chars")//1000, a("chars")//4, a("leaves"), f"{100*a('found')/a('leaves'):.1f}", a("empty_pages"), "minfound%", f"{min(100*r['found']/max(r['leaves'],1) for r in v):.0f}")
print("TOTAL input tok", sum(r["chars"] for r in res)//4, "output tok", sum(r["gold_chars"] for r in res)//4, "chunks", sum(r["chunks"] for r in res), "chunk*schema tok", sum(r["chunks"]*r["schema_chars"] for r in res)//4)
print("\nper field by domain: field, docs, median values, median located%, median chunks in doc, median cover chunks, BM25 recall@3/5/10")
G = collections.defaultdict(list); [G[(f["domain"],f["field"])].append(f) for f in fields]
m=lambda xs: st.median(xs) if xs else 0
for (d,k),v in sorted(G.items()):
    print(d,k,len(v),m([f["n"] for f in v]),f"{100*m([f['located']/f['n'] for f in v]):.0f}",m([f["chunks"] for f in v]),m([f["cover"] for f in v]),*(f"{m([f[r] for f in v]):.2f}" for r in ("r3","r5","r10")))
print("\nnot found samples"); [print(r["domain"],r["doc"][:30],r["found"],"/",r["leaves"],r["notfound"][:3]) for r in res if r["found"]/max(r["leaves"],1)<.8]
