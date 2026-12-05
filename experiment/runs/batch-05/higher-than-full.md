# 第五批中得分高于 Full-document 的全部题目

每道题独立将 RAG、Divide-and-Conquer 与 Full-document 配对。222 道已完成题中，RAG 有 9 道高于全文，Divide-and-Conquer 有 7 道高于全文，3 道重叠。此处按分数严格大于筛选，分数是 0–1 的原字段指标，语义评分由模型完成。每题保留三种方法的原始作答和本地参考答案。两种增强方法可以独立进入比较，因此只要有一项可与全文同题评分即可。

| Case | 题目 | Full-document | RAG | Divide-and-Conquer |
|---|---|---:|---:|---:|
| 031 | Amazon 协议：借款应如何申请、提前多久通知？ | 0.960 | 0.980 | 0.900 |
| 047 | 3M 协议：贷款能用在哪里，哪些用途受到限制？ | 0.700 | 0.870 | 0.720 |
| 069 | FlashAttention-3：论文的标识符是什么？ | 0.000 | 1.000 | 0.000 |
| 074 | 法律简历：有哪些资质、荣誉或协会经历？ | 0.000 | 0.667 | 0.667 |
| 080 | 大语言模型综述：这份论文的发布日期是哪天？ | 0.000 | 1.000 | 0.000 |
| 098 | Disney 协议：各类提款需提前多久通知？ | 0.900 | 0.950 | 0.880 |
| 106 | Trimble 协议：不同借款类型的申请时限和手续是什么？ | 0.930 | 1.000 | 0.950 |
| 110 | THOR 财报：两个报告期的总债务是多少？ | 0.000 | 未交卷 | 1.000 |
| 117 | 金融简历：候选人有哪些技能？ | 0.733 | 0.733 | 0.867 |
| 183 | Fan 等人的 RAG 综述：论文的标识符是什么？ | 0.000 | 1.000 | 0.000 |
| 185 | 学术简历：其他栏目有哪些，各自写了什么？ | 0.286 | 0.000 | 0.571 |
| 194 | ADP 财报：公司和各业务部门的营收同比增长是多少？ | 0.000 | 1.000 | 0.000 |
| 207 | Boeing 协议：贷款机构有哪些？ | 0.941 | 未交卷 | 0.971 |

## 031 · Amazon 协议：借款应如何申请、提前多久通知？

原文件 `amzn_credit_agreement_2014_09_05.pdf`。原字段 `terms.borrowing_request`。

[逐步记录](031-credit_agreement-terms-borrowing_request/steps.json) · [原始作答](031-credit_agreement-terms-borrowing_request/results.json) · [分数与 judge 记录](031-credit_agreement-terms-borrowing_request/scores.json)

<details>
<summary>ExtractBench 参考答案</summary>

```json
"a Borrower’s irrevocable notice to the Administrative Agent, which may be given by (A) telephone or (B) a Loan Notice; provided that any telephonic notice must be confirmed immediately by delivery to the Administrative Agent of a Loan Notice. Each such Loan Notice must be received by the Administrative Agent not later than 1:00 p.m. (i) three Business Days prior to the requested date of any Borrowing of, conversion to or continuation of Eurocurrency Rate Loans denominated in Dollars or of any conversion of Eurocurrency Rate Loans denominated in Dollars to Base Rate Loans, (ii) four Business Days (or five Business Days in the case of a Special Notice Currency) prior to the requested date of any Borrowing or continuation of Eurocurrency Rate Loans denominated in Alternative Currencies, and (iii) on the requested date of any Borrowing of Base Rate Loans; provided that if the applicable Borrower wishes to request Eurocurrency Rate Loans having an Interest Period other than one, two, three or six months in duration as provided in the definition of “Interest Period,” the applicable notice must be received by the Administrative Agent not later than 1:00 p.m. (i) four Business Days prior to the requested date of such Borrowing, conversion or continuation of Eurocurrency Rate Loans denominated in Dollars, or (ii) five Business Days (or six Business days in the case of a Special Notice Currency) prior to the requested date of such Borrowing, conversion or continuation of Eurocurrency Rate Loans denominated in Alternative Currencies,"
```

</details>

<details>
<summary>Full-document</summary>

```json
"Give irrevocable notice to the Administrative Agent by signed Loan Notice (Exhibit A or an acceptable alternative, including approved electronic submission) or by telephone with immediate confirmation by Loan Notice. The Administrative Agent must receive the Loan Notice by 1:00 p.m. Eastern time on the requested drawdown date for Base Rate Loans, 3 Business Days before drawdown for Dollar-denominated Eurocurrency Rate Loans, or 4 Business Days before drawdown for Alternative Currency Eurocurrency Rate Loans (5 for a Special Notice Currency). For Eurocurrency Rate Loans with an Interest Period other than 1, 2, 3, or 6 months, the 1:00 p.m. Eastern deadline is 4 Business Days before drawdown for Dollars or 5 Business Days before drawdown for Alternative Currencies (6 for a Special Notice Currency)."
```

</details>

<details>
<summary>RAG</summary>

```json
"The borrower must give irrevocable notice to the Administrative Agent by delivering a Loan Notice or by telephone, immediately confirmed by delivery of a Loan Notice. Notice is due by 1:00 p.m. on the requested borrowing date for Base Rate Loans, 3 Business Days before for Dollar Eurocurrency Rate Loans, and 4 Business Days before for Alternative Currency Eurocurrency Rate Loans (5 for a Special Notice Currency). For Eurocurrency Rate Loans with an Interest Period other than one, two, three, or six months, the 1:00 p.m. deadline is 4 Business Days before for Dollar loans and 5 Business Days before for Alternative Currency loans (6 for a Special Notice Currency). See §2.02(a), PDF pp. 53–54."
```

</details>

<details>
<summary>Divide-and-Conquer</summary>

```json
"Give irrevocable notice to the Administrative Agent by signed Loan Notice, including through an Agent-approved electronic system, or by telephone with immediate confirmation by delivery of a signed Loan Notice. The Agent must receive the Loan Notice by 1:00 p.m. Eastern on the requested borrowing date for Base Rate Loans, 3 Business Days before for Dollar Eurocurrency Rate Loans, or 4 Business Days before for Alternative Currency Eurocurrency Rate Loans (5 for a Special Notice Currency). For Eurocurrency Rate Loans with an Interest Period other than 1, 2, 3, or 6 months, the same cutoff applies 4 Business Days before for Dollars or 5 Business Days before for Alternative Currencies (6 for a Special Notice Currency). The requested borrowing date must be a Business Day."
```

</details>


## 047 · 3M 协议：贷款能用在哪里，哪些用途受到限制？

原文件 `mmm_credit_agreement_2019_11_15.pdf`。原字段 `terms.use_of_proceeds`。

[逐步记录](047-credit_agreement-terms-use_of_proceeds/steps.json) · [原始作答](047-credit_agreement-terms-use_of_proceeds/results.json) · [分数与 judge 记录](047-credit_agreement-terms-use_of_proceeds/scores.json)

<details>
<summary>ExtractBench 参考答案</summary>

```json
"Use the proceeds of the Advances solely for the Borrower’s general corporate purposes; provided, however, the proceeds of the Advances shall not be used by the Borrower (i) in connection with any acquisition by the Borrower of other businesses, whether through merger, consolidation, acquisition of assets, acquisition of stock or other ownership interests or otherwise; or (ii) in connection with or preparation for any case or proceeding contemplated by Section 10.1(j) hereof; and (y) not request any Borrowing, and not knowingly use, and use commercially reasonable efforts to procure that its Subsidiaries and its or their respective directors, officers, employees and agents shall not knowingly use, the proceeds of any Borrowing (A) in furtherance of a corrupt offer, payment, promise to pay, or authorization of the payment or giving of money, or anything else of value, to any Person in a manner which constitutes (1) a violation of the FCPA, (2) a violation of the Bribery Act, or (3) a material violation of any other AntiCorruption Laws, (B) for the purpose of funding, financing or facilitating any activities, business or transaction of or with any Sanctioned Person, or in any Sanctioned Country, except to the extent licensed by the Office of Foreign Assets Control of the U.S. Department of the Treasury or the U.S. Department of State or otherwise authorized under the U.S. law, or (C) in any manner that would result in the violation of any Sanctions applicable to any party hereto."
```

</details>

<details>
<summary>Full-document</summary>

```json
"Solely for 3M Company's general corporate purposes. Proceeds may not be used in connection with acquiring other businesses or in connection with or preparation for any case or proceeding covered by Section 10.1(j). The agreement also prohibits using proceeds to purchase or carry margin stock or to extend credit to others for that purpose, and restricts uses involving corrupt payments or applicable Sanctions. Funding, financing, or facilitating activities, business, or transactions of or with a Sanctioned Person or in a Sanctioned Country is permitted only to the extent licensed by OFAC or the U.S. Department of State or otherwise authorized under U.S. law."
```

</details>

<details>
<summary>RAG</summary>

```json
"The proceeds of the Advances may be used solely for the Borrower’s general corporate purposes, excluding acquisitions of other businesses and any use in connection with or in preparation for a case or proceeding contemplated by Section 10.1(j). The agreement also prohibits requesting any Borrowing or knowingly using its proceeds to further corrupt offers or payments in violation of the FCPA or Bribery Act or in material violation of other Anti-Corruption Laws, to fund, finance, or facilitate activities, business, or transactions of or with a Sanctioned Person or in a Sanctioned Country unless licensed or otherwise authorized under U.S. law, or in any manner that would violate Sanctions applicable to any party to the agreement."
```

</details>

<details>
<summary>Divide-and-Conquer</summary>

```json
"Solely for the Borrower’s general corporate purposes. Proceeds may not be used to acquire other businesses, in connection with or in preparation for a case or proceeding under Section 10.1(j), or to purchase or carry margin stock or extend credit to others for either purpose. The agreement also restricts Borrowings and uses of proceeds involving prohibited corrupt conduct, dealings with Sanctioned Persons or in Sanctioned Countries absent U.S. authorization, or violations of applicable Sanctions."
```

</details>


## 069 · FlashAttention-3：论文的标识符是什么？

原文件 `shah24--flashattention-3.pdf`。原字段 `ids`。

[逐步记录](069-research-ids/steps.json) · [原始作答](069-research-ids/results.json) · [分数与 judge 记录](069-research-ids/scores.json)

<details>
<summary>ExtractBench 参考答案</summary>

```json
"arXiv:2407.08608v2"
```

</details>

<details>
<summary>Full-document</summary>

```json
"arXiv:2407.08608"
```

</details>

<details>
<summary>RAG</summary>

```json
"arXiv:2407.08608v2"
```

</details>

<details>
<summary>Divide-and-Conquer</summary>

```json
"arXiv:2407.08608"
```

</details>


## 074 · 法律简历：有哪些资质、荣誉或协会经历？

原文件 `Resume-Legal.pdf`。原字段 `certificationsAndAwards`。

[逐步记录](074-resume-certificationsAndAwards/steps.json) · [原始作答](074-resume-certificationsAndAwards/results.json) · [分数与 judge 记录](074-resume-certificationsAndAwards/scores.json)

<details>
<summary>ExtractBench 参考答案</summary>

```json
[
  {
    "organization": "National Bar Association (NBA)",
    "description": "Member"
  },
  {
    "organization": "State Bar Association - Corporate Law Section"
  },
  {
    "organization": "Association of Corporate Counsel (ACC)"
  }
]
```

</details>

<details>
<summary>Full-document</summary>

```json
[
  {
    "date": "2011",
    "category": "License",
    "description": "Bar admission",
    "organization": "Riverside State Bar"
  },
  {
    "date": "2012",
    "category": "License",
    "description": "Bar admission",
    "organization": "Northern District State Bar"
  },
  {
    "category": "License",
    "description": "Admission to practice before the court",
    "organization": "Federal District Court, Southern Region"
  },
  {
    "category": "Membership",
    "description": "Member",
    "organization": "National Bar Association (NBA)"
  },
  {
    "category": "Affiliation",
    "description": "Corporate Law Section",
    "organization": "State Bar Association"
  },
  {
    "category": "Affiliation",
    "description": "Professional affiliation",
    "organization": "Association of Corporate Counsel (ACC)"
  },
  {
    "date": "May 2008",
    "category": "Honor",
    "description": "Summa Cum Laude, BA in Political Science",
    "organization": "Northgate University"
  }
]
```

</details>

<details>
<summary>RAG</summary>

```json
[
  {
    "date": "May 2008",
    "category": "Honor",
    "description": "Summa Cum Laude",
    "organization": "Northgate University"
  },
  {
    "date": "2011",
    "category": "License",
    "description": "Bar admission",
    "organization": "Riverside State Bar"
  },
  {
    "date": "2012",
    "category": "License",
    "description": "Bar admission",
    "organization": "Northern District State Bar"
  },
  {
    "category": "License",
    "description": "Admission to practice before the court",
    "organization": "Federal District Court, Southern Region"
  },
  {
    "category": "Membership",
    "description": "Member",
    "organization": "National Bar Association (NBA)"
  },
  {
    "category": "Affiliation",
    "description": "Corporate Law Section",
    "organization": "State Bar Association"
  },
  {
    "category": "Affiliation",
    "description": "Professional affiliation",
    "organization": "Association of Corporate Counsel (ACC)"
  }
]
```

</details>

<details>
<summary>Divide-and-Conquer</summary>

```json
[
  {
    "date": "2011",
    "category": "License",
    "description": "Bar admission",
    "organization": "Riverside State Bar"
  },
  {
    "date": "2012",
    "category": "License",
    "description": "Bar admission",
    "organization": "Northern District State Bar"
  },
  {
    "category": "License",
    "description": "Bar admission",
    "organization": "Federal District Court, Southern Region"
  },
  {
    "category": "Membership",
    "description": "Member",
    "organization": "National Bar Association (NBA)"
  },
  {
    "category": "Affiliation",
    "description": "Corporate Law Section affiliation",
    "organization": "State Bar Association"
  },
  {
    "category": "Affiliation",
    "description": "Professional affiliation",
    "organization": "Association of Corporate Counsel (ACC)"
  },
  {
    "category": "Honor",
    "description": "Summa Cum Laude for the BA in Political Science. The degree period ended in May 2008.",
    "organization": "Northgate University"
  }
]
```

</details>


## 080 · 大语言模型综述：这份论文的发布日期是哪天？

原文件 `[zhao25] a survey of LLMs.pdf`。原字段 `publication_date`。

[逐步记录](080-research-publication_date/steps.json) · [原始作答](080-research-publication_date/results.json) · [分数与 judge 记录](080-research-publication_date/scores.json)

<details>
<summary>ExtractBench 参考答案</summary>

```json
"11 March 2025"
```

</details>

<details>
<summary>Full-document</summary>

```json
"2023-03-31"
```

</details>

<details>
<summary>RAG</summary>

```json
"2025-03-11"
```

</details>

<details>
<summary>Divide-and-Conquer</summary>

```json
"2023-03-31"
```

</details>


## 098 · Disney 协议：各类提款需提前多久通知？

原文件 `dis_credit-agreement_2022-03-24.pdf`。原字段 `terms.borrowing_request`。

[逐步记录](098-credit_agreement-terms-borrowing_request/steps.json) · [原始作答](098-credit_agreement-terms-borrowing_request/results.json) · [分数与 judge 记录](098-credit_agreement-terms-borrowing_request/scores.json)

<details>
<summary>ExtractBench 参考答案</summary>

```json
"Each Borrowing shall be made on notice, given not later than (i) 11:00 A.M. (New York City time) on the same Business Day as the date of a proposed Borrowing comprised of Base Rate Advances, (ii) 11:00 A.M. (New York City time) on the third Business Day prior to the date of a proposed Borrowing comprised of EURIBOR Advances or TIBOR Advances, (iii) 11:00 A.M. (New York City time) on the fifth RFR Business Day prior to the date of a proposed Borrowing comprised of SONIA Advances and (iv)(A) 11:00 A.M. (New York City time) on the third Business Day prior to the date of a proposed Borrowing comprised of Term SOFR Advances or (B) if applicable pursuant to Section 2.08, 11:00 A.M. (New York City time) on the fifth RFR Business Day prior to the date of a proposed Borrowing comprised of Daily Simple SOFR Advances, by the Borrower to the Designated Agent, which shall give to each Lender prompt notice thereof."
```

</details>

<details>
<summary>Full-document</summary>

```json
"The Borrower must give the Designated Agent a Notice of Borrowing substantially in the form of Exhibit A, either in writing or by telephone with immediate written confirmation. The deadline is 11:00 a.m. New York City time on the borrowing date for Base Rate Advances, on the third Business Day before borrowing for Term SOFR, EURIBOR, or TIBOR Advances, and on the fifth RFR Business Day before borrowing for SONIA or, where applicable under Section 2.08, Daily Simple SOFR Advances."
```

</details>

<details>
<summary>RAG</summary>

```json
"Submit a Notice of Borrowing to the Designated Agent in writing or by telephone with immediate written confirmation, substantially in the form of Exhibit A. The deadline is 11:00 a.m. New York City time on the borrowing date for Base Rate Advances, on the third Business Day before borrowing for EURIBOR, TIBOR, or Term SOFR Advances, and on the fifth RFR Business Day before borrowing for SONIA Advances or Daily Simple SOFR Advances if applicable under §2.08 (§2.02(a), PDF p. 26)."
```

</details>

<details>
<summary>Divide-and-Conquer</summary>

```json
"Submit a Notice of Borrowing substantially in the form of Exhibit A to the Designated Agent in writing or by telephone with immediate written confirmation. The deadline is 11:00 a.m. New York City time on the borrowing date for Base Rate Advances, on the third Business Day before borrowing for EURIBOR, TIBOR, or Term SOFR Advances, and on the fifth RFR Business Day before borrowing for SONIA Advances or Daily Simple SOFR Advances (if applicable under § 2.08)."
```

</details>


## 106 · Trimble 协议：不同借款类型的申请时限和手续是什么？

原文件 `trmb_credit-agreement_2022-03-24.pdf`。原字段 `terms.borrowing_request`。

[逐步记录](106-credit_agreement-terms-borrowing_request/steps.json) · [原始作答](106-credit_agreement-terms-borrowing_request/results.json) · [分数与 judge 记录](106-credit_agreement-terms-borrowing_request/scores.json)

<details>
<summary>ExtractBench 参考答案</summary>

```json
"To request a Revolving Borrowing, the applicable Borrower (or the Company on its behalf) shall submit a Borrowing Request, signed by its Authorized Officer, to the Administrative Agent (a) in the case of a Term SOFR Borrowing denominated in US Dollars, not later than 11:00 a.m., Local Time, two Business Days before the date of the proposed Borrowing, (b) in the case of SONIA Borrowing, a EURIBOR Borrowing or any other Borrowing denominated in an Alternative Currency, not later than 11:00 a.m., Local Time, four Business Days before the date of the proposed Borrowing or (c) in the case of an ABR Borrowing, not later than 11:00 a.m., Local Time, on the day of the proposed Borrowing (or, in the case of any ABR Term Borrowing, such later time on such day as may be agreed to in writing by the Administrative Agent)."
```

</details>

<details>
<summary>Full-document</summary>

```json
"The Borrower (or the Company on its behalf) must submit an irrevocable written Borrowing Request to the Administrative Agent, signed by its Authorized Officer and using Exhibit B or another form approved by the Administrative Agent. The deadline is 11:00 a.m. Local Time two Business Days before the proposed drawdown for USD Term SOFR, four Business Days before for SONIA, EURIBOR or any other Alternative Currency borrowing, and on the proposed drawdown date for ABR. For an ABR Term Borrowing, the Administrative Agent may agree in writing to a later time that day. Delivery may be by hand, overnight courier, certified or registered mail, fax, or approved electronic procedures."
```

</details>

<details>
<summary>RAG</summary>

```json
"Under Section 2.03 (PDF p. 39), the applicable Borrower or the Company on its behalf must submit an irrevocable Borrowing Request signed by its Authorized Officer to the Administrative Agent by 11:00 a.m. Local Time two Business Days before a USD Term SOFR Borrowing, four Business Days before a SONIA, EURIBOR, or other Alternative Currency Borrowing, or on the day of an ABR Borrowing. For an ABR Term Borrowing, the Administrative Agent may agree in writing to a later time that day."
```

</details>

<details>
<summary>Divide-and-Conquer</summary>

```json
"The Borrower, or the Company on its behalf, must submit an irrevocable written Borrowing Request signed by an Authorized Officer to the Administrative Agent (Bank of America, N.A.), using Exhibit B or another form the Agent approves. The deadline is 11:00 a.m. Local Time two Business Days before a US Dollar Term SOFR Borrowing, four Business Days before a SONIA, EURIBOR, or other Alternative Currency Borrowing, and on the proposed borrowing date for an ABR Borrowing. For an ABR Term Borrowing, the Agent may agree in writing to a later time that same day. The proposed borrowing date must be a Business Day. The specific delivery channel is unverified."
```

</details>


## 110 · THOR 财报：两个报告期的总债务是多少？

原文件 `tho_10q_fy2025q2.pdf`。原字段 `balance_sheet.total_debt`。

[逐步记录](110-10kq-balance_sheet-total_debt/steps.json) · [原始作答](110-10kq-balance_sheet-total_debt/results.json) · [分数与 judge 记录](110-10kq-balance_sheet-total_debt/scores.json)

<details>
<summary>ExtractBench 参考答案</summary>

```json
[
  {
    "data_period": "FY2025 Q2",
    "metric_type": "actual",
    "segment_type": "company",
    "segment_name": "NA",
    "unit": "USD",
    "scale": 1000,
    "value": 1031137
  },
  {
    "data_period": "FY2024",
    "metric_type": "actual",
    "segment_type": "company",
    "segment_name": "NA",
    "unit": "USD",
    "scale": 1000,
    "value": 1133915
  }
]
```

</details>

<details>
<summary>Full-document</summary>

```json
[
  {
    "data_period": "FY2025 Q2",
    "segment_type": "company",
    "segment_name": "NA",
    "metric_type": "actual",
    "unit": "USD",
    "scale": 1000,
    "value": 1093624
  },
  {
    "data_period": "FY2024",
    "segment_type": "company",
    "segment_name": "NA",
    "metric_type": "actual",
    "unit": "USD",
    "scale": 1000,
    "value": 1205966
  }
]
```

</details>

<details>
<summary>RAG</summary>

```json
{
  "status": "no_submission",
  "reason": "Reader requested another lookup after 8 queries."
}
```

</details>

<details>
<summary>Divide-and-Conquer</summary>

```json
[
  {
    "data_period": "FY2025 Q2",
    "segment_type": "company",
    "segment_name": "NA",
    "metric_type": "actual",
    "unit": "USD",
    "scale": 1000,
    "value": 1031137
  },
  {
    "data_period": "FY2024",
    "segment_type": "company",
    "segment_name": "NA",
    "metric_type": "actual",
    "unit": "USD",
    "scale": 1000,
    "value": 1133915
  }
]
```

</details>


## 117 · 金融简历：候选人有哪些技能？

原文件 `Resume-Finance.pdf`。原字段 `skills`。

[逐步记录](117-resume-skills/steps.json) · [原始作答](117-resume-skills/results.json) · [分数与 judge 记录](117-resume-skills/scores.json)

<details>
<summary>ExtractBench 参考答案</summary>

```json
{
  "Financial Expertise": [
    "Financial modeling and forecasting",
    "Risk management and mitigation",
    "M&A analysis and valuation",
    "Budget planning and cost control",
    "Regulatory compliance"
  ],
  "Technical Skills": [
    "Advanced Excel (VBA, Power Query)",
    "Financial software platforms",
    "SAP Financial Suite",
    "Tableau",
    "Power BI",
    "Python for financial analysis"
  ],
  "Soft Skills": [
    "Strategic thinking and planning",
    "Stakeholder management",
    "Cross-functional collaboration",
    "Presentation and reporting"
  ]
}
```

</details>

<details>
<summary>Full-document</summary>

```json
{
  "Financial Expertise": [
    "Financial modeling and forecasting",
    "Risk management and mitigation",
    "M&A analysis and valuation",
    "Budget planning and cost control",
    "Regulatory compliance"
  ],
  "Technical Skills": [
    "Advanced Excel (VBA, Power Query)",
    "Financial software platforms",
    "SAP Financial Suite",
    "Tableau, Power BI",
    "Python for financial analysis"
  ],
  "Soft Skills": [
    "Strategic thinking and planning",
    "Stakeholder management",
    "Cresentationand colatiaton"
  ]
}
```

</details>

<details>
<summary>RAG</summary>

```json
{
  "Financial Expertise": [
    "Financial modeling and forecasting",
    "Risk management and mitigation",
    "M&A analysis and valuation",
    "Budget planning and cost control",
    "Regulatory compliance"
  ],
  "Technical Skills": [
    "Advanced Excel (VBA, Power Query)",
    "Financial software platforms",
    "SAP Financial Suite",
    "Tableau, Power BI",
    "Python for financial analysis"
  ],
  "Soft Skills": [
    "Strategic thinking and planning",
    "Stakeholder management",
    "Cresentationand colatiaton"
  ]
}
```

</details>

<details>
<summary>Divide-and-Conquer</summary>

```json
{
  "Financial Expertise": [
    "Financial modeling and forecasting",
    "Risk management and mitigation",
    "M&A analysis and valuation",
    "Budget planning and cost control",
    "Regulatory compliance"
  ],
  "Technical Skills": [
    "Advanced Excel (VBA, Power Query)",
    "Financial software platforms",
    "SAP Financial Suite",
    "Tableau",
    "Power BI",
    "Python for financial analysis"
  ],
  "Soft Skills": [
    "Strategic thinking and planning",
    "Stakeholder management",
    "Cresentationand colatiaton"
  ]
}
```

</details>


## 183 · Fan 等人的 RAG 综述：论文的标识符是什么？

原文件 `[fan24] rag survey.pdf`。原字段 `ids`。

[逐步记录](183-research-ids/steps.json) · [原始作答](183-research-ids/results.json) · [分数与 judge 记录](183-research-ids/scores.json)

<details>
<summary>ExtractBench 参考答案</summary>

```json
"arXiv:2405.06211v3"
```

</details>

<details>
<summary>Full-document</summary>

```json
"arXiv:2405.06211"
```

</details>

<details>
<summary>RAG</summary>

```json
"arXiv:2405.06211v3"
```

</details>

<details>
<summary>Divide-and-Conquer</summary>

```json
"arXiv:2405.06211"
```

</details>


## 185 · 学术简历：其他栏目有哪些，各自写了什么？

原文件 `Resume-Academic01.pdf`。原字段 `other`。

[逐步记录](185-resume-other/steps.json) · [原始作答](185-resume-other/results.json) · [分数与 judge 记录](185-resume-other/scores.json)

<details>
<summary>ExtractBench 参考答案</summary>

```json
[
  {
    "content": "Italian Renaissance and Baroque painting (15th-17th centuries); Caravaggio and Caravaggism; Artistic patronage and collecting practices; Cultural exchange between Italy and Northern Europe; Gender and art in early modern Italy; Conservation and technical art history; Reception history and historiography of Italian art; Sacred and profane imagery in Counter-Reformation Rome",
    "sectionTitle": "RESEARCH AREAS"
  },
  {
    "content": "- Rossi, I. (ed.) (2021). *Caravaggio and His Followers in Rome*. Exhibition catalogue, Galleria\nBorghese/Louvre. Officina Libraria, 456 pp.\n- Rossi, I. & Schmidt, H. (2018). *The Age of Caravaggio*. Exhibition catalogue, Metropolitan\nMuseum of Art. Yale University Press, 380 pp.\n- Rossi, I. (2015). *Artemisia Gentileschi: Power and Passion*. Exhibition catalogue, Palazzo\nBraschi, Rome. Skira, 320 pp.\n- Multiple catalogue essays for major exhibitions at Uffizi Gallery, National Gallery London, Prado\nMuseum (1990-2024)",
    "sectionTitle": "EXHIBITION CATALOGUES"
  },
  {
    "content": "Over 80 contributed chapters and encyclopedia entries including contributions to Grove Art Online,\nOxford Art Online, and major edited volumes on Renaissance and Baroque art.",
    "sectionTitle": "BOOK CHAPTERS & ENCYCLOPEDIA ENTRIES"
  },
  {
    "content": "Doctoral Students - Completed: 34\n\nSelected recent completions:\n- Dr. Marco Bellini (2017-2022): \"Caravaggio's Northern Followers\" - Now Associate Professor,\nUniversity of Amsterdam\n- Dr. Laura Ferretti (2014-2020): \"Women Collectors in 17th Century Rome\" - Now Curator,\nGalleria Nazionale d'Arte Antica\n- Dr. Hans Mueller (2013-2019): \"Artistic Exchange Netherlands-Italy\" - Now Senior Lecturer,\nUniversity of Leiden\n- Dr. Elena Bianchi (2012-2018): \"Sacred Art in Counter-Reformation\" - Now Associate Professor,\nUniversity of Padua\n- Dr. James Foster (2010-2016): \"Caravaggio's Technique and Materials\" - Now Conservation\nScientist, Getty Conservation Institute\n\nCurrent PhD Students: 3\nMA/Laurea Magistrale Students: Supervised over 120 thesis projects (1986-2020)",
    "sectionTitle": "GRADUATE SUPERVISION"
  },
  {
    "content": "Editorial Boards:\n- Editor-in-Chief, *Arte Lombarda* (2010-2018)\n- Editorial Board, *Art Bulletin* (2005-2015)\n- Editorial Board, *Renaissance Studies* (2000-2012)\n- Editorial Board, *Journal of the History of Collections* (1998-2010)\n- Advisory Editor, *Burlington Magazine* (2012-Present)\n- Editorial Advisory Board, *Artibus et Historiae* (1995-Present)\n\nProfessional Leadership:\n- President, International Association of Art Historians (CIHA) (2012-2016)\n- Vice President, Comité International d'Histoire de l'Art (2008-2012)\n- Board Member, College Art Association (2004-2010)\n- President, Renaissance Society of America (2002-2004)\n\nCommittee Service:\n- Chair, Prix Balzan Selection Committee for Art History (2018-2020)\n- Member, Getty Foundation Council (2014-2020)\n- Member, Kress Foundation Board of Trustees (2010-2018)\n- Numerous PhD examination committees at universities worldwide\n- Grant review panels for NEH, ACLS, Mellon Foundation, Kress Foundation",
    "sectionTitle": "SERVICE TO PROFESSION"
  },
  {
    "content": "Extensive reviewing for major publishers (Yale, Princeton, Cambridge, Chicago, Oxford University Presses) and journals. Over 400 manuscript reviews. External examiner for PhD theses at 25+ universities internationally.",
    "sectionTitle": "PEER REVIEW & MANUSCRIPT EVALUATION"
  },
  {
    "content": "Over 200 conference presentations and invited lectures at major universities and museums\nworldwide (1982-2024). Recent keynote addresses include:\n- Renaissance Society of America Annual Meeting (2023)\n- College Art Association Annual Conference (2022, 2015, 2008)\n- European Association of Art Historians Congress (2021)\n- International Congress of the History of Art (2016, 2008, 2000)\n- Getty Research Institute Symposium (2019)\n- Clark Art Institute Lecture Series (2018)\n- National Gallery of Art, Washington - A. W. Mellon Lectures (2014)",
    "sectionTitle": "CONFERENCE PRESENTATIONS & KEYNOTES"
  }
]
```

</details>

<details>
<summary>Full-document</summary>

```json
[
  {
    "sectionTitle": "RESEARCH AREAS",
    "content": "Italian Renaissance and Baroque painting (15th–17th centuries), Caravaggio and Caravaggism, artistic patronage and collecting practices, cultural exchange between Italy and Northern Europe, gender and art in early modern Italy, conservation and technical art history, reception history and historiography of Italian art, and sacred and profane imagery in Counter-Reformation Rome."
  },
  {
    "sectionTitle": "GRADUATE SUPERVISION",
    "content": "Supervised 34 completed doctoral students and over 120 MA/Laurea Magistrale thesis projects (1986–2020). The CV lists three current PhD students and five selected doctoral completions: Marco Bellini, Laura Ferretti, Hans Mueller, Elena Bianchi, and James Foster."
  },
  {
    "sectionTitle": "CURATORIAL WORK",
    "content": "Lead curator of Caravaggio and His Legacy at Galleria Borghese, the Louvre, and the Metropolitan Museum of Art (2020–2022), with over 850,000 visitors. Co-curator of The Age of Caravaggio at the Metropolitan Museum of Art (2018), scientific director of Artemisia Gentileschi Retrospective (2015–2016), and curatorial advisor for the Uffizi Gallery permanent collection reinstallation (2010–2012). Guest curator for exhibitions at major museums worldwide since 1985."
  },
  {
    "sectionTitle": "SERVICE TO PROFESSION",
    "content": "Editor-in-chief of Arte Lombarda (2010–2018), with editorial roles at Art Bulletin, Renaissance Studies, Journal of the History of Collections, Burlington Magazine, and Artibus et Historiae. Held leadership roles with the International Association of Art Historians, Comité International d'Histoire de l'Art, College Art Association, and Renaissance Society of America. Served on the Prix Balzan Selection Committee for Art History, Getty Foundation Council, Kress Foundation Board of Trustees, PhD examination committees, and grant review panels."
  },
  {
    "sectionTitle": "PEER REVIEW & MANUSCRIPT EVALUATION",
    "content": "Completed over 400 manuscript reviews for major publishers and journals, including Yale, Princeton, Cambridge, Chicago, and Oxford University Presses. Served as an external examiner for PhD theses at more than 25 universities internationally."
  },
  {
    "sectionTitle": "CONFERENCE PRESENTATIONS & KEYNOTES",
    "content": "Delivered over 200 conference presentations and invited lectures worldwide (1982–2024). Selected appearances include the Renaissance Society of America Annual Meeting, College Art Association Annual Conference, European Association of Art Historians Congress, International Congress of the History of Art, Getty Research Institute Symposium, Clark Art Institute Lecture Series, and A. W. Mellon Lectures at the National Gallery of Art in Washington."
  },
  {
    "sectionTitle": "MEDIA APPEARANCES & PUBLIC ENGAGEMENT",
    "content": "Consultant and on-screen expert for the BBC documentary series The Art of Italy (2023), featured in Netflix's Caravaggio: Into the Shadows (2021), and a regular contributor to Italian cultural programs on RAI since 2000. Gave interviews to major newspapers and magazines and public lectures at major museums. Her 2019 TEDx talk on Caravaggio and modern visual culture received 1.2 million views."
  }
]
```

</details>

<details>
<summary>RAG</summary>

```json
[
  {
    "sectionTitle": "Research Areas",
    "content": "Italian Renaissance and Baroque painting, Caravaggio and Caravaggism, patronage and collecting, artistic exchange between Italy and Northern Europe, gender and art in early modern Italy, conservation and technical art history, reception and historiography of Italian art, and sacred and profane imagery in Counter-Reformation Rome."
  },
  {
    "sectionTitle": "Graduate Supervision",
    "content": "Supervised 34 completed PhDs, three current PhD students, and more than 120 master's thesis projects from 1986 to 2020."
  },
  {
    "sectionTitle": "Curatorial Work",
    "content": "Lead curator of Caravaggio and His Legacy (2020–2022), which drew over 850,000 visitors. Co-curator of The Age of Caravaggio (2018), scientific director of the Artemisia Gentileschi Retrospective (2015–2016), and advisor on the Uffizi Gallery's permanent collection reinstallation (2010–2012). Guest curator at major museums worldwide since 1985."
  },
  {
    "sectionTitle": "Professional Service",
    "content": "The CV lists professional service on page 6."
  },
  {
    "sectionTitle": "Peer Review and Manuscript Evaluation",
    "content": "Completed more than 400 reviews and served as an external PhD examiner at more than 25 universities."
  },
  {
    "sectionTitle": "Conference Presentations and Keynotes",
    "content": "Delivered more than 200 conference presentations and invited lectures from 1982 to 2024."
  },
  {
    "sectionTitle": "Media and Public Engagement",
    "content": "Consultant and on-screen expert for the BBC's The Art of Italy (2023), featured in Netflix's Caravaggio: Into the Shadows (2021), and a regular contributor to RAI cultural programs since 2000. Gave interviews to major newspapers and magazines and public lectures at major museums. A 2019 TEDx talk on Caravaggio and modern visual culture received 1.2 million views."
  },
  {
    "sectionTitle": "Languages",
    "content": "Native Italian, fluent English and French, and reading proficiency in German and Latin."
  },
  {
    "sectionTitle": "Professional Societies",
    "content": "Fellow of the American Academy in Rome and corresponding member of the British Academy. Member of the Accademia Nazionale dei Lincei, American Academy of Arts and Sciences, Renaissance Society of America, College Art Association, Association of Art Historians (UK), and Comité International d’Histoire de l’Art."
  }
]
```

</details>

<details>
<summary>Divide-and-Conquer</summary>

```json
[
  {
    "sectionTitle": "Research Areas",
    "content": "Italian Renaissance and Baroque painting (15th–17th centuries), Caravaggio and Caravaggism, patronage and collecting, cultural exchange between Italy and Northern Europe, gender and art in early modern Italy, conservation and technical art history, reception history and historiography, and sacred and profane imagery in Counter-Reformation Rome."
  },
  {
    "sectionTitle": "Teaching",
    "content": "Undergraduate and graduate teaching at Sapienza University of Rome (1998–2020), including PhD dissertation seminars and a Museum Studies Practicum. Also taught at the University of Bologna (1991–1998) and held earlier teaching appointments."
  },
  {
    "sectionTitle": "Graduate Supervision",
    "content": "Supervised 34 doctoral students to completion and over 120 MA/Laurea Magistrale thesis projects (1986–2020). The document lists three current PhD students. One selected doctoral completion is Dr. James Foster (2010–2016), whose dissertation was “Caravaggio's Technique and Materials” and who is listed as a Conservation Scientist at the Getty Conservation Institute."
  },
  {
    "sectionTitle": "Curatorial Work",
    "content": "Lead Curator of Caravaggio and His Legacy at Galleria Borghese, the Louvre, and the Metropolitan Museum of Art (2020–2022, over 850,000 visitors). Co-Curator of The Age of Caravaggio at the Metropolitan Museum of Art (2018). Scientific Director of the Artemisia Gentileschi Retrospective at multiple venues (2015–2016). Curatorial Advisor for the Uffizi Gallery permanent collection reinstallation (2010–2012). Guest curator for numerous exhibitions at major museums worldwide from 1985 onward, as reported in the document."
  },
  {
    "sectionTitle": "Service to Profession",
    "content": "Editor-in-Chief of Arte Lombarda (2010–2018). Served on the editorial boards of Art Bulletin (2005–2015), Renaissance Studies (2000–2012), and Journal of the History of Collections (1998–2010). Listed as Advisory Editor of Burlington Magazine from 2012 and on the Editorial Advisory Board of Artibus et Historiae from 1995. President of the International Association of Art Historians (CIHA) (2012–2016), Vice President of the Comité International d'Histoire de l'Art (2008–2012), board member of the College Art Association (2004–2010), and President of the Renaissance Society of America (2002–2004). Chaired the Prix Balzan Selection Committee for Art History (2018–2020), served on the Getty Foundation Council (2014–2020) and Kress Foundation Board of Trustees (2010–2018), and participated in international PhD examination committees and grant review panels for NEH, ACLS, the Mellon Foundation, and the Kress Foundation."
  },
  {
    "sectionTitle": "Peer Review & Manuscript Evaluation",
    "content": "Completed over 400 manuscript reviews for major journals and publishers, including Yale, Princeton, Cambridge, Chicago, and Oxford University Presses. Served as an external PhD thesis examiner at more than 25 universities internationally."
  },
  {
    "sectionTitle": "Conference Presentations & Keynotes",
    "content": "Delivered over 200 conference presentations and invited lectures worldwide (1982–2024). Listed keynotes include the Renaissance Society of America Annual Meeting (2023), College Art Association Annual Conference (2022, 2015, 2008), European Association of Art Historians Congress (2021), International Congress of the History of Art (2016, 2008, 2000), Getty Research Institute Symposium (2019), Clark Art Institute Lecture Series (2018), and National Gallery of Art A. W. Mellon Lectures in Washington (2014)."
  },
  {
    "sectionTitle": "Media Appearances & Public Engagement",
    "content": "Consultant and on-screen expert for BBC's The Art of Italy (2023), featured in Netflix's Caravaggio: Into the Shadows (2021), and listed as a regular contributor to RAI cultural programs from 2000. Gave interviews to The New York Times, The Guardian, Financial Times, Il Corriere della Sera, and La Repubblica. Public lectures at major museums drew thousands, and a 2019 TEDx talk on Caravaggio and modern visual culture drew 1.2 million views."
  },
  {
    "sectionTitle": "Languages",
    "content": "Italian (native), English and French (fluent), and German and Latin (reading proficiency)."
  },
  {
    "sectionTitle": "Professional Societies",
    "content": "Fellow of the American Academy in Rome and Corresponding Member of the British Academy. Member of the Accademia Nazionale dei Lincei, American Academy of Arts and Sciences, Renaissance Society of America, College Art Association, Association of Art Historians (UK), and Comité International d'Histoire de l'Art."
  }
]
```

</details>


## 194 · ADP 财报：公司和各业务部门的营收同比增长是多少？

原文件 `adp_10q_fy2025q2.pdf`。原字段 `income_statement.revenue_growth`。

[逐步记录](194-10kq-income_statement-revenue_growth/steps.json) · [原始作答](194-10kq-income_statement-revenue_growth/results.json) · [分数与 judge 记录](194-10kq-income_statement-revenue_growth/scores.json)

<details>
<summary>ExtractBench 参考答案</summary>

```json
[
  {
    "data_period": "FY2025 Q2",
    "metric_type": "actual",
    "segment_type": "company",
    "segment_name": "NA",
    "unit": "%",
    "scale": 1,
    "value": 8,
    "comparison_type": "Yoy"
  },
  {
    "data_period": "FY2025 H1",
    "metric_type": "actual",
    "segment_type": "company",
    "segment_name": "NA",
    "unit": "%",
    "scale": 1,
    "value": 8,
    "comparison_type": "Yoy"
  },
  {
    "data_period": "FY2024 Q2",
    "metric_type": "actual",
    "segment_type": "company",
    "segment_name": "NA",
    "unit": "%",
    "scale": 1,
    "value": 6,
    "comparison_type": "Yoy"
  },
  {
    "data_period": "FY2024 H1",
    "metric_type": "actual",
    "segment_type": "company",
    "segment_name": "NA",
    "unit": "%",
    "scale": 1,
    "value": 7,
    "comparison_type": "Yoy"
  },
  {
    "data_period": "FY2025 Q2",
    "metric_type": "actual",
    "segment_type": "business_segment",
    "segment_name": "Employer Services",
    "unit": "%",
    "scale": 1,
    "value": 8,
    "comparison_type": "Yoy"
  },
  {
    "data_period": "FY2025 H1",
    "metric_type": "actual",
    "segment_type": "business_segment",
    "segment_name": "Employer Services",
    "unit": "%",
    "scale": 1,
    "value": 8,
    "comparison_type": "Yoy"
  },
  {
    "data_period": "FY2025 Q2",
    "metric_type": "actual",
    "segment_type": "business_segment",
    "segment_name": "PEO Services",
    "unit": "%",
    "scale": 1,
    "value": 8,
    "comparison_type": "Yoy"
  },
  {
    "data_period": "FY2025 H1",
    "metric_type": "actual",
    "segment_type": "business_segment",
    "segment_name": "PEO Services",
    "unit": "%",
    "scale": 1,
    "value": 7,
    "comparison_type": "Yoy"
  }
]
```

</details>

<details>
<summary>Full-document</summary>

```json
[
  {
    "data_period": "FY2025 Q2",
    "metric_type": "actual",
    "segment_type": "company",
    "segment_name": "NA",
    "unit": "%",
    "scale": null,
    "value": 8,
    "comparison_type": "Yoy"
  },
  {
    "data_period": "FY2024 Q2",
    "metric_type": "actual",
    "segment_type": "company",
    "segment_name": "NA",
    "unit": "%",
    "scale": null,
    "value": 6,
    "comparison_type": "Yoy"
  },
  {
    "data_period": "FY2025 H1",
    "metric_type": "actual",
    "segment_type": "company",
    "segment_name": "NA",
    "unit": "%",
    "scale": null,
    "value": 8,
    "comparison_type": "Yoy"
  },
  {
    "data_period": "FY2024 H1",
    "metric_type": "actual",
    "segment_type": "company",
    "segment_name": "NA",
    "unit": "%",
    "scale": null,
    "value": 7,
    "comparison_type": "Yoy"
  },
  {
    "data_period": "FY2025 Q2",
    "metric_type": "actual",
    "segment_type": "business_segment",
    "segment_name": "Employer Services",
    "unit": "%",
    "scale": null,
    "value": 8,
    "comparison_type": "Yoy"
  },
  {
    "data_period": "FY2025 H1",
    "metric_type": "actual",
    "segment_type": "business_segment",
    "segment_name": "Employer Services",
    "unit": "%",
    "scale": null,
    "value": 8,
    "comparison_type": "Yoy"
  },
  {
    "data_period": "FY2025 Q2",
    "metric_type": "actual",
    "segment_type": "business_segment",
    "segment_name": "PEO Services",
    "unit": "%",
    "scale": null,
    "value": 8,
    "comparison_type": "Yoy"
  },
  {
    "data_period": "FY2025 H1",
    "metric_type": "actual",
    "segment_type": "business_segment",
    "segment_name": "PEO Services",
    "unit": "%",
    "scale": null,
    "value": 7,
    "comparison_type": "Yoy"
  }
]
```

</details>

<details>
<summary>RAG</summary>

```json
[
  {
    "data_period": "FY2025 Q2",
    "metric_type": "actual",
    "segment_type": "company",
    "segment_name": "NA",
    "unit": "%",
    "scale": 1,
    "value": 8,
    "comparison_type": "Yoy"
  },
  {
    "data_period": "FY2024 Q2",
    "metric_type": "actual",
    "segment_type": "company",
    "segment_name": "NA",
    "unit": "%",
    "scale": 1,
    "value": 6,
    "comparison_type": "Yoy"
  },
  {
    "data_period": "FY2025 H1",
    "metric_type": "actual",
    "segment_type": "company",
    "segment_name": "NA",
    "unit": "%",
    "scale": 1,
    "value": 8,
    "comparison_type": "Yoy"
  },
  {
    "data_period": "FY2024 H1",
    "metric_type": "actual",
    "segment_type": "company",
    "segment_name": "NA",
    "unit": "%",
    "scale": 1,
    "value": 7,
    "comparison_type": "Yoy"
  },
  {
    "data_period": "FY2025 Q2",
    "metric_type": "actual",
    "segment_type": "business_segment",
    "segment_name": "Employer Services",
    "unit": "%",
    "scale": 1,
    "value": 8,
    "comparison_type": "Yoy"
  },
  {
    "data_period": "FY2025 H1",
    "metric_type": "actual",
    "segment_type": "business_segment",
    "segment_name": "Employer Services",
    "unit": "%",
    "scale": 1,
    "value": 8,
    "comparison_type": "Yoy"
  },
  {
    "data_period": "FY2025 Q2",
    "metric_type": "actual",
    "segment_type": "business_segment",
    "segment_name": "PEO Services",
    "unit": "%",
    "scale": 1,
    "value": 8,
    "comparison_type": "Yoy"
  },
  {
    "data_period": "FY2025 H1",
    "metric_type": "actual",
    "segment_type": "business_segment",
    "segment_name": "PEO Services",
    "unit": "%",
    "scale": 1,
    "value": 7,
    "comparison_type": "Yoy"
  },
  {
    "data_period": "FY2025 Q2",
    "metric_type": "actual",
    "segment_type": "business_segment",
    "segment_name": "Other",
    "unit": "%",
    "scale": 1,
    "value": "n/m",
    "comparison_type": "Yoy"
  },
  {
    "data_period": "FY2025 H1",
    "metric_type": "actual",
    "segment_type": "business_segment",
    "segment_name": "Other",
    "unit": "%",
    "scale": 1,
    "value": "n/m",
    "comparison_type": "Yoy"
  }
]
```

</details>

<details>
<summary>Divide-and-Conquer</summary>

```json
[
  {
    "data_period": "FY2025 Q2",
    "metric_type": "actual",
    "segment_type": "company",
    "segment_name": "NA",
    "unit": "%",
    "scale": null,
    "value": 8,
    "comparison_type": "Yoy"
  },
  {
    "data_period": "FY2025 H1",
    "metric_type": "actual",
    "segment_type": "company",
    "segment_name": "NA",
    "unit": "%",
    "scale": null,
    "value": 8,
    "comparison_type": "Yoy"
  },
  {
    "data_period": "FY2024 Q2",
    "metric_type": "actual",
    "segment_type": "company",
    "segment_name": "NA",
    "unit": "%",
    "scale": null,
    "value": 6,
    "comparison_type": "Yoy"
  },
  {
    "data_period": "FY2024 H1",
    "metric_type": "actual",
    "segment_type": "company",
    "segment_name": "NA",
    "unit": "%",
    "scale": null,
    "value": 7,
    "comparison_type": "Yoy"
  },
  {
    "data_period": "FY2025 Q2",
    "metric_type": "actual",
    "segment_type": "business_segment",
    "segment_name": "Employer Services",
    "unit": "%",
    "scale": null,
    "value": 8,
    "comparison_type": "Yoy"
  },
  {
    "data_period": "FY2025 H1",
    "metric_type": "actual",
    "segment_type": "business_segment",
    "segment_name": "Employer Services",
    "unit": "%",
    "scale": null,
    "value": 8,
    "comparison_type": "Yoy"
  },
  {
    "data_period": "FY2025 Q2",
    "metric_type": "actual",
    "segment_type": "business_segment",
    "segment_name": "PEO Services",
    "unit": "%",
    "scale": null,
    "value": 8,
    "comparison_type": "Yoy"
  },
  {
    "data_period": "FY2025 H1",
    "metric_type": "actual",
    "segment_type": "business_segment",
    "segment_name": "PEO Services",
    "unit": "%",
    "scale": null,
    "value": 7,
    "comparison_type": "Yoy"
  }
]
```

</details>


## 207 · Boeing 协议：贷款机构有哪些？

原文件 `ba_credit_agreement_2003_11_21.pdf`。原字段 `parties.lenders`。

[逐步记录](207-credit_agreement-parties-lenders/steps.json) · [原始作答](207-credit_agreement-parties-lenders/results.json) · [分数与 judge 记录](207-credit_agreement-parties-lenders/scores.json)

<details>
<summary>ExtractBench 参考答案</summary>

```json
[
  "ABN AmroBank, N.V.",
  "Australia andNew Zealand",
  "Banking GroupLimited",
  "Banco Bilbao Vizcaya Argerntaria",
  "Bank One, NA",
  "Bank of America,N.A.",
  "The Bank ofTokyo-Mitsubishi, Ltd.",
  "Barclays Bank PLC",
  "Bayerische Landesbank, Cayman Island Branch",
  "BMO Nesbitt Burns Financing, Inc.",
  "BNP Paribas",
  "Citibank, N.A.",
  "Credit Lyonnais New YorkBranch",
  "Credit Suisse First BostonCayman Islands Branch",
  "Deutsche Bank AG NewYork Branch",
  "JPMorgan Chase Bank",
  "KBC Bank, N.V.",
  "Keybank NationalAssociation",
  "Lloyds TSB Bank Plc",
  "Merrill Lynch Bank USA",
  "Mizuho Corporate Bank,Ltd.",
  "Morgan Stanley Bank",
  "The Northern TrustCompany",
  "PNC Bank, NationalAssociation",
  "Royal Bank of Scotland",
  "SANPAOLO IMI S.p.a.",
  "Societe Generale",
  "Standard CharteredBank",
  "Sumitomo Mitsui Banking Corporation",
  "UBS Loan Finance LLC",
  "U.S. Bank National Association",
  "Wachovia Bank, National Association",
  "Westpac Banking Corporation",
  "William Street Commitment Corporation"
]
```

</details>

<details>
<summary>Full-document</summary>

```json
[
  "ABN Amro Bank, N.V.",
  "Australia and New Zealand Banking Group Limited",
  "Banco Bilbao Vizcaya Argentaria",
  "Bank One, NA",
  "Bank of America, N.A.",
  "The Bank of Tokyo-Mitsubishi, Ltd.",
  "Barclays Bank PLC",
  "Bayerische Landesbank, Cayman Island Branch",
  "BMO Nesbitt Burns Financing, Inc.",
  "BNP Paribas",
  "Citibank, N.A.",
  "Credit Lyonnais New York Branch",
  "Credit Suisse First Boston, acting through its Cayman Islands Branch",
  "Deutsche Bank AG New York Branch",
  "JPMorgan Chase Bank",
  "KBC Bank, N.V.",
  "KeyBank National Association",
  "Lloyds TSB Bank PLC",
  "Merrill Lynch Bank USA",
  "Mizuho Corporate Bank, Ltd.",
  "Morgan Stanley Bank",
  "The Northern Trust Company",
  "PNC Bank, National Association",
  "The Royal Bank of Scotland PLC",
  "Sanpaolo IMI S.p.A.",
  "Societe Generale",
  "Standard Chartered Bank",
  "Sumitomo Mitsui Banking Corporation",
  "UBS Loan Finance LLC",
  "U.S. Bank National Association",
  "Wachovia Bank, National Association",
  "Westpac Banking Corporation",
  "William Street Commitment Corporation"
]
```

</details>

<details>
<summary>RAG</summary>

```json
{
  "status": "no_submission",
  "reason": "Reader requested another lookup after 8 queries."
}
```

</details>

<details>
<summary>Divide-and-Conquer</summary>

```json
[
  "ABN Amro Bank, N.V.",
  "Australia and New Zealand Banking Group Limited",
  "Banco Bilbao Vizcaya Argentaria",
  "Bank One, NA",
  "Bank of America, N.A.",
  "The Bank of Tokyo-Mitsubishi, Ltd.",
  "Barclays Bank PLC",
  "Bayerische Landesbank, Cayman Island Branch",
  "BMO Nesbitt Burns Financing, Inc.",
  "BNP Paribas",
  "Citibank, N.A.",
  "Credit Lyonnais New York Branch",
  "Credit Suisse First Boston, acting through its Cayman Islands Branch",
  "Deutsche Bank AG New York Branch",
  "JPMorgan Chase Bank",
  "KBC Bank, N.V.",
  "Keybank National Association",
  "Lloyds TSB Bank Plc",
  "Merrill Lynch Bank USA",
  "Mizuho Corporate Bank, Ltd.",
  "Morgan Stanley Bank",
  "The Northern Trust Company",
  "PNC Bank, National Association",
  "The Royal Bank of Scotland PLC",
  "SANPAOLO IMI S.p.a.",
  "Societe Generale",
  "Standard Chartered Bank",
  "Sumitomo Mitsui Banking Corporation",
  "UBS Loan Finance LLC",
  "U.S. Bank National Association",
  "Wachovia Bank, National Association",
  "Westpac Banking Corporation",
  "William Street Commitment Corporation"
]
```

</details>

