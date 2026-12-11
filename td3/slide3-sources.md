# Third slide: each figure and its evidence

The third slide is in `td3/slides.pdf` (page 3) and `td3/slides.html`. From the root of the repository, one command recomputes every figure from the traces and the prices of the day:

```sh
python td3/slide3_figures.py
```

Below, **configuration 7** is the recommended 2-of-3 quorum (`gpt-oss-120b`, `gpt-oss-20b`, `qwen3.8-27b`). Costs are in USD excluding tax, per question.

## Assumptions and method

| Figure on the slide | Value | Evidence | Inputs |
|---|---|---|---|
| Panel and threshold of the quorum | 3 models, k = 2 | `td3/configurations.json`, line 11 | none |
| Cost of an error | 200 USD | `td3/configurations.json`, line 3 | assumption of Lecture 3, origin in `td3/decision.md`, section 1 |
| Cost of an abstention | 2 USD | `td3/configurations.json`, line 4 | assumption of Lecture 3, origin in `td3/decision.md`, section 1 |
| Date of the prices | 2026-12-02 | `td3/day-prices.csv`, lines 2 to 4 | price page named in the column `price_source` |

## Table of the slide

| Figure on the slide | Value | Evidence | Inputs |
|---|---|---|---|
| `gpt-oss-120b` alone, wrong | 1 of 20 | `td3/outcomes-by-question.csv`, line 40: question C19, value 0, reference 1990 | `td1/traces-td1.csv`, lines 107 to 114 (C19, `gpt-oss-120b`) |
| `gpt-oss-120b` alone, no answer | 0 of 20 | `td3/outcomes.csv`, line 3, column `no_answer` | the 20 trace lines of the model |
| `gpt-oss-120b` alone, calls | 0.000385 USD | `td3/slide3_figures.py`: 0.00769697 / 20 | (12814 x 0.33 + 4885 x 0.71) / 1,000,000 = 0.00769697. Tokens: `td1/traces-td1.csv`, lines 2 to 118 (20 calls, C01 to C20). Price: `td3/day-prices.csv`, line 2, dated 2026-12-02. Call by call: `td3/cost-evidence.csv`, lines 22 to 41 |
| `gpt-oss-120b` alone, real spend | N/A | `td3/configuration-comparison-en.csv`, line 3, column `actual_spend_usd_ex_tax` | no dated proof of the plan used on 21/10/2026: `td3/README.md`, "Method and assumptions" |
| `gpt-oss-120b` alone, total | 10.000385 USD | `td3/outcomes.csv`, line 3, column `total_usd_per_question` | 0.000385 + 1/20 x 200 + 0/20 x 2 |
| Configuration 7, wrong | 0 of 20 | `td3/outcomes.csv`, line 7, column `incorrect` | votes: `td3/outcomes-by-question.csv`, lines 102 to 121 |
| Configuration 7, no answer | 1 of 20 | `td3/outcomes-by-question.csv`, line 120: question C19, values 0, 1990 and 83580 | `td1/traces-td1.csv`, lines 107 to 114, 231 to 239 and 544 to 557 |
| Configuration 7, calls | 0.001653 USD | `td3/slide3_figures.py`: 0.03306775 / 20 | the sum of the three models, detailed below |
| Configuration 7, real spend | N/A | `td3/configuration-comparison-en.csv`, line 7, column `actual_spend_usd_ex_tax` | same reason as above |
| Configuration 7, total | 0.101653 USD | `td3/outcomes.csv`, line 7, column `total_usd_per_question` | 0.001653 + 0/20 x 200 + 1/20 x 2 |

### The calls of configuration 7, back to the tokens

60 calls: 20 questions x 3 models. Call by call: `td3/cost-evidence.csv`, lines 182 to 241.

| Model | Trace lines in `td1/traces-td1.csv` | Tokens, input / output | Price line in `td3/day-prices.csv` | Cost, USD |
|---|---|---:|---|---:|
| `gpt-oss-120b` | 2 to 118 (C01 to C20) | 12814 / 4885 | line 2: 0.33 / 0.71, 2026-12-02 | 0.00769697 |
| `gpt-oss-20b` | 119 to 243 (C01 to C20) | 12814 / 5750 | line 3: 0.17 / 0.36, 2026-12-02 | 0.00424838 |
| `qwen3.8-27b` | 410 to 562 (C01 to C20) | 12598 / 2761 | line 4: 0.80 / 4.00, 2026-12-02 | 0.02112240 |
| **Total** | | 38226 / 13396 | | **0.03306775** |

0.03306775 / 20 questions = **0.001653 USD per question**. One call covers several lines of the CSV file, because its SQL query does.

## Tipping point and uncertainty

| Figure on the slide | Value | Evidence | Inputs |
|---|---|---|---|
| Tipping point | 2.03 USD per error | `td3/slide3_figures.py`; equation in `td3/analysis.md`, section 1.2; recomputed in `td3/review-B.md` | (20 x (0.0016533875 - 0.0003848485) + 1 x 2) / 1 |
| 95 % interval of configuration 7 | 0 % to 16.1 % | `td3/slide3_figures.py`; `td3/analysis.md`, section 2.2 | Wilson, 0 wrong of 20, z = 1.96 |
| Upper bound of `gpt-oss-120b` alone | 23.6 % | `td3/slide3_figures.py` | Wilson, 1 wrong of 20, z = 1.96 |
| Configuration 7 at its upper bound | 32.30 USD | `td3/slide3_figures.py`; `td3/analysis.md`, section 2.2 | 0.161 x 200 + 1/20 x 2 + 0.001653 |
| `gpt-oss-120b` alone at its upper bound | 47.20 USD | `td3/slide3_figures.py`; `td3/analysis.md`, section 2.2 | 0.236 x 200 + 0/20 x 2 + 0.000385 |
| Number of questions | 20 | `td1/reference-td1.csv`, C01 to C20 | none |
| Date of the proof of the Groq plan | 2026-12-11 | `td3/evidence/groq-free-plan-2026-12-11.png`, date in the file name | none |
