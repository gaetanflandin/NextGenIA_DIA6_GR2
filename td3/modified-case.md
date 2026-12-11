# Modified case of the day (C2)

Pair B's outcomes, decision and explanation are [at the end of this page](#pair-b-outcomes-new-decision-and-difference-explained).

## Pair A: cost calculations

The 120B withdrawal is a simulation specified by `td3/modified-case-en.md`: each attempted 120B call is a 404 with no counter, no answer and zero cost. No API calls were made. Reproduce from the repository root with `python td3/compute_costs.py --modified`. Results and per-attempt evidence are in `modified-case-table.csv` and `cost-evidence-modified.csv`; routing is in `routing-decisions-modified.csv`. The original table and day traces are unchanged.

| Configuration | Attempts | 404s | Usage | Priced / usage | Input | Output | Full API equivalent USD | Known partial USD | USD / question |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| GPT-OSS-20B alone | 20 | 0 | 20 | 20/20 | 12814 | 5750 | 0.00424838 | N/A | 0.000212419 |
| GPT-OSS-120B alone | 20 | 20 | 0 | N/A | 0 | 0 | 0 | N/A | 0 |
| Day model alone | 20 | 0 | 20 | 0/20 | 12958 | 2527 | N/A | 0 | N/A |
| TD2 2-of-3 | 60 | 20 | 40 | 20/40 | 23792 | 5418 | N/A | 0.02112240 | N/A |
| Day 2-of-3 | 60 | 20 | 40 | 20/40 | 25772 | 8277 | N/A | 0.00424838 | N/A |
| 2-of-3 quorum fully priced | 60 | 20 | 40 | 40/40 | 25412 | 8511 | 0.02537078 | N/A | 0.001268539 |
| TD2 routing | 20 | 4 | 16 | 6/16 | 9476 | 3101 | N/A | 0.00150682 | N/A |

Token totals count recorded counters on non-refused calls; 0 for 120B alone means no tokens were consumed in the simulation, not that the 404s have counters. Coverage excludes refusals; with no usage its denominator is zero and coverage is N/A. A zero known partial subtotal for the day model does not establish a zero paid equivalent. The prices and full/partial conventions are those of `day-prices.csv` and the original table; equivalents are excl. tax. Actual spend is N/A for configurations containing unverified Groq calls, zero for the simulated 120B-only refusals, and zero new consumption for day-model replay. The recorded replay is not a new experiment.

Compared with `configuration-comparison-en.csv`:

- **20B alone:** no 120B calls, so attempts, tokens, coverage and full equivalent 0.00424838 are unchanged.
- **120B alone:** 20 attempts remain, all refused; usage drops 20 to 0, tokens 12814/4885 to 0/0, coverage 20/20 to N/A and full equivalent 0.00769697 to 0, a decrease of 0.00769697 USD. All 20 calls return no answer under the simulation.
- **Day model alone:** no 120B calls, so its replay, attempts, 0/20 coverage, N/A equivalent and zero known subtotal are unchanged.
- **TD2 2-of-3:** 20 of 60 calls fail; usage falls 60 to 40 and priced coverage 40/60 to 20/40. The known subtotal falls from 0.02881937 to 0.02112240 USD, a decrease of 0.00769697. Full equivalent remains N/A because Cohere's exact paid route is undocumented. Cohere and Qwen must agree for an answer.
- **Day 2-of-3:** 20 of 60 calls fail; usage falls 60 to 40 and coverage 40/60 to 20/40. The known subtotal falls from 0.01194535 to 0.00424838 USD, a decrease of 0.00769697. Full equivalent remains N/A because the day model has no documented exact paid route. 20B and the day model must agree for an answer.
- **2-of-3 quorum fully priced:** 20 of 60 calls fail; usage falls 60 to 40 and coverage changes 60/60 to 40/40. The full equivalent falls from 0.03306775 to 0.02537078 USD, a decrease of 0.00769697. The 20B and Qwen members must agree for an answer.
- **TD2 routing:** C02, C08, C09 and C11 each retain one refused attempt; the router removes both 120B routes and abstains because no remaining resource meets difficulty 3. No fallback call occurs. Attempts remain 20; failures rise 0 to 4, usage falls 20 to 16, coverage changes 10/20 to 6/16 and the known subtotal falls from 0.00328110 to 0.00150682 USD, a decrease of 0.00177428. Full equivalent remains N/A due to Cohere. The other ten Cohere and six 20B calls are unchanged.

All quorum panels retain n=3 and k=2, with 120B present but unable to vote. The routing scenario is the existing internal-dashboard, non-high-impact scenario in `compute_costs.py`; `td2/C-routing/atelier-routage.py` supplies the availability and capability rule. Refusals are simulated assignment assumptions, not observed HTTP responses.

Pair B's outcomes and decision follow. Actual Groq account spending remains unverified.

## Pair B: outcomes, new decision and difference explained

Reproduce from the repository root with `python td3/outcomes.py --modified`. It writes `td3/outcomes-modified.csv`, `td3/outcomes-by-question-modified.csv` and `td3/decision-tables-modified.md`. The votes use our `vote_k_sur_n`; the original results are in `td3/outcomes.csv`.

### 1. The new table

Use case unchanged: a figure shown to a customer, 200 USD per error and 2 USD per abstention (assumptions of Lecture 3). Costs are per question, USD excl. tax.

| Configuration | Before: right / wrong / no answer | Now: right / wrong / no answer | Calls | Errors + no answer | Total |
|---|---|---|---:|---:|---:|
| 1. `gpt-oss-20b` alone | 18 / 2 / 0 | 18 / 2 / 0 | 0.000212 | 20.00 | 20.000212 |
| 2. `gpt-oss-120b` alone | 19 / 1 / 0 | 0 / 0 / 20 | 0 | 2.00 | 2.000000 |
| 3. day model alone | 18 / 2 / 0 | 18 / 2 / 0 | N/A | 20.00 | N/A |
| 4. 2-of-3 quorum of TD 2 | 16 / 2 / 2 | 11 / 2 / 7 | N/A | 20.70 | N/A |
| 5. 2-of-3 quorum of the day | 19 / 1 / 0 | 16 / 0 / 4 | N/A | 0.40 | N/A |
| 6. routing rule of TD 2 | 20 / 0 / 0 | 16 / 0 / 4 | N/A | 0.40 | N/A |
| **7. 2-of-3 quorum fully priced** | 19 / 0 / 1 | **12 / 0 / 8** | 0.001269 | 0.80 | **0.801269** |

The full columns (attempts, access failures, coverage, two cost columns) are in `td3/modified-case-table.csv`.

### 2. The new decision

**We keep configuration 7, the quorum `gpt-oss-120b` + `gpt-oss-20b` + `qwen3.8-27b`. Its check stays the strict majority, k = 2 and n = 3: without two equal values, a person answers.** With one member withdrawn, `gpt-oss-20b` and `qwen3.8-27b` must now agree.

- It has the lowest complete total: 0.001269 + (0 / 20) x 200 + (8 / 20) x 2 = 0.801269 USD per question, against 2.000000 for line 2 (a person answers everything) and 20.000212 for line 1.
- It shows no wrong figure: 0 wrong of 20.

**Why not lines 5 and 6, whose errors and abstentions cost 0.40?**

- Line 5, the quorum of the day: its total is N/A, because the day model has no price. `td3/day-prices.csv` also records that no endpoint serves this model, so it cannot be called for a customer.
- Line 6, the routing rule: its total is N/A, and each answer comes from one model with no quorum, which is not acceptable for a customer.

### 3. The difference explained

| Line | What changes for the answers, and why |
|---|---|
| 1 | Nothing: it never calls `gpt-oss-120b` |
| 2 | All 20 calls are refused: 20 questions with no answer. Its one wrong answer (C19) disappears |
| 3 | Nothing: it never calls `gpt-oss-120b` |
| 4 | 5 right answers become abstentions (C02, C08, C11, C15, C16): `north-mini-code` and `qwen3.8-27b` do not give the same value. C09 and C10 stay wrong: these two models agree on the same wrong value |
| 5 | C02, C08 and C18 lose their majority. C19 was wrong and becomes an abstention: the wrong agreement between `gpt-oss-120b` and the day model is no longer possible |
| 6 | C02, C08, C09 and C11 were sent to `gpt-oss-120b`. Our rule names no other reliable model for this family, so they have no answer |
| 7 | 7 right answers become abstentions (C02, C08, C09, C10, C15, C16, C17): `gpt-oss-20b` and `qwen3.8-27b` disagree. C19 was already an abstention |

The changes in attempts, access failures, coverage and cost of each line are explained by pair A above.

**The recommendation does not change. For our use case, the withdrawal costs 0.801269 - 0.101653 = 0.699615 USD per question** (exact values: 0.801268539 - 0.1016533875):

- abstentions: from 1 of 20 to 8 of 20, so 0.70 USD more;
- calls: 0.000385 USD less, because a refused call costs 0.

The quorum stays safe but becomes much less useful: a person now answers 8 questions out of 20 instead of 1. These frequencies are observations on this batch of twenty questions.
