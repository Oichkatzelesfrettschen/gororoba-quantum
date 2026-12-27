# How far the Python of these runs is from optimized

Predictions: [PREDICTIONS.md](PREDICTIONS.md), committed at 99b229344 before the runs. Script: [throughput.py](throughput.py). The claim that the
Python is already well optimized is refuted for two of three workloads: rewrites with the same answers run far more than 3 times faster.

## Results

Two readings on a shared Ryzen 5 5600X3D and RTX 4070 Ti, at load averages of 41 and 20 on 12 threads
([first](kepler-first-reading.json), [second](kepler.json)).

**Holm decisions for 3,000 families of 12** ([holm.json](holm.json), [holm-statsmodels.json](holm-statsmodels.json))

| Form | Seconds |
|---|---|
| statsmodels multipletests, one call a family (from 60 timed) | 39 to 49 |
| retained function of et_statistics.py, in a loop | 0.007 to 0.013 |
| one batched NumPy call | 0.0006 to 0.0009 |

statsmodels 0.15.0 runs `gc.collect()` in every call (stats/multitest.py, line 246), which takes 99 percent of the time in a profile. Threads
or a card would not have helped there.

**Orbit solver**, millions of orbit epochs a second, double precision unless marked

| Form | First | Second | Largest error (px) |
|---|---|---|---|
| NumPy function of the record, 1 thread | 4.2 | 4.5 | reference |
| Numba, 1 thread | 6.2 | 6.2 | 1.5e-12 |
| Numba, 6 threads | 19.6 | 27.6 | 1.5e-12 |
| Numba, 12 threads | 34.8 | 36.4 | 1.5e-12 |
| CUDA kernel, double | 856 | 931 | 2.6e-12 |
| CUDA kernel, single | 32,210 | 32,751 | 0.0011 |
| CUDA double with Numba on 6 threads | 660 | 949 | 2.6e-12 |

On a second machine (Ryzen 9 7945HX, RTX 4090 Laptop; [first](kepler-second-machine-first.json), [second](kepler-second-machine.json))
the card gives 815 and 817 in double and 31,217 and 29,982 in single precision, with the same errors. CPU and card together give 23 and 24 percent more than the card,
above the 15 percent of T5. Six processor threads can add 4 to 5 percent, so most of that gain has another, unknown cause.

**Tracks as a matrix product**, the form tensor cores take ([matrix.json](matrix.json), second reading)

| Precision | Track values a second | Largest error (px) |
|---|---|---|
| double | 3.1e10 | 6e-6 |
| single | 1.0e11 | 0.0002 |
| half | 2.2e11 | 0.93 |

**Record run of ../propagator-models**: 28.0 s with 1 worker, 11.8 to 13.6 s with 3 and 8.0 to 9.9 s with 6. The bytes are equal for 1, 3 and 6 workers.

| Id | Verdict |
|---|---|
| T1 | holds: about 57,000 and 63,000 times faster, equal decisions |
| T2 | undecided: 4.6 times, then 6.1 times, against a line at 5 |
| T3 | holds: double 44 and 34 times Numba on 6 threads; single 38 and 35 times double, 0.0011 px |
| T4 | holds: half precision is off by 0.93 px |
| T5 | holds on the host it names (-23 and +2 percent), fails on the second machine (+23 and +24 percent) |
| T6 | undecided: 1.52 times, then 1.28 and 1.47, against a line at 1.5 |

## What the numbers say

- Single precision on the card is about 7,000 times the NumPy function and is accurate to a thousandth of a pixel, against lattice steps near one pixel.
- On the first host the CPU can add 2 to 3 percent of the card's rate, less than the change between two readings.
- With the first host at a load of 44, NumPy fell to 0.9 and Numba on 6 threads to 15, while the card kept 832 and 27,777 (one exploratory reading, not retained).
- The tracks of the CCD 4 box over two sectors fill four dimensions plus a mean, to 0.001 pixel, although they reach 1,011 pixels from it. The family has
  four parameters, so its track set is flat to that depth. A linear map can then replace the orbit solver over that box. It also gives the reason the family
  imitates the Sun's motion only in part (an inference): whatever part of a displacement lies outside those four directions stays.
- Half precision fails because 1,011 pixels at 11 bits leave steps of half a pixel. Splitting each value over two halves was not tried.

## Limits

- The production scorer blind_s19_ccd3_cross_score.py already runs on a card with its own interpolated tracks. It was not timed here, so no speed-up of it is claimed.
- The solver rates leave out the pixel map, the reading of images and the copy back from the card.
- Ray-tracing cores were not run: OptiX has no Python binding in this environment, and the solver holds no ray intersection.
- Numba and CuPy stand outside the pinned test environment of the repository, so no gate or replay may depend on them.
