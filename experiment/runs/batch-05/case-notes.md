# Batch 5 per-question observations

This page keeps observations that can be checked against the raw records. Each run keeps its first answer; any later reproduction is recorded as a separate trial.

## Both swimming results tables missed the same banner

001 and 004 ask for the competition name. The independent reviewer read the full event name on the banner on page 1 of both PDFs. All three methods submitted `null` on both questions. Both parsed texts contain the swimmers and results, but "WORLD AQUATICS" cannot be found anywhere in either text. "KYUSHU UNIVERSITY MASTERS" on page 4 of 001 is a team name. The event name given as an example in the original schema happens to equal the gold, and the example alone cannot tell whether it is this event. These two cases show that even when a PDF has plenty of extractable text, the text all readers share can still miss what needs to be answered.

[001 inputs and outputs](001-swimming-championship/) · [004 inputs and outputs](004-swimming-championship/) · [Independent source notes](review/source-first.md)

## A RAG question that needed only one number used up its lookups

015 asks for the total commitment of the 3M credit agreement. Full-document and Divide-and-Conquer both submitted 1,250,000,000, matching the original field's gold. RAG ran five semantic searches and three page reads (pages 10, 9 and 3), then requested a ninth lookup and did not submit. 1,250,000,000 appears directly on pages 1 and 101 of the parsed text; none of the eight returns contains the number written in full or "1.25 billion". This question needs only one number, and retrieval still has a cost. Whether other indirect clues could imply the amount remains to be checked.

[RAG lookups and each return](015-credit_agreement-terms-loan_commitment-amount/rag/trace.json) · [The three results](015-credit_agreement-terms-loan_commitment-amount/results.json)

## The eight lookups and vector rankings for the 3M agreement

The original field asks for the total principal available across all facilities. Page 1 lists the amount near the agreement title, and the summary says 3M is given a 364-day $1.25 billion credit facility. Page 101 is the list of each bank's commitment, with the total on the last line. The amount falls in two different chunks. Each semantic search takes the top five of 90 chunks. The numbers below are rankings recomputed afterwards for the original queries; for all five searches, the top-five chunk IDs saved at the time were checked.

| Round | Actual action or query | Rank of first-page chunk | Rank of bank-list chunk |
|---:|---|---:|---:|
| 1 | `search(aggregate principal amount of the Facilities total commitments made available term loan revolving facility)` | 47 | 37 |
| 2 | `search("Aggregate Commitment Amount" means)` | 88 | 66 |
| 3 | `read_page(10)` | — | — |
| 4 | `read_page(9)` | — | — |
| 5 | `search(Schedule 1.1 Commitments Bank Total Aggregate Commitment Amount)` | 65 | 35 |
| 6 | `search("SCHEDULE I" "COMMITMENTS" "TOTAL")` | 63 | 51 |
| 7 | `read_page(3)` | — | — |
| 8 | `search(Schedule I commitments total aggregate principal amount revolving credit facility)` | 41 | 30 |

The ninth request repeated the query from round 6; the request was recorded but not executed. Two offline controls were run afterwards on the same index, without calling the reader or changing the first prediction. Both phrasings were chosen after reading the source.

- How much can 3M borrow under this credit agreement? → first-page chunk ranked 3, bank-list chunk ranked 42.
- What is the size of 3M's 364-day credit facility? → first-page chunk ranked 2, bank-list chunk ranked 19.

As a further control, the name not originally in the question was removed. Searching the schema description verbatim ranks the first-page chunk 57 and the table-end chunk 51; asking "How much can the borrower borrow under this credit agreement?" ranks them 34 and 67. The reader's initial input does not contain 3M; the company name already appears in the first return. These controls suggest studying whether the reader uses entity names it has already retrieved to rewrite its next query.

**Candidate follow-up control**: fix the total budget at eight lookups. In the control version, the model decides the first round freely; in the candidate version, one search is run with the schema's original question description, the model sees the top five chunks and then decides whether to submit, rewrite the query or read a page directly. The first search counts toward the eight-lookup budget. Record the questions rescued, those that still find no evidence, and those that could have read a page directly but spent an extra lookup. No formal comparison has been run yet.

[Frozen original trace](015-credit_agreement-terms-loan_commitment-amount/rag/trace.json) · [All rankings recomputed afterwards](3m-diagnostic.json)

## A number in the notes may still lack its conditions

005 asks how many shares Cisco repurchased and retired. One note passed to the supervisor clearly states that the quarterly buyback program purchased 21 million shares, and points out that this passage does not confirm all were retired. Full-document and RAG gave values for several periods; the supervisor submitted `null`. The gold has no value for any of its four periods. This example is recorded to leave a distinction for later review: that the source contains a number, and whether that number answers the question as framed, need to be checked separately.

[Material actually given to the supervisor](005-10kq-cash_flow_statement-shares_repurchased/divide/requests/supervisor.json) · [First output](005-10kq-cash_flow_statement-shares_repurchased/results.json)

## The citation list of a survey exhausted both pipelines' budgets

038 asks for the citations in Fan et al.'s RAG survey. After eight lookups RAG still wanted to search. Divide-and-Conquer kept collapsing notes within the 10,000-character per-call budget; after round 12 the combined notes no longer got shorter, the program stopped under the preset rule, and the final supervisor call never happened. This case should be counted separately from "the supervisor received material and submitted null". Both end states keep the first prediction.

[RAG lookups](038-research-citations/rag/trace.json) · [Chunking and intermediate collapse](038-research-citations/divide/trace.json) · [Run status](038-research-citations/results.json)

## Asked only for the page count, RAG can submit with zero lookups

192 asks how many pages a survey has. RAG's generic starting context says "PDF pages: 35", and it answered 35 correctly with zero lookups; Full also answered correctly. Divide-and-Conquer's last map only confirmed "at least 35 pages" and passed its reservation that the evidence could not confirm this was the last page to the supervisor, which submitted null. This case shows two things. If the first step were forced to search the original question, this question would spend an extra lookup. The document-level metadata each method receives also affects whether a question is directly answerable; this is an interface difference and cannot yet be used to judge the model's reasoning ability.

[RAG's initial input](192-research-number_of_pages/rag/requests/read-00.json) · [Final notes given to the supervisor](192-research-number_of_pages/divide/requests/supervisor.json) · [Independent source check](review/source-first.md)

## All three methods scored zero, yet the independent reviewer supports their answers

181 asks for the venue of the RAG survey. The three methods gave the short or full name of KDD 2024; the original field's gold is arXiv, and all three answers scored 0. Looking only at the source and schema, the independent reviewer read a footnote on page 1 that explicitly labels the paper as the long version of a KDD 2024 survey, and page 15 has a conference entry with the same title and authors; the PDF is indeed also the arXiv long version. One first needs to decide whether the question asks for the formal publication venue or the platform where the given version was released. This example cannot confirm from the scores that all three methods misread at once.

[Original field grades](181-research-venue/scores.json) · [Independent source notes](review/source-first.md) · [Anonymized review](review/peer.md)

## Six keywords can also stall the merge

The original question 221 asks only for the keywords of a 144-page survey. Full-document's and RAG's six terms match the gold, using 1 and 3 model calls respectively. After 93 map calls, Divide-and-Conquer used 47 more intermediate collapse calls; after 11 rounds the notes stopped shrinking and it never reached the final supervisor. What it shares with 038 is that the intermediate notes could not be collapsed within budget, even though the required final answer lengths are completely different.

[First result of the keywords question](221-research-keywords/results.json) · [Collapse process](221-research-keywords/divide/trace.json)
