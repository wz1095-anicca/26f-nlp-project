"""Build the frozen questions, verify transcribed source figures, and fingerprint inputs before inference."""
import hashlib
import json
import re
import subprocess
from pathlib import Path
import pymupdf

HERE = Path(__file__).resolve().parent
def save(name, data):
    (HERE / name).write_text(json.dumps(data, indent=2) + "\n")
def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

# Amounts USD millions; comparative quarters listed here 2023 first, then 2024.
tables = {
    "alphabet": (32, 5, 27225, {
        "Consolidated": ([74604,84742], [21838,27425]), "Google Services": ([66285,73928],[23454,29674]),
        "Google Cloud": ([8031,10347],[395,1172]), "Other Bets": ([285,365],[-813,-1134])}),
    "amazon": (19, 6, 71178, {
        "Consolidated": ([134383,147977],[7681,14672]), "North America": ([82546,90033],[3211,5065]),
        "International": ([29697,31663],[-895,273]), "AWS": ([22140,26281],[5365,9334])}),
    "meta": (28, 6, 32045, {
        "Consolidated": ([31999,39071],[9392,14847]), "Family of Apps": ([31723,38718],[13131,19335]),
        "Reality Labs": ([276,353],[-3739,-4488])})}
design, references, files = {}, {}, {}
year_keys = ["2023-06-30", "2024-06-30"]
fields = ["revenue", "operating-income", "cash"]
aliases = {"Consolidated": ["Consolidated", "Total", "Company", "Companywide", "Consolidated total", "Total company",
             "Alphabet", "Alphabet Inc", "Amazon", "Amazon.com, Inc.", "Meta", "Meta Platforms, Inc."],
           "AWS": ["AWS","Amazon Web Services","Amazon Web Services (AWS)"],
           "Family of Apps":["Family of Apps", "FoA","Family of Apps (FoA)"],
           "Reality Labs":["Reality Labs","RL","Reality Labs (RL)"]}
schema = {"type":"array", "items":{"type":"object","properties":{"business":{"type":"string"},"period_end":{"type":"string","format":"date"},"usd_millions":{"type":"number"}},"required":["business","period_end","usd_millions"],"additionalProperties":False}}
for issuer,(segment_page,cash_page,cash,segments) in tables.items():
    path = HERE / "sources" / (issuer+"-2024q2.pdf")
    files[issuer] = {"file":str(path.relative_to(HERE)), "sha256":digest(path),"pages":len(pymupdf.open(path))}
    assert "10-Q" in pymupdf.open(path)[0].get_text()
    for field_idx,field in enumerate(fields):
        is_cash = field=="cash"
        page = cash_page if is_cash else segment_page
        source = subprocess.check_output(["pdftotext","-f",str(page),"-l",str(page),"-layout",str(path),"-"]).decode()
        (HERE/"evidence"/f"{issuer}-p{page}.txt").write_text(source)
        # Second independent parser verifies the literal values are present in the model's actual input too.
        model_text = pymupdf.open(path)[page-1].get_text()
        if is_cash:
            q = 'Extract consolidated cash and cash equivalents as of June 30, 2024. Return one record using "Consolidated" as the business and the balance-sheet date as period_end. Report USD millions.'
            vals = [("Consolidated",year_keys[1],cash)]
            cash_rows=[s for s in source.splitlines() if re.match(r"\s*Cash and cash equivalents\s+\$",s,re.I)]
            assert len(cash_rows)==1 and f"{cash:,}" in cash_rows[0]
        else:
            metric = "revenue (net sales)" if field_idx==0 else "operating income (loss)"
            q = f'Extract {metric} for the two three-month periods ended June 30, 2024 and June 30, 2023. For each period give the consolidated company and each named business grouping in the issuer\'s operating segment results, including any group of other businesses. Exclude unallocated corporate and reconciliation items. Use "Consolidated" for the company and the printed names for businesses. Report signed USD millions and the quarter-end date.'
            vals = [(k,yr,value) for k,col in segments.items() for yr,value in zip(year_keys,col[field_idx])]
            # Verify each comparative pair sits on one row and follows the issuer-specific order in the Q2 columns.
            for name,cols in segments.items():
                raw = list(cols[field_idx]); raw = raw[::-1] if issuer=="meta" else raw
                fmt = [f"({-v:,})" if v<0 else f"{v:,}" for v in raw]
                assert any(re.search(r"(?<![0-9,])"+re.escape(fmt[0])+r"\s+\$?\s*"+re.escape(fmt[1])+r"(?![0-9,])", line) for line in source.splitlines()),(issuer,field,name,fmt)
        for _,_,v in vals:
            token = f"({-v:,})" if v<0 else f"{v:,}"
            assert token in model_text, (issuer, field, token)
        key = issuer+"-"+field
        design[key] = {"issuer":issuer,"request":{"field":field,"question":q,"answer_schema":schema}}
        references[key] = {"physical_pdf_page":page,"file":str(path.relative_to(HERE)), "records":[dict(business=b,period_end=p,usd_millions=v) for b,p,v in vals]}
save("questions.json", design); save("gold.json",references); save("aliases.json",aliases)
save("frozen.json", {"inputs":files,"hashes":{n:digest(HERE/n) for n in ["questions.json","gold.json","aliases.json","domain.txt","PREREG.md"]}})
