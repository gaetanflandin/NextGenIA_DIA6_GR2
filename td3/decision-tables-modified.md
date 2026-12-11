Use case: figure shown to the customer. Cost of an error: 200 USD. Cost of an abstention: 2 USD.

| Configuration | Right | Wrong | No answer | Coverage | Calls USD/question | Errors USD/question | No answer USD/question | Errors + no answer | Total USD/question |
|---|---|---|---|---|---:|---:|---:|---:|---:|
| gpt-oss-20b alone | 18 of 20 | 2 of 20 | 0 of 20 | 20/20 | 0.000212 | 20.0000 | 0.0000 | 20.0000 | 20.000212 |
| gpt-oss-120b alone | 0 of 20 | 0 of 20 | 20 of 20 | N/A | 0.000000 | 0.0000 | 2.0000 | 2.0000 | 2.000000 |
| day model alone | 18 of 20 | 2 of 20 | 0 of 20 | 0/20 | N/A | 20.0000 | 0.0000 | 20.0000 | N/A |
| 2-of-3 quorum of TD 2 | 11 of 20 | 2 of 20 | 7 of 20 | 20/40 | N/A | 20.0000 | 0.7000 | 20.7000 | N/A |
| 2-of-3 quorum of the day | 16 of 20 | 0 of 20 | 4 of 20 | 20/40 | N/A | 0.0000 | 0.4000 | 0.4000 | N/A |
| 2-of-3 quorum fully priced | 12 of 20 | 0 of 20 | 8 of 20 | 40/40 | 0.001269 | 0.0000 | 0.8000 | 0.8000 | 0.801269 |
| routing rule of TD 2 | 16 of 20 | 0 of 20 | 4 of 20 | 6/16 | N/A | 0.0000 | 0.4000 | 0.4000 | N/A |
