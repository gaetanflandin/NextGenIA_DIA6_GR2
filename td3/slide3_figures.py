#!/usr/bin/env python3
"""TD 3, Step 6: recompute and print every figure of the third slide.

Run from the root of the repository:
    python3 td3/slide3_figures.py
Costs start again from the tokens of td1/traces-td1.csv and the prices of td3/day-prices.csv.
Outcomes are read in td3/outcomes.csv, the costs of an error and of an abstention in
td3/configurations.json. Nothing is written.
"""
import csv
import json
from math import sqrt
from pathlib import Path

HERE = Path(__file__).resolve().parent
ALONE, QUORUM = "gpt-oss-120b alone", "2-of-3 quorum fully priced"


def read(path):
    with open(path, encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def wilson(wrong, n=20, z=1.96):
    p = wrong / n
    centre = (p + z * z / (2 * n)) / (1 + z * z / n)
    half = z * sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return centre - half, centre + half


config = json.loads((HERE / "configurations.json").read_text(encoding="utf-8"))
E, A = config["cost_error_usd"], config["cost_abstention_usd"]
panels = {c["name"]: c["panel"] for c in config["configurations"]}
prices = {r["model_id"]: r for r in read(HERE / "day-prices.csv")}
traces = read(HERE.parent / "td1" / "traces-td1.csv")
outcomes = {r["configuration"]: r for r in read(HERE / "outcomes.csv")}

print(f"Assumptions: error {E} USD, abstention {A} USD")
result = {}
for name in (ALONE, QUORUM):
    total = 0
    print(f"\n{name}")
    for model in panels[name]:
        rows = [r for r in traces if r["model_requested"] == model]
        tokens_in = sum(int(r["tokens_prompt"]) for r in rows)
        tokens_out = sum(int(r["tokens_completion"]) for r in rows)
        price = prices[model]
        p_in, p_out = float(price["input_usd_per_million"]), float(price["output_usd_per_million"])
        cost = (tokens_in * p_in + tokens_out * p_out) / 1e6
        total += cost
        print(f"  {model}: {len(rows)} calls, ({tokens_in} x {p_in} + {tokens_out} x {p_out}) / 1,000,000 "
              f"= {cost:.8f} USD, price of {price['price_date']}")
    wrong, missing = int(outcomes[name]["incorrect"]), int(outcomes[name]["no_answer"])
    calls = total / 20
    print(f"  calls: {total:.8f} / 20 = {calls:.6f} USD per question")
    print(f"  wrong: {wrong} of 20, no answer: {missing} of 20")
    print(f"  total cost per question: {calls + wrong / 20 * E + missing / 20 * A:.6f} USD")
    result[name] = calls, wrong, missing

(c1, w1, m1), (c2, w2, m2) = result[ALONE], result[QUORUM]
tipping = (20 * (c2 - c1) + (m2 - m1) * A) / (w1 - w2)
print(f"\nTipping point: {tipping:.2f} USD per error")
for name, (calls, wrong, missing) in result.items():
    low, high = wilson(wrong)
    high = round(high, 3)  # the slide uses the bound rounded to 0.1 %
    print(f"95 % interval, {name}: {max(low, 0):.1%} to {high:.1%}; "
          f"total cost at the upper bound: {high * E + missing / 20 * A + calls:.2f} USD per question")
