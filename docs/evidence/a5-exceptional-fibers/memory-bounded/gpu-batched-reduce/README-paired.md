# uint16 transfers, paired on one host: outcome

Scored against [PREDICTION-paired.md](PREDICTION-paired.md), committed (a29ce5cf1) before the runs. Records:
`paired/paired-N-ARM.json` and `.err` for N = 1 to 8, and `paired/order.txt` with each run's start and end (UTC). Arm B ran from a29ce5cf1, whose engine and
`modular_echelon_gpu.py` equal those of b970b0f3c, the commit the prediction names (`git diff --quiet b970b0f3c
a29ce5cf1` on both files exits 0).

| Run | Arm | reduce + rebuild (s) | rref, control (s) | products (s) | upload (B) |
|---|---|---|---|---|---|
| 1 | A | 12.9 + 2.8 = 15.7 | 18.1 | 51.9 | 10,726,251,572 |
| 2 | B | 12.3 + 2.1 = 14.4 | 18.3 | 51.6 | 5,363,125,786 |
| 3 | B | 11.9 + 2.0 = 13.9 | 18.3 | 54.2 | 5,363,125,786 |
| 4 | A | 15.3 + 3.8 = 19.1 | 27.8 | 63.1 | 10,726,251,572 |
| 5 | B | 13.4 + 3.0 = 16.4 | 26.3 | 85.3 | 5,363,125,786 |
| 6 | A | 15.5 + 4.2 = 19.7 | 26.4 | 91.9 | 10,726,251,572 |
| 7 | A | 14.9 + 3.6 = 18.5 | 27.6 | 116.8 | 10,726,251,572 |
| 8 | B | 13.1 + 3.1 = 16.2 | 26.8 | 97.3 | 5,363,125,786 |

- Q1 held: every run gives r_12 = 1644 and the per-block ranks of `tx-n12-gpu`.
- Q2 held: the upload is 10,726,251,572 B in every A run and 5,363,125,786 B in every B run.
- Q3 held: B lies below A in all four pairs (15.7 against 14.4, 19.1 against 13.9, 19.7 against 16.4, 18.5 against
  16.2).
- Q4 held: the means are 18.25 s (A) and 15.22 s (B), a difference of 3.03 s.
- Control failed: mean rref is 24.98 s (A) and 22.43 s (B), 11.4 percent apart, above the 10 percent the prediction
  set, so by its own rule the run is inconclusive.

Cause of the drift (observed on the host): another session's six-process CPU job started at 18:25:07Z, 77 s into run 4
(which ran from 18:23:50Z to 18:26:49Z), and the scheduler placed its workers on cores of the pinned set; rref rose from about 18 s to about 27 s and the
host products stage from about 52 s to 117 s. The order A B B A B A A B then put three A runs and two B runs in the
loaded stretch, which raises A's mean rref. In the three pairs whose two runs saw the same load (rref within 1 s:
runs 1-2, 5-6, 7-8) B is faster by 1.3 s, 3.3 s and 2.3 s; this is an observation, not a rescore. The next
discriminating check is the same paired design on a host with no concurrent job, with the control applied per pair as
well as to the means, recorded before it runs.
