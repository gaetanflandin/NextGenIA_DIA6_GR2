# Modified case — Pair A cost calculations (C2)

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

Both quorum panels retain n=3 and k=2, with 120B present but unable to vote. The routing scenario is the existing internal-dashboard, non-high-impact scenario in `compute_costs.py`; `td2/C-routing/atelier-routage.py` supplies the availability and capability rule. Refusals are simulated assignment assumptions, not observed HTTP responses.

Pair B's correct, incorrect and abstention columns are reserved and remain blank. The full assignment's answer-count checks, decision costs, recommendation, and comparison with the original recommendation require Pair B's outcomes and the agreed error and abstention costs; they are not yet completed here. Actual Groq account spending also remains unverified.
