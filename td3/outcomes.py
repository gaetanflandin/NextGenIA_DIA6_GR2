#!/usr/bin/env python3
"""TD 3, Step 2 (pair B): outcomes and total cost per question of each configuration.

Run from the root of the repository:
    python3 td3/outcomes.py
    python3 td3/outcomes.py --modified   # Step 5: openai/gpt-oss-120b is withdrawn (HTTP 404)
Reads td1/traces-td1.csv, td1/reference-td1.csv, td1/skeleton-multi-llm-en.py (vote_k_sur_n),
td3/traces-day-model.csv, td3/day-prices.csv, td3/configurations.json and, if present,
td3/routing-rule.csv (case_id,panel,k : panel = model ids separated by "|").
Writes td3/outcomes.csv, td3/outcomes-by-question.csv and td3/decision-tables.md
(with the suffix -modified for the modified case).
"""
import argparse
import csv
import importlib.util
import json
import sys
from pathlib import Path
from types import SimpleNamespace

WITHDRAWN = "openai/gpt-oss-120b"  # td3/modified-case-en.md
CASES = [f"C{i:02d}" for i in range(1, 21)]
HERE = Path(__file__).resolve().parent


def read(path):
    with open(path, encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def load_vote(path):
    sys.path.insert(0, str(path.resolve().parent))  # the skeleton imports sandbox_sqlite
    spec = importlib.util.spec_from_file_location("student_skeleton", path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return lambda proposals, k: module.Orchestrateur.vote_k_sur_n(None, proposals, k)


def answer(attempts):
    """Value of the last attempt, or None. A failed call or invalid SQL gives no value."""
    if not attempts:
        return None
    last = attempts[-1]
    valid = last["verdict"] in {"correct", "incorrect"} and last["value"] != ""
    return int(last["value"]) if valid else None


def call_cost(row, prices):
    """('known'|'refused'|'unknown', USD or None). N/A is never replaced by 0."""
    tokens = (row["tokens_prompt"], row["tokens_completion"])
    if all(tokens):
        price = prices.get(row["model_requested"])
        usd = None if price is None else (int(tokens[0]) * price[0] + int(tokens[1]) * price[1]) / 1e6
        return "known", usd
    if row["http_status"].isdigit() and int(row["http_status"]) >= 400:
        return "refused", 0.0
    return "unknown", None


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=HERE.parent)
    parser.add_argument("--modified", action="store_true",
                        help="modified case of the day: every call to the withdrawn model is refused")
    args = parser.parse_args()
    root = args.root

    reference = {r["case_id"]: int(r["revenue_cents"]) for r in read(root / "td1" / "reference-td1.csv")}
    rows = read(root / "td1" / "traces-td1.csv") + read(HERE / "traces-day-model.csv")
    prices = {r["model_id"]: (float(r["input_usd_per_million"]), float(r["output_usd_per_million"]))
              for r in read(HERE / "day-prices.csv") if r["input_usd_per_million"] != "N/A"}
    config = json.loads((HERE / "configurations.json").read_text(encoding="utf-8"))
    vote = load_vote(root / "td1" / "skeleton-multi-llm-en.py")

    if args.modified:  # one refused call per question: no value, no token counter, HTTP 404
        for row in rows:
            if row["model_requested"] == WITHDRAWN:
                row.update(value="", verdict="error", http_status="404",
                           tokens_prompt="", tokens_completion="")

    traces = {}
    for row in sorted(rows, key=lambda r: r["date_utc"]):  # stable: last row = last attempt
        traces.setdefault((row["model_requested"], row["case_id"]), []).append(row)

    # One plan per configuration: case -> (panel, k). k = 1 means one model alone.
    plans = [(c["name"], {case: (c["panel"], c["k"]) for case in CASES}) for c in config["configurations"]]
    routing = HERE / "routing-rule.csv"
    if routing.exists():
        plans.append(("routing rule of TD 2",
                      {r["case_id"]: (r["panel"].split("|"), int(r["k"])) for r in read(routing)}))
    else:
        print("WARNING: td3/routing-rule.csv is absent, line 6 is not computed", file=sys.stderr)

    table, detail = [], []
    for name, plan in plans:
        missing_cases = [c for c in CASES if c not in plan]
        if missing_cases:
            raise SystemExit(f"{name}: no plan for {missing_cases}")
        count = {"correct": 0, "incorrect": 0, "no_answer": 0}
        wrong, abstained, calls = [], [], []
        for case in CASES:
            panel, k = plan[case]
            for model in panel:
                if (model, case) not in traces:
                    print(f"WARNING: no trace for {model} on {case}", file=sys.stderr)
            values = [answer(traces.get((m, case), [])) for m in panel]
            for model in panel:
                calls += traces.get((model, case), [])
            if len(panel) == 1:
                value = values[0]
            else:  # the vote never receives the reference
                providers = [traces[(m, case)][-1]["provider"] if (m, case) in traces else "unknown" for m in panel]
                value = vote([SimpleNamespace(provider=p, model_requested=m, value=v,
                                              verdict="executed" if v is not None else "error")
                              for p, m, v in zip(providers, panel, values)], k)["value"]
            outcome = ("no_answer" if value is None
                       else "correct" if value == reference[case] else "incorrect")
            count[outcome] += 1
            if outcome == "incorrect":
                wrong.append(case)
            if outcome == "no_answer":
                abstained.append(case)
            detail.append({"configuration": name, "case_id": case, "panel": "|".join(panel), "k": k,
                           "member_values": "|".join("none" if v is None else str(v) for v in values),
                           "value": "" if value is None else value,
                           "reference": reference[case], "outcome": outcome})
        assert sum(count.values()) == 20
        costs = [call_cost(r, prices) for r in calls]
        known = [c for c in costs if c[0] == "known"]
        costed = [c for c in known if c[1] is not None]
        subtotal = sum(c[1] for c in costed)
        complete = bool(calls) and all(c[1] is not None for c in costs)
        per_question = subtotal / 20 if complete else None
        errors = count["incorrect"] / 20 * config["cost_error_usd"]
        abstentions = count["no_answer"] / 20 * config["cost_abstention_usd"]
        table.append({"configuration": name, **count, "wrong_cases": " ".join(wrong),
                      "no_answer_cases": " ".join(abstained), "attempts": len(calls),
                      "coverage": f"{len(costed)}/{len(known)}" if known else "N/A",
                      "calls_usd_per_question": "N/A" if per_question is None else f"{per_question:.6f}",
                      "errors_usd_per_question": f"{errors:.4f}",
                      "abstentions_usd_per_question": f"{abstentions:.4f}",
                      "errors_plus_abstentions_usd": f"{errors + abstentions:.4f}",
                      "total_usd_per_question": "N/A" if per_question is None
                      else f"{per_question + errors + abstentions:.6f}"})

    suffix = "-modified" if args.modified else ""
    for filename, data in ((f"outcomes{suffix}.csv", table), (f"outcomes-by-question{suffix}.csv", detail)):
        with open(HERE / filename, "w", encoding="utf-8", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=list(data[0]))
            writer.writeheader()
            writer.writerows(data)

    lines = [f"Use case: {config['use_case']}. Cost of an error: {config['cost_error_usd']} USD. "
             f"Cost of an abstention: {config['cost_abstention_usd']} USD.", "",
             "| Configuration | Right | Wrong | No answer | Coverage | Calls USD/question | "
             "Errors USD/question | No answer USD/question | Errors + no answer | Total USD/question |",
             "|---|---|---|---|---|---:|---:|---:|---:|---:|"]
    for r in table:
        lines.append(f"| {r['configuration']} | {r['correct']} of 20 | {r['incorrect']} of 20 | "
                     f"{r['no_answer']} of 20 | {r['coverage']} | {r['calls_usd_per_question']} | "
                     f"{r['errors_usd_per_question']} | {r['abstentions_usd_per_question']} | "
                     f"{r['errors_plus_abstentions_usd']} | {r['total_usd_per_question']} |")
    text = "\n".join(lines) + "\n"
    (HERE / f"decision-tables{suffix}.md").write_text(text, encoding="utf-8")
    print(text)
    for r in table:
        print(f"{r['configuration']}: wrong [{r['wrong_cases']}], no answer [{r['no_answer_cases']}]")


if __name__ == "__main__":
    main()
