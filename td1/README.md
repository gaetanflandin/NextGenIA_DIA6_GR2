# TD1 ? model and SQL evaluation

[Group report](../reports/td1.md) | [Questions](questions-td1-en.md) | [References](reference-td1.csv) | [Consolidated traces](traces-td1.csv) | [Model summary](five-model-summary-en.csv) | [Data](../data/)

The historical batch contains 20 questions for each of five models. Raw states and individual model traces are retained alongside the consolidated results. `python td1/verify-data.py` verifies data offline from the project root. Notebooks use `td1/` as their working directory; `sql.ipynb` needs pandas, and `comparaison.ipynb` needs IPython. Live model calls are not required to reproduce the stored analyses.
