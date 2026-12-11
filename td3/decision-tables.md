Use case: figure shown to the customer. Cost of an error: 200 USD. Cost of an abstention: 2 USD.

| Configuration | Right | Wrong | No answer | Coverage | Calls USD/question | Errors USD/question | No answer USD/question | Errors + no answer | Total USD/question |
|---|---|---|---|---|---:|---:|---:|---:|---:|
| gpt-oss-20b alone | 18 of 20 | 2 of 20 | 0 of 20 | 20/20 | 0.000212 | 20.0000 | 0.0000 | 20.0000 | 20.000212 |
| gpt-oss-120b alone | 19 of 20 | 1 of 20 | 0 of 20 | 20/20 | 0.000385 | 10.0000 | 0.0000 | 10.0000 | 10.000385 |
| day model alone | 18 of 20 | 2 of 20 | 0 of 20 | 0/20 | N/A | 20.0000 | 0.0000 | 20.0000 | N/A |
| 2-of-3 quorum of TD 2 | 16 of 20 | 2 of 20 | 2 of 20 | 40/60 | N/A | 20.0000 | 0.2000 | 20.2000 | N/A |
| 2-of-3 quorum of the day | 19 of 20 | 1 of 20 | 0 of 20 | 40/60 | N/A | 10.0000 | 0.0000 | 10.0000 | N/A |
| 2-of-3 quorum fully priced | 19 of 20 | 0 of 20 | 1 of 20 | 60/60 | 0.001653 | 0.0000 | 0.1000 | 0.1000 | 0.101653 |
| routing rule of TD 2 | 20 of 20 | 0 of 20 | 0 of 20 | 10/20 | N/A | 0.0000 | 0.0000 | 0.0000 | N/A |
