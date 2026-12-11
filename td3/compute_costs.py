"""TD3 Pair A: offline costs on the course day data; standard library only."""
import argparse
import csv
import importlib.util
from collections import Counter
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TD = ROOT / "td3"
NA = "N/A"
ZERO = Decimal(0)
MILLION = Decimal(1000000)
A = ("groq", "openai/gpt-oss-120b")
B = ("groq", "openai/gpt-oss-20b")
C = ("openrouter", "cohere/north-mini-code:free")
D = ("groq", "qwen/qwen3.8-27b")
DAY = ("openrouter", "inclusionai/ling-3.0-flash-sante:free")
CASES = [f"C{i:02}" for i in range(1, 21)]
FAMILIES = {
    "period": ("C01 C04 C05 C06 C07 C20", 1),
    "product_list": ("C03 C12 C13 C14", 1),
    "age_at_order": ("C10", 2),
    "combinations": ("C15 C16 C17 C18 C19", 2),
    "completed_age_at_date": ("C02 C08 C09 C11", 3),
}
FIELDS = """configuration panel threshold nature attempts access_failures known_usage_attempts
costed_attempts coverage input_tokens output_tokens api_equivalent_usd_ex_tax
known_subtotal_usd_ex_tax api_equivalent_per_question_usd_ex_tax actual_spend_usd_ex_tax
actual_spend_evidence correct incorrect abstentions price_date price_source trace_file limitations""".split()

def read(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))

def write(path, fields, rows):
    with path.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)

def number(x):
    return None if x is None or str(x).strip() in ("", NA) else Decimal(x)

def fmt(x):
    return NA if x is None else format(x, "f")

def label(key):
    return ":".join(key)

def load_router():
    spec = importlib.util.spec_from_file_location("td2_routing", ROOT / "td2" / "C-routing" / "atelier-routage.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--modified", action="store_true", help="withdraw 120B (Step 5)")
    parser.add_argument("--outcomes", action="store_true", help="independent outcome check; Pair B must validate with its own vote")
    args = parser.parse_args()
    traces = {}
    for rel in ("td1/traces-td1.csv", "td3/traces-day-model.csv"):
        for r in read(ROOT / rel):
            key = (r["provider"], r["model_requested"])
            ident = (key, r["case_id"])
            # This particular batch has one attempt per cell. Do not invent retry measurements.
            if ident in traces or r["attempts"] != "1":
                raise ValueError(f"Expected one measured attempt per cell: {r['cell_id']}")
            r["_file"] = rel
            traces[ident] = r
    prices = {(r["provider"], r["model_id"]): r for r in read(TD / "day-prices.csv")}
    references = {r["case_id"]: int(r["revenue_cents"]) for r in read(ROOT / "td1" / "reference-td1.csv")}
    assert set(references) == set(CASES)
    # Historical account/route verification only: a current-plan screenshot or
    # retrospective group confirmation alone does not verify the TD1 plan.
    proof_path = TD / "free-plan-evidence.csv"
    proofs = {}
    if proof_path.exists():
        for r in read(proof_path):
            if all(r.get(k, "").strip() for k in ("provider","model_id","date","source","evidence")):
                proofs[(r["provider"],r["model_id"])] = f"{r['source']} ({r['date']}): {r['evidence']}"
    router = load_router()
    by_case = {q: (family, difficulty) for family, (qs, difficulty) in FAMILIES.items() for q in qs.split()}
    assert set(by_case) == set(CASES)
    route = {}
    route_notes = []
    base = dict(difficulty=1, high_impact=False, can_wait=True, deadline_minutes=120, budget=0.30)
    for q in CASES:
        family, difficulty = by_case[q]
        request = dict(base, difficulty=difficulty)
        result = router.choose(request, router.RESOURCES)
        assert result["action"] == "run"
        key = tuple(result["resource"].split(":", 1))
        called = [key]
        final = key
        note = result["reason"]
        if args.modified and key == A:
            # First call is refused; all routes for the exact withdrawn model are gone.
            # Remove both Free and Developer entries, not just the first route.
            remaining = [r for r in router.RESOURCES if not r["id"].startswith(label(A))]
            fallback = router.choose(request, remaining)
            note += "; HTTP 404; " + fallback["reason"]
            if fallback["action"] == "run":
                final = tuple(fallback["resource"].split(":", 1))
                called.append(final)
            else:
                final = None
        route[q] = called
        route_notes.append(dict(case_id=q, family=family, difficulty=difficulty,
                                calls="; ".join(map(label,called)), final_model=label(final) if final else NA,
                                note=note))
    configs = [
        ("gpt-oss-20b alone", [B], None),
        ("gpt-oss-120b alone", [A], None),
        ("day model alone", [DAY], None),
        ("2-of-3 quorum of TD 2", [A,C,D], 2),
        ("2-of-3 quorum of the day", [A,B,DAY], 2),
        ("2-of-3 quorum fully priced", [A,B,D], 2),
        ("routing rule of TD 2", None, None),
    ]
    table, audit = [], []
    for name,panel,k in configs:
        selected = {q: panel if panel is not None else route[q] for q in CASES}
        keys = list(dict.fromkeys(key for q in CASES for key in selected[q]))
        attempts = failures = usage = costed = inputs = outputs = 0
        subtotal = actual = ZERO
        unknown_api = unknown_spend = missing_tokens = False
        sources, dates, evidence, tracefiles, limits = set(),set(),set(),set(),set()
        outcomes = Counter()
        for q in CASES:
            values = []
            for key in selected[q]:
                r = traces[(key,q)]
                assert r["model_returned"] == r["model_requested"]
                p = prices[key]
                dates.add(f"{label(key)}: {p['price_date']}")
                sources.add(f"{label(key)}: {p['price_source']} (td3/day-prices.csv)")
                tracefiles.add(r["_file"])
                attempts += 1
                status = r["http_status"]
                tin,tout = number(r["tokens_prompt"]),number(r["tokens_completion"])
                native = number(r["cost_native"])
                value = int(r["value"]) if r["value"] and r["verdict"] in ("correct","incorrect") else None
                refused = args.modified and key == A
                if refused:
                    status,tin,tout,native,value = "404",None,None,ZERO,None
                is_failure = status in {"401","404","429"} and tin is None and tout is None
                cost = None
                spend = None
                if is_failure:
                    failures += 1
                    cost = spend = ZERO
                    evidence.add("HTTP refusal before answer; " + ("td3/modified-case-en.md (simulated 404)" if refused else r["_file"]))
                else:
                    if tin is not None and tout is not None:
                        usage += 1
                        inputs += int(tin)
                        outputs += int(tout)
                        pi,po = number(p["input_usd_per_million"]),number(p["output_usd_per_million"])
                        if pi is not None and po is not None:
                            cost = (tin*pi + tout*po)/MILLION
                            costed += 1
                        else:
                            limits.add(f"No exact paid route: {label(key)}")
                    else:
                        missing_tokens = True
                        limits.add(f"Missing counters: {r['cell_id']}")
                    if r["nature"] == "replay":
                        # Not a new payment; record historical native zero if present, separately label replay.
                        spend = native
                        evidence.add(f"{r['_file']}: replay native cost; no new consumption today")
                    elif native is not None:
                        spend = native
                        evidence.add(f"{r['_file']}: cost_native for {label(key)}")
                    elif key in proofs:
                        spend = ZERO
                        evidence.add(proofs[key])
                    else:
                        limits.add(f"TD1 Free plan and route not verified with dated historical evidence: {label(key)}")
                        evidence.add("Group confirms TD1 Free usage (2026-12-11); historical plan/route verification pending; current-plan screenshot: td3/evidence/groq-free-plan-2026-12-11.png")
                if cost is None: unknown_api = True
                else: subtotal += cost
                if spend is None: unknown_spend = True
                else: actual += spend
                values.append(value)
                audit.append(dict(configuration=name,case_id=q,model=label(key),
                    trace_file=r["_file"],cell_id=r["cell_id"],http_status=status,
                    nature="simulation" if refused else r["nature"],input_tokens=fmt(tin),
                    output_tokens=fmt(tout),input_price=p["input_usd_per_million"],
                    output_price=p["output_usd_per_million"],price_date=p["price_date"],
                    api_equivalent_usd=fmt(cost),actual_spend_usd=fmt(spend)))
            if k:
                winners = [v for v,n in Counter(v for v in values if v is not None).items() if n>=k]
                assert len(winners)<=1
                answer = winners[0] if winners else None
            else:
                answer = values[-1]
            outcomes["abstentions" if answer is None else "correct" if answer==references[q] else "incorrect"] += 1
        nature = "real + replay" if DAY in keys and len(keys)>1 else "replay" if keys==[DAY] else "real"
        if args.modified and A in keys:
            nature += " + simulation"
            limits.add("120B withdrawn; simulated HTTP 404 per modified-case-en.md")
        if panel is None:
            limits.add("TD2 choose(): all routes initially available; internal dashboard, high_impact=False; deterministic checks not extra LLM calls")
        if DAY in keys: limits.add("Day model counters are replayed; no new usage")
        if unknown_api: limits.add("Known subtotal is partial, not full cost")
        if unknown_spend: limits.add("Actual spend unknown until dated account evidence is supplied")
        total = None if unknown_api else subtotal
        row=dict(configuration=name,panel="; ".join(map(label,keys)),threshold=f"{k}-of-{len(panel)}" if k else NA,
            nature=nature,attempts=attempts,access_failures=failures,known_usage_attempts=usage,
            costed_attempts=costed,coverage=f"{costed}/{usage}" if usage else NA,
            input_tokens=NA if missing_tokens else inputs,output_tokens=NA if missing_tokens else outputs,
            api_equivalent_usd_ex_tax=fmt(total),known_subtotal_usd_ex_tax=fmt(subtotal) if unknown_api else NA,
            api_equivalent_per_question_usd_ex_tax=fmt(total/20 if total is not None else None),
            actual_spend_usd_ex_tax=fmt(None if unknown_spend else actual),
            actual_spend_evidence="; ".join(sorted(evidence)),price_date="; ".join(sorted(dates)),
            price_source="; ".join(sorted(sources)),trace_file="; ".join(sorted(tracefiles)),
            limitations="; ".join(sorted(limits)))
        for key in ("correct","incorrect","abstentions"):
            row[key] = outcomes[key] if args.outcomes else ""
        table.append(row)
        assert sum(outcomes.values())==20
        print(f"{name}: attempts={attempts}, coverage={row['coverage']}, API={fmt(total)}, known subtotal={row['known_subtotal_usd_ex_tax']}")
    suffix = "-modified" if args.modified else ""
    target = TD / ("modified-case-table.csv" if args.modified else "configuration-comparison-en.csv")
    if target.exists() and not args.outcomes:
        # Keep Pair B's outcomes if already completed; reject mismatched configurations.
        aliases = {
            "GPT-OSS-20B alone": "gpt-oss-20b alone",
            "GPT-OSS-120B alone": "gpt-oss-120b alone",
            "Day model alone": "day model alone",
            "TD2 2-of-3": "2-of-3 quorum of TD 2",
            "Day 2-of-3": "2-of-3 quorum of the day",
            "TD2 routing": "routing rule of TD 2",
        }
        previous = {}
        for old in read(target):
            name = aliases.get(old["configuration"], old["configuration"])
            if name in previous:
                raise ValueError(f"Duplicate configuration after renaming: {name}")
            previous[name] = old
        for r in table:
            old = previous.get(r["configuration"])
            if old is not None:
                if old["panel"] != r["panel"] or old["threshold"] != r["threshold"]:
                    raise ValueError(f"Cannot preserve outcomes for changed configuration: {r['configuration']}")
                for field in ("correct", "incorrect", "abstentions"):
                    r[field] = old.get(field, "")
    write(target,FIELDS,table)
    write(TD / f"cost-evidence{suffix}.csv",list(audit[0]),audit)
    write(TD / f"routing-decisions{suffix}.csv",list(route_notes[0]),route_notes)

if __name__ == "__main__":
    main()
