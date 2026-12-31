# How far the Python of these runs is from optimized

Predictions: [PREDICTIONS.md](PREDICTIONS.md), committed at 99b229344 before the runs. Script: [throughput.py](throughput.py).

As an isolated kernel the orbit solver is far from optimized: one thread gains about 8 times and a card much more. How much a real run gains depends on its share
of that run, and only one run was profiled:

- In the record run of ../propagator-models with one worker, a profile (not retained) gave 44 percent of the time to 1.3 million calls of `np.linalg.norm` on small
  arrays, 1.2 million of them from one fixed-step integrator under test, which has to run as it stands. The universal-variable solver was a small share.
- The closed wide CCD 3 search already evaluates its geometry in CUDA. Its record gives 1.87 million processor seconds to the splitting of boxes on the host, and 1.07 of the
  1.59 million card seconds to the geometry ([fused scorer](../blind-s19-ccd3-wide-fused-scorer.md)).
- The processor paths of blind_s19_cross_data.py, blind_s19_ccd4_seasons.py and blind_s19_ccd3_cross_score.py were not profiled.
- The slow Holm check was a loop around statsmodels written for an audit. The retained function takes milliseconds for the same families.

## Results

Two readings on a shared Ryzen 5 5600X3D and RTX 4070 Ti, at load averages of 41 and 20 on 12 threads
([first](kepler-first-reading.json), [second](kepler.json)).

**Holm decisions for 3,000 families of 12** ([holm.json](holm.json), [holm-statsmodels.json](holm-statsmodels.json))

| Form | Seconds |
|---|---|
| statsmodels multipletests, one call a family (from 60 timed) | 39 |
| retained function of et_statistics.py, in a loop | 0.0076 |
| one batched NumPy call | 0.0006 |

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
| CUDA double with Numba on all 12 threads | 660 | 949 | 2.6e-12 |

The last row was meant for 6 threads. Numba keeps its thread limit per calling thread, and the solver ran in a new one, which took every thread of the
machine; the rate of 6 threads set the split of the work. A review found it. The key `cuda_double_and_numba_6` in these two files and in those of the second machine
therefore names a run on all threads. The limit is now set and checked inside the new thread. One reading
at a load of 17 ([corrected](kepler-worker-limit.json)) gives 680 for both against 862 for the card alone, 21 percent less.

On a second machine (Ryzen 9 7945HX, RTX 4090 Laptop; [first](kepler-second-machine-first.json), [second](kepler-second-machine.json))
the card gives 815 and 817 in double and 31,217 and 29,982 in single precision, with the same errors. In four runs there the pair came out 6 to 24 percent above the card alone,
with 32 threads (23 and 24) and with 6 (6 and 8, 2026-12-30: [first](kepler-second-machine-worker-limit-first.json), [second](kepler-second-machine-worker-limit.json)).
The card holds 95.5 to 96.6 percent of the members, so a processor of any speed can add at most 3.5 to 4.7 percent. A reader found this; the readings below, taken in turn, show no such gain.

**Card alone and pair in turn**, 15 times each after the rows above, medians in milliseconds for 60,000 members

| Machine, threads of the pair | Card alone, first timing | Card alone, in turn | Pair, in turn | Gain in turn | Most the split allows |
|---|---|---|---|---|---|
| Second, 6 ([file](kepler-second-machine-in-turn.json)) | 29.4 | 24.3 | 24.0 | +1.3 percent | 3.5 |
| Second, 32 ([file](kepler-second-machine-in-turn-32-threads.json)) | 29.5 | 24.4 | 24.3 | +0.5 percent | 3.6 |
| Second, 32, split sized for 32 ([file](kepler-second-machine-split-32.json)) | 29.3 | 24.3 | 32.4 | -25 percent | 10.6 |
| First, 6, load 30 ([file](kepler-in-turn.json)) | 28.6 | 27.1 | 46.8 | -42 percent | 1.4 |
| First, 12, load 43 ([file](kepler-in-turn-12-threads.json)) | 29.0 | 26.2 | 29.8 | -12 percent | 1.7 |

On the second machine the first timing of the card alone takes 21 percent longer than a call in turn; on the first it takes 6 and 11 percent longer. That accounts for the gains of 23 and 24 percent but for 1 to 3 points. The runs with 6 and 8 percent
took 27.7 and 27.3 ms for the pair, longer than the warm card alone, so there the pair was slow as well. In these runs the rows show 22 percent again,
with 6 threads as with 32. Its double-precision rate there is 989 million orbit epochs a second once warm, not 815. The clock of the card was not read, so a clock that rises under load is a hypothesis; the order of the rows and the second
buffer on the card are others that these files do not exclude. On the first machine, under load, the card waits for the processor part.

**Tracks as a matrix product**, the form tensor cores take, with both axes in one row and a mean for each ([matrix.json](matrix.json))

| Precision | Track values a second | Largest error (px) |
|---|---|---|
| double | 3.2e+10 | 4e-4 |
| single | 1.1e+11 | 0.00042 |
| half | 1.6e+11 | 0.27 |

**Record run of ../propagator-models**, median of 3 in turn at a load of 33 ([record-run.json](record-run.json)): 111 s with 1 worker, 44 s with 3 and 34 s with 6. The
bytes are equal in all nine runs. They ran the script of commit f4bbaeed, with a grid of 1,125 orbits; the present script draws more than ten times as many orbits and was not timed.

| Id | Verdict |
|---|---|
| T1 | holds: about 63,000 times faster, equal decisions on the 60 families that were compared; the baseline is a loop that no run here uses |
| T2 | fails in the first reading (4.6 times, where 5 were predicted) and holds in the second (6.1) |
| T3 | holds: double 44 and 34 times Numba on 6 threads; single 38 and 35 times double, 0.0011 px |
| T4 | holds: half precision is off by 0.27 px |
| T5 | holds in turn on both machines: -42 percent on the first and +1.3 on the second with 6 threads. The prediction names no method, and by the rows alone the second machine fails it: +6 to +24, against -23 to +2 on the first. The readings in turn stand because the split bounds any true gain at 4.7 percent |
| T6 | holds on another workload than the one predicted: 1.29 times on the run with the 1,125-orbit grid, where the prediction named the 9.7 s run before it |
| T7 | holds: +1.3 percent on the second machine (limit 4.5) and -42 percent on the first (limit 2.4) |
| T8 | holds in the run that tests it: with the split sized for 32 threads the gain is -25 percent, the pair taking a third longer than the card alone (limit +10.6 percent, load 2.8). The runs before it sized the split by the 6-thread rate, where the bound cannot move: +0.5 percent with 32 threads, -12 percent with the first machine's 12 |
| T9 | holds: the card alone is 21 percent faster in turn, where 2 were asked |

## What the numbers say

- Single precision on the card is about 7,000 times the NumPy function, but one thread of the
  second machine alone gains 7.5 times on the plain compiled loop from arithmetic and loop order (last table). Against the best processor form it is about 90 times faster on the second machine. It is accurate to a thousandth of a pixel, against lattice steps near one pixel.
- On the first host the CPU can add 2 to 3 percent of the card's rate, less than the change between two readings.
- With the first host at a load of 44, NumPy fell to 0.9 and Numba on 6 threads to 15, while the card kept 832 and 27,777 (one exploratory reading, not retained).
- A linear map does not replace the solver. From the box coordinates it misses the tracks by 37 pixels, a quadratic one by 4.0 and a cubic one by 0.47 (39, 4.4 and 0.52 as
  seen from the Earth). From 1/distance and the three velocities the values are 22, 1.8 and 0.14 (24, 1.9 and 0.16). Both axes together fill 6 dimensions to
  0.001 pixel, 8 as seen from the Earth ([readings](mechanism-tracks.json)).
- Half precision fails because 267 pixels at 11 bits leave steps of a quarter pixel. Splitting each value over two halves was not tried. The product has so
  low a rank that it probably measures the memory of the card and not its tensor cores.

## On a machine that others keep busy

Predictions: [PREDICTIONS-under-load.md](PREDICTIONS-under-load.md), committed at 150aba2a7. Script: [under_load.py](under_load.py). First host, load average 40 to
69 on 12 threads (read by hand, not in the records); tasks waited for a processor 61 to 84 percent of the time.

| Id | Measured | Verdict |
|---|---|---|
| L1 | small blocks taken in turn against equal shares: 1.27 times on 12 threads, 1.48 on 6 ([readings](under-load-numba.json)) | misses 1.3 on 12 threads |
| L2 | lean NumPy against the retained function, one thread: 3.0 times at 50 members a block, 3.9 at 250 and 1.25 at 2,000 (2.7 in processor time); error 2.6e-12 px ([readings](under-load-numpy.json)) | mixed: fails at 2,000; its reason is wrong too, since the powers stand outside the series |
| L3 | page faults at 2,000 members: 15,593 against 28,101 | fails: 55 percent, not a tenth |
| L4 | 99th percentile lateness of the foreground task: 3.8 ms beside the batch job, 3.6 with nice 19, 3.8 in the idle-weight scope, 3.6 with no batch job ([readings](under-load-fluid.json)) | fails, and could not have held: 3.8 to 3.6 leaves no room for 1.5 times |
| L5 | the batch job keeps 8 percent of its rate in the idle-weight scope, 19 percent at nice 19 | holds |

A task of 2 ms every 16 ms stayed on time beside every form of the batch job, so this task cannot show what priority is worth; lowering it cost the job 5 to 13 times its rate. A
heavier foreground task was not tested.

**Where the solver spends its time (exploratory).** On one thread, processor time for a block of 250 members ([first host](mechanism-cube-first-host.json),
[second machine](mechanism-cube.json), [script](mechanism_checks.py)):

| Form | First host (ms) | Second machine (ms) |
|---|---|---|
| retained NumPy | 34.2 | 18.8 |
| the same with `chi**3` as `chi * chi * chi` | 23.7 | 17.3 |

The product saves 31 percent on the first host and 8 percent on the second, whose NumPy build uses wider vectors. The result moves by 1e-12 px.

**What the compiled forms gain (exploratory).** Million orbit epochs a second on one thread of the second machine ([readings](mechanism-arithmetic.json)):

| Form | Rate | Packed products in the machine code |
|---|---|---|
| plain Numba loop | 7.4 | 0 |
| its divisions in the series as products with constants | 13.0 | 0 |
| Horner's rule, same loop order | 12.1 | 0 |
| Horner's rule, epochs innermost | 55.4 | 136 |

Removing divisions gives 1.8 times; Horner's rule costs 7 percent of that. The vector unit with the loop order gives 4.6 times the Horner row and 4.25 times the
constants row, 7.5 times the plain loop in all. By thread count, median of 7, error 2.6e-12 px:

| Threads | First host, plain | First host, vector | Second machine, plain | Second machine, vector |
|---|---|---|---|---|
| 1 | 2.4, 2.7 | 28, 13 | 6.9, 6.8, 6.7 | 54, 52, 52 |
| 6 | 11, 11 | 39, 50 | 38, 38, 38 | 239, 227, 236 |
| 12 | 10, 17 | 39, 49 | 70, 71, 70 | 314, 314, 322 |
| 16 | - | - | 84, 85, 86 | 359, 349, 344 |

Readings: [first](under-load-compiled-first.json), [second](under-load-compiled.json), [second machine, third run](under-load-compiled-second-machine.json); the other two runs of the
second machine are not retained. The vector form on 16 threads reaches 0.35 of the warm double-precision rate of the card there (344 of 989 million, the retained run). T3 and T5 therefore speak
of the plain Numba loop: against the vector form the card in double precision leads by about 2.9 times, and a combined run could gain up to about 35 percent (not run).

## Limits

- The 12-thread rows of the first host used more than the half of it that its owner allots to batch work.
- The production scorer blind_s19_ccd3_cross_score.py already runs on a card with its own interpolated tracks. It was not timed here, so no speed-up of it is claimed.
- An earlier version of this page gave the cube 61 percent, from wall time at a load of 40 or more; the processor times above replace it.
- The Numba half of the combined run was not checked for error, nor were the outputs at 1 and 12 threads. The solvers are checked against the retained function and
  not against the 40-digit solution; a reader compared the retained function with it on 12 orbits and found 2e-12 px.
- The rows time the card alone before the pair. On the second machine that first timing takes 21 percent longer, so its CUDA rows in double precision are about 17 percent low; compare the pair with the readings in turn only.
- The rates of the first machine were read under loads of 17 to 43 from other work.
- The solver rates leave out the pixel map, the reading of images and the copy back from the card.
- Ray-tracing cores were not run: OptiX has no Python binding in this environment, and the solver holds no ray intersection.
- Numba and CuPy stand outside the pinned test environment of the repository, so no gate or replay may depend on them.
