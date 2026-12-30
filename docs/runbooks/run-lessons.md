# Lessons of the hardware and compute runs

Read this before planning, sending or reading a hardware job, or before speeding up its code.
The [checklist](run-checklist.md) turns each section into questions.
Related guides are the [run rulebook](run-rulebook.md), the [run economy rules](../notes/qpu_run_economy.md), the [hardware controls](../notes/ibm_quantum/hardware-controls.md), [vectorized fits](vectorized-fits.md) and [quantum run performance](quantum-run-performance.md).

## What a job records, and who reads it

The [field table](../evidence/ibm-recorded-fields/fields.tsv) lists all 120 fields of the raw files with the lines that name them; the rows below add record.json and
collect.json. "Unread" means that a search finds no script that uses the value. It is a search by name, not a proof.

| Field | What it tells | A script that reads it |
|---|---|---|
| raw pub `registers.*.bitstrings` | every shot, in shot order | [sign_decode.py](../evidence/a5-kernel-sign-decode/sign_decode.py) |
| raw pub `num_shots`, `num_bits` | shape of the shot array | [analyze.py](../evidence/hardware-residuals/ibm-lifetime/analyze.py) |
| raw pub `pub_name`, `pub_index` | which circuit the file holds | [common.py](../evidence/hardware-residuals/ibm/common.py) |
| raw pub `scheduler_timing.circuit_duration` | played length in dt | [inventory.py](../evidence/hardware-residuals/ibm-lifetime/inventory.py) |
| raw pub `scheduler_timing.timing` | start and length of each played instruction | [shots.py](../evidence/kingston-cz-phase/shots.py) |
| job metrics `timestamps.running` | when the job runs | [common.py](../evidence/hardware-residuals/ibm/common.py) |
| job metrics `usage.qpu_charge_time_seconds` | charged time | [adjudicate.py](../../gororoba_quantum/adjudicate.py) |
| job metrics `usage.details` | itemized usage | unread |
| job metrics `qiskit_version` | software of the service | unread |
| options `twirling.enable_gates` | whether gates are twirled | [sign_decode.py](../evidence/a5-kernel-sign-decode/sign_decode.py) |
| options `twirling.num_randomizations`, `shots_per_randomization` | how shots split over randomizations | unread |
| options `dynamical_decoupling.enable` | whether idle pulses are added | [sign_decode.py](../evidence/a5-kernel-sign-decode/sign_decode.py) |
| options `dynamical_decoupling.sequence_type`, `skip_reset_qubits` | which idle pulses, and where | unread |
| options `execution.init_qubits`, `rep_delay` | reset before a shot, and delay between shots | [inventory.py](../evidence/hardware-residuals/ibm-lifetime/inventory.py) |
| calibration `placed_qubit_calibration` | stored values of the qubits used | [a6_calibration_age.py](../evidence/hardware-residuals/ibm/a6_calibration_age.py) |
| calibration `placed_gate_calibration` | gate and measurement durations | [measurement_sequence_analysis.py](../../gororoba_quantum/measurement_sequence_analysis.py) |
| collect.json `calibration_changed_during_shots` | whether the calibration moves under a circuit | [correction_collection.py](../../gororoba_quantum/correction_collection.py) |
| collect.json `summary_per_replica` | the statistic of each copy | [d4_four_term.py](../evidence/pathion-kernel-map/conjectures/d4_four_term.py) |
| record.json `target_gate_lower_bound_dt` | planned lower bound of the length | [runtime_contracts.py](../../gororoba_quantum/runtime_contracts.py) |
| record.json `duration_assumption`, `overhead_assumption` | text of the timing assumptions | only checked for being non-empty: [experiment_optimizer.py](../../gororoba_quantum/experiment_optimizer.py) |
| record.json `modeled_value_upper_bound` | upper end of the planned value | unread |
| simulation metadata `time_taken` | run time of the simulation | unread; the name is a filter entry |

- Text order puts `pub_100.json` between `pub_10.json` and `pub_11.json`; a reader that pairs files by position mixes circuits above 100 files. ([n21_q143_beat_model.py](../../scripts/n21_q143_beat_model.py))
- Pairing by `pub_index` or `pub_name`, or a refusal of a wrong order, closes this. ([review_folded_jobs.py](../../scripts/review_folded_jobs.py))

## Played against planned time

- 3,416 circuits in 97 job folders pair with a planned length by name; 26 circuits have no plan in the records. ([played-timing.json](../evidence/ibm-recorded-fields/played-timing.json))
- 76 of the 97 folders play every circuit longer than planned by one number of dt, within 3. ([played-timing.json](../evidence/ibm-recorded-fields/played-timing.json))
- On ibm_kingston that number is 2244 to 2248 dt in 57 of 71 folders, and the reset before the shot takes 1139 dt of it. ([played-timing.json](../evidence/ibm-recorded-fields/played-timing.json))
- In the other 21 folders the excess differs between circuits, up to 285,521 dt in one of them; the cause is not opened. ([played-timing.json](../evidence/ibm-recorded-fields/played-timing.json))
- The planned length gives no placement: at all nine couplers of one job the cz gates of a row play back to back. ([2026-12-29](../../results/live/2026-12-29T205902.175833Z/RESULT.md))

## Blind spots by class

### z axis
- A start 0.06 rad off the plane reads as "one gate" in a fit without z at the start; review finds it before the send. ([kingston-cz-growth-case](../archive/reviews/kingston-cz-growth-case/README.md))
- A circuit without a cz reads z at the start, and the fit holds it as a number. ([kingston-cz-growth-case](../archive/reviews/kingston-cz-growth-case/README.md))
### Odd gate counts
- Counts of 4 and 16 alone are blind to a pattern that repeats every 2, 3, 4, 6 or 12 gates. ([2026-12-29](../../results/live/2026-12-29T205902.175833Z/RESULT.md))
- At 151-138 the size of one gate stays open between 0.04 and 0.19 rad. ([2026-12-29](../../results/live/2026-12-29T205902.175833Z/RESULT.md))
### Waits before, between and after gates
- The first gate of a row is also the first gate after the preparing pulse; 4 circuits with a wait before the first gate separate the two. ([kingston-cz-growth-case](../archive/reviews/kingston-cz-growth-case/README.md))
- Without barriers the chip plays each pulse as early as it can, and an untouched leaf turns back during the first gate. ([iqm-garnet-idle-leaf](../evidence/iqm-garnet-idle-leaf/README.md))
### The partner's phase
- A partner without a wait leaves its own turn unread; 4 added circuits close this before the send. ([kingston-cz-growth-case](../archive/reviews/kingston-cz-growth-case/README.md))
- A phase of 0.07 rad on each of two qubits reads as refuted in 0.78 to 0.80 of draws; the case states it as a limit. ([kingston-phase-correction-case](../archive/reviews/kingston-phase-correction-case/README.md))
### Busy neighbors
- Neighbors that stay in 0 show no phase, because they are never in a superposition. ([2026-12-29](../../results/live/2026-12-29T205902.175833Z/RESULT.md))
- Echoes that play at the same time on neighbors keep their ZZ phase; neighbors play them at different times. ([kernel-echo-frames](../archive/reviews/kernel-echo-frames/README.md))
### Third level
- A job that returns 0 or 1 shows no third level, so leakage stays unmeasured. ([iqm-garnet-center-dropout](../evidence/iqm-garnet-center-dropout/README.md))
- An estimator that takes level 2 to read as level 1 carries a bias; solving both readings for three levels closes it. ([qb8-gate-loss-case](../archive/reviews/qb8-gate-loss-case/README.md))
### Change between calibrations
- The phase of 53-39 goes from -0.14 to -0.01 rad between 2026-12-27 and 2026-12-29, and 53-52 shows +0.09 rad. ([2026-12-29](../../results/live/2026-12-29T205902.175833Z/RESULT.md))
- A calibration that changes during the shots of one circuit voids the job; the analysis reads the execution of every circuit. ([kernel-echo-frames](../archive/reviews/kernel-echo-frames/README.md))
### Order of shots
- At 151-138 the phase differs by at most 1.3 errors with what 151 reads in the shot before. ([2026-12-29](../../results/live/2026-12-29T205902.175833Z/RESULT.md))
- The raw shots are in order and the qubits are reset before each, so this check needs no new circuit. ([2026-12-29](../../results/live/2026-12-29T205902.175833Z/RESULT.md))
### Readout error of every qubit read
- Uneven readout of the center moves the gate phase by up to 0.018 rad; two readout circuits take it off. ([kingston-cz-phase-case](../archive/reviews/kingston-cz-phase-case/README.md))
- A simulation that reads the center and the prepared bits without error is unlike the job; readout error on every read qubit closes it. ([kingston-cz-phase-case](../archive/reviews/kingston-cz-phase-case/README.md))

## Controls that could not fail, and verdict rules that read wrong

- A control that asks for a rise that is met ninety times over cannot fail. ([kingston-phase-correction-case](../archive/reviews/kingston-phase-correction-case/README.md))
- A prediction that published errors alone satisfy cannot fail; contrasts read beyond the published value close it. ([loss-by-setting-case](../archive/reviews/loss-by-setting-case/README.md))
- A check of gate names passes a turn of the wrong sign; a comparison of angles closes it. ([kingston-phase-correction-case](../archive/reviews/kingston-phase-correction-case/README.md))
- A full turn lost reads as a recovery of 0.65 rad; a share counts only where one share fits. ([kingston-cz-growth-case](../archive/reviews/kingston-cz-growth-case/README.md))
- An exchange with a period of 2400 dt reads "fades" in 8 of 8 draws; four waits and a verdict "swings" close it. ([kingston-cz-growth-case](../archive/reviews/kingston-cz-growth-case/README.md))
- A cz that turns too far reads as the phase found; a verdict "mixed" with a planted error closes it. ([kingston-cz-phase-case](../archive/reviews/kingston-cz-phase-case/README.md))
- A phase of the other sign reads as refuted; four states close it: found, other sign, absent, not read. ([kingston-phase-correction-case](../archive/reviews/kingston-phase-correction-case/README.md))
- A pulse 0.05 rad too long reads as the effect under test in 256 of 256 trials; pulses that turn in opposite senses close it. ([kernel-echo-frames](../archive/reviews/kernel-echo-frames/README.md))
- A verdict condition that stands in text and not in code is not applied. ([idle-neighbor-case](../archive/reviews/idle-neighbor-case/README.md))
- Two programs that predict the same shifts give a job that tests the calibration and not the program. ([kingston-operand-angle](../archive/reviews/kingston-operand-angle/README.md))
- A test that passes with its comparison deleted checks nothing; single-value mutants close it. ([tess-background-box-variants](../archive/reviews/tess-background-box-variants/README.md))

## Simulations unlike the machine; error bars

- Shot noise without the measured excess is too quiet; a second setting draws 1.54 times the shot noise. ([kernel-echo-frames](../archive/reviews/kernel-echo-frames/README.md))
- Pulses 0.05 to 0.20 rad too long pass within the tolerance of a planted angle when the simulation holds no pulse fault. ([kingston-cz-phase-case](../archive/reviews/kingston-cz-phase-case/README.md))
- With both remedies, a calibrated model gives 0.398 where the job reads 0.365, and the job does not say why. ([2026-12-26](../../results/live/2026-12-26T055754.280399Z/RESULT.md))
- A covariance error pooled over quiet cells drops the spread of the cell itself; the largest of three errors counts. ([loss-by-setting-case](../archive/reviews/loss-by-setting-case/README.md))

## Cost, custody and records

- Each job carries about 2.3 s of charge that is not circuit time. ([qpu_run_economy.md](../notes/qpu_run_economy.md))
- A time estimate at a planned rate gives 31 s where the measured 9.2 microseconds per shot gives 40 s. ([kernel-echo-frames](../archive/reviews/kernel-echo-frames/README.md))
- A quoted 3.5 credits stands in no stored field, while the submit path computes 4.0; the case names both. ([qb8-gate-loss-case](../archive/reviews/qb8-gate-loss-case/README.md))
- On sixteen IQM Garnet jobs the runtime exceeds execution by exactly the compilation time. ([iqm-garnet-billing-v3](../evidence/iqm-garnet-billing-v3/README.md))
- Approval binds calibration values and not timestamps. ([qpu_run_economy.md](../notes/qpu_run_economy.md))
- A case edited after the send has other bytes than the approved one; restoring the sent bytes closes it. ([kernel-echo-frames](../archive/reviews/kernel-echo-frames/README.md))
- A job that stands in no register has no replay gate; it is entered when it is acquired. ([kingston-phase-correction-case](../archive/reviews/kingston-phase-correction-case/README.md))
- An analysis that reads a prediction the run does not bind can read another one; a checked digest closes it. ([loss-by-setting-case](../archive/reviews/loss-by-setting-case/README.md))

## Lessons of classical searches that carry over

- A cutout service scales the code of masked pixels like data, so masked blocks read as almost noise free. ([PREDICTIONS-ztf-second-stage-places.md](../evidence/tess-tglc-star-model/PREDICTIONS-ztf-second-stage-places.md))
- The reader of targets refuses to open them while the prediction, nulls and code are not committed. ([ztf_second_stage_read.py](../evidence/tess-tglc-star-model/ztf_second_stage_read.py))
- Neighboring tracks correlate at 0.71 to 0.95, so 84 tracks are far fewer independent readings. ([strap-or-scatter-results.md](../evidence/tess-tglc-star-model/strap-or-scatter-results.md))
- A rule that holds on one field fails on the second, with a median of +2.50 against a predicted -3 or lower. ([strap-or-scatter-results.md](../evidence/tess-tglc-star-model/strap-or-scatter-results.md))

## Code speed

- A dry run of 78 circuits falls from 603 to 204 CPU seconds. ([live-run-cost](../evidence/live-run-cost/RESULT.md))
- Circuits side by side with one thread each take 46 CPU seconds against 120, and 20 s of wall time against 109. ([live-run-cost](../evidence/live-run-cost/RESULT.md))
- A batched fit takes 141 to 159 us a call against 3182 to 3491 us. ([vectorized-fits.md](vectorized-fits.md))
- One array in place of a rotation object per step makes a fit about 5 times faster, with equal verdicts. ([kingston-cz-growth-case](../archive/reviews/kingston-cz-growth-case/README.md))
- The pool takes a quasar cross-validation from 17.9 to 8.6 s with equal record bytes. (Source: commit be1b38b67.)
- An exact swap in place of alternation takes a fit from 3.8 to 0.09 s; the statistic changes too, so the two are not like for like. (Source: commit bdccfd64f.)

Attempts that are slower, or give other bits:

- A pooled map over 21 distances takes 0.52 to 0.58 s against 0.53 s serial. (Source: commit 9b0b90a75.)
- A pool over 12 CPUs takes 1.9 s against 1.7 s serial, and 3.7 s from a cold start. ([a5-stiefel-pfaffian-germs](../evidence/a5-stiefel-pfaffian-germs/README.md))
- A cold pool costs 113 ms for a loop of 1.1 ms; a warm one costs 2.9 ms. ([AGENTS.md](../../ci/AGENTS.md))
- torch CUDA takes 39.3 s where numpy on 4 workers takes 34.9 s. ([ghost_error_scale_branching](../evidence/ghost_error_scale_branching/README.md))
- Unbatched GPU shots of a feed-forward circuit take 11.0 ms against 1.27 ms on CPU threads. ([aer_gpu_configuration](../evidence/aer_gpu_configuration/README.md))
- A Numba product loop differs from OpenBLAS in 62143 of 65536 values, so it cannot stand in a replay. ([vectorized-fits.md](vectorized-fits.md))

## Open

- The cause of the larger turn of the first gates at 151-138 is untested. ([2026-12-29](../../results/live/2026-12-29T205902.175833Z/RESULT.md))
- A phase of -0.036 rad on qubit 67 at its cz with 66 is read once, on 2026-12-27. ([2026-12-27](../../results/live/2026-12-27T224405.674268Z/RESULT.md))
- The job of 2026-12-27 plays no wait, so it cannot tell whether qubit 53 moves when the phase of 53-39 goes. ([2026-12-29](../../results/live/2026-12-29T205902.175833Z/RESULT.md))
- Readers of fields are found by quoted name only, so an attribute access can hide a reader. ([fields.py](../evidence/ibm-recorded-fields/fields.py))
- How the phase of a gate changes between calibrations is known for one pair of dates and one coupler, 53-39. A rate needs the same circuits on several dates. ([2026-12-29](../../results/live/2026-12-29T205902.175833Z/RESULT.md))
- Of the ten raw-file scripts opened, [n21_q143_beat_model.py](../../scripts/n21_q143_beat_model.py) alone pairs by position; it holds for jobs of at most 100 circuits.
