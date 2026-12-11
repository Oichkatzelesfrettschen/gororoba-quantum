# Basis comparisons and timing pairs

[Predictions](ordering-predictions.md) and [measurements](basis-orders.json)
use the E8-bar to VB input at p = 32009, r = 10754. At every N from 9 to
13, interred and unbounded std give identical sorted output digests under
redSB. They also match the earlier unbounded slimgb digests. On these
inputs the agreement of the bounded and unbounded reduced bases cannot
show that the bound safely discards higher-degree pairs in general.

Each entry gives wall seconds including a fresh Singular process. In each
group the bound is off, N, N, off. The host runs other jobs. Degrees 9 and
10 use a repeat after a deliberate load test ended. Two pairs per degree
do not establish a general speedup.

| N | redSB | noredSB |
|---|---|---|
| 9 | 3.017, 3.339, 2.993, 2.992 | 3.673, 3.617, 3.071, 3.032 |
| 10 | 5.526, 5.384, 4.791, 5.096 | 6.009, 5.816, 4.566, 4.847 |
| 11 | 17.515, 14.905, 14.571, 14.937 | 14.846, 14.623, 14.229, 14.567 |
| 12 | 31.061, 28.296, 21.506, 26.008 | 18.286, 18.898, 19.849, 19.182 |
| 13 | 55.350, 57.096, 52.497, 58.575 | 63.130, 53.862, 59.598, 53.132 |

With redSB the bounded call wins both pairs at 10, 11 and 12, neither at
9 and one at 13. Without reduction the bounded and unbounded digests
differ at all five degrees. Different generating lists alone do not
distinguish ideals.

For X- to N-, generator 2 contains t1*t7 and t1*t7*t9. For E8-bar to N-,
generator 3 contains t6² and t6²*t9. Equal weights for the two terms in
either polynomial force weight zero on t9. This rules out strictly
positive weights for these displayed generators in these coordinates.
The cost of a different slice or a changed generating set stays open.

Run from this directory. The gate assigns two workers to independent digest checks.
Set GOROROBA_WORKERS=1 for a serial replay. The timing pairs run serially in either case. The gate uses repository-relative paths. The control mutates retained fields. The check
recomputes std and interred, checks the reduced digests against the
earlier record, tests the N = 6 negative control, checks the terms in
the residue field and validates pair order, positive times and distinct
unreduced digests. The check does not regenerate the timing series or
the unreduced lists at N = 9 through 13. Use
a fresh output path for a full timing run including both slimgb modes
and the N = 6 negative control.

```sh
"$PYTHON" -B basis_orders.py --self-test basis-orders.json
"$PYTHON" -B basis_orders.py --check basis-orders.json
"$PYTHON" -B basis_orders.py --out "$D/new-orders.json"
```
