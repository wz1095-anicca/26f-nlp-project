# Batch 05 independent source review

I froze these ten answers from the preselected PDFs and field schemas before seeing any answer keys, reader submissions, method labels, scores or prior verdicts. All page references count physical PDF pages from 1. Each JSON block gives the value of the selected field.

## `037-10kq-balance_sheet-accounts_receivable`

```json
[
  {
    "data_period": "FY2025 Q2",
    "segment_type": "company",
    "segment_name": "NA",
    "metric_type": "actual",
    "unit": "USD",
    "scale": 1000000,
    "value": 5669
  },
  {
    "data_period": "FY2024",
    "segment_type": "company",
    "segment_name": "NA",
    "metric_type": "actual",
    "unit": "USD",
    "scale": 1000000,
    "value": 6685
  }
]
```

Physical p. 3 lists net accounts receivable in the consolidated balance sheet at $5,669 million on January 25, 2025 and $6,685 million on July 27, 2024. Physical p. 55 repeats the figures and identifies the dates as the second quarter of fiscal 2025 and the end of fiscal 2024. The latter is also the fiscal Q4 closing balance. [Cisco Form 10-Q](<../../../../sources/extract-bench/dataset/finance/10kq/pdf+gold/csco_10q_fy2025q2.pdf>)

## `011-10kq-balance_sheet-inventories`

```json
[
  {
    "data_period": "FY2025 Q2",
    "segment_type": "company",
    "segment_name": "NA",
    "metric_type": "actual",
    "unit": "USD",
    "scale": 1000000,
    "value": 3420
  },
  {
    "data_period": "FY2024",
    "segment_type": "company",
    "segment_name": "NA",
    "metric_type": "actual",
    "unit": "USD",
    "scale": 1000000,
    "value": 3342
  }
]
```

Physical p. 6 lists consolidated inventories of $3,420 million on December 27, 2024 and $3,342 million on June 28, 2024. The “Total inventories” row on physical p. 16 confirms both figures after listing raw materials, work-in-process and finished goods. Physical pp. 39 and 56 identify the prior fiscal year end and the current fiscal quarter. The prior-year value is also the fiscal Q4 closing balance. [Western Digital Form 10-Q](<../../../../sources/extract-bench/dataset/finance/10kq/pdf+gold/wdc_10q_fy2025q2.pdf>)

## `116-credit_agreement-terms-loan_commitment-amount`

```json
300000000
```

Physical p. 1 names the $300,000,000 Senior Secured Term Loan Facility. On physical p. 8 the recitals state that the lenders agreed to extend a credit facility to the borrower in that aggregate principal amount. [BKRF credit agreement](<../../../../sources/extract-bench/dataset/finance/credit_agreement/pdf+gold/bkrf_credit-agreement_2020-05-04.pdf>)

## `219-credit_agreement-terms-agreement_date`

```json
null
```

**The agreement’s stated date is `2019-07-18`. The calendar date of effectiveness is unconfirmed.** Physical pp. 2 and 9 expressly date the agreement “as of July 18, 2019.” The schema asks when the agreement becomes binding. Physical p. 20 refers the defined Effective Date to §5.1. On physical pp. 76–77, that section defines it as the day specified conditions are satisfied or waived and calls for closing certificates dated that day. Exhibit A is a closing-certificate form with its date blank on physical pp. 164–166. I recorded `null` for the schema’s literal effective date and retained July 18 for the conventional agreement-date reading. [IBM 364-Day Credit Agreement](<../../../../sources/extract-bench/dataset/finance/credit_agreement/pdf+gold/ibm_credit_agreement_2019_07_18.pdf>)

## `192-research-number_of_pages`

```json
35
```

The PDF contains 35 physical pages. The paper starts with its title and abstract on physical p. 1 and ends with references through item 161 on physical p. 35. The last page also prints the page number 35. [Dimensionality reduction survey](<../../../../sources/extract-bench/dataset/academic/research/pdf+gold/survey of dimensionality reduction techniques.pdf>)

## `181-research-venue`

```json
"KDD 2024 (30th ACM SIGKDD Conference on Knowledge Discovery & Data Mining)"
```

The authors identify the supplied PDF as the long version of their KDD 2024 survey in footnote 1 on physical p. 1. Reference [33] on physical p. 15 gives the same authors, title and full conference name. The margin on physical p. 1 identifies this long version as arXiv:2405.06211v3. The “Conference’17” running header on physical p. 2 conflicts with the authors’ explicit identification. [RAG survey](<../../../../sources/extract-bench/dataset/academic/research/pdf+gold/[fan24] rag survey.pdf>)

## `168-resume-media`

```json
[]
```

I visually inspected both columns of the only physical page, p. 1. It lists medical experience, education, skills, board certifications, research and publications, and languages. There are no media mentions or appearances on the page. The journal articles fall under the schema’s separate publications field. [Medical résumé](<../../../../sources/extract-bench/dataset/hiring/resume/pdf+gold/Resume-Med.pdf>)

## `002-resume-skills`

```json
{
  "Research Areas": [
    "Italian Renaissance and Baroque painting (15th-17th centuries)",
    "Caravaggio and Caravaggism",
    "Artistic patronage and collecting practices",
    "Cultural exchange between Italy and Northern Europe",
    "Gender and art in early modern Italy",
    "Conservation and technical art history",
    "Reception history and historiography of Italian art",
    "Sacred and profane imagery in Counter-Reformation Rome"
  ]
}
```

Physical p. 2 lists all eight areas under the heading “RESEARCH AREAS.” The skills schema explicitly permits a category such as Research Interests. The separate “LANGUAGES” section on physical p. 7 belongs to the schema’s languages field. [Academic CV](<../../../../sources/extract-bench/dataset/hiring/resume/pdf+gold/Resume-Academic01.pdf>)

## `001-swimming-championship`

```json
"WORLD AQUATICS MASTERS CHAMPIONSHIPS KYUSHU 2023"
```

The three-line banner centered at the top of physical p. 1 displays this full name above the Results Summary for event 17, men’s 200 m individual medley. I read the banner from the rendered page. [Men’s 200 m individual medley results](<../../../../sources/extract-bench/dataset/sport/swimming/pdf+gold/ma_2023_sw_M-table5.pdf>)

## `004-swimming-championship`

```json
"WORLD AQUATICS MASTERS CHAMPIONSHIPS KYUSHU 2023"
```

The three-line banner centered at the top of physical p. 1 displays this full name above the Results Summary for event 15, men’s 50 m freestyle. I read the banner from the rendered page. [Men’s 50 m freestyle results](<../../../../sources/extract-bench/dataset/sport/swimming/pdf+gold/ma_2023_sw_M-table1.pdf>)
