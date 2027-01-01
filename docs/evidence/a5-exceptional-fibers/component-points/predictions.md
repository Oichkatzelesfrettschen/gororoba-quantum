# Predictions for the point counts over F_13

Committed before any count over F_13 was run. [component_point_counts.py](component_point_counts.py) counts the components of the retained
Q(i) quadric ideals modulo 13, at i = 5 and i = 8.

Inputs: the six ideals `qi-g17-*`, `qi-g21-*` and `qi-g24-*` of
`../working/runs/quadric-ideals-macaulay2-w8-qi/`. Baseline: the counts over F_5 (1056, 1081, 186, 31 and 4056) and,
for the formulas of the first four rows, unretained counts over F_9 of November 2026.

| Set | Formula | Predicted over F_13 |
|---|---|---|
| Iso component, degree 23 | q^4 + 3q^3 + 2q^2 + q + 1 | 35504 |
| E8-bar component of degree 11 | q^4 + 3q^3 + 3q^2 + q + 1 | 35673 |
| E8-bar component of degree 4 | (q + 1)(q^2 + q + 1) | 2562 |
| intersection of the two E8-bar components | q^2 + q + 1 | 183 |
| W8 component of degree 20 | (q^2 + 1)^2 (q + 1), the section w = 0 of the degenerate Segre cone Z | 404600 |

What counts against a row: any other count at either root and either basepoint. Another count of the degree-20
component refutes the hypothesis that it is the section of Z, as long as the reduction modulo 13 keeps dimension 6,
degree 50 and the primes of degrees 20 and 30. The degree-30 component and its intersection with the degree-20 one
carry no prediction; their counts are exploratory.
