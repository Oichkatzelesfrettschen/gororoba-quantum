# MATH-304: the fractional-rzz witness against Protocol B

[predictions.md](predictions.md) holds P1 to P4, committed before the first run (74311f9af).
[rzz_witness_compare.py](rzz_witness_compare.py) writes [result.json](result.json) (`--out`), and `--check` rebuilds it and
compares bytes. Every number is an exact density-matrix expectation from qiskit-aer 0.18.2 with qiskit 2.6.2, run on ALIENWARE.
Nothing is sampled, so no seed enters.

| # | Prediction | Outcome |
|---|---|---|
| P1 | W reads cos(2 arctan r) and B reads (1 + eta r)^2/16 at r in {1/2, 1, 2} | held to 1e-12 (`laws`) |
| P2 | Ideal per-shot standard error of r at r = 1: W 1.0, B sqrt(6) | held: 1.0 and 2.449, a shot ratio of 6.0 |
| P3 | Depolarizing error on each entangler raises the ratio | held: 6.08, 6.21 and 6.43 at p2 = 0.002, 0.005 and 0.01 (W 1 entangler, B 3) |
| P4 | Replacing the entangler by the identity fixes <X_s> at 1 | held: the mutated circuit reads 1.0 at r = 1/2, 1 and 2 (`mutation_x_by_r`), against the unmutated 0.6, 0 and -0.6 (`laws`) |

The witness resolves r with about six times fewer shots than Protocol B at C = 2. It reads back the angle that the gate
programs and holds no multiplication operator, so it calibrates the device and does not test the algebra. This record
leaves the MATH-304 classification unchanged. The comparison models depolarizing entangler error only, and the coherent
error of a native fractional `rzz` (hardware-controls.md G6) is untested. Any hardware use needs its own case with a
cz-decomposition control.
