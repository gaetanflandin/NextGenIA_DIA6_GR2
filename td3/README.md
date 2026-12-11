# TD3 — Pair A: configuration costs

## Reproduce from the repository root

```powershell
python td3/compute_costs.py
```

Python standard library only. No API requests, no API key, no TensorFlow.
Inputs: `td1/traces-td1.csv`, `td1/reference-td1.csv`, `td2/C-routing/atelier-routage.py`,
`td3/traces-day-model.csv`, and `td3/day-prices.csv`.
The original four day files are kept unchanged in `td3/`.

Outputs:
- `td3/configuration-comparison-en.csv`: the six required configurations plus Pair B's fully priced quorum.
- `td3/cost-evidence.csv`: one line per selected attempt and configuration, with
  the trace cell ID, token counts, price, date and computed equivalent.
- `td3/routing-decisions.csv`: per-question decisions from the existing TD2 router.

The outcome columns belong to Pair B. They are initially blank. The default
command preserves their values if already filled for the same panel and threshold, including when migrating the earlier Pair A configuration names.
For an independent check, `python td3/compute_costs.py --outcomes` fills the
outcome columns with a simple majority of executed integer values (no reference
used in voting), compared with the reference afterward. Pair B must verify
these results with the repository's actual `vote_k_sur_n` implementation.
Do not overwrite Pair B's work without agreement.

## One call calculated by hand

Trace: `td1/traces-td1.csv`, cell `groq:openai/gpt-oss-120b:C01`,
21 October 2026, HTTP 200, one real attempt.

Question C01: revenue excluding VAT in euro cents for orders from
2026-03-01 00:00:00 (inclusive) to 2026-06-01 00:00:00 (exclusive).

- Model: `openai/gpt-oss-120b`, Groq.
- Input: 638 tokens; output: 140 tokens (58 reasoning tokens already included).
- `td3/day-prices.csv`: Groq Developer, input USD 0.33/M and output USD
  0.71/M, dated 2026-12-02, https://console.groq.com/docs/models.

API-equivalent USD excl. tax:
(638 × 0.33 + 140 × 0.71) / 1,000,000
= (210.54 + 99.40) / 1,000,000 = **0.00030994 USD**.

The native cost field is empty; it is not evidence of zero actual spend.

## Method and assumptions

- The batch has 100 real and 20 replay rows, one attempt per cell, all HTTP 200,
  with input and completion counters. No unrecorded retries are assumed.
- Completion tokens are counted once. All OpenRouter reasoning counters in this
  batch are zero or empty; Groq reasoning is already included in completion.
- All selected calls are counted, even incorrect or invalid SQL responses.
- Exact-model paid prices are taken only from the day price file, not the TD1
  price columns. A missing paid route makes the full equivalent N/A. A known
  subtotal is partial, including zero when no paid price is available.
- Coverage is costed attempts / known-usage attempts, not the answer rate.
- A complete API equivalent is divided by all 20 questions.
- Actual spend is separate from the API equivalent. OpenRouter native zero is
  recorded in its traces; replay counters and native costs describe the original
  run, not new usage. The raw missing Groq `cost_native` remains empty.
- On 11 December 2026 the user confirmed that all group members used the Groq
  Free plan during TD1. This is a retrospective group attestation of historical
  usage. `td3/evidence/groq-free-plan-2026-12-11.png` shows a Free current
  plan at $0; the screenshot itself shows neither a date nor account identity,
  and cannot establish the plan or route used on 21 October. The date comes
  from the supplied filename and context, not a visible timestamp.
- `td1/methode-cout-en.md`, steps 1 and 2, requires a dated check of the plan and
  route actually used; if the plan cannot be verified, spend is N/A. The group
  attestation and current screenshot do not document a dated historical
  account/route check. Thus historical Groq spend remains N/A, including for
  configurations containing those calls. This is an evidence limitation, not a
  claim that the group incurred charges.
- The optional `td3/free-plan-evidence.csv` has columns
  `provider,model_id,date,source,evidence`. Populate it only with documented,
  dated verification of the account and Free route actually used in TD1 for
  each model. The script accepts complete rows but cannot validate the source;
  the reviewer must verify it before running. A current screenshot or the
  retrospective attestation alone does not meet that standard. Never include
  credentials.
- Routing: `td2/C-routing/atelier-routage.py` is imported and its `choose()` function called
  on the 20 cases. Family membership comes from `td2/C-routing/taux-familles-td2.csv` and
  `td2/C-routing/rapport_routage.md`, section 3.2. Assumed scenario:
  all routes initially available, internal dashboard, high_impact=False,
  120-minute deadline, can_wait=True, USD 0.30 budget. It makes 10 Cohere,
  6 GPT-OSS-20B and 4 GPT-OSS-120B calls. Read-only and deterministic checks
  are not additional LLM calls. A higher-impact scenario may need more calls;
  agree on this assumption with Pair B before making the decision.

## Step 5 — after the first table is committed

```powershell
python td3/compute_costs.py --modified
```

Produces `td3/modified-case-table.csv`, `td3/cost-evidence-modified.csv`
and `td3/routing-decisions-modified.csv`, without changing the first table.
It models the supplied `modified-case-en.md`: one simulated HTTP 404 per
withdrawn 120B call, no counters, zero cost, no value, quorum unchanged.
Both 120B routes are removed from the fallback pool. The four level-3
routing cases then abstain. Pair B filled the outcome columns
(the independent check is available by adding `--outcomes`).
No new calls or actual consumption are implied by this simulation.

## Cross-reviews

- [Pair A reviews Pair B's original-case decision](review-A.md).
- [Pair B reviews Pair C's statistical analysis](review-B.md).
- [Pair C reviews Pair A's costs](review-C.md): the C19 120B call and
  20-call total agree with the recorded traces, prices and cost evidence.
  The review's reviewer names are still placeholders. Its reference to
  `traces-td1.csv` predates the reorganization; the file is now
  [td1/traces-td1.csv](../td1/traces-td1.csv).

The Pair C review covers the original 120B cost example. The modified-case
outcomes and decision are in [modified-case.md](modified-case.md); rebuild them
with `python td3/outcomes.py --modified`.

## Course references

- [TD3 assignment, Step 1 and Step 5](https://storage.googleapis.com/docs.g.quanticfactory.io/ESILV/next-generation-ai/latest/students/kit-td1/enonce-td3-en.html)
- [Cost method](https://storage.googleapis.com/docs.g.quanticfactory.io/ESILV/next-generation-ai/latest/students/kit-td1/methode-cout-en.html)

The CSV fields follow Step 1, including an explicit coverage column.
The separate downloadable blank template could not be opened during preparation;
check its header against the generated file if required.
