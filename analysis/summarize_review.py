"""Import a completed/part-completed 30-question XLSX; preserve direct and inherited judgments."""
import argparse, collections, csv, hashlib, json, posixpath, shutil, zipfile
from pathlib import Path
import xml.etree.ElementTree as ET
A=Path(__file__).resolve().parent
NS={'s':'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}
def readcsv(p):
    with p.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def savecsv(p,rows):
    with p.open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def main():
    ap=argparse.ArgumentParser();ap.add_argument('xlsx',type=Path);args=ap.parse_args()
    with zipfile.ZipFile(args.xlsx) as z:
        strings=[''.join(x.itertext()) for x in ET.fromstring(z.read('xl/sharedStrings.xml'))]
        sheets=ET.fromstring(z.read('xl/workbook.xml')).find('s:sheets',NS)
        chosen=next((s for s in sheets if s.attrib['name']=='人工核查30题'),None)
        if chosen is None:chosen=next(s for s in sheets if s.attrib['name']=='逐题核查')
        rid=chosen.attrib['{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id']
        target=next(x.attrib['Target'] for x in ET.fromstring(z.read('xl/_rels/workbook.xml.rels')) if x.attrib['Id']==rid)
        target=target.lstrip('/') if target.startswith('/') else posixpath.normpath('xl/'+target)
        root=ET.fromstring(z.read(target));cells={}
        for c in root.findall('.//s:c',NS):
            v=c.find('s:v',NS)
            if v is not None:cells[c.attrib['r']]=strings[int(v.text)] if c.attrib.get('t')=='s' else v.text
    es=json.loads((A/'inputs/review_manifest.json').read_text());maps=json.loads((A/'inputs/review_input_map.json').read_text())
    index=json.loads((A/'inputs/review_index.json').read_text())
    key={(r['case'],r['anonymous']):r for r in readcsv(A/'inputs/review_key.csv')}
    features={r['case']:r for r in readcsv(A/'outputs/case_features.csv')}
    lookup={(m['case'],m['anonymous']):m for m in maps};rows=[];case_rows=[]
    for i,e in enumerate(es,1):
        case=e['case'];f=features[case];gold_entries=[]
        lo=index[i-1]['start'];hi=index[i]['start'] if i<len(index) else 1700
        for r in range(lo,hi):
            if 'gold疑问' in cells.get(f'H{r}',''):
                value=cells.get(f'J{r}','');note=cells.get(f'L{r}','')
                if value or note:gold_entries.append({'cell':f'J{r}','judgment':value,'notes':note})
        groups=collections.defaultdict(list)
        for letter,v in e['answers'].items():groups[json.dumps(v,ensure_ascii=False,sort_keys=True)].append(letter)
        for letters in groups.values():
            direct=[]
            for letter in letters:
                m=lookup[case,letter];value=cells.get(m['judgment_cell'],'')
                if value:direct.append((letter,value,cells.get(m['notes_cell'],'')))
            if len({r[1] for r in direct})>1:raise ValueError(f'Conflicting labels in identical group: {case}, {letters}')
            for letter in letters:
                m=lookup[case,letter];k=key[case,letter];raw=cells.get(m['judgment_cell'],'');note=cells.get(m['notes_cell'],'')
                label=raw or (direct[0][1] if direct else '')
                rows.append(dict(question_number=i,case=case,question=e['question_zh'],pdf=e['pdf'],category=f['category'],cardinality=f['cardinality'],answer_form=f['answer_form'],anonymous=letter,method=k['method'],human_judgment=label,judgment_entered=raw,judgment_origin='direct' if raw else 'identical_answer_inherited' if direct else 'pending',inherited_from=direct[0][0] if not raw and direct else '',notes_entered=note,effective_notes=note or (direct[0][2] if direct else ''),gold_reviews_json=json.dumps(gold_entries,ensure_ascii=False),official_status=k['official_status'],official_score=k['official_score']))
        rr=[r for r in rows if r['case']==case];case_rows.append(dict(question_number=i,case=case,pdf=e['pdf'],category=f['category'],cardinality=f['cardinality'],question=e['question_zh'],review_state='reviewed' if all(r['human_judgment'] for r in rr) else 'partial' if any(r['human_judgment'] for r in rr) else 'pending',gold_reviews=gold_entries))
    rows.sort(key=lambda r:(r['question_number'],r['anonymous']));assert len(rows)==90 and len({r['case'] for r in rows})==30
    out=A/'outputs'
    for r in rows:
        qnum=int(r['question_number'])
        r['review_assistance']='AI-assisted' if qnum in [23,24] else 'reviewer-led; assistant-selected evidence visible'
        r['adjudication_flag']='open-ended coverage criterion changed after review began' if qnum==23 else 'publication platform versus formal venue ambiguity' if qnum==24 else ''
    savecsv(out/'human_review_30.csv',rows)
    savecsv(out/'review_sample_30.csv',[{k:v for k,v in r.items() if k!='gold_reviews'} for r in case_rows])
    summary=dict(questions=30,predictions=90,reviewed_questions=sum(r['review_state']=='reviewed' for r in case_rows),pending_questions=sum(r['review_state']=='pending' for r in case_rows),partial_questions=sum(r['review_state']=='partial' for r in case_rows),direct_judgments=sum(r['judgment_origin']=='direct' for r in rows),inherited_judgments=sum(r['judgment_origin']=='identical_answer_inherited' for r in rows),pending_predictions=sum(not r['human_judgment'] for r in rows),counts={m:dict(collections.Counter(r['human_judgment'] or 'pending' for r in rows if r['method']==m)) for m in ['full','rag','divide']},category_counts=dict(collections.Counter(r['category'] for r in case_rows)),source_sha256=hashlib.sha256(args.xlsx.read_bytes()).hexdigest(),sample_selection=json.loads((A/'inputs/sampling_record.json').read_text()),cases=case_rows)
    (out/'human_review_30_summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2))
    dest=out/'Human_Review_Completed.xlsx'
    if args.xlsx.resolve()!=dest.resolve():shutil.copy2(args.xlsx,dest)
    lines=['# 30-question human review — progress','',f"Reviewed: {summary['reviewed_questions']}/30 questions. Pending: {summary['pending_questions']}; partial: {summary['partial_questions']}.",'','Judgments and comments are preserved from the supplied workbook. Blank inputs remain pending unless an explicitly reviewed, exactly identical output supplies the judgment. Questions 23 and 24 are marked AI-assisted.','', '| Method | Supported | Partially supported | Unsupported | Unable to judge | Not submitted | Pending |','|---|---:|---:|---:|---:|---:|---:|']
    for method,c in summary['counts'].items():lines.append('| '+method.upper()+' | '+' | '.join(str(c.get(k,0)) for k in ['支持','部分支持','不支持','无法判断','未交卷','pending'])+' |')
    lines+=['','Interpretation is provided in Human_Review_Summary_EN.md. Raw labels are retained even where the rubric or evidence requires adjudication; labels are not silently corrected.','', 'Sampling: category and single/list/any coverage, excluding the original 15. Only two unselected swimming cases remained, so one additional eligible case was randomly selected from the remaining pool. The 200-item citation-list question was replaced for workload reasons by a randomly selected unreviewed research-list case with at most 30 gold items. Neither exception used model performance as a selection criterion.','', 'Sources: completed spreadsheet, inputs/review_key.csv, review_manifest.json, review_input_map.json and the frozen batch-05 outputs. No new model calls or automatic-score changes.']
    print(json.dumps({k:v for k,v in summary.items() if k not in ['cases','sample_selection']},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
