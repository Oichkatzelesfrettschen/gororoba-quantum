# Predictions: the solver on a machine that others keep busy

Recorded before the runs of under_load.py. Known beforehand: the build host has about 30 runnable tasks on 12 threads and a processor
pressure of 68 percent; at that load Numba on 12 threads was no faster than on 6; agent jobs inherit nice -4 from their terminal, while each
terminal has a control group of its own.

| Id | Prediction | Counts against it |
|---|---|---|
| L1 | Numba on 12 threads with small blocks taken in turn is at least 1.3 times faster than with one equal share for each thread | under 1.3 times |
| L2 | The NumPy solver spends most of its time in the powers and divisions of the series; one that multiplies in place by Horner's rule is at least 3 times faster on one thread, with an error of at most 1e-9 px | under 3 times, or a larger error |
| L3 | At a block of 2,000 members the in-place form makes at most a tenth of the page faults of the retained one | more than a tenth |
| L4 | While a 12-thread batch job runs, nice 19 lowers the 99th percentile lateness of a foreground task in another scope by less than 1.5 times, and an idle-weight scope lowers it by at least 1.5 times | either half missed |
| L5 | The idle-weight scope costs the batch job at least 20 percent of its rate on the busy host | under 20 percent |

The foreground task wakes every 16 ms and does about 2 ms of Python. Lateness is the time at which it finishes after its wake-up mark. The three
settings of the batch job alternate four times, and each figure is the median of the four.
