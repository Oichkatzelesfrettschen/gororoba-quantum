# Calibration drift from the retained record medians

`result.json` is `scripts/calibration_median_drift.py --out` over the 157
run records under `results/live/` (each named with its sha256). Every record
stores, for each backend it read, the calibration identity (properties
`last_update_date`) and the medians of T1, T2, readout error and CZ error over
the qubits and couplers it admitted (`live_run.BackendSnapshot.medians`). It
replaces the kernels `calibration-drift-cpu` and `calibration-drift-ghost`,
which crashed before any analysis and plotted one point per record
(`docs/evidence/simulation-notebook-audit/README.md`).

## How the medians are read

- **One row per identity.** Several records read the same calibration, so a
  record-indexed series repeats points. The series keeps one row per
  (backend, identity), ordered by the identity's timestamp; every record of
  one identity without an operator exclusion carries the same medians (the
  script stops otherwise).
- **Operator exclusions change the population.** A record made with
  `--exclude-qubits` takes its medians over the qubits it kept, as few as 1
  of 156. Within one Kingston identity (2026-10-15T15:29:07-07:00) five such
  records give median T2 from 76 to 290 us. These records are listed per
  identity and kept out of the series.
- **A new identity need not remeasure.** Of the 41 Fez steps between
  consecutive identities, 13 change the T1 median and 4 the CZ median; the
  rest repeat the previous values.
- **The snapshot reproduces the record.** For the 8 identities with both a
  retained snapshot (`docs/evidence/calibration/history/`) and a device-wide
  record, the snapshot's T1, T2 and CZ errors over that record's admitted
  qubits and couplers give its medians to 1e-12. The snapshot stores
  assignment flips rather than the service's `readout_error`; their medians
  differ by at most 3.7e-4.

## Result

Device-wide medians, 2026-10-10 to 2026-10-14 (`series_summary`):

| Backend | Identities | T1 (us) | T2 (us) | Readout error | CZ error |
| --- | ---: | --- | --- | --- | --- |
| ibm_fez | 42 | 124.5-141.0 | 89.6-101.7 | 0.0090-0.0111 | 0.00264-0.00274 |
| ibm_kingston | 40 | 242.0-248.5 | 135.9-142.3 | 0.0081-0.0110 | 0.00190-0.00221 |
| ibm_marrakesh | 38 | 151.3-180.1 | 74.0-92.8 | 0.0119-0.0175 | 0.00269-0.00286 |

The device-wide median also moves when the quality exclusions change, so
`paired_snapshot_drift` holds the population fixed. Between consecutive
retained snapshots it takes the per-qubit (per-coupler) relative change
(b - a)/a over the qubits (couplers) the policy admits in both, 110 to 152
qubits and 87 to 160 couplers, and reports three statistics of it
(`relative_change`): the signed median, the median of the absolute change
and its 90th percentile (numpy linear interpolation). The signed median
cancels qubits that move in opposite directions, so it measures a
device-wide shift; the absolute statistics measure how far the typical
qubit and the tail move.

Over the pairs in which the quantity changed at all:

| Quantity | Pairs | largest abs(signed median) | median abs(rel) | p90 abs(rel) |
| --- | ---: | ---: | --- | --- |
| T1 | 7 | 0.078 (Fez, 55 h) | 0.149-0.248 | 0.499-0.756 |
| T2 | 7 | 0.031 (Fez, 12 h) | 0.120-0.304 | 0.472-0.756 |
| assignment error | 11 | 0.085 (Marrakesh, 11 h) | 0.190-0.451 | 0.572-2.484 |
| CZ error | 8 | 0.061 (Kingston, 13 h) | 0.115-0.233 | 0.413-1.037 |

The signed median of T1 moves by at most 7.8 percent between snapshots,
while the typical qubit's T1 moves by 15 to 25 percent and one qubit in ten
by 50 to 76 percent or more. On the Fez pair over 55 hours (2026-10-13 13:41 to
2026-10-15 20:31), T1 has signed median 0.078, median absolute change 0.224
and 90th percentile 0.735; on the Kingston pair over 12.6 hours
(2026-10-15 20:35 to 2026-10-16 09:09), T2 has -0.023, 0.141 and 0.472.

A pair whose quantity was not remeasured carries zero in all three
statistics, since a properties update repeats the earlier value. Pairs less
than an hour apart (Kingston 18:47 to 19:15 and 19:47 to 20:25) changed none
of the four.

## Later snapshots: the typical change grows little with time

[PREDICTION-later-snapshots.md](PREDICTION-later-snapshots.md) was committed before [`later_snapshots.py`](later_snapshots.py) compared the
41 pairs to 2026-12-31 that hold a snapshot not read above. All three predictions hold ([`later-snapshots.json`](later-snapshots.json)).

| Quantity | Pairs that changed | abs(signed median), largest | median abs(rel) | Typical change at least twice the common one |
| --- | ---: | ---: | --- | ---: |
| T1 | 22 | 0.060 | 0.170-0.235 | 22 of 22 |
| T2 | 22 | 0.123 | 0.149-0.299 | 20 of 22 |
| assignment error | 32 | 0.273 | 0.155-0.667 | 30 of 32 |
| CZ error | 22 | 0.101 | 0.114-0.250 | 20 of 22 |

None of the three predictions tests time. Read afterwards, over any two snapshots of ibm_kingston with the qubit admitted in both
([`history-or-latest.json`](history-or-latest.json), `after_the_verdicts`), the median change of a log value is:

| Days between | T1 | T2 |
| --- | ---: | ---: |
| under 1 | 0.205 | 0.168 |
| 1 to 7 | 0.213 | 0.162 |
| 7 to 45 | 0.208 | 0.193 |
| over 45 | 0.222 | 0.215 |

A level that never moves would give equal rows, and each qubit an even chance to change more over the longer span. Three pairs of
spans were tried (past 45 days against within 7, past 30 against 7, past 45 against 3). T2 drifts at each: 108, 106 and 103 of 149
qubits change more over the longer one. T1 is not decided: 83, 90 and 92 of 149. The qubits share the snapshots, so the counts are
not independent draws.

## The history of a qubit predicts its next T1 better than its latest value

[PREDICTION-history-or-latest.md](PREDICTION-history-or-latest.md) was committed before [`history_or_latest.py`](history_or_latest.py)
ran. Error is the median size of the log ratio of a new value to the predicted one, for qubits with at least four earlier values.

| ibm_kingston | Latest value | Median of all earlier ones | Ratio | Snapshots at which the history is better |
| --- | ---: | ---: | ---: | ---: |
| T1 | 0.209 | 0.164 | **0.78** | 17 of 17 |
| T2 | 0.178 | 0.145 | 0.82 | 14 of 17 |
| T1, control: a walk made from the same values | 0.165 | 0.281 | 1.70 | 0 of 17 |

- **The published T1 of a qubit is mostly a draw about a level of its own.** A pure redraw gives a ratio between 0.84, with four earlier
  values, and 0.71, with many. A walk gives one above 1.
- **The level of T2 moves slowly.** The median of its last eight values does better than that of all, 0.144 against 0.150. For T1 the
  two are close, 0.162 against 0.164. Read after the verdicts, where eight earlier values exist.
- The choice of qubits does not make the result: with every qubit scored, admitted or not, the history of T1 is better at 17 of 17
  snapshots too, with a ratio of 0.79, and that of T2 at 12 of 17, with 0.86.
- The control sums the values about their mean, which uses later values. Summed about the mean of the first four, the walk
  gives 2.75 for T1 and 3.19 for T2, and the history still loses at every snapshot.
- **A choice of qubits for T1 gains from the median of the retained snapshots.** The latest calibration still decides what only it
  knows: a faulty qubit, a gate taken out, a readout set anew.
- It gives a reason for a result on record: a later calibration fits an old run better than that of its own time on 10 of 14 runs
  ([ghost runs](../ghost_runs/README.md)). If both are draws, neither is nearer to the run by its date. That link is an inference.
- ibm_fez, with two snapshots to score, gives 0.91 and 0.88.
- That T1 scatters in time about a stable mean is known: [Carroll et al. 2022](https://doi.org/10.1038/s41534-022-00643-y) follow ten
  qubits over nine months. New here are the size of the effect in the values that a compiler reads and the comparison of the two
  predictors. The snapshots follow the days of the jobs, and the scatter of the fit behind a published value is part of the draw.

The medians and snapshots carry no qubit frequency, so this drift neither
supports nor excludes a frame detuning; the frame detunings fitted to the
atlas fringes (`docs/evidence/atlas_detuning_map/`) are a separate
observable.

Gate `core-record-check-04` (`tests/test_cli_record_checks.py`) runs `--check result.json`: it
recomputes from the 157 named records and 17 named snapshots, requires each
sha256, and requires the result byte for byte, so records and snapshots
exported later leave it unchanged. Gates `core-calibration-later-snapshots` and `core-calibration-history-or-latest` replay the two
later parts from the snapshots that `later-snapshots.json` names.
