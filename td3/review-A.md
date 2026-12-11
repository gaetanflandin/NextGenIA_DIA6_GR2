# Pair A review — preliminary checks and final cross-review (11 December 2026)

## Scope and status

The preliminary checks below are followed by Pair A's completed cross-review of Pair B's original-case TD3 decision. Outcome columns in the Pair A cost tables remain reserved for Pair B; modified-case outcomes have not been validated here. No new model calls or account access were made. Prices below are the repository's recorded prices, not independently verified current quotes.

## C10: independent 2-of-3 check

`td2/A-quorum/atelier-vote.py`, `PANEL` and `proposals_for`, specifies the three members below, using the last matching real trace per member; an invalid or empty value does not vote. The C10 rows in `td1/traces-td1.csv` give:

| Panel member (provider:model) | Value, cents | Trace verdict |
|---|---:|---|
| groq:openai/gpt-oss-120b | 558980 | correct |
| openrouter:cohere/north-mini-code:free | 119410 | incorrect |
| groq:qwen/qwen3.8-27b | 119410 | incorrect |

Counting the actual values gives 119410 twice and 558980 once. Therefore 119410 reaches k=2, with 2/3 votes. The separately evaluated reference is 558980 cents, so this is an **incorrect consensus**, short by 439570 cents. `td2/B-consensus/decisions-vote-td2.csv`, C10, records the same value, voters, reference and false-consensus verdict. The 20B model is not a member of this panel, even though its C10 trace is correct.

`td1/reference-td1.csv`, C10, supplies the reference SQL and 558980. Executing that SQL against `data/boutique.sqlite` returns 558980. It computes completed age at each order date by subtracting one when the order's month-day precedes the birthday, then sums quantity times price for age 25. `td2/B-consensus/delta_c10.py` identifies 439570 cents in orders where the year difference is 26 but completed age is 25, matching the difference above. Reproduce from the root with `python td2/B-consensus/delta_c10.py` and `python td2/A-quorum/atelier-vote.py --traces td1/traces-td1.csv --case C10`; the latter also exercises the existing vote implementation, independently of the manual count above.

## Preliminary cost checks

`td3/compute_costs.py` uses `(input tokens × input USD/M + output tokens × output USD/M) / 1000000`, counts completion tokens once, and separates the paid-route equivalent from actual spend. I summed the attempt-level entries in `td3/cost-evidence.csv` and checked them against `td3/configuration-comparison-en.csv` and the model rates in `td3/day-prices.csv`:

| Configuration | Attempts; priced / usage | Known equivalent subtotal, USD excl. tax | Full equivalent |
|---|---:|---:|---:|
| gpt-oss-20b alone | 20; 20/20 | 0.00424838 | 0.00424838 |
| gpt-oss-120b alone | 20; 20/20 | 0.00769697 | 0.00769697 |
| day model alone | 20; 0/20 | 0 | N/A |
| 2-of-3 quorum of TD 2 | 60; 40/60 | 0.02881937 | N/A |
| 2-of-3 quorum of the day | 60; 40/60 | 0.01194535 | N/A |
| 2-of-3 quorum fully priced | 60; 60/60 | 0.03306775 | 0.03306775 |
| routing rule of TD 2 | 20; 10/20 | 0.00328110 | N/A |

For example, the full 20B equivalent is `(12814 × 0.17 + 5750 × 0.36) / 1000000 = 0.00424838`; the 120B equivalent is `(12814 × 0.33 + 4885 × 0.71) / 1000000 = 0.00769697`. For the TD2 panel, Qwen adds `(12598 × 0.80 + 2761 × 4.00) / 1000000 = 0.02112240`; adding 120B yields 0.02881937. Cohere has no documented exact-model paid rate, so this is only a subtotal. The day panel subtotal is 0.00769697 + 0.00424838 = 0.01194535; its replayed day model has no documented exact-model paid route. For routing, 120B contributes 0.00177428 and 20B 0.00150682; the ten Cohere calls remain unpriced. A zero subtotal for the day model means no attempts were priced, not that its paid equivalent is zero. Per-question full equivalents are 0.000212419 and 0.0003848485 USD for the two complete single-model configurations; the fully priced quorum is 0.0016533875 USD per question; other full equivalents and per-question equivalents remain N/A.

The routing result depends on the scenario and family assignments in `td3/compute_costs.py` and its calls to `td2/C-routing/atelier-routage.py`; its selected calls are recorded in `td3/routing-decisions.csv`. Replay usage is historical, not a new experiment. These preliminary checks cover arithmetic and recorded assumptions; the later cross-review independently checks Pair B's fixed-panel outcomes. External prices and trace completeness are not independently verified.

## Actual spending evidence and remaining work

No dated Groq account billing record, invoice, or account-specific confirmation of the plan used for these calls was found in the repository. `td1/five-model-summary-en.csv` and `td1/consigne-etudiante-en.md` describe the Free-plan protocol; `td1/methode-cout-en.md`, step 2, explicitly labels its verified account example fictional. Neither establishes actual spending for this batch. The Groq-containing configurations therefore correctly retain N/A actual spend. OpenRouter native zero and replay evidence are identified separately in the table; replay indicates no new consumption, not independent Groq billing proof. The optional `td3/free-plan-evidence.csv` is absent. If supplied later, its date, source and model-specific account evidence must actually establish the applicable charges before a zero is used: the script accepts nonempty fields without validating that inference.

The preliminary section above records the state before Pair B completed its work. The final cross-review follows. The blank-template header mentioned in `td3/README.md` remains unverified.


## Final cross-review of Pair B's TD3 decision

**Reviewer:** Gaëtan Flandin (Pair A).  
**Reviewed decision:** `td3/decision.md`, sections 1–3, recommends the fully priced 2-of-3 panel GPT-OSS-120B, GPT-OSS-20B and Qwen3.8-27B for a revenue figure shown to a customer, with human handling when no two values agree. `td3/configurations.json`, configuration `2-of-3 quorum fully priced`, fixes this panel and k=2, and records the assumed costs of USD 200 per error and USD 2 per abstention. These are decision assumptions, not empirically measured business losses.

### Independent calculation

Read `td1/traces-td1.csv` and `td3/traces-day-model.csv` as CSV, select each configured model and C01–C20, count equal valid numeric values independently of Pair B's vote code, then compare the winner with `td1/reference-td1.csv`. There is one recorded row per model and question in these inputs. For the recommended panel all 60 calls have usage and prices; 19 answers match, none are wrong, and C19 has no majority. In C19 the 120B, 20B and Qwen trace values are respectively 0, 1990 and 83580 cents; the reference is 1990. The independent result is therefore:

- Error rate: 0/20 = **0%**; abstention rate: 1/20 = **5%**. The remaining 19/20 = 95% are correct. These are batch frequencies, not out-of-sample guarantees.
- `td3/day-prices.csv` records the following per-million input/output USD rates, dated 2026-12-02. Token totals come directly from the 20 matching `td1/traces-td1.csv` rows per model, and are cross-checkable in `td3/cost-evidence.csv` under the separate 120B and 20B configurations and the Qwen calls in `2-of-3 quorum of TD 2`:

| Groq model | Input / output tokens | Input / output USD per million | API equivalent USD |
|---|---:|---:|---:|
| openai/gpt-oss-120b | 12814 / 4885 | 0.33 / 0.71 | (12814 × 0.33 + 4885 × 0.71) / 1000000 = 0.00769697 |
| openai/gpt-oss-20b | 12814 / 5750 | 0.17 / 0.36 | (12814 × 0.17 + 5750 × 0.36) / 1000000 = 0.00424838 |
| qwen/qwen3.8-27b | 12598 / 2761 | 0.80 / 4.00 | (12598 × 0.80 + 2761 × 4.00) / 1000000 = 0.02112240 |

- Sixty priced calls / 60 usage attempts = **60/60** coverage. Total API equivalent = 0.03306775 USD; divided by 20 questions = **0.0016533875 USD/question**, displayed as 0.001653 to six decimals.
- Decision cost per question = `0.03306775 / 20 + (0 / 20 × 200) + (1 / 20 × 2)` = **0.1016533875 USD**, displayed as **0.101653 USD**. The abstention component is 0.10 USD/question and the error component is zero.

### Comparison and judgment

`td3/outcomes.csv`, `td3/outcomes-by-question.csv` (the fully priced panel, especially C19), and `td3/decision-tables.md` report 19 correct, 0 wrong, 1 no answer, 60/60 coverage, 0.001653 calls and 0.101653 total per question. These agree with the independent calculation after rounding. Independently counting all 20 questions for each of the six fixed panels in `td3/configurations.json` also reproduced all 120 per-question member-value and outcome rows in `td3/outcomes-by-question.csv` and their aggregate counts in `td3/outcomes.csv`; this included the replayed day-model traces. This does not independently validate the router's policy or its claimed out-of-sample accuracy.

The recommendation is **validated as the lowest complete calculated decision cost among the listed configurations**, subject to its stated customer-use quorum and human-review assumption. The other fully priced alternatives cost 20.000212419 USD/question for 20B alone and 10.0003848485 for 120B alone under the same loss assumptions (`td3/configuration-comparison-en.csv`, single-model rows, plus Pair B's independently reproduced outcomes). A global minimum cannot be established against configurations whose full API cost is N/A. Pair B correctly leaves the day model, TD2 quorum, day quorum and routing totals as N/A in `decision-tables.md` and `outcomes.csv`, even when the known error/abstention component is zero. `td3/day-prices.csv` has no documented exact-model paid rate for Cohere or the day model; `td3/cost-evidence.csv` and `td3/configuration-comparison-en.csv` show their partial coverage and known subtotals. No missing price is treated as zero in the reported full total.

No numerical correction to the reviewed decision is required. The fully priced panel includes two GPT-OSS models from the same family; correlated errors and the small, reused 20-question sample limit generalization. The routing line uses its internal-dashboard scenario and is not independently assessed here as a customer-safe alternative. Current-plan evidence and retrospective confirmation do not independently establish a historical account/route check; actual spending remains separate from the API equivalents reviewed here. The recommendation is for the original case; it is not a validation of the modified withdrawal case.
