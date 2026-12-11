# Analysis — Pair C

## 1. Tipping point

The tipping point is the value at which two configurations have the same total cost per question.

It helps determine when one configuration becomes more cost-effective than another, depending on the cost of an incorrect answer.

### 1.1 Total cost formula

For each configuration, we define:

- `c`: API-equivalent call cost per question (USD).
- `e`: number of incorrect answers out of 20.
- `a`: number of abstentions out of 20.
- `E`: cost of one incorrect answer (USD).
- `A`: cost of one abstention (USD).

The total cost per question is:

\[
CT = c + \frac{e}{20}E + \frac{a}{20}A
\]

This formula includes the cost of calls, incorrect answers and abstentions.

### 1.2 Calculating the tipping point

We compare two configurations, A and B.

The tipping point is obtained by setting their total costs equal:

\[
c_A+\frac{e_A}{20}E^*+\frac{a_A}{20}A
=
c_B+\frac{e_B}{20}E^*+\frac{a_B}{20}A
\]

Solving for the cost of an incorrect answer gives:

\[
E^* =
\frac{20(c_B-c_A)+(a_B-a_A)A}{e_A-e_B}
\]

Where:

- \(E^*\) is the tipping point.
- Below this value, one configuration may be cheaper.
- Above this value, the other configuration may become cheaper.

Pair A's cost review supplies the API-equivalent call costs; Pair B's outcome table supplies the correct, incorrect and abstention counts. Combining those results with Pair B's assumed error cost of 200 USD and abstention cost of 2 USD gives:

| Configuration | Pair A call cost per question (USD) | Pair B outcomes (correct / incorrect / abstentions) | Total per question (USD) |
|---|---:|---:|---:|
| `gpt-oss-20b` alone | 0.000212419 | 18 / 2 / 0 | 20.000212419 |
| `gpt-oss-120b` alone | 0.0003848485 | 19 / 1 / 0 | 10.0003848485 |
| Fully priced 2-of-3 quorum (configuration 7) | 0.0016533875 | 19 / 0 / 1 | 0.1016533875 |

For the tipping point, we compare configuration 7 (A) with `gpt-oss-120b` alone (B), the lowest-cost single-model alternative:

- Configuration 7: \(c_A=0.0016533875\), \(e_A=0\), \(a_A=1\).
- Configuration 2: \(c_B=0.0003848485\), \(e_B=1\), \(a_B=0\).
- Abstention cost: \(A=2\) USD.

\[
E^* =
\frac{20(0.0003848485-0.0016533875)+(0-1)\times2}{0-1}
=2.02537078\text{ USD}
\]

Below approximately 2.03 USD per incorrect answer, configuration 2 has the lower total cost. Above that value, configuration 7 has the lower total cost, assuming the abstention cost remains 2 USD. With the decision table's error cost of 200 USD, configuration 7's observed total is 0.101653 USD per question, compared with 10.000385 USD for configuration 2.

If both configurations have the same number of incorrect answers, changing the error cost cannot change their ranking. In that case, another variable, such as call cost or abstention cost, must be studied.

## 2. Uncertainty — Wilson 95% confidence interval

An observed error frequency on twenty questions does not necessarily represent the true error rate.

The Wilson confidence interval is used to quantify this uncertainty.

### 2.1 Day model results

The day-model traces contain:

- Correct answers: 18 out of 20.
- Incorrect answers: 2 out of 20.
- Abstentions: 0 out of 20.

The observed error rate is:

\[
p = \frac{2}{20}=0.10=10\%
\]

Using the Wilson method with a 95% confidence level:

- Number of questions: \(n=20\).
- Number of errors: \(x=2\).
- \(z=1.96\).

The formulas are:

\[
centre=\frac{p+z^2/(2n)}{1+z^2/n}
\]

\[
halfwidth=
\frac{z\sqrt{p(1-p)/n+z^2/(4n^2)}}{1+z^2/n}
\]

\[
CI=[centre-halfwidth,\ centre+halfwidth]
\]

The resulting 95% confidence interval is approximately:

\[
[2.8\%,30.1\%]
\]

This means that the observed 10% error rate is uncertain because the sample contains only twenty questions.

### 2.2 Impact on the decision

The upper bound of the Wilson interval is approximately 30.1%.

To test whether a recommendation remains valid under uncertainty, the error contribution to the cost per question can be recalculated using this upper bound:

\[
ErrorCostPerQuestion=0.301\times E
\]

The recommendation must then be checked again using the actual call cost and abstention cost of the selected configuration.

Pair B's selected configuration is the fully priced 2-of-3 quorum (configuration 7): 19 correct answers, 0 incorrect answers and 1 abstention out of 20. Its observed error rate is 0%. Its Wilson 95% confidence interval is approximately:

\[
[0\%,16.11\%]
\]

Using the upper bound as a conservative scenario, with the bound rounded to 16.1%, the error contribution is \(0.161\times E\). At the assumed error cost of 200 USD, that is 32.20 USD per question. Adding the observed abstention cost (1 out of 20, or 0.10 USD per question) and call cost (0.001653 USD per question) gives 32.30 USD per question.

This exceeds the 10.00 USD observed for configuration 2, but that compares an upper bound with an observed value. At its own upper bound (1 wrong answer out of 20: 23.6%), configuration 2 costs \(0.236\times200+0.000385=47.20\) USD per question. The recommendation therefore holds when both configurations are read at their upper bounds. The two intervals overlap: twenty questions do not prove that the quorum is better in general. These figures are recomputed by `python td3/slide3_figures.py`.

## 3. Limitations

This experiment has several limitations.

### 3.1 Small sample size

The experiment contains only twenty questions. This is a small sample and does not establish a general error rate for a model.

### 3.2 Questions are not independent

The twenty questions are not necessarily independent and do not represent real production traffic.

### 3.3 Limited reference values

Reference values are available only on this test bench. In a real production environment, the correct answer may not always be known.

### 3.4 Replayed traces

The traces of the day model are replays, not new live API calls. Their token counters must not be interpreted as today's actual consumption.

### 3.5 No permanent model ranking

The results only describe this particular batch of twenty questions. They do not establish a permanent ranking of the models.

### 3.6 Quorum limitations

A quorum does not guarantee that the final answer is correct. Several models can agree on the same incorrect answer, resulting in a wrong consensus.

## 4. Conclusion

The tipping point helps identify when the additional cost of a configuration is justified by the reduction in incorrect answers.

The Wilson confidence interval shows that the observed error frequency on twenty questions is uncertain.

The final recommendation must therefore consider:

- The API-equivalent cost per question.
- The number of incorrect answers.
- The number of abstentions.
- The cost of an incorrect answer.
- The cost of an abstention.
- The uncertainty of the observed error frequency.

For the selected comparison, the tipping point is approximately 2.03 USD per incorrect answer. At the assumed error cost of 200 USD, configuration 7 has the lower observed total; it also has the lower total when both are read at their Wilson upper bounds (32.30 USD against 47.20 USD per question). The two intervals overlap, so this result remains uncertain given the sample of twenty questions.

These results should be interpreted only within the limits of the twenty-question experiment.