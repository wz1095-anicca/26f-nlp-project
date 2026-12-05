"""Report coverage and paired scores for completed frozen cases, retaining all status categories."""
from collections import Counter, defaultdict
from itertools import combinations
import json
from pathlib import Path
from statistics import mean, median

ROOT = Path(__file__).resolve().parent
METHODS = ('full', 'rag', 'divide')


def read(path):
    return json.loads(path.read_text())


def canonical(answer):
    return json.dumps(answer, sort_keys=True, ensure_ascii=False, separators=(',', ':'))


def submission(result):
    if result['status'] == 'ok':
        return 'abstained' if result['answer'] is None else 'submitted'
    if 'another lookup after' in result.get('reason', ''):
        return 'lookup_limit'
    if 'compression made no progress' in result.get('reason', ''):
        return 'compression_stall'
    return 'technical_failure'


def by_group(records):
    counts = Counter()
    by_method = defaultdict(Counter)
    shared = []
    internally_consistent = []
    pairs = defaultdict(Counter)
    calls = defaultdict(list)
    sizes = defaultdict(list)
    for row, results, grades in records:
        counts['finished'] += 1
        for method, result in results.items():
            by_method[method][submission(result)] += 1
            calls[method].append(result['completed_calls'])
            sizes[method].append(result['max_input_units'])
        if not grades:
            continue
        counts['graded_cases'] += 1
        counts['bench_' + grades['benchmark_status']] += 1
        grades = grades['outcomes']
        for method, grade in grades.items():
            by_method[method]['benchmark_' + grade['status']] += 1
            if grade.get('judge_counts_consistent') is False:
                by_method[method]['judge_count_mismatch'] += 1
            if grade.get('judge_counts_consistent') is True:
                by_method[method]['judge_count_consistent'] += 1
        if all(grade['status'] == 'scored' for grade in grades.values()):
            shared.append({method: grades[method]['score'] for method in METHODS})
            if all(grade.get('judge_counts_consistent') is not False for grade in grades.values()):
                internally_consistent.append(shared[-1])
            for a, b in combinations(METHODS, 2):
                diff = grades[a]['score'] - grades[b]['score']
                pairs[a + '_vs_' + b]['tie' if abs(diff) < 1e-9 else 'higher' if diff > 0 else 'lower'] += 1
        for a, b in combinations(METHODS, 2):
            if (grades[a]['status'] == grades[b]['status'] == 'scored'
                    and canonical(results[a]['answer']) == canonical(results[b]['answer'])
                    and abs(grades[a]['score'] - grades[b]['score']) > 1e-9):
                counts['identical_json_unequal_score_pairs'] += 1
    return {
        'coverage': dict(counts), 'methods': dict(by_method),
        'shared_scored_cases': len(shared),
        'mean_score_on_shared': {m: mean(v[m] for v in shared) for m in METHODS} if shared else {},
        'shared_without_flagged_count_mismatch': len(internally_consistent),
        'mean_after_excluding_flagged_counts': {m: mean(v[m] for v in internally_consistent) for m in METHODS} if internally_consistent else {},
        'shared_pairwise_comparison': dict(pairs),
        'calls_total': {m: sum(v) for m, v in calls.items()},
        'calls_median': {m: median(v) for m, v in calls.items()},
        'maximum_input_units': {m: max(v) for m, v in sizes.items()},
    }


def main():
    design = read(ROOT / 'design.json')
    ocr_pdfs = {p.stem + '.pdf' for p in (ROOT / 'ocr').glob('*.json') if 'pages' in read(p)}
    groups = defaultdict(list)
    pending = []
    issues = defaultdict(list)
    for row in design['cases']:
        folder = ROOT / row['case']
        if not (folder / 'results.json').exists():
            pending.append(row['case'])
            continue
        results = read(folder / 'results.json')
        f = folder / 'scores.json'
        grades = read(f) if f.exists() else None
        original = read(folder / 'manifest.json')['request']['answer_schema']
        alternatives = original.get('anyOf', [original])
        types = set()
        for alternative in alternatives:
            value = alternative.get('type', 'unspecified')
            types.update(value if isinstance(value, list) else [value])
        response_type = '|'.join(sorted(types - {'null'})) or 'null'
        group_names = ['all', 'domain/' + row['domain'], 'input/' + ('ocr' if row['pdf'] in ocr_pdfs else 'native'), 'answer/' + response_type]
        if grades:
            if not grades.get('gold_present'):
                gold_type = 'missing'
            elif grades['gold'] is None:
                gold_type = 'null'
            elif grades['gold'] in ([], {}, ''):
                gold_type = 'empty'
            else:
                gold_type = 'populated'
            group_names.append('gold/' + gold_type)
        if grades and isinstance(grades.get('gold'), list):
            length = len(grades['gold'])
            group_names.append('gold_list_length/' + ('0' if length == 0 else '1' if length == 1 else '2-5' if length <= 5 else '6+'))
        for group in group_names:
            groups[group].append((row, results, grades))
        for m in METHODS:
            if submission(results[m]) in {'lookup_limit','compression_stall','technical_failure'}:
                issues[submission(results[m])].append([row['case'], m, results[m].get('reason')])
            if not grades:
                continue
            grade = grades['outcomes'][m]
            if grade['status'] != 'scored':
                issues[grade['status']].append([row['case'], m])
            if grade.get('judge_counts_consistent') is False:
                issues['judge_count_mismatch'].append([row['case'], m])
        if grades:
            for a,b in combinations(METHODS,2):
                outs = grades['outcomes']
                if (outs[a]['status'] == outs[b]['status'] == 'scored'
                        and canonical(results[a]['answer']) == canonical(results[b]['answer'])
                        and abs(outs[a]['score']-outs[b]['score']) > 1e-9):
                    issues['identical_json_unequal_score_pairs'].append([row['case'],a,b,outs[a]['score'],outs[b]['score']])
    data = dict(selected=design['selected'], pending=pending, groups={group: by_group(v) for group,v in groups.items()}, issues=issues)
    target = ROOT / 'summary.json'
    tmp = target.with_suffix('.tmp')
    tmp.write_text(json.dumps(data, indent=2, ensure_ascii=False) + '\n')
    tmp.replace(target)
    print(json.dumps(data['groups'].get('all'), ensure_ascii=False))


if __name__ == '__main__':
    main()
