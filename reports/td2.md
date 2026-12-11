# TD2 — Quorum, consensus and model routing

## 1. Introduction and objectives

TD2 studies how an orchestrator can combine or select model-generated SQL answers without assuming that a fluent or popular answer is correct. Pair A implemented strict-majority voting; Pair B investigated false consensus; Pair C designed a routing rule based on observed capabilities, availability and the impact of errors. The work reuses the historical TD1 experiment and its independent references. Voting replays and routing scenarios are offline analyses, not additional model calls.

## 2. Experimental setup and TD1 model portfolio

The [TD1 traces](../td1/traces-td1.csv) contain one real attempt for each of five models on 20 questions, for 100 attempts. All returned HTTP 200, although three generated SQL statements were invalid. Answers are revenue amounts in integer euro cents; the [reference file](../td1/reference-td1.csv) contains independently evaluated SQL and answers. The vote receives valid values, then its decision is compared with the reference. The reference does not select the winner.

| Model and provider | Correct / 20 | Incorrect values | Invalid SQL |
|---|---:|---:|---:|
| GPT-OSS-120B, Groq | 19 | 1 | 0 |
| GPT-OSS-20B, Groq | 18 | 2 | 0 |
| Cohere North Mini Code, OpenRouter | 13 | 6 | 1 |
| Qwen3.8-27B, Groq | 14 | 6 | 0 |
| Dots3 Note Preview, OpenRouter | 12 | 6 | 2 |

The questions cover periods, product lists, completed age at a reference date, age at the order, and combinations of filters. The [TD1 report](td1.md) and [model comparison](../td1/model-question-comparison-en.csv) document the batch and its limitations.

## 3. Pair A — Quorum and voting

The [voting implementation](../td2/A-quorum/vote_td2.py) counts exact agreement between executed integer values, including zero. Each provider–model pair has at most one vote; duplicate identities are rejected. An unavailable or invalid response casts no vote but remains in the panel size. The threshold must be a strict majority, and failure to reach it produces an abstention rather than a guessed answer.

The 2-of-3 panel is GPT-OSS-120B, Cohere and Qwen. The 3-of-5 panel adds GPT-OSS-20B and Dots. The [per-question replay](../td2/A-quorum/comparaison-votes.csv) gives:

| Configuration | Correct | Incorrect | Abstentions | Coverage | Accuracy among answers |
|---|---:|---:|---:|---:|---:|
| 2-of-3 | 16 | 2 | 2 | 18/20 = 90% | 16/18 = 88.9% |
| 3-of-5 | 15 | 0 | 5 | 15/20 = 75% | 15/15 = 100% |

The five-model panel avoids the two observed false consensuses but abstains three additional times. On C08, for example, 120B and Qwen agree correctly on 605,580 cents, enough for 2-of-3 but not for 3-of-5. Both panels abstain on C17 and C19. Because panel composition and threshold change together, this comparison cannot isolate the effect of the threshold alone. The 100% accuracy among five-model decisions is a batch result, not a guarantee.

Pair A also applied an inclusive 10,000 ms per-model timeout to recorded latencies. The maximum historical latency was 6,928.70 ms, so this setting preserves the recorded decisions. A simulated 5-second threshold reduces coverage from 18 to 17 answers for 2-of-3 and from 15 to 14 for 3-of-5. Multiple responses and corrections were tested synthetically; the historical traces have one attempt per model and question and do not establish real multiple-response behaviour. See the [Pair A report](../td2/A-quorum/rapport-pair-A.md) and [tests](../td2/A-quorum/test_vote_td2.py).

## 4. Pair B — Consensus and reliability

Agreement is a property of the proposals; correctness is established separately against a reference. The recorded 2-of-3 vote makes correct consensuses on, for example, C08, but accepts wrong consensuses on C09 and C10. On C09, Cohere and Qwen both return 0 against a reference of 487,980 cents; 3-of-5 abstains. The [decision table](../td2/B-consensus/decisions-vote-td2.csv) and [Pair B analysis](../td2/B-consensus/td2_PartB.md) provide the case-level evidence.

C10 asks for the revenue from orders placed when the customer was exactly 25. Its actual trace values are:

| Model | Value, cents | Comparison with reference |
|---|---:|---|
| GPT-OSS-120B | 558,980 | Correct |
| Cohere | 119,410 | Incorrect |
| Qwen | 119,410 | Incorrect |
| GPT-OSS-20B | 558,980 | Correct |
| Dots | 0 | Incorrect |

In the fixed 2-of-3 panel, Cohere and Qwen supply two votes for **119,410**, so the quorum accepts an incorrect answer. The independent reference is **558,980**. In the five-model panel, the correct and shared incorrect values have two votes each and 0 has one; none reaches three, so the vote abstains.

The correct predicate computes completed age at the order date, subtracting one from the year difference when the birthday has not yet occurred. Cohere omits eligible customers whose year difference is 26; Qwen's alternative branch uses 24 instead of 26. The [delta calculation](../td2/B-consensus/delta_c10.py) attributes the missing 439,570 cents to 59 order lines across four customers, matching 558,980 − 119,410. Different SQL can therefore produce the same error on the same data. The Pair B report also includes a constructed boundary-date demonstration and a historical C11 pilot; neither is additional evidence of a current-batch five-model vote.

## 5. Pair C — Routing strategy

The [family-rate table](../td2/C-routing/taux-familles-td2.csv) shows why a single global accuracy score is insufficient. All five models succeeded on the six period and four product-list questions. Only 120B achieved 4/4 on completed age at a date; 20B achieved 5/5 on combinations and 1/1 on age at the order. The age-at-order sample contains only one question, so its apparent 100% must not be interpreted as a reliable population estimate.

The [routing rule](../td2/C-routing/atelier-routage.py) assigns capability levels to these families. In the recorded all-available, internal-dashboard scenario it selects Cohere for the ten period/product questions, 20B for six age-at-order/combination questions and 120B for four completed-age questions. The replayed selection yields 20 correct answers on the same 20 questions, with no abstention; this is in-sample because the policy was built using those observations. The [routing decisions](../td3/routing-decisions.csv) and [TD3 outcomes](../td3/outcomes.csv) record this scenario.

The rule prefers an eligible zero-cash route, may defer to a reset within the deadline, then considers an eligible paid route within budget, and otherwise abstains. It requests read-only execution and value checks for simple internal use, date/age boundary checks for more difficult requests, and a quorum or stronger review for high-impact use. These are specified checks, not evidence that a new model call or human review occurred.

| Simulated scenario | Before adjustment | After adjustment |
|---|---|---|
| Simple, difficulty 1 | Generic `small-free` | Cohere free route, level 1 |
| Complex, difficulty 3 | Generic senior subscription | GPT-OSS-120B Free, level 3 |
| Deferrable, free quota unavailable | Defer 60 minutes | Defer 60 minutes and recheck availability |
| Urgent, free quota unavailable | Generic paid senior, $0.30 envelope | 120B Developer, $0.00075 envelope |
| Budget exhausted or unknown capability | Abstain | Abstain; no low-capability fallback |

These are synthetic availability scenarios in the [before](../td2/C-routing/sortie-routage-avant.txt) and [after](../td2/C-routing/sortie-routage-apres.txt) outputs. The $0.00075 is the router's historical 1,000-input/1,000-output token envelope, not a measured bill or the later TD3 day-price calculation. The scenarios show a change from generic resources and checks to named models, capability levels and explicit reasons; they do not measure an improvement in real-world accuracy.

## 6. Cross-review and validation

Pair A's test suite covers voting, abstention, invalid inputs, timeouts, C09/C10 and reproduction of its delivered CSV. Pair B's C10 delta independently checks the difference against the shop data. These checks support the reported historical calculations. The requested `review-1.md` and `review-2.md` files for each TD2 pair are absent from the repository; completion of those formal cross-reviews cannot be claimed. The later [TD3 Pair A review](../td3/review-A.md) independently recounts C10 but is not a substitute for missing TD2 review records.

From the repository root, the main offline checks are:

```sh
python -B -m unittest discover -s td2/A-quorum -p test_vote_td2.py -v
python td2/A-quorum/atelier-vote.py --traces td1/traces-td1.csv --case C10
python td2/B-consensus/delta_c10.py
python td2/C-routing/atelier-routage.py
```

## 7. Limitations

The sample has only 20 related questions and a single historical attempt per model and question. It does not establish current availability, independent model errors or out-of-sample accuracy. The 3-of-5 experiment changes both membership and threshold, and the router was designed on the evaluated batch. A quorum can reinforce a shared mistake, and an abstention requires a feasible manual or deterministic fallback. The timing and availability experiments are simulations, not new service measurements.

## 8. Conclusion

On this batch, 2-of-3 answered more questions but accepted two wrong consensuses; 3-of-5 avoided those errors at the cost of more abstentions. C10 demonstrates that agreement does not replace checking the underlying age predicate. Routing offers a way to match resources and checks to question difficulty, but its apparent 20/20 result needs independent evaluation before deployment.
