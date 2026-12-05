# 把定稿文本排成一页 Letter PDF，字号不低于 10.5pt
import pymupdf
A=lambda u,t:f'<a href="{u}">{t}</a>'
html=f'''
<h1>Evidence Shape and PDF-to-JSON Extraction: A Comparison of Full-Document, Chunk-Based, and RAG Pipelines</h1>
<p class="by">[Team member names] &middot; Fundamentals of NLP final project proposal</p>
<h2>Problem and hypothesis</h2>
<p>We will test when full-document, chunk-and-merge, and retrieval-based pipelines work best for converting long PDFs into schema-defined JSON. In the ExtractBench baselines, frontier models given whole PDFs produced valid JSON in only 107 of 210 runs, and the authors leave decomposition and retrieval as future work.</p>
<p>Our hypothesis is that the best pipeline depends on evidence shape: how many chunks hold a field's answers, and how closely those passages resemble the field's description. We expect RAG to do best on concentrated, easily queried fields and chunk-and-merge on dispersed lists. We expect full-document extraction to degrade as the required output grows.</p>
<h2>Dataset</h2>
<p>We will use {A("https://arxiv.org/abs/2602.12247","ExtractBench")} (Ferguson et al., 2026): 35 PDFs (2,076 pages) in five domains, each with a JSON Schema, human-annotated gold JSON, and {A("https://github.com/ContextualAI/extract-bench","public scoring code")}. The main comparison uses the 23 long documents (credit agreements, SEC filings, and research papers): 6 for development and 17 held out for final results. Resumes and swimming results serve as short-document controls; five resumes have no text layer and will need OCR or exclusion.</p>
<p>An LLM-free pilot supports the question. With PyMuPDF text, 1,000-token chunks, and a basic BM25 query per field, the top 10 chunks held 100% of locatable answers for abstracts (median) but 2% for citations. These matches are heuristic, so we treat this only as motivation.</p>
<h2>Prior work</h2>
<p>{A("https://pmc.ncbi.nlm.nih.gov/articles/PMC11743751/","CLEAR")} (Lopez et al., 2025) compared entity-based retrieval, embedding RAG, and full-note input on clinical variables, reporting F1, time, and tokens; we borrow this comparison design for nested JSON from PDFs. {A("https://arxiv.org/abs/2510.27119","UDABench")} (Deng et al., 2025) found that full-document systems were most accurate on complex datasets, while retrieval was cheaper on long documents; we ask which fields drive that gap. {A("https://arxiv.org/abs/2502.18179","Colakoglu et al.")} (2025) study the design space for layout-rich extraction, including chunking. {A("https://arxiv.org/abs/2408.08067","RAGChecker")} (Ru et al., 2024) diagnoses retriever and generator errors separately, which guides our error analysis.</p>
<h2>Method and controls</h2>
<p>We will build all three pipelines ourselves and vary only the pipeline. Each uses the same parsed text, frontier LLM, prompt template, and scoring model; chunk size and top-k are set on development documents and then frozen.</p>
<p>For each field, we will measure how many chunks are needed to cover its answers and how similar those chunks are to its description. Adding a gold-passage condition separates retrieval misses from extraction errors. We will report JSON validity and content accuracy separately, plus omissions, unsupported values, cost, tokens, and latency. Because about 85% of scored fields use the LLM judge, we will hand-check a sample of its decisions. Uncertainty will come from document-level bootstrapping, reported by domain.</p>
<h2>Plan and risks</h2>
<ol><li><b>Baseline:</b> Run all three pipelines end to end on the 6 development documents plus 2 short ones, confirm the scorer, and measure real cost.</li>
<li><b>Core study:</b> Run the held-out documents, test the evidence-shape hypothesis, and categorize errors with examples.</li>
<li><b>Stretch:</b> Test a hybrid that picks a pipeline per field based on evidence shape, or adds entity-assisted retrieval.</li></ol>
<p>The main risks are API cost, parser errors, and judge noise. If cost is high, we will use fewer documents or a cheaper model and report the change. Even if no pipeline clearly wins, the per-field failure analysis still gives us results to report.</p>'''
css='''body{font-family:serif;font-size:10.5pt;line-height:1.16}h1{font-size:13pt;text-align:center;margin:0 0 2pt 0}.by{text-align:center;margin:0 0 4pt 0}h2{font-size:11pt;margin:6pt 0 2pt 0}p{margin:0 0 3pt 0;text-align:justify}ol{margin:0 0 3pt 0}a{color:#1a4f8a;text-decoration:none}'''
import sys
out=sys.argv[1]; w=pymupdf.DocumentWriter(out); st=pymupdf.Story(html=html,user_css=css); r=pymupdf.paper_rect('letter'); box=r+(54,50,-54,-50)
n=0; more=1
while more:
    dev=w.begin_page(r); more,_=st.place(box); st.draw(dev); w.end_page(); n+=1
w.close(); print('pages',n)
d=pymupdf.open(out); d[0].get_pixmap(dpi=90).save(sys.argv[2]); print(d[0].get_text().strip()[-60:], 'links', len(d[0].get_links()))
