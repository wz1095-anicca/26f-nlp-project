"""Offline, additive analysis of frozen batch-05. Never calls models or rewrites runs."""
import csv, hashlib, json, random, statistics, sys
from collections import Counter, defaultdict
from pathlib import Path
import tiktoken

ROOT=Path(__file__).resolve().parents[1]
B=Path(sys.argv[1]).expanduser().resolve() if len(sys.argv)>1 else ROOT/'experiment/runs/batch-05'
OUT=Path(__file__).parent/'outputs'
METHODS=('full','rag','divide')
ENC=tiktoken.get_encoding('cl100k_base')
def read(p): return json.loads(p.read_text())
def canonical(v):return json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':'))
def csvwrite(name,rs):
    if not rs:return
    with (OUT/name).open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rs[0]));w.writeheader();w.writerows(rs)
def types(s):
    ts=s.get('type',[]);r=set([ts] if isinstance(ts,str) else ts)
    for a in s.get('anyOf',[]):r|=types(a)
    return r-{'null'}
def label(cat,f,s):
    ts=types(s);card='list' if ts=={'array'} else 'mixed_dynamic' if 'array' in ts or 'object' in ts else 'single'
    if card=='mixed_dynamic':return card,'mixed_dynamic','Array or object allowed; kept separate'
    if cat=='10kq' and card=='list':return card,'mixed_record_list','Financial values plus period/unit metadata; not a scalar number'
    if card=='list':
        it=s.get('items',next((a.get('items',{}) for a in s.get('anyOf',[]) if a.get('type')=='array'),{}))
        if 'object' in types(it):return card,'mixed_record_list','Record has heterogeneous child fields; preserve parent list'
        if f in ['parties.lenders','parties.lead_arranger']:return card,'name_identifier','List of institution names'
        if f in ['socialLinks','personalInfo.contact.emails','personalInfo.contact.phones']:return card,'name_identifier','List of URLs or contact identifiers'
        return card,'free_text','Text list, including citations, keywords, languages or media'
    if ts and ts<={'number','integer'}:return card,'number','Schema numeric scalar'
    if ts=={'boolean'}:return card,'boolean','Kept outside requested four semantic types'
    if 'date' in f.lower():return card,'date','Field description requests date'
    if f in ['meta.report_period','meta.company','venue','ids','publication_type','championship','event_details.sex','event_details.category','parties.administrative_agent','parties.borrower','terms.governing_law','terms.loan_commitment.currency','personalInfo.fullName']:return card,'name_identifier','Entity, identifier, categorical label or reporting-period code'
    return card,'free_text','Narrative or descriptive text'
def length_bin(n,status,cut=(32,256)):
    if status!='present':return status
    return 'short_1_32' if n<=cut[0] else 'medium_33_256' if n<=cut[1] else 'long_257_plus'
def main():
    OUT.mkdir(exist_ok=True);design=read(B/'design.json');cases=[];labels={};preds=[];flags=[]
    for d in design['cases']:
        folder=B/d['case']
        if not (folder/'results.json').exists():continue
        man=read(folder/'manifest.json');sc=read(folder/'scores.json');res=read(folder/'results.json');s=man['request']['answer_schema']
        card,form,why=label(d['domain'],d['field'],s)
        key=(d['domain'],d['field'])
        if key in labels:assert labels[key]['schema_json']==canonical(s),('schema changed within field',key)
        labels[key]=dict(category=d['domain'],field=d['field'],cardinality=card,answer_form=form,rationale=why,human_review='pending',description=s.get('description',''),schema_json=canonical(s),schema_review='assistant_checked_against_manifest',schema_review_date='2026-12-05')
        v=sc.get('gold');status='missing' if not sc.get('gold_present') else 'null' if v is None else 'empty' if v in ([],{},'') else 'present'
        n=len(ENC.encode(canonical(v),disallowed_special=())) if sc.get('gold_present') else 0
        c=dict(case=d['case'],category=d['domain'],pdf=d['pdf'],pdf_sha256=man['pdf_sha256'],field=d['field'],cardinality=card,answer_form=form,gold_status=status,gold_tokens=n if status!='missing' else '',length_group=length_bin(n,status),length_sensitivity=('short_1_64' if n<=64 else 'medium_65_512' if n<=512 else 'long_513_plus') if status=='present' else status,joint_scored=all(sc['outcomes'][m]['status']=='scored' for m in METHODS))
        cases.append(c)
        for m in METHODS:
            g=sc['outcomes'][m];r=res[m]
            preds.append(dict(**c,method=m,score=g.get('score') if g['status']=='scored' else '',score_status=g['status'],passed=g.get('passed',''),reader_status=r['status'],submission=g.get('submission',''),reader_calls=r['completed_calls']))
            if g.get('judge_counts_consistent') is False:flags.append(dict(case=d['case'],method=m,issue='judge_count_inconsistent',detail='Inspect array judge counts; no scores changed'))
            if g['status']=='scored' and canonical(g.get('extracted_value'))==canonical(g.get('gold_value')) and g['score']<1:
                flags.append(dict(case=d['case'],method=m,issue='exact_value_less_than_one',detail=str(g['score'])))
        for i,a in enumerate(METHODS):
            for b in METHODS[i+1:]:
                ga,gb=sc['outcomes'][a],sc['outcomes'][b]
                if ga['status']==gb['status']=='scored' and canonical(res[a].get('answer'))==canonical(res[b].get('answer')) and abs(ga['score']-gb['score'])>1e-9:
                    flags.append(dict(case=d['case'],method=a+'/'+b,issue='identical_answers_unequal_scores',detail=f"{ga['score']} vs {gb['score']}"))
    csvwrite('field_labels_for_confirmation.csv',sorted(labels.values(),key=lambda x:(x['category'],x['field'])))
    csvwrite('case_features.csv',cases);csvwrite('predictions_long.csv',preds)
    groups=defaultdict(list)
    for r in preds:
        groups[('overall','all')].append(r)
        for k in ['category','cardinality','answer_form','length_group','length_sensitivity','gold_status']:groups[(k,str(r[k]))].append(r)
        for k in ['cardinality','answer_form','length_group']:groups[('category_by_'+k,r['category']+' / '+str(r[k]))].append(r)
    table=[]
    for (dim,val),rs in sorted(groups.items()):
        for m in METHODS:
            ms=[r for r in rs if r['method']==m];joint=[r for r in ms if r['joint_scored']];available=[r for r in ms if r['score']!=''];eligible=[r for r in ms if r['gold_status']!='missing']
            bydoc=defaultdict(list)
            for r in joint:bydoc[r['pdf_sha256']].append(r['score'])
            table.append(dict(dimension=dim,group=val,method=m,cases=len(ms),documents=len(set(r['pdf_sha256'] for r in ms)),scored=len(available),joint_cases=len(joint),joint_documents=len(bydoc),joint_mean=statistics.mean(r['score'] for r in joint) if joint else '',joint_document_macro=statistics.mean(statistics.mean(v) for v in bydoc.values()) if bydoc else '',available_mean=statistics.mean(r['score'] for r in available) if available else '',failure_as_zero_mean=statistics.mean(r['score'] if r['score']!='' else 0 for r in eligible) if eligible else '',unsubmitted=sum(r['score_status']=='no_submission' for r in ms),null_submissions=sum(r['submission']=='abstention' for r in ms),median_reader_calls=statistics.median(r['reader_calls'] for r in ms),interpretation='descriptive_small_group' if len(joint)<10 or len(bydoc)<3 else 'descriptive'))
    csvwrite('group_results.csv',table)
    csvwrite('scoring_flags.csv',flags or [dict(case='',method='',issue='none_detected_by_static_checks',detail='Not proof of judge correctness')])
    result=dict(completed=len(cases),joint=sum(c['joint_scored'] for c in cases),labels=len(labels),manual_predictions=90,static_flag_count=len(flags),category_counts=dict(Counter(c['category'] for c in cases)),answer_form_counts=dict(Counter(c['answer_form'] for c in cases)),length_counts=dict(Counter(c['length_group'] for c in cases)),static_issues=dict(Counter(x['issue'] for x in flags)),length_thresholds=[32,256],sensitivity_thresholds=[64,512],length_threshold_status='posthoc exploratory, declared before this script computed group scores; not development-tuned',tokenizer='cl100k_base',serialization='compact JSON, sorted keys, Unicode retained',source_design_sha256=hashlib.sha256((B/'design.json').read_bytes()).hexdigest())
    (OUT/'analysis_metadata.json').write_text(json.dumps(result,ensure_ascii=False,indent=2))
    assert len(cases)==222 and result['joint']==208 
    mainrows=[r for r in table if r['dimension']=='overall']
    for m in METHODS:
        original=read(B/'summary.json')['groups']['all']['mean_score_on_shared'][m]
        assert abs(next(r['joint_mean'] for r in mainrows if r['method']==m)-original)<1e-10
    print(json.dumps(result,ensure_ascii=False,indent=2));print('Overall',mainrows)
if __name__=='__main__':main()
