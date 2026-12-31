# Predictions: how far the Python of these runs is from optimized

Recorded before the benchmark runs. Known beforehand: 50 calls of statsmodels multipletests took 6.5 s on the system Python, and the
record run of ../propagator-models took 9.7 s of wall time with 3 workers.

Claim under test: the Python of these runs is already well optimized. It is refuted for a workload when a rewrite with the same
answers runs at least 3 times faster on the same host.

Host: Ryzen 5 5600X3D (6 cores, 12 threads) shared with other sessions, RTX 4070 Ti 12 GB. Each time is the median of 3 after
one warm-up; compile time stands apart. Load average is recorded.

Workloads: (H) Holm decisions for 3,000 random families of 12. (K) the universal-variable solver of blind_s19_cross_data.py over
members and 400 epochs, the inner loop of the cross-sector families. (R) the record run of ../propagator-models.

| Id | Prediction | Counts against it |
|---|---|---|
| T1 | H: one batched NumPy call is at least 100 times faster than a statsmodels call per family, with equal decisions | under 100 times, or a decision differs |
| T2 | K: Numba on 6 threads is at least 5 times faster than the NumPy function on one | under 5 times |
| T3 | K: a CUDA kernel in double precision is at least 3 times faster than Numba on 6 threads; in single precision at least 5 times faster than in double, with error at most 0.05 px | any of the three missed |
| T4 | K as a low-rank matrix product, the one form that tensor cores take: half precision misses 0.05 px | half precision within 0.05 px |
| T5 | K: CPU and card together gain at most 15 percent over the card alone | more than 15 percent |
| T6 | R: 6 workers are at most 1.5 times faster than 3 | more than 1.5 times |

Ray-tracing cores intersect rays with boxes and triangles in single precision. The solver has no such step, so OptiX is not run.

## Card alone and pair in turn

Recorded on 2026-12-30, before the run it describes. A reader of the combined run found that the card holds 95.5 to 96.6 percent of the
members on the second machine, so a processor of any speed adds at most 1/share - 1, or 3.6 to 4.7 percent. The gains of 6, 8, 23 and
24 percent exceed that. The card must have run faster in the pair than when it was timed alone, minutes earlier in the same process.

Method: after the rows of `throughput.py kepler`, the card alone and the pair run in turn, 15 times each, on the same 60,000 members, and the card's
part of the pair is timed by itself. The run is repeated with all threads of the machine in the pair. The gain is the ratio of the medians, less one.

| Id | Prediction | Counts against it |
|---|---|---|
| T7 | With 6 threads the gain in turn is at most 1/share - 1 plus one percentage point, on both machines | a larger gain |
| T8 | With all threads it keeps to the same bound, so threads beyond 6 are not the cause of the earlier 23 and 24 percent | a larger gain |
| T9 | On the second machine the card alone in turn is at least 2 percent faster than its row `cuda_double` of the same run | less than 2 percent; the excess then has another cause |
