# One real question · extracting keywords from a 144-page survey

**Question**　The paper is *A Survey of Large Language Models*. The keywords item is taken from ExtractBench's research schema and requires a list of strings. Page 1 of the paper prints six index terms. All three pipelines see the same field description. [Original PDF](<sources/extract-bench/dataset/academic/research/pdf+gold/[zhao25] a survey of LLMs.pdf>) · [Schema actually received when answering](experiment/runs/batch-05/221-research-keywords/manifest.json)

| Reader | How it answered this time | Result |
|---|---|---|
| Full-document | Read the 144 pages of parsed text and the field description together, 1 call. | Submitted 6 items, score 1. |
| RAG | First asked to search for terms such as keywords. Then chose to read page 1, and finally submitted. 2 lookups and 3 model calls in total. | Exactly the same 6 items as Full, score 1. |
| Divide-and-Conquer | Covering the full text took 93 map calls, followed by 47 intermediate collapses. After one collapse round the notes did not get shorter, triggering the stop condition. | 140 calls, never reached the final supervisor answer, unfinished. |

The six items, in order, are **Large Language Models, Emergent Abilities, Adaptation Tuning, Utilization, Alignment, Capacity Evaluation**. A question whose output is only six items can still make a pipeline that has to traverse the full text run many intermediate calls. This question shows one concrete failure path. [The three results](experiment/runs/batch-05/221-research-keywords/results.json) · [Gold and scores](experiment/runs/batch-05/221-research-keywords/scores.json)

**Follow one actual call**　Look first at RAG's input after its search, then open its response to the application at that step: the model itself chose read_page and page 1. Only the next step's input record contains what page 1 returned. [Input after search](experiment/runs/batch-05/221-research-keywords/rag/requests/read-01.json) · [The model's action](experiment/runs/batch-05/221-research-keywords/rag/calls/read-01.json) · [Input after reading the page](experiment/runs/batch-05/221-research-keywords/rag/requests/read-02.json)

**Follow one chunk merge**　Under divide → calls in steps.json, the sources of each collapse node point to the upstream notes it actually received; input and output point to that step's complete prompt and return value. You can trace from the first group all the way to the round that stopped. [Input of the first collapse](experiment/runs/batch-05/221-research-keywords/divide/requests/collapse-01-000.json) · [Output](experiment/runs/batch-05/221-research-keywords/divide/calls/collapse-01-000.json) · [All steps](experiment/runs/batch-05/221-research-keywords/steps.json)
