# TD3 — Cost, decision and uncertainty

## 1. Introduction and objectives

TD3 compares model configurations for a revenue figure shown to a customer. The analysis combines call costs, incorrect answers and abstentions, then examines how the decision changes with the cost of an error and with statistical uncertainty. Pair A calculated costs, Pair B evaluated outcomes and recommended a configuration, and Pair C analysed the tipping point and confidence intervals. The modified case simulates withdrawal of GPT-OSS-120B.

All amounts below are USD excluding tax unless otherwise stated. The calculations use recorded prices and traces; no new model calls are implied.

## 2. Data of the day and experimental setup

The inputs comprise 100 real TD1 attempts on 20 questions and 20 **replayed**, not newly incurred, day-model attempts for `inclusionai/ling-3.0-flash-sante:free`. Each recorded cell has one attempt and HTTP 200. The [TD1 traces](../td1/traces-td1.csv), [day-model traces](../td3/traces-day-model.csv), [reference answers](../td1/reference-td1.csv), [configuration definitions](../td3/configurations.json) and [day-price file](../td3/day-prices.csv) preserve the inputs. The latter records Groq Developer rates dated 2 December 2026; no exact-model paid rate is documented for Cohere or the day model. The prices are repository evidence, not a fresh catalogue check.

The seven configurations comprise three single models, two existing 2-of-3 quorums, the TD2 router and an additional fully priced 2-of-3 quorum. The router assumes an internal dashboard, all routes initially available, a 120-minute deadline and a $0.30 budget. Its 20 historical selections are recorded in [routing decisions](../td3/routing-decisions.csv); the day-model counters are replayed whenever that model participates.

## 3. Pair A — Cost analysis

### Method and actual spending

For each attempt with input and output token counters and documented exact-model paid rates, the API-equivalent cost is

\[
C_{\mathrm{API}}=\frac{T_{\mathrm{in}}P_{\mathrm{in}}+T_{\mathrm{out}}P_{\mathrm{out}}}{1{,}000{,}000}.
\]

Completion tokens are counted once, including reasoning tokens already included in that counter. Coverage is priced attempts divided by attempts with known usage, not the percentage of correct answers. If any selected call lacks its exact paid rate, the full equivalent and its per-question value are N/A; a known subtotal covers only priced calls. The [cost script](../td3/compute_costs.py), [comparison table](../td3/configuration-comparison-en.csv) and [attempt-level evidence](../td3/cost-evidence.csv) document the calculation.

Actual spend is a separate quantity. Groq's native cost fields are missing; the group retrospectively confirmed Free usage during TD1, and the [supplied screenshot](../td3/evidence/groq-free-plan-2026-12-11.png) shows a current Free plan. The screenshot itself does not identify the account or show a date, and it cannot verify the historical route. Under the [documented method](../td1/methode-cout-en.md), the dated historical account/route check remains missing, so actual spend for configurations with those Groq calls is N/A. OpenRouter native zero and zero new consumption for replay are recorded separately. A missing native cost or paid rate is not evidence of zero.

### Original comparison

Each configuration addresses 20 questions. `N/A` in the subtotal column means that a full equivalent is available; a zero subtotal for the day model means none of its calls has a documented paid rate. Token totals are input/output counts, including replayed counters where applicable.

| Configuration and panel | Attempts | Coverage | Input / output tokens | Full API equivalent | Known partial subtotal | Full API / question |
|---|---:|---:|---:|---:|---:|---:|
| GPT-OSS-20B alone | 20 | 20/20 | 12,814 / 5,750 | 0.00424838 | N/A | 0.000212419 |
| GPT-OSS-120B alone | 20 | 20/20 | 12,814 / 4,885 | 0.00769697 | N/A | 0.0003848485 |
| Day model alone | 20 | 0/20 | 12,958 / 2,527 | N/A | 0 | N/A |
| TD2 2-of-3: 120B + Cohere + Qwen | 60 | 40/60 | 36,606 / 10,303 | N/A | 0.02881937 | N/A |
| Day 2-of-3: 120B + 20B + day model | 60 | 40/60 | 38,586 / 13,162 | N/A | 0.01194535 | N/A |
| Fully priced 2-of-3: 120B + 20B + Qwen | 60 | 60/60 | 38,226 / 13,396 | 0.03306775 | N/A | 0.0016533875 |
| TD2 routing | 20 | 10/20 | 12,004 / 4,425 | N/A | 0.00328110 | N/A |

The TD2 quorum's $0.02881937 is the sum of priced 120B and Qwen calls; it excludes unpriced Cohere calls. The fully priced quorum replaces Cohere with 20B, adding its $0.00424838 equivalent to obtain the complete $0.03306775. The partial subtotal cannot be treated as the TD2 quorum's full cost.

### Worked example

For 120B on C01, the [trace](../td1/traces-td1.csv) records 638 input and 140 completion tokens. At the recorded Groq Developer rates of $0.33 and $0.71 per million, respectively,

\[
(638\times0.33+140\times0.71)/1{,}000{,}000=0.00030994.
\]

This estimates a paid-route equivalent for that call; it does not establish what the group was charged.

## 4. Pair B — Outcomes and decision

Pair B's [per-question results](../td3/outcomes-by-question.csv) and [decision](../td3/decision.md) compare each value with the reference after voting. The assumed cost is $200 for an incorrect customer-facing figure and $2 for an abstention handled by a person. These are course assumptions, not measured business losses. With 20 questions, call equivalent per question \(c\), errors \(e\) and abstentions \(a\),

\[
C_{\mathrm{decision}}=c+\frac{e}{20}\,200+\frac{a}{20}\,2.
\]

| Configuration | Correct / wrong / abstain | Calls per question | Error + abstention cost per question | Total per question |
|---|---:|---:|---:|---:|
| 20B alone | 18 / 2 / 0 | 0.000212 | 20.00 | 20.000212 |
| 120B alone | 19 / 1 / 0 | 0.000385 | 10.00 | 10.000385 |
| Day model alone | 18 / 2 / 0 | N/A | 20.00 | N/A |
| TD2 2-of-3 | 16 / 2 / 2 | N/A | 20.20 | N/A |
| Day 2-of-3 | 19 / 1 / 0 | N/A | 10.00 | N/A |
| Fully priced 2-of-3 | 19 / 0 / 1 | 0.001653 | 0.10 | 0.101653 |
| TD2 routing | 20 / 0 / 0 | N/A | 0.00 | N/A |

Values are displayed as in [outcomes.csv](../td3/outcomes.csv), rounded to six decimals where applicable. Pair B recommends the fully priced quorum of 120B, 20B and Qwen, with human handling when no two values agree. Its precise total is $0.0016533875 + $0 + $0.10 = **$0.1016533875 per question**. On C19 the three outputs are 0, 1,990 and 83,580 cents, so it abstains; 120B alone returns the wrong value 0.

The recommendation has the lowest **complete** calculated total among the listed configurations. A global cost ranking is not available for configurations with N/A call cost. In particular, the router's zero observed error/abstention component is not a zero total; moreover, its internal-dashboard rule uses one selected model and was fitted to the same batch, whereas the customer-facing decision requires stronger checking.

## 5. Pair C — Statistical analysis

### Tipping point

The [statistical analysis](../td3/analysis.md) compares the fully priced quorum with 120B alone while holding the abstention cost at $2. Their call costs per question are $0.0016533875 and $0.0003848485; the quorum has 0 errors and 1 abstention, while 120B has 1 error and no abstention. Equating their decision costs gives

\[
E^*=2+20(0.0016533875-0.0003848485)=\mathbf{2.02537078}\text{ USD per error}.
\]

Below that value, 120B alone is cheaper under the observed frequencies; above it, the fully priced quorum is cheaper. At the assumed $200 error cost the latter has the lower observed complete total. This threshold depends on the $2 abstention cost, the recorded prices and the observed batch outcomes.

### Confidence intervals and interpretation

For the day model, 2 errors in 20 yield an observed 10% error rate and a Wilson 95% interval of approximately **2.8%–30.1%**. For the recommended quorum, 0 errors in 20 yield approximately **0%–16.1%**. These intervals use a binomial model with \(z=1.96\); the related, deliberately selected questions challenge its independence and representativeness assumptions.

Pair C applies the quorum's 16.11% upper bound as a stress scenario: at $200 per error, its error component is about $32.22 per question, and adding $0.10 abstention cost and $0.001653 calls gives about **$32.32**. This exceeds 120B's *observed* $10.000385 total. Pair B's [review](../td3/review-B.md) instead compares upper bounds for both configurations: using approximately 23.6% for 120B gives about $47.20, versus approximately $32.30 for the quorum using a rounded 16.1%. These are different scenario comparisons, not evidence that one model is definitively better. The intervals overlap, and a valid comparative uncertainty analysis would need a suitable paired, representative sample.

## 6. Modified case — Withdrawal of GPT-OSS-120B

The [modified-case specification](../td3/modified-case-en.md) assumes every 120B call is refused with HTTP 404 before an answer, has no token counter and costs zero. This is a **simulation**, not an observed provider withdrawal or a new API response. Each refusal remains an attempt and an access failure. Existing quorum members and thresholds remain unchanged. The [modified table](../td3/modified-case-table.csv) and [attempt evidence](../td3/cost-evidence-modified.csv) give:

| Configuration | Attempts / 404s | Coverage | Input / output tokens | Full API equivalent | Known partial subtotal | Full API / question |
|---|---:|---:|---:|---:|---:|---:|
| 20B alone | 20 / 0 | 20/20 | 12,814 / 5,750 | 0.00424838 | N/A | 0.000212419 |
| 120B alone | 20 / 20 | N/A | 0 / 0 | 0 | N/A | 0 |
| Day model alone | 20 / 0 | 0/20 | 12,958 / 2,527 | N/A | 0 | N/A |
| TD2 2-of-3 | 60 / 20 | 20/40 | 23,792 / 5,418 | N/A | 0.02112240 | N/A |
| Day 2-of-3 | 60 / 20 | 20/40 | 25,772 / 8,277 | N/A | 0.00424838 | N/A |
| Fully priced 2-of-3 | 60 / 20 | 40/40 | 25,412 / 8,511 | 0.02537078 | N/A | 0.001268539 |
| TD2 routing | 20 / 4 | 6/16 | 9,476 / 3,101 | N/A | 0.00150682 | N/A |

Zero token totals for 120B alone indicate no simulated consumed tokens, not measured counters on the refusals. Coverage is N/A when there are no usage attempts. The fully priced quorum's cost falls by $0.00769697, the original 120B equivalent, but the remaining 20B and Qwen must agree to reach the unchanged 2-of-3 threshold. The other quorums similarly require agreement between their two remaining members. The day and 20B single-model lines do not call 120B and remain unchanged.

For C02, C08, C09 and C11, routing first attempts 120B, removes both routes serving that model and finds no remaining difficulty-3 resource; it abstains without an extra fallback call. Its known subtotal falls by $0.00177428. See the [modified routing decisions](../td3/routing-decisions-modified.csv) and [Pair A explanation](../td3/modified-case.md).

**Updated decision (Pair B).** With the withdrawal, the fully priced quorum gives 12 right, 0 wrong and 8 abstentions, for a total of $0.801269 per question. It stays the recommended configuration: it keeps the lowest complete total, with no wrong figure shown. The withdrawal costs $0.699615 per question for our use case, because a person now answers 8 questions out of 20 instead of 1. The counts of each line, the decision and the difference are in the [modified case](../td3/modified-case.md), and the results per question in [outcomes-by-question-modified.csv](../td3/outcomes-by-question-modified.csv).

## 7. Cross-review and reproducibility

The [Pair A cross-review](../td3/review-A.md) independently recounts the recommended original quorum, confirms 19 correct, 0 wrong and 1 abstention, and reproduces its cost and decision total. Pair B's [review of Pair C](../td3/review-B.md) checks the tipping-point formula and Wilson intervals; its historical findings should be read alongside the current [analysis](../td3/analysis.md), which contains the numerical additions. The [slides](../td3/slides.html) present the group's decision and analysis.

Pair C's [review of Pair A](../td3/review-C.md) checks the original GPT-OSS-120B cost. Its C19 example uses 662 input and 417 output tokens at the recorded $0.33/$0.71 per million, giving $0.00051453; the 20-call sum is $0.00769697, or $0.0003848485 per question ($0.000385 rounded). These figures agree with the [TD1 traces](../td1/traces-td1.csv), [price file](../td3/day-prices.csv), [attempt evidence](../td3/cost-evidence.csv) and [configuration table](../td3/configuration-comparison-en.csv). The review's reviewer names remain placeholders, and its unqualified trace filename predates the repository reorganization. Its scope is the original cost calculation; it does not validate modified-case outcomes or a new decision.

From the repository root, offline reproduction is available through:

```sh
python td3/compute_costs.py
python td3/compute_costs.py --modified
python td3/outcomes.py
python td3/outcomes.py --modified
python td3/analyse.py
```

The cost script preserves existing outcome columns by default when panel and threshold match. The outcomes script rewrites Pair B's output files, for the original case or, with `--modified`, for the modified case. Save any subsequent contributions before regenerating outputs. No credentials or live requests are needed for these commands.

## 8. Limitations

The estimates use a small, reused batch and do not provide a general model ranking. Model errors can be correlated, notably because two members of the recommended panel are GPT-OSS models. Day-model results are replayed, and the 404 case is simulated. Some paid equivalents and historical Groq spending lack sufficient evidence, so their totals remain N/A. Business loss values and the availability of human handling are assumptions; the router's single-model dashboard scenario is not independently validated for customer-facing use. The TD3 blank-template header also remains unverified according to the [cost README](../td3/README.md).

## 9. Conclusion

For the original batch and assumed losses, the fully priced quorum offers the lowest complete calculated decision cost, with one abstention and no observed error. The tipping point shows how that choice depends on the loss assigned to an error, while the confidence intervals show substantial uncertainty around the observed frequencies. The 120B withdrawal reduces calculated call costs but also removes a quorum member: the recommendation stays the same, at $0.801269 per question instead of $0.101653, because abstentions rise from 1 to 8 out of 20.
