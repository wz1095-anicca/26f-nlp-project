import json,sys,collections,re
from pathlib import Path
exec(open('eval_check.py').read().split('rows = []')[0])
rows=json.load(open('eval_rows.json'))
a=collections.Counter(); 
for r in rows:
    for k in ('det','llm','judge_calls','judge_chars'): a[k]+=r[k]
print('non-resume totals',dict(a),'docs',len(rows))
for r in rows:
    if r['domain']=='research': print(r['doc'][:28],r['det'],r['llm'],r['judge_chars'],r['metrics'])
# 简历 schema 外面包了一层，解包后测试
sch=next(DS.rglob('resume-schema.json')); w=json.loads(sch.read_text()); s=w['schema_definition']
print('resume keys',list(s)[:5])
tot=collections.Counter()
for g in sorted((sch.parent/'pdf+gold').glob('*.gold.json')):
    gold=json.loads(g.read_text()); prompts.clear()
    try:
        d,l,rep=run(s,gold,gold); tot['det']+=len(d); tot['pass']+=sum(x.passed for x in d); tot['llm']+=len(l); tot['chars']+=sum(prompts.values())
    except Exception as e: print('FAIL',g.name,str(e)[:100])
print('resume unwrapped',dict(tot))
# 扰动后仍通过的确定性字段
for name in ('credit_agreement','swimming'):
    sch=next(DS.rglob(f'{name}-schema.json')); s=json.loads(sch.read_text()); g=sorted((sch.parent/'pdf+gold').glob('*.gold.json'))[0]; gold=json.loads(g.read_text())
    d,_,_=run(s,gold,perturb(gold,random.Random(0)))
    print(name,[(x.path,x.metric_id,str(x.gold_value)[:30],str(x.extracted_value)[:36]) for x in d if x.passed][:6])
# 单个字段被改错：一个 array_llm 打包了多少标准答案值
sch=next(DS.rglob('10kq-schema.json')); s=json.loads(sch.read_text()); g=sorted((sch.parent/'pdf+gold').glob('*.gold.json'))[0]; gold=json.loads(g.read_text()); d,l,rep=run(s,gold,gold)
print('10kq sample fields',len(d)+len(l),collections.Counter(f.metric_id for f in rep.field_outcomes),[f.path for f in rep.field_outcomes][:6])
