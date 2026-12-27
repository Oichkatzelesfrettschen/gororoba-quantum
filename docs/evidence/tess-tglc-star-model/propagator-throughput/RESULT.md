# How far the Python of these runs is from optimized

Predictions: [PREDICTIONS.md](PREDICTIONS.md), committed at 99b229344 before the runs. Script: [throughput.py](throughput.py).

The orbit solver as an isolated kernel is far from optimized: one thread gains 7 to 12 times and a card much more. The actual runs gain little from that, because the
solver is not where their time goes:

- In the record run of ../propagator-models with one worker, a profile gives 44 percent to 1.3 million calls of `np.linalg.norm` on small arrays; 1.2 million
  of them come from one fixed-step integrator under test, which has to run as it stands. The retained universal-variable solver is a small share.
- The wide CCD 3 search already evaluates its geometry in CUDA, at 0.3 to 0.5 microseconds a track. Its record names the splitting of boxes on the host, 1.87 million processor
  seconds, as the largest term ([fused scorer](../blind-s19-ccd3-wide-fused-scorer.md)). That record is closed, and no production slab was profiled here.
- The slow Holm check was a loop around statsmodels written for an audit. The retained function takes 7 to 13 ms for the same families.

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

- Single precision on the card is about 7,000 times the NumPy function, but that function is slow for a reason that has nothing to do with the processor (next
  section). Against the best processor form it is about 90 times faster on the second machine. It is accurate to a thousandth of a pixel, against lattice steps near one pixel.
- On the first host the CPU can add 2 to 3 percent of the card's rate, less than the change between two readings.
- With the first host at a load of 44, NumPy fell to 0.9 and Numba on 6 threads to 15, while the card kept 832 and 27,777 (one exploratory reading, not retained).
- Each coordinate of a track fills four dimensions plus a mean to 0.001 pixel. That is a property of two short windows, since an offset and a slope in each give four,
  and says nothing about the four parameters. A linear map from the box coordinates to the tracks is wrong by 22 pixels, a quadratic one by 1.8 and a
  cubic one by 0.14 (0.17 as seen from the Earth); both axes together need 6 dimensions, and 9 as seen from the Earth
  ([readings](mechanism-tracks.json)). A linear map therefore does not replace the solver.
- Half precision fails because 1,011 pixels at 11 bits leave steps of half a pixel. Splitting each value over two halves was not tried.

## On a machine that others keep busy

Predictions: [PREDICTIONS-under-load.md](PREDICTIONS-under-load.md), committed at 150aba2a7. Script: [under_load.py](under_load.py). First host, load average 40 to
69 on 12 threads; tasks waited for a processor 61 to 84 percent of the time.

| Id | Measured | Verdict |
|---|---|---|
| L1 | small blocks taken in turn against equal shares: 1.27 times on 12 threads, 1.48 on 6 ([readings](under-load-numba.json)) | misses 1.3 on 12 threads |
| L2 | lean NumPy against the retained function, one thread: 3.0 times at 50 members a block, 3.9 at 250; error 2.6e-12 px ([readings](under-load-numpy.json)) | holds |
| L3 | page faults at 2,000 members: 15,593 against 28,101 | fails: 55 percent, not a tenth |
| L4 | 99th percentile lateness of the foreground task: 3.8 ms beside the batch job, 3.6 with nice 19, 3.8 in the idle-weight scope, 3.6 with no batch job ([readings](under-load-fluid.json)) | fails: the idle-weight scope gains nothing |
| L5 | the batch job keeps 8 percent of its rate in the idle-weight scope, 19 percent at nice 19 | holds |

A task of 2 ms every 16 ms stayed on time beside every form of the batch job, so this task cannot show what priority is worth; lowering it cost the job 5 to 13 times its rate. A
heavier foreground task was not tested.

**One expression held most of the time (exploratory).** Of 94 ms for a block of 250 members, the seven evaluations of `chi**3` take 58 ms; `chi * chi * chi`
takes 0.4 ms. NumPy has a fast path for a square and calls the general power function for a cube. The product can differ in the last bit.

**The compiled form with the epochs as its inner loop (exploratory).** On one thread of the second machine, Horner's rule alone takes the plain loop from 6.3 to 10.8 million
orbit epochs a second, and moving the epochs inside takes that to 46.7. The machine code of the last form holds 136 packed products and the other two hold none, so 1.7 times
comes from fewer operations and 4.3 times from the vector unit and the loop order ([readings](mechanism-arithmetic.json), [script](mechanism_checks.py)). Million orbit epochs a
second, median of 7, error 2.6e-12 px:

| Threads | First host, plain | First host, vector | Second machine, plain | Second machine, vector |
|---|---|---|---|---|
| 1 | 2.4, 2.7 | 28, 13 | 6.9, 6.8, 6.7 | 54, 52, 52 |
| 6 | 11, 11 | 39, 50 | 38, 38, 38 | 239, 227, 236 |
| 12 | 10, 17 | 39, 49 | 70, 71, 70 | 314, 314, 322 |
| 16 | - | - | 84, 85, 86 | 359, 349, 344 |

Readings: [first](under-load-compiled-first.json), [second](under-load-compiled.json), [second machine, third run](under-load-compiled-second-machine.json); the other two runs of the
second machine are not retained. The vector form on 16 threads reaches 0.42 to 0.44 of the double-precision rate of the card there. T3 and T5 therefore speak
of the plain Numba loop: against the vector form the card in double precision leads by about 2.3 times, and a combined run could gain up to about 40 percent (not run).

## Limits

- The 12-thread rows of the first host used more than the half of it that its owner allots to batch work.
- The production scorer blind_s19_ccd3_cross_score.py already runs on a card with its own interpolated tracks. It was not timed here, so no speed-up of it is claimed.
- The solver rates leave out the pixel map, the reading of images and the copy back from the card.
- Ray-tracing cores were not run: OptiX has no Python binding in this environment, and the solver holds no ray intersection.
- Numba and CuPy stand outside the pinned test environment of the repository, so no gate or replay may depend on them.
