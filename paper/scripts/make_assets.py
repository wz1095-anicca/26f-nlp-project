"""Build every figure (PDF) and table (.tex) used by paper/main.tex from saved results.

No model calls and no randomness: all inputs are JSON files already produced by the
analysis scripts. Regenerate the inputs first if the underlying runs change:
    python analysis/eval_sensitivity.py
    (cd experiment/runs/hint-followup/costs && python break_even.py
     && python reuse_sensitivity.py > reuse_sensitivity.json)

Usage (from the repository root):
    python paper/scripts/make_assets.py
"""
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[2]
FIG = ROOT / "paper" / "figures"
TAB = ROOT / "paper" / "tables"
COSTS = ROOT / "experiment/runs/hint-followup/costs"
SENS = json.loads((ROOT / "analysis/outputs/eval_sensitivity.json").read_text())
BREAK = json.loads((COSTS / "break_even.json").read_text())["summary"]
REUSE = json.loads((COSTS / "reuse_sensitivity.json").read_text())
HINT = json.loads((ROOT / "experiment/runs/hint-followup/full-factorial/summary.json").read_text())

# Fixed reader colors (reference categorical slots 1-3), used in every figure.
READER_COLOR = {"Full": "#257de0", "RAG": "#f47230", "Divide": "#00b894"}
INK, MUTED, GRID = "#191919", "#666666", "#e5e5e5"
DOMAIN_LABEL = {"10kq": "10-K/10-Q", "credit_agreement": "Credit agreement",
                "research": "Research paper", "resume": "R\\'esum\\'e", "swimming": "Swimming"}
PLOT_DOMAIN = {**DOMAIN_LABEL, "resume": "Résumé"}

plt.rcParams.update({"font.size": 9, "axes.edgecolor": MUTED, "axes.labelcolor": INK,
                     "xtick.color": MUTED, "ytick.color": MUTED, "axes.titlesize": 10,
                     "axes.spines.top": False, "axes.spines.right": False})


def save(fig, name):
    """Write one figure as vector PDF (for LaTeX) and PNG (for quick viewing)."""
    fig.tight_layout()
    fig.savefig(FIG / f"{name}.pdf")
    fig.savefig(FIG / f"{name}.png", dpi=200)
    plt.close(fig)


def write_table(name, body):
    (TAB / f"{name}.tex").write_text(body.strip() + "\n")


def f3(x):
    return f"{x:.3f}"


def gap(t):
    """Paired mean difference with its document-clustered bootstrap CI, e.g. +0.011 [-0.027, +0.041]."""
    lo, hi = t["ci95"]
    return rf"${t['mean_diff']:+.3f}$ {{\footnotesize[${lo:+.3f}$, ${hi:+.3f}$]}}"


# Figure 1: in how many questions is each reader cheaper, under three reuse scenarios.
def fig_reuse():
    scen = [("one_question", "One question\nper document"),
            ("sampled_questions", "Sampled questions\nper document"),
            ("all_schema_fields", "Every schema field\nper document")]
    fig, ax = plt.subplots(figsize=(6.0, 2.7))
    width = 0.36
    for i, reader in enumerate(("RAG", "Full")):
        vals = [REUSE["reuse_scenarios"][k]["cheaper"].get(reader.lower(), 0) for k, _ in scen]
        xs = [j + (i - 0.5) * (width + 0.02) for j in range(len(scen))]
        bars = ax.bar(xs, vals, width, color=READER_COLOR[reader], label=f"{reader} cheaper")
        ax.bar_label(bars, padding=2, color=INK, fontsize=8)
    ax.set_xticks(range(len(scen)), [lab for _, lab in scen])
    ax.set_ylabel("Questions (of 121)")
    ax.set_title("Which reader is cheaper depends on how often a document is queried")
    ax.yaxis.grid(True, color=GRID)
    ax.set_axisbelow(True)
    ax.set_ylim(0, 130)
    ax.legend(frameon=False, loc="upper right")
    save(fig, "reuse_scenarios")


# Figure 2: break-even reuse count N* (Full becomes cheaper than RAG) by domain.
def fig_break_even(column=False):
    """column=True draws a one-column version for the two-column ACL paper (break_even_acl.pdf)."""
    never = "Never" if column else "Never\n(≤ 1000)"
    buckets = [("1", "1", "#c6dbf5"), ("2-5", "2–5", "#8fbbea"), ("6-20", "6–20", "#4f94dc"),
               ("21+", "21+", "#1f5fae"), ("never", never, "#a8a8a8")]
    data = BREAK["both_perfect"]["by_domain"]
    domains = sorted(data, key=lambda d: -sum(data[d].values()))
    fig, ax = plt.subplots(figsize=(3.2, 2.5) if column else (6.4, 2.6))
    left = [0] * len(domains)
    for key, label, color in buckets:
        vals = [data[d].get(key, 0) for d in domains]
        ax.barh(range(len(domains)), vals, left=left, color=color, label=label,
                edgecolor="white", linewidth=1.5)
        left = [a + b for a, b in zip(left, vals)]
    ax.set_yticks(range(len(domains)), [PLOT_DOMAIN[d] for d in domains])
    ax.invert_yaxis()
    ax.set_xlabel("Questions where both readers score 1.0")
    median = BREAK["both_perfect"]["median_finite_break_even"]
    if column:
        ax.set_title(f"Break-even reuse count N* (median {median})")
        ax.legend(frameon=False, ncol=5, loc="upper center", bbox_to_anchor=(0.35, -0.3),
                  handlelength=1.0, columnspacing=0.8,
                  title="Uses of one document until Full is cheaper", title_fontsize=6.5)
        save(fig, "break_even_acl")
        return
    ax.set_title(f"Break-even reuse count by domain (median finite N* = {median})")
    ax.legend(frameon=False, loc="center left", bbox_to_anchor=(1.01, 0.5),
              title="N* (uses of one\ndocument until\nFull is cheaper)", title_fontsize=8)
    save(fig, "break_even")


def fig_break_even_acl():
    # Smaller type so the one-column figure stays legible at ACL column width.
    with plt.rc_context({"font.size": 7, "axes.titlesize": 7.5}):
        fig_break_even(column=True)


# Figure 3: hint intervention, mean native field score on the 23 held-out questions.
def fig_hint():
    m = HINT["all_questions"]["means"]
    groups = [("Full", m["full_plain"], m["full_domain"]), ("RAG", m["rag_plain"], m["rag_domain"])]
    fig, ax = plt.subplots(figsize=(4.8, 2.7))
    width = 0.36
    for i, (label, color) in enumerate((("No hint", "#b5b5b5"), ("Domain hint", "#6a4ce2"))):
        xs = [j + (i - 0.5) * (width + 0.02) for j in range(len(groups))]
        bars = ax.bar(xs, [g[1 + i] for g in groups], width, color=color, label=label)
        ax.bar_label(bars, fmt="%.3f", padding=2, color=INK, fontsize=8)
    ax.set_xticks(range(len(groups)), [g[0] for g in groups])
    ax.set_ylim(0, 1)
    ax.set_ylabel("Mean field score\n(no submission = 0)")
    ax.set_title("Mean score with and without the domain hint (n = 23)")
    ax.yaxis.grid(True, color=GRID)
    ax.set_axisbelow(True)
    ax.legend(frameon=False, loc="upper right")
    save(fig, "hint_intervention")


# Figure 4: how the mean gaps move when flagged questions are excluded.
def fig_sensitivity():
    variants = [("all", "All jointly scored"), ("A_drop_eval_flagged_rag_losses", "A: drop evaluation-\nflagged RAG losses"),
                ("B_drop_gold_flagged_by_audit", "B: drop audit-\nflagged gold"), ("A_and_B", "A and B")]
    s = SENS["sensitivity"]
    fig, ax = plt.subplots(figsize=(6.0, 2.6))
    for key, label, color, dy in (("full_minus_rag", "Full − RAG", READER_COLOR["RAG"], -0.12),
                                  ("full_minus_divide", "Full − Divide", READER_COLOR["Divide"], 0.12)):
        ys = [i + dy for i in range(len(variants))]
        # Point = mean paired difference; bar = 95% document-clustered bootstrap CI.
        tests = [s[v]["tests"][key] for v, _ in variants]
        xs = [t["mean_diff"] for t in tests]
        err = [[x - t["ci95"][0] for x, t in zip(xs, tests)], [t["ci95"][1] - x for x, t in zip(xs, tests)]]
        ax.errorbar(xs, ys, xerr=err, fmt="none", ecolor=color, elinewidth=1.5, zorder=2)
        ax.scatter(xs, ys, s=40, color=color, label=label, zorder=3)
    ax.axvline(0, color=MUTED, linewidth=1)
    ax.set_xticks([-0.04, 0, 0.04, 0.08])
    ax.set_yticks(range(len(variants)), [f"{lab} (n={s[v]['questions']})" for v, lab in variants])
    ax.invert_yaxis()
    ax.set_xlabel("Mean score difference, positive = Full better\n(bars: 95% document-bootstrap CI)")
    ax.set_title("Sensitivity of the reader gaps to evaluation problems")
    ax.xaxis.grid(True, color=GRID)
    ax.set_axisbelow(True)
    ax.legend(frameon=False, loc="center left", bbox_to_anchor=(1.01, 0.5))
    save(fig, "eval_sensitivity")


# Table: overall means on the jointly scored set and with failures as zero.
def tab_overall():
    a, q = SENS["sensitivity"]["all"], SENS["failure_inclusive"]
    rows = "\n".join(
        f"{name} & {f3(m['full'])} & {f3(m['rag'])} & {f3(m['divide'])} & "
        f"{gap(t['full_minus_rag'])} & {gap(t['full_minus_divide'])} \\\\"
        for name, m, t in ((f"Jointly scored ($n={a['questions']}$)", a, a["tests"]),
                           (f"No submission $=0$ ($n={q['questions']}$)", q, q)))
    write_table("overall", rf"""
\begin{{tabular}}{{lccccc}}
\toprule
Scoring set & Full & RAG & Divide & F$-$R [95\% CI] & F$-$D [95\% CI] \\
\midrule
{rows}
\bottomrule
\end{{tabular}}""")


# Table: domain x cardinality means.
def tab_domain_cardinality():
    rows = "\n".join(
        f"{DOMAIN_LABEL[r['domain']]} & {r['cardinality'].replace('_', ' ')} & {r['questions']} & "
        f"{r['documents']} & {f3(r['full'])} & {f3(r['rag'])} & {f3(r['divide'])} \\\\"
        for r in SENS["domain_cardinality"])
    write_table("domain_cardinality", rf"""
\begin{{tabular}}{{llrrccc}}
\toprule
Domain & Cardinality & Qs & Docs & Full & RAG & Divide \\
\midrule
{rows}
\bottomrule
\end{{tabular}}""")


# Table: attribution of the RAG < Full gap, with the evaluation-artifact column.
def tab_attribution():
    label = {"partial_answer": ("Stopped at a partial answer with budget left", "Retrieval/completion"),
             "output_convention": ("Evidence seen; scale or sign convention differs", "Evaluation"),
             "judge_gold_wording": ("Wording, judge or gold issue", "Evaluation"),
             "field_scope": ("Different reading of the field's scope", "Task specification")}
    rows = "\n".join(f"{label[a['category']][0]} & {label[a['category']][1]} & {a['questions']} & "
                     f"{a['gap_share'] * 100:.0f}\\% \\\\" for a in SENS["attribution"])
    write_table("attribution", rf"""
\begin{{tabular}}{{p{{6.2cm}}lrr}}
\toprule
Failure category & Source & Qs & Share of gap \\
\midrule
{rows}
\bottomrule
\end{{tabular}}""")


# Table: evaluation sensitivity.
def tab_sensitivity():
    names = {"all": "All jointly scored", "A_drop_eval_flagged_rag_losses": "A: drop evaluation-flagged RAG losses",
             "B_drop_gold_flagged_by_audit": "B: drop audit-flagged gold", "A_and_B": "A and B"}
    rows = "\n".join(f"{names[k]} & {v['questions']} & {f3(v['full'])} & {f3(v['rag'])} & {f3(v['divide'])} & "
                     f"{gap(v['tests']['full_minus_rag'])} & {gap(v['tests']['full_minus_divide'])} \\\\"
                     for k, v in SENS["sensitivity"].items())
    write_table("sensitivity", rf"""
\begin{{tabular}}{{lrccccc}}
\toprule
Subset & $n$ & Full & RAG & Divide & F$-$R [95\% CI] & F$-$D [95\% CI] \\
\midrule
{rows}
\bottomrule
\end{{tabular}}""")


# Table: hint intervention with effects and cluster-bootstrap intervals.
def tab_hint():
    a = HINT["all_questions"]
    m, st = a["means"], a["states"]
    row = lambda name, k: f"{name} & {f3(m[k])} & {st[k].get('no_submission', 0)}/23 \\\\"
    eff = lambda name, e: (f"{name} & {e['change']:+.3f} & {e['wins_losses_ties'][0]}/"
                           f"{e['wins_losses_ties'][1]}/{e['wins_losses_ties'][2]} & "
                           f"[{e['cluster_bootstrap_95'][0]:+.3f}, {e['cluster_bootstrap_95'][1]:+.3f}] \\\\")
    write_table("hint", rf"""
\begin{{tabular}}{{lcc}}
\toprule
Condition & Mean score & No submission \\
\midrule
{row('Full', 'full_plain')}
{row('Full + domain hint', 'full_domain')}
{row('RAG', 'rag_plain')}
{row('RAG + domain hint', 'rag_domain')}
\bottomrule
\end{{tabular}}
\par\medskip
\begin{{tabular}}{{lccc}}
\toprule
Hint effect & Change & W/L/T & 95\% CI (by filing) \\
\midrule
{eff('Full', a['full_hint_effect'])}
{eff('RAG', a['rag_hint_effect'])}
\bottomrule
\end{{tabular}}""")


if __name__ == "__main__":
    FIG.mkdir(parents=True, exist_ok=True)
    TAB.mkdir(parents=True, exist_ok=True)
    for build in (fig_reuse, fig_break_even, fig_break_even_acl, fig_hint, fig_sensitivity, tab_overall,
                  tab_domain_cardinality, tab_attribution, tab_sensitivity, tab_hint):
        build()
    print("wrote", sorted(p.name for p in FIG.iterdir()), sorted(p.name for p in TAB.iterdir()))
