# Paper assets

The report itself is written in the team's Overleaf project, not here. This folder keeps the script that regenerates the figures and LaTeX tables from saved results, so every number in the report can be traced to an analysis.

| Output | Built from | Used in the report |
|---|---|---|
| `figures/break_even_acl.pdf` | `costs/break_even.json` | Figure 1, break-even reuse count |
| `tables/overall.tex`, `tables/sensitivity.tex`, `tables/attribution.tex`, `tables/domain_cardinality.tex` | `analysis/outputs/eval_sensitivity.json` | Broad comparison, attribution, evaluation sensitivity, field-type appendix |
| `tables/hint.tex` | `full-factorial/summary.json` | Hint follow-up |

`figures/` and `tables/` are generated, so they are not tracked. To rebuild them, run these commands from the repository root:

```bash
/opt/anaconda3/bin/python3.13 analysis/eval_sensitivity.py
cd experiment/runs/hint-followup/costs && TIKTOKEN_CACHE_DIR=$PWD/tokenizer-cache /opt/anaconda3/bin/python3.13 break_even.py && TIKTOKEN_CACHE_DIR=$PWD/tokenizer-cache /opt/anaconda3/bin/python3.13 reuse_sensitivity.py > reuse_sensitivity.json && cd -
/opt/anaconda3/bin/python3.13 paper/scripts/make_assets.py
```

The cost steps need the run data restored from the handoff ZIP. No step uses randomness except the bootstrap intervals, which use seed 0 and 10,000 resamples.
