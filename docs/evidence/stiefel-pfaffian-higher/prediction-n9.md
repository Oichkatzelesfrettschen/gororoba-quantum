# Prediction for the plane factorization at n = 9

Written  2026-12-26T19:54:53.850Z, before any run.
Inputs: the plane of components.py (fixed vectors), primes 500000041 (CPU) and 1000000009 (GPU, separate implementation).
Baseline: n = 6, 7, 8 gave g irreducible of degree 2^(n-2) - 4, D | h, D not dividing g, both characters of -D.
Prediction: degree f = degree h = 126, g irreducible of degree 124 on the plane, D | h, D does not divide g, both characters occur, symmetry holds and its control differs.
Counts against it: a factorization of g at both primes. A factorization at one prime alone is a bad prime and decides nothing.

## Outcome

Run of prime 500000041: 2026-12-26, 20:03 to 20:35 UTC, `components.run(9, 500000041)` on a rented machine with 32 virtual CPUs (AMD EPYC 7B13, Python 3.14.4, numpy 2.5.5,
python-flint 0.9.0). Every part of the prediction holds; the row is in [`components.json`](components.json), and `check_points` and `validate_row` pass on that machine.
Run of prime 1000000009: 2026-12-26, 22:57 to 23:20 UTC, on a hosted Tesla T4 (Python 3.13.16, numpy 2.1.3, python-flint 0.9.0, torch 2.11.0). Every part of the prediction holds: degree f = degree h =
126, D divides h and not g, g is irreducible of degree 124, the symmetry holds and its control differs, and -D has the character 1 at (x, y) = (1, 374334676) and -1 at (9, 436167082). The sign table, the Pfaffians and
the evaluation at -D are separate code from the first run; the plane, the interpolation and the factorization are shared with it. The program and this row are not retained here, and no check of this directory replays them.
