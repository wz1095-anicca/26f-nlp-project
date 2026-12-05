"""Render the batch results using the verified traces, scores, and blind review."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
METHODS = {'full':'Full-document','rag':'RAG','divide':'Divide-and-Conquer'}
DOMAINS = {'10kq':'财报','credit_agreement':'信贷协议','resume':'简历','research':'论文','swimming':'游泳成绩'}


def read(path):
    return json.loads((ROOT / path).read_text())


def main():
    summary=read('summary.json')
    trace=read('progress.json')
    flags=read('observations.json')
    groups=summary['groups']
    all_cases=groups['all']
    state=all_cases['coverage']
    obs=flags['counts']
    complete=state.get('finished',0)
    lines=[
        '# 第五批结果', '',
        f"共抽取 223 道，已取得 {complete} 道的运行记录，{state.get('graded_cases',0)} 道有评分记录，{trace['case_state'].get('verified',0)} 道已核验分步日志。每题由三条 pipeline 分别作答。",
        '', '| Pipeline | 交了具体值（含空清单） | 交了 null | 查询用尽 | 压缩停滞 | 其他运行失败 | 有数值评分 | 可比题均分 | 模型调用 |',
        '|---|---:|---:|---:|---:|---:|---:|---:|---:|'
    ]
    for k,name in METHODS.items():
        m=all_cases['methods'][k]
        score=all_cases['mean_score_on_shared'].get(k)
        score='—' if score is None else f'{score:.3f}'
        lines.append(f"| {name} | {m.get('submitted',0)} | {m.get('abstained',0)} | {m.get('lookup_limit',0)} | {m.get('compression_stall',0)} | {m.get('technical_failure',0)} | {m.get('benchmark_scored',0)} | {score} | {all_cases['calls_total'][k]:,} |")
    lines += [
        '', f"可比题均分限于三者都有 ExtractBench 数值评分的同一组 {all_cases['shared_scored_cases']} 道题，范围为 0–1。未交卷、参考字段缺失、评分器异常等状态保留在总数中。模型交了 null 时，由该原字段的 metric 决定得分。需要模型判断的原生 metric 使用本实验的 headless GPT-6.2 Sol judge，传入 ExtractBench 的评分要求。完全相同的 judge 请求复用结果，本轮不能据此估计多次独立评分的稳定性。模型调用数包含各方法所有已完成的读题、查证、map 和 supervisor 调用，评分另计。",
        '', '## 各组覆盖和同题得分', '',
        '| 组别 | 已运行题目 | 三者均可评分 | Full-document | RAG | Divide-and-Conquer |',
        '|---|---:|---:|---:|---:|---:|'
    ]
    selected_groups = {**{'domain/'+k:v for k,v in DOMAINS.items()},'input/native':'PDF 自带的文本层','input/ocr':'本地 OCR'}
    for k,title in selected_groups.items():
        if k not in groups: continue
        g=groups[k]
        cells=[f"{g['mean_score_on_shared'][m]:.3f}" if m in g['mean_score_on_shared'] else '—' for m in METHODS]
        lines.append(f"| {title} | {g['coverage']['finished']} | {g['shared_scored_cases']} | "+' | '.join(cells)+' |')
    lines += ['', '同一 PDF 可能贡献多道题。各组的文档数、题量、内容和评分规则不同，这些均分用于定位值得复核的例子。', '', '## RAG 和 supervisor 的待复核记录','']
    lines += [
        f"- RAG 有 {obs.get('rag_limit_requested_another_lookup',0)} 道在八次查询之后又请求查询，{obs.get('rag_repeated_identical_tool_and_argument',0)} 道重复过完全相同的工具及参数。重复查询本身不能判为错误。",
        f"- Divide-and-Conquer 有 {obs.get('divide_used_intermediate_compression',0)} 道用了至少一轮中间压缩。Supervisor 在 {obs.get('supervisor_null_other_reader_submitted_value',0)} 道交了 null、同时至少另一种方法交了具体值。判定是否丢失证据需要逐题核对任务口径和 supervisor 真正收到的材料。",
        f"- {all_cases['coverage'].get('identical_json_unequal_score_pairs',0)} 对方法在同题输出结构相同但得分不同。数组评分记录中，有 {sum(x.get('judge_count_mismatch',0) for x in all_cases['methods'].values())} 条的匹配、遗漏或多报数与数组长度对不上。数目对得上也仍有可能判错。",
        '', '[预登记的独立原文笔记](review/source-first.md) · [匿名答案复核](review/peer.md) · [逐题观察](case-notes.md) · [原始统计与评分例外](summary.json) · [逐题日志核验](comparison-index.json) · [RAG 与 supervisor 可复查的题号](observations.json)',
    ]
    (ROOT/'results.md').write_text('\n'.join(lines)+'\n')


if __name__=='__main__':
    main()
