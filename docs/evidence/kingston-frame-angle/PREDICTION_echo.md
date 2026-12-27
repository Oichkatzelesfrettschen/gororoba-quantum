# Prediction for the search on the job of 2026-12-26

Written before frame_angle_echo.py read the shots of that job. The job itself has been read before (its
label_shifts.json and placements.json exist), so the search is exploratory and no independent test of the phase at 53.

No retained ibm_kingston kernel job but that of 2026-12-27 plays a cz between qubits 53 and 39: the isa.qpy of the
collected kernel jobs were read for it. The search therefore looks for one phase on each of five other placements.

## Reading

The primary cell of a placement is the echo setting on. It carries one angle if R2 on the random frames left out is at
least 0.3, at least three of four folds choose the same angle, and R2 of the control (every random frame holds the shots
of another) is at most 0.1. Echo off is reported and decides nothing, since the model holds no phase of a wait.

## Prediction

At most one of the five placements carries one angle. Of the placements of 2026-12-27 one in four did.

It is refuted if two or more placements carry one angle. A placement that carries one names a coupler and a phase for a
later job and no more: the search picks one of 21 angles and 31 sizes.

## Power

power_echo.json: at a planted Z phase of -0.14 rad (model variance of the shifts 0.054) the reading finds it in 200 of 200
draws, with or without a further 0.036 of unexplained variance. With nothing fixed it claims an angle in 0.015 of the
draws at a variance of 0.008 and in none of 200 at 0.04 and 0.079. A smaller phase has less power and was not drawn.
