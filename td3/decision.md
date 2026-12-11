# TD 3, Step 2: outcomes and decision (pair B)

Rebuild every figure from the root of the repository: `python td3/outcomes.py`.
It writes `td3/outcomes.csv`, `td3/outcomes-by-question.csv` and `td3/decision-tables.md`.
The votes are decided by our `vote_k_sur_n` (`td1/skeleton-multi-llm-en.py`); the reference is compared afterwards.

## 1. Use case and cost of an error

**Use case: a revenue figure shown to a customer.**

| Event | Cost | Origin |
|---|---:|---|
| An error (a wrong figure is shown) | 200 USD | Assumption of Lecture 3 for this use case. In a company, the business gives it |
| An abstention (a person answers by hand) | 2 USD | Assumption of Lecture 3. In a company, the business gives it |

## 2. Total cost per question

Total = cost of the calls / 20 + (wrong / 20) x 200 + (no answer / 20) x 2. USD excl. tax, prices of the day.

| Configuration | Right | Wrong | No answer | Coverage | Calls | Errors + no answer | Total |
|---|---|---|---|---|---:|---:|---:|
| 1. `gpt-oss-20b` alone | 18 of 20 | 2 of 20 | 0 of 20 | 20/20 | 0.000212 | 20.00 | 20.000212 |
| 2. `gpt-oss-120b` alone | 19 of 20 | 1 of 20 | 0 of 20 | 20/20 | 0.000385 | 10.00 | 10.000385 |
| 3. day model alone | 18 of 20 | 2 of 20 | 0 of 20 | 0/20 | N/A | 20.00 | N/A |
| 4. 2-of-3 quorum of TD 2 | 16 of 20 | 2 of 20 | 2 of 20 | 40/60 | N/A | 20.20 | N/A |
| 5. 2-of-3 quorum of the day | 19 of 20 | 1 of 20 | 0 of 20 | 40/60 | N/A | 10.00 | N/A |
| 6. routing rule of TD 2 | 20 of 20 | 0 of 20 | 0 of 20 | 10/20 | N/A | 0.00 | N/A |
| **7. 2-of-3 quorum fully priced**: `gpt-oss-120b`, `gpt-oss-20b`, `qwen3.8-27b` | 19 of 20 | 0 of 20 | 1 of 20 | 60/60 | 0.001653 | 0.10 | **0.101653** |

N/A: at least one model called has no documented paid price (`day-prices.csv`). It is not zero.
Line 7 is our addition: every model in it has a dated price, so its total is complete.

## 3. Recommendation

**Configuration 7, the 2-of-3 quorum `gpt-oss-120b` + `gpt-oss-20b` + `qwen3.8-27b`.
Its check is the strict majority (k = 2, n = 3): without two equal values the question goes to a person.**

- It has the lowest complete total: 0.101653 USD per question, against 10.000385 for `gpt-oss-120b` alone.
- Its calls cost 0.001653 USD per question, 0.001269 more than `gpt-oss-120b` alone. They replace the one wrong answer (C19) by one abstention.
- On C19 the three members return 0, 1990 and 83580. There is no majority, so no wrong figure is shown.

**Why not the routing rule (line 6)?** Its part for errors and abstentions is lower (0.00 against 0.10), but we do not choose it:

- line 6 is the internal-dashboard scenario: each answer comes from one model, with no second model to confirm the value, which is not acceptable for a customer;
- the rule was written from these same twenty questions, so 20 of 20 is not an independent result;
- its total is N/A: only 10 of its 20 calls have a price.

**Why not the quorum of the day (line 5)?** On C19, `gpt-oss-120b` and the day model both return 0 (reference 1990): a wrong consensus, 1 of 20.

## 4. Limits

These frequencies are observations on this batch of twenty questions, not general error rates. A quorum does not prove that a value is right: on C09 and C10 the quorum of TD 2 agreed on a wrong value. Two members of line 7 (`gpt-oss-120b`, `gpt-oss-20b`) come from the same family, so their errors can be correlated.
