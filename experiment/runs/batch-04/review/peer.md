# Batch 04 independent blind review

Across eight questions, 23 of 24 assigned slots contained an answer. All 23 completed answers were substantively correct under the questions and the original field schema. The remaining slot was explicitly marked `no submission`. Every submitted figure list contained all the requested numbers, each exactly once, with a materially accurate description and no extra figures. The swimming responses agreed on the distance and on every athlete field.

I derived the inventories below from the three source PDFs and checked the anonymous A/B/C packets against them. Page references are physical PDF pages starting at 1. The review used the questions and original schema, the source PDFs, and the anonymous packets.

## Decisions by question

| Question | Source evidence | A | B | C |
|---|---|---|---|---|
| fa-local | Figs. 1 and 2, both p. 6 | 2/2 correct | 2/2 correct | 2/2 correct |
| fa-spread | Figs. 1 and 9, pp. 6 and 22 | 2/2 correct | 2/2 correct | 2/2 correct |
| fa-all | Figs. 1–9, pp. 6–22 | 9/9 correct | 9/9 correct | 9/9 correct |
| dr-local | Figs. 16 and 17, both p. 28 | 2/2 correct | 2/2 correct | 2/2 correct |
| dr-spread | Figs. 1 and 17, pp. 3 and 28 | 2/2 correct | 2/2 correct | 2/2 correct |
| dr-all | Figs. 1–19, pp. 3–30 | No submission | 19/19 correct | 19/19 correct |
| sw-distance | Men's 50m Butterfly heading, pp. 1–3 | `50m`, exact | `50m`, exact | `50m`, exact |
| sw-groups | 3 age groups with 1, 4, and 12 swimmers, pp. 1–3 | All 17 rows correct | All 17 rows correct | All 17 rows correct |

The FlashAttention caption for Fig. 7 (p. 11) and appendix caption for Fig. 9 (p. 22) use identical wording. The submissions give separate, correctly numbered entries for both. Differences such as “forward-pass speed” and “forward speed” preserve the caption's meaning.

In dr-all, B and C both cover the comparison or method named in each caption. C adds details on orthogonal PCA axes, variance, and centering for Fig. 2. The paragraph directly beneath the one-sentence caption on p. 5 supports these details. This is an elaboration beyond the printed caption without a factual contradiction. The shorter wording in B captures the full caption. Other differences in the figure responses are paraphrases or choices about illustrative detail.

The three sw-groups answers are identical as structured objects. PRIBOJ's printed `DSQ` appears as `DQ` in all three, matching the original schema's stated spelling for disqualification. All three retain ABE's `NT`. All five unranked rows use `NA` for rank. The only records assigned to performances are the two printed CR marks.

## Caption inventory

### FlashAttention-3

| Fig. | PDF p. | Caption content |
|---|---:|---|
| 1 | 6 | Pingpong scheduling overlaps softmax in one warpgroup with GEMMs in the other. Color identifies the iteration. |
| 2 | 6 | Two-stage WGMMA–softmax pipeline. |
| 3 | 8 | FP32 WGMMA accumulator register layout for rows 0 and 8, threads 0–3, entries 0–7. |
| 4 | 8 | FP8 WGMMA operand A register layout for the same rows, threads, and entries. |
| 5 | 10 | FP16/BF16 attention forward speed on H100. |
| 6 | 11 | FP16/BF16 attention backward speed on H100. |
| 7 | 11 | FP8 attention forward speed on H100. |
| 8 | 20 | Three-stage pipelining. |
| 9 | 22 | FP8 attention forward speed on H100. |

### Survey of dimensionality reduction techniques

| Fig. | PDF p. | Caption content |
|---|---:|---|
| 1 | 3 | Vector quantization, with black circles for input points and red squares for class representatives. |
| 2 | 5 | Graphical example of a PCA transformation in two dimensions. |
| 3 | 6 | Projection of an article's word-frequency vector into a subspace of topic vectors. Projected components indicate each topic's importance in the article. |
| 4 | 9 | Red and blue points form two subsets, each described by a two-dimensional linear subspace. |
| 5 | 10 | Curved dataset and the same data after transformation. |
| 6 | 11 | Data distributed along two principal surfaces. |
| 7 | 12 | Generative Topographic Mapping produces observed data by mapping points from a lower-dimensional space. |
| 8 | 13 | Ring-shaped data, red SOM representatives, and blue neighbor links. The topology can place a representative at an empty location in the center. |
| 9 | 14 | Neural Gas learns a two-dimensional topology on the left and a one-dimensional topology on the right. |
| 10 | 15 | Standard PCA's first component for a curved dataset and the first component after the data are expanded through Φ. |
| 11 | 17 | Robust PCA compared with Standard PCA. |
| 12 | 19 | PCA and ICA for the same input distribution. |
| 13 | 20 | The variance-maximizing first PCA direction gives normally distributed projections. The first ICA direction gives non-Gaussian projections. |
| 14 | 21 | Dictionary decomposition of documents using topics in W and their weights in U. |
| 15 | 24 | Tensor expressed as a sum of vector outer products, with the general Tucker model and its PARAFAC or NTF simplifications. |
| 16 | 28 | Projecting points into lower dimensions while preserving original distances as faithfully as possible. The printed label is `Fig.16.` |
| 17 | 28 | Geodesic distance along the manifold compared with straight-line Euclidean distance between the same points. |
| 18 | 29 | Schematic of the transformations in LTSA. |
| 19 | 30 | LLE, Hessian LLE, and ISOMAP compared on Swiss roll data. |

## Swimming source inventory

All three pages give event 14, men's 50m Butterfly. Page 1 lists 90–94, page 2 lists 85–89, and page 3 lists 80–84. The table below transcribes the result column as printed. A dash indicates a blank rank or an unmarked record cell.

| Age group | Rank | Athlete | Fed. | YB | Team | Time/status | Record |
|---|---:|---|---|---:|---|---|---|
| 90–94 | — | Chen-I LIN | TPE | 1933 | Chinese Taipei Master Swim | DNS | — |
| 85–89 | 1 | David CUMMING | GBR | 1938 | Eastbourne SC | 45.52 | CR |
| 85–89 | 2 | Tony GOODWIN | AUS | 1937 | Manly Masters Swimming Club | 47.49 | — |
| 85–89 | 3 | Masakazu MITSUHASHI | JPN | 1938 | CFC SOGA | 1:09.63 | — |
| 85–89 | — | Hiroshi MATSUMOTO | JPN | 1936 | TEAM FURINKAZAN | DNS | — |
| 80–84 | 1 | Yasutaka KOIKE | JPN | 1943 | NARITASUIEIAIKO | 37.31 | CR |
| 80–84 | 2 | Akira TAKAKURA | JPN | 1941 | KONAMI TENJIN | 38.14 | — |
| 80–84 | 3 | Takahiro TOKUDA | JPN | 1941 | MURASAKI SPORTS | 40.94 | — |
| 80–84 | 4 | Koutarou YUGAWA | JPN | 1941 | NAGASAKISC | 41.83 | — |
| 80–84 | 5 | Kazuhiko EBARA | JPN | 1941 | BIG S AMI | 41.97 | — |
| 80–84 | 6 | Kenji HIROSE | JPN | 1940 | TEAM SHIMABARA | 49.70 | — |
| 80–84 | 7 | Anan AEOCHAROEN | THA | 1942 | Prachaniwet Sport Center | 54.23 | — |
| 80–84 | 8 | Hikaru KAGAMI | JPN | 1943 | ITOMAN KOGA | 59.02 | — |
| 80–84 | 9 | Jamie CHALMERS | CAN | 1943 | Carleton University Masters | 1:19.02 | — |
| 80–84 | — | Hiroshi ABE | JPN | 1942 | SAPPORO MST | NT | — |
| 80–84 | — | Istvan PRIBOJ | SRB | 1942 | SC Spartak | DSQ | — |
| 80–84 | — | Yoni TADIR | ISR | 1943 | Aquatikim | DNS | — |

The WR/CR reference times in the page headings are 54.13/1:03.95 (p. 1), 43.62/45.98 (p. 2), and 34.75/39.59 (p. 3). Individual result rows mark only CUMMING's 45.52 and KOIKE's 37.31 as CR.
