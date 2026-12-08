from score import OUT,load

j=load(OUT/"scores.json")
d=load(OUT/"diagnostics.json")
def pct(v):
    return f"{v:.1%}"

lines=["# Basic and prompt-enhanced RAG on original field schemas",
       "",
       "Three Q2 2024 filings from Alphabet, Amazon and Meta were reused from the earlier explicit-question test. These issuers were outside the seven-issuer financial hint study. The reader received only the original ExtractBench field identifier and projected schema. Both conditions used the same Contriever index of PDF text, 8 lookups and 10,000 application-input characters per call. Enhanced RAG appended the unchanged [domain note](domain.txt) to every reader task. Both variants ran headless with gpt-6.2-sol and low reasoning effort.",
       "",
       "The six segment questions were each run twice per arm. The six balance-sheet questions were each run once per arm. Each score below measures the fraction of prespecified reference records that appeared with an unambiguous correct period, level, entity and amount. Unsupported or additional rows outside the designated source tables are not graded for precision. The local gold covers 100 distinct records, 88 from segment tables and 12 from balance sheets. The earlier custom questions covered 47 records under different wording, schema and grading. Results here use local gold and are not official ExtractBench scores.",
       "",
       "| Field | Basic coverage by run | Enhanced coverage by run | Basic reader calls | Enhanced reader calls |",
       "|---|---|---|---:|---:|"]
for k in j["by_case_coverage"]:
    runs=sorted([r for r in j["runs"] if r["case"]==k],key=lambda r:r["repeat"])
    arms=[[r for r in runs if r["arm"]==arm] for arm in ("rag","rag-domain")]
    pairs=["; ".join(f"{r['matched']}/{r['reference']}" for r in arm) for arm in arms]
    ns=[" + ".join(str(r["calls"]) for r in arm)for arm in arms]
    lines.append("| "+" | ".join([k,*pairs,*ns])+" |")
lines+=["","| Group and arm | Equal-weight question coverage | Matched / reference rows across runs | Company | Business groupings | Calls | Estimated direct reader USD |",
        "|---|---:|---:|---:|---:|---:|---:|"]
for group,arms in j["summary"].items():
    for arm,r in arms.items():
        ratio=lambda x: f"{x[0]}/{x[1]}" if x[1] else "—"
        lines.append(f"| {group}, {arm} | {pct(r['macro_coverage'])} | {ratio(r['records'])} | {ratio(r['company'])} | {ratio(r['segments'])} | {r['calls']} | {r['reader_estimate_usd']:.3f} |")
lines+=["","## Which questions changed?","",
       "Two of the six income-statement questions account for the entire gain in mean strict coverage; four tied after averaging their repeats. On Meta revenue, basic RAG returned only company totals on both runs (4/12). Enhanced RAG recovered Family of Apps and Reality Labs in both runs (10/12). For two company periods it returned both reported and constant-currency revenue as actuals under the same key. For example, FY2024 Q2 included $39,071m and $39.44bn. The score requires an unambiguous company amount. [Meta enhanced final input](rep-1/results/meta-revenue/rag-domain/requests/read-04.json)",
       "",
       "On Amazon operating income, both versions returned the expected figures and periods. The Amazon filing names North America and International as operating segments. On both runs basic RAG labeled these rows as geographic segments; enhanced RAG labeled them as business segments, moving coverage from 8/16 to 16/16. [Original segment table](../new-issuers/evidence/amazon-p19.txt)",
       "",
       "On the two comparative quarters alone (the periods included in the earlier clear-wording study) the six segment questions recover 66/88 basic and 80/88 enhanced typed, unambiguous reference rows across both repeats. The earlier clear-wording study used a simpler company/business-name schema. Both task wording and output schema changed, so the observed difference cannot be attributed to wording alone."]
lines+=["","## Effect of scoring conventions","",
       "As a post-hoc sensitivity check, the second column below accepts the correct typed record even when another amount appears for the same key; the third additionally accepts a correctly named business reported with the wrong segment type. All refer to the six income-statement questions. Correctly normalized dollar amounts and periods are still required.",
       "",
       "| Arm | Primary unambiguous | Correct typed amount present | Named amount present |","|---|---:|---:|---:|"]
for arm in ("rag","rag-domain"):
    s=d["macro"][arm+"/segmented"]
    lines.append("| "+" | ".join([arm]+[pct(s[k]) for k in ("matched","typed_present","named_amount_present")])+" |")
lines+=["","The reader-cost projection uses the previously specified direct API text assumptions with unchanged outputs. It excludes indexing, grading and infrastructure. It is not an observed bill. Both arms used the existing PDF index. No separately indexed knowledge document was tested.",
       "",
       f"The verification matched {j['unique_calls']} distinct headless sessions to the exact logged prompts, checked each prompt budget and hint, and checked each matched pair's initial prompt. Full prompts, retrieval traces and responses are stored in [first runs](rep-1/results/) and [repeats](rep-2/results/). See the [frozen protocol](protocol.md), [new source-table references](gold.json), [scores](scores.json), [sensitivity scores](diagnostics.json), and [earlier explicit-scope study](../new-issuers/README.md).",
       "",
       "For offline scoring run `python score.py`, `python diagnose.py`, then `python report.py` in the existing experiment environment. The live launcher `python run_native.py` uses completed receipts on resume. A new independent run requires a clean destination for reader receipts."]
(OUT/"README.md").write_text("\n".join(lines)+"\n")
