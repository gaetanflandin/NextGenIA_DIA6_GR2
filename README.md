# Next-Generation AI ? DIA6 GR2

The repository preserves the group's three assignments and their offline evidence. Monetary amounts are USD excluding tax; API-equivalent estimates are distinct from actual spend.

- [TD1: models, SQL and traces](td1/README.md) and [TD1 report](reports/td1.md)
- [TD2: quorum, consensus and routing](td2/README.md) and [TD2 report](reports/td2.md)
- [TD3: cost and decisions](td3/README.md) and [TD3 report](reports/td3.md)
- [TD3 cross-reviews](td3/README.md#cross-reviews), including [Pair C's cost review](td3/review-C.md)
- [Shared shop data](data/)

## Offline reproduction

Use Python 3.10+ from the repository root; the scripts below use the standard library and require no credentials or model calls:

```sh
python td1/verify-data.py
python -B -m unittest discover -s td2/A-quorum -p test_vote_td2.py -v
python td2/A-quorum/atelier-vote.py --traces td1/traces-td1.csv --case C10
python td2/C-routing/atelier-routage.py
python td3/compute_costs.py
python td3/compute_costs.py --modified
python td3/outcomes.py
python td3/outcomes.py --modified
```

The cost commands regenerate their CSV tables and evidence, preserving existing outcome columns when panel and threshold match. The outcomes command rewrites Pair B's output files, for the original case or, with `--modified`, for the modified case; save other contributions before running it. The notebook files are intended to run with `td1/` as their working directory and require their own optional notebook dependencies. The access checker and live `--run` mode can contact providers and are not part of offline reproduction.

TD2 reviews `review-1.md` and `review-2.md` for each pair were not found in the merged source and have not been fabricated. The TD3 modified-case outcomes and decision are in [td3/modified-case.md](td3/modified-case.md).

Pair C's TD3 cost review is present; its reviewer names remain placeholders.
