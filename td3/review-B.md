# Pair B review: the tipping point of pair C

**Reviewers:** Lisandru ZUCCARELLI and Thierno DIALLO (pair B).
**Reviewed:** `td3/analysis.md` and `td3/analyse.py`, pair C, commit `50bf576`, on 11 December 2026.
The calculations of this review were prepared with AI assistance.

## 1. What was recomputed

**The tipping point.** A is `gpt-oss-120b` alone, B is the 2-of-3 quorum `gpt-oss-120b` + `gpt-oss-20b` + `qwen3.8-27b` recommended in `td3/decision.md`. The number that moves is E, the cost of an error. An abstention costs 2 USD.

| Figure | A | B | Source |
|---|---:|---:|---|
| Total of the calls, USD | 0.00769697 | 0.03306775 | `td3/configuration-comparison-en.csv`, `api_equivalent_usd_ex_tax` |
| Calls per question, USD | 0.0003848485 | 0.0016533875 | total / 20 questions |
| Wrong answers | 1 of 20 | 0 of 20 | same file, `incorrect` |
| Questions with no answer | 0 of 20 | 1 of 20 | same file, `abstentions` |

Equal total costs, with the formula of section 1.2 of `td3/analysis.md`:

```
E = (20 x (0.0016533875 - 0.0003848485) + (1 - 0) x 2) / (1 - 0)
  = 0.02537078 + 2
  = 2.03 USD per error
```

Check: at E = 2.02537 both configurations cost 0.10165 USD per question.

**The 95 % Wilson interval.** We recomputed it for the day model (2 of 20) and for the configuration that we recommend (0 of 20), n = 20 and z = 1.96: 2.8 % to 30.1 %, and 0 % to 16.1 %. Both agree with the table of the assignment.

## 2. What was found

| # | Finding | Status |
|---|---|---|
| 1 | The formula of the tipping point (section 1.2) is right | Correct |
| 2 | The interval of the day model, 2.8 % to 30.1 %, is right | Correct |
| 3 | The tipping point has no numerical value: section 1.2 and the conclusion say that it "will be calculated" | To fix |
| 4 | The interval is the one of the day model, not of the recommended configuration. The decision uses 0 of 20 | To fix |
| 5 | The decision is not read again at the upper bound with a figure (section 2.2) | To fix |

## 3. What was fixed

Pair C added the missing figures in commit `cbe108f`, after this review: findings 3 and 4 are fixed. For finding 5, the first correction compared the quorum at its upper bound with `gpt-oss-120b` at its observed rate; section 2.2 now reads both configurations at their upper bounds. All three findings are fixed.

The values that we gave to pair C:

- **Finding 3:** the tipping point is 2.03 USD per error. Below, `gpt-oss-120b` alone is cheaper; above, the quorum is cheaper. Our use case is at 200 USD per error, so the quorum applies.
- **Finding 4:** 0 wrong of 20, interval 0 % to 16.1 %.
- **Finding 5:** at the upper bound, the quorum costs 0.161 x 200 + 0.10 + 0.001653 = 32.30 USD per question. `gpt-oss-120b` alone at its own upper bound (23.6 %) costs 47.20 USD. The recommendation holds, but the two intervals overlap: twenty questions do not prove that the quorum is better in general.

The third slide (`td3/slides.html`, `td3/slides.pdf`) already uses these values.
