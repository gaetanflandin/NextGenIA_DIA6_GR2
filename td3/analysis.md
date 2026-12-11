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

The numerical tipping point will be calculated using the final configuration table and decision from pairs A and B.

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

The final uncertainty calculation must use the error count of the configuration selected by pair B. The day-model interval above is only the result for the day model alone.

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

The final numerical tipping point and the robustness check will be completed using the configuration table and decision provided by pairs A and B.

These results should be interpreted only within the limits of the twenty-question experiment.