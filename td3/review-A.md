# Pair A review — preliminary checks (11 December 2026)

## Scope and status

This is Pair A's preliminary, offline review of the committed TD2 data and TD3 cost work. It is not the final cross-review of Pair B's TD3 work: the outcome columns in `td3/configuration-comparison-en.csv` are blank and Pair B's completed results and validation are still needed. No new model calls or account access were made. Prices below are the repository's recorded prices, not independently verified current quotes.

## C10: independent 2-of-3 check

`atelier-vote.py`, `PANEL` and `proposals_for`, specifies the three members below, using the last matching real trace per member; an invalid or empty value does not vote. The C10 rows in `traces-td1.csv` give:

| Panel member (provider:model) | Value, cents | Trace verdict |
|---|---:|---|
| groq:openai/gpt-oss-120b | 558980 | correct |
| openrouter:cohere/north-mini-code:free | 119410 | incorrect |
| groq:qwen/qwen3.8-27b | 119410 | incorrect |

Counting the actual values gives 119410 twice and 558980 once. Therefore 119410 reaches k=2, with 2/3 votes. The separately evaluated reference is 558980 cents, so this is an **incorrect consensus**, short by 439570 cents. `decisions-vote-td2.csv`, C10, records the same value, voters, reference and false-consensus verdict. The 20B model is not a member of this panel, even though its C10 trace is correct.

`reference-td1.csv`, C10, supplies the reference SQL and 558980. Executing that SQL against `data/boutique.sqlite` returns 558980. It computes completed age at each order date by subtracting one when the order's month-day precedes the birthday, then sums quantity times price for age 25. `delta_c10.py` identifies 439570 cents in orders where the year difference is 26 but completed age is 25, matching the difference above. Reproduce from the root with `python delta_c10.py` and `python atelier-vote.py --traces traces-td1.csv --case C10`; the latter also exercises the existing vote implementation, independently of the manual count above.

## Preliminary cost checks

`td3/compute_costs.py` uses `(input tokens × input USD/M + output tokens × output USD/M) / 1000000`, counts completion tokens once, and separates the paid-route equivalent from actual spend. I summed the attempt-level entries in `td3/cost-evidence.csv` and checked them against `td3/configuration-comparison-en.csv` and the model rates in `td3/day-prices.csv`:

| Configuration | Attempts; priced / usage | Known equivalent subtotal, USD excl. tax | Full equivalent |
|---|---:|---:|---:|
| GPT-OSS-20B alone | 20; 20/20 | 0.00424838 | 0.00424838 |
| GPT-OSS-120B alone | 20; 20/20 | 0.00769697 | 0.00769697 |
| Day model alone | 20; 0/20 | 0 | N/A |
| TD2 2-of-3 | 60; 40/60 | 0.02881937 | N/A |
| Day 2-of-3 | 60; 40/60 | 0.01194535 | N/A |
| TD2 routing | 20; 10/20 | 0.00328110 | N/A |

For example, the full 20B equivalent is `(12814 × 0.17 + 5750 × 0.36) / 1000000 = 0.00424838`; the 120B equivalent is `(12814 × 0.33 + 4885 × 0.71) / 1000000 = 0.00769697`. For the TD2 panel, Qwen adds `(12598 × 0.80 + 2761 × 4.00) / 1000000 = 0.02112240`; adding 120B yields 0.02881937. Cohere has no documented exact-model paid rate, so this is only a subtotal. The day panel subtotal is 0.00769697 + 0.00424838 = 0.01194535; its replayed day model has no documented exact-model paid route. For routing, 120B contributes 0.00177428 and 20B 0.00150682; the ten Cohere calls remain unpriced. A zero subtotal for the day model means no attempts were priced, not that its paid equivalent is zero. Per-question full equivalents are 0.000212419 and 0.0003848485 USD for the two complete single-model configurations; other full equivalents and per-question equivalents remain N/A.

The routing result depends on the scenario and family assignments in `td3/compute_costs.py` and its calls to `atelier-routage.py`; its selected calls are recorded in `td3/routing-decisions.csv`. Replay usage is historical, not a new experiment. The review checks arithmetic and recorded assumptions; it does not independently verify external prices, completeness of the trace collection, or Pair B's outcomes.

## Actual spending evidence and remaining work

No dated Groq account billing record, invoice, or account-specific confirmation of the plan used for these calls was found in the repository. `five-model-summary-en.csv` and `consigne-etudiante-en.md` describe the Free-plan protocol; `methode-cout-en.md`, step 2, explicitly labels its verified account example fictional. Neither establishes actual spending for this batch. The Groq-containing configurations therefore correctly retain N/A actual spend. OpenRouter native zero and replay evidence are identified separately in the table; replay indicates no new consumption, not independent Groq billing proof. The optional `td3/free-plan-evidence.csv` is absent. If supplied later, its date, source and model-specific account evidence must actually establish the applicable charges before a zero is used: the script accepts nonempty fields without validating that inference.

Final cross-review remains pending Pair B's completed TD3 outcomes and independent verification of its voting and assumptions, including the routing scenario. Do not treat this preliminary check as approval of work not yet available. The blank-template header mentioned in `td3/README.md` also remains unverified.
