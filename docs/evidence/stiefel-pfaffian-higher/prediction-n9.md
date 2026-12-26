# Prediction for the plane factorization at n = 9

Written  2026-12-26T19:54:53.850Z, before any run.
Inputs: the plane of components.py (fixed vectors), primes 500000041 (CPU) and 1000000009 (GPU, separate implementation).
Baseline: n = 6, 7, 8 gave g irreducible of degree 2^(n-2) - 4, D | h, D not dividing g, both characters of -D.
Prediction: degree f = degree h = 126, g irreducible of degree 124 on the plane, D | h, D does not divide g, both characters occur, symmetry holds and its control differs.
Counts against it: a factorization of g at both primes. A factorization at one prime alone is a bad prime and decides nothing.

## Outcome

Run of prime 500000041: 2026-12-26, 20:03 to 20:35 UTC, `components.run(9, 500000041)` on a rented machine with 32 virtual CPUs (AMD EPYC 7B13, Python 3.14.4, numpy 2.5.5,
python-flint 0.9.0). Every part of the prediction holds; the row is in [`components.json`](components.json), and `check_points` and `validate_row` pass on that machine.
Run of prime 1000000009 on a GPU: not run.
