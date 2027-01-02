# Prediction: the second star fails together too

Written before [second_star.py](second_star.py) read a shot. The job is that of
[2026-12-28](../../../results/iqm/runs/2026-12-28T045422Z-garnet-loss-by-setting-garnet-settings), which plays the same trains on QB8
with QB13, QB3, QB9 and on QB16 with QB11, QB17, QB20.

**Known before.** The mean covariance over the six pairs of each star is in the `joint_errors` of the analysis of that job: on QB16
0.0043 and 0.0061 after 8 and 16 bare gates over three couplers. The covariance of center and leaf by end is in
[level 2 by end](../iqm-garnet-level2-by-end/README.md). Not read before: the covariance of two leaves of QB16, and the shots with all
four qubits wrong.

**Why it can fail.** A center in level 2 with one leaf in 0 makes the center and that leaf wrong together. It gives two leaves no common
error. The known numbers can come from center and leaf alone.

| | Claim on QB16 | Refuted by |
|---|---|---|
| P1 | In the trains over three couplers the mean covariance of two leaves lies more than 3 errors above 0 | 3 errors or less |
| P2 | There the shots with all four wrong are at least twice those of independent errors | less than twice |
| P3 | In the trains without gates (zero, rest, idle) the mean covariance of two leaves lies within 3 errors of 0 | more than 3 errors |

The error is the spread between the circuits of a group over the root of their number. Control: with the shots of each qubit shifted
in a cycle by a different amount, P1 and P2 must fail. If the control passes them, the test is void. QB8 is reported beside QB16 and
decides nothing.
