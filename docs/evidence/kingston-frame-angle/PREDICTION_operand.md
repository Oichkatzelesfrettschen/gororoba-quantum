# Prediction for the search on the jobs of 2026-11-30

Written before operand_angle.py read any counts. The jobs themselves have been read before: their label profiles repeat
between jobs at a correlation of 0.87 with an echo and no gate twirling
([sign decode](../a5-kernel-sign-decode/README.md)). The search is therefore exploratory. It is no test of the phase at
qubit 53, which none of these jobs uses.

## Reading

The rule stands in the head of [`operand_angle.py`](operand_angle.py). A placement carries one angle if, on three jobs
together, R2 on the operands left out is at least 0.3, four of five folds choose the same angle and at most one of 31
turns of the labels reaches that R2, and if the angle then gives R2 of at least 0.3 on a fourth job with another
compiled program. The jobs with twirled gates are reported and decide nothing.

## Prediction

- One or two of the eight placements carry one angle. On 2026-12-27 one of four did, on 2026-12-26 none of five.
- On a placement that carries one, R2 on the twirled jobs is below 0.1.

The first is refuted by none, or by three or more. None would mean that a repeated profile needs more than one fixed
angle of this kind, or an error that the model lacks.

## Power

power_operand.json: a planted Z phase of -0.14 rad is found in 200 of 200 draws, also with as much unexplained variance
as the phase makes. With nothing fixed the rule claims an angle in none of 200 draws at a variance of 0.01 and of 0.05.
The draws cover the choice on the three jobs, not the fourth job, and no smaller phase was drawn. The unexplained part
is drawn anew for each circuit; one that operands share is not covered.
