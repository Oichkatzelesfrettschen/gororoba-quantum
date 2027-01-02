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
| options `twirling.enable_gates` | whether gates are twirled | [review_folded_jobs.py](../../scripts/review_folded_jobs.py) |
| options `twirling.num_randomizations`, `shots_per_randomization` | how shots split over randomizations | unread |
| options `dynamical_decoupling.enable` | whether idle pulses are added | [review_folded_jobs.py](../../scripts/review_folded_jobs.py) |
| options `dynamical_decoupling.sequence_type`, `skip_reset_qubits` | which idle pulses, and where | unread |
| options `execution.init_qubits`, `rep_delay` | reset before a shot, and delay between shots | [inventory.py](../evidence/hardware-residuals/ibm-lifetime/inventory.py) |
| record.json `placed_qubit_calibration` | stored values of the qubits used | [a6_calibration_age.py](../evidence/hardware-residuals/ibm/a6_calibration_age.py) |
| collect.json `placed_gate_calibration` | gate and measurement durations | [measurement_sequence_analysis.py](../../gororoba_quantum/measurement_sequence_analysis.py) |
| collect.json `calibration_changed_during_shots` | whether the calibration moves under a circuit | [correction_collection.py](../../gororoba_quantum/correction_collection.py) |
| collect.json `summary_per_replica` | the statistic of each copy | [d4_four_term.py](../evidence/pathion-kernel-map/conjectures/d4_four_term.py) |
| record.json `target_gate_lower_bound_dt` | planned lower bound of the length | [played_timing.py](../evidence/ibm-recorded-fields/played_timing.py) |
| record.json `duration_assumption`, `overhead_assumption` | text of the timing assumptions | unread; the planner checks only that they are not empty |
| record.json `modeled_value_upper_bound` | upper end of the planned value | unread |
| simulation metadata `time_taken` | run time of the simulation | unread; the name is a filter entry |

- Text order puts `pub_100.json` between `pub_10.json` and `pub_11.json`; a reader that sorts the names as text and pairs by position mixes circuits above 100 files, as [n21_q143_beat_model.py](../../scripts/n21_q143_beat_model.py) would.
- Pairing by `pub_index`, by `pub_name` or by the number in the file name closes this, or a refusal of a wrong order. ([review_folded_jobs.py](../../scripts/review_folded_jobs.py))

## Played against planned time

- 4,378 circuits in 100 job folders pair with a planned length by name; for 26 circuits in 4 folders the records hold no planned length. ([played-timing.json](../evidence/ibm-recorded-fields/played-timing.json))
- 79 of the 100 folders play every circuit longer than planned by one number of dt, within 3; 12 of them hold a single circuit. ([played-timing.json](../evidence/ibm-recorded-fields/played-timing.json))
- On ibm_kingston that number is 2245 to 2248 dt in 60 of 74 folders. The schedule of a job shows its parts: 33 dt, a reset of 1106 dt before the circuit, and 1106 dt for the readout behind it. ([played-timing.json](../evidence/ibm-recorded-fields/played-timing.json), [raw schedule](../../results/live/2026-12-30T021736.623400Z/raw/dcq6jkqqamls73fnjm30/pub_00.json))
- In the other 21 folders the number differs between circuits. The largest excess is 285,521 dt, in a circuit with 19 broadcasts of feed-forward, which the planned length does not count. ([played-timing.json](../evidence/ibm-recorded-fields/played-timing.json), [raw schedule](../../results/live/2026-10-27T014354.701394Z/raw/dbg04idjm0ks73efj0j0/pub_24.json))
- The planned length says nothing about when a pulse plays: at nine couplers the cz of a row play back to back, the first in the instant the pulse before it ends. ([2026-12-29](../../results/live/2026-12-29T205902.175833Z/RESULT.md))
- Circuits side by side whose gates differ in length end together, so the shorter ones start later by the difference times the number of gates, 3 dt a gate in one job. Any effect of a neighbor or of the time since the reset then changes with the number of gates. ([raw schedule](../../results/live/2026-12-30T021736.623400Z/raw/dcq6jkqqamls73fnjm30/pub_00.json))

## Blind spots by class

### z axis
- A start 0.06 rad off the plane reads as "one gate" in a fit without z at the start; review finds it before the send. ([kingston-cz-growth-case](../archive/reviews/kingston-cz-growth-case/README.md))
- A circuit without a cz reads z at the start, and the fit holds it as a number. ([kingston-cz-growth-case](../archive/reviews/kingston-cz-growth-case/README.md))
### Odd gate counts
- Counts of 4 and 16 alone are blind to a pattern that repeats every 2, 3, 4, 6 or 12 gates. ([2026-12-29](../../results/live/2026-12-29T205902.175833Z/RESULT.md))
- Depths 0, 4 and 16 give the same x and y for an angle and for that angle plus a quarter turn a gate; a reading after one gate tells them apart. ([kingston-matched-epochs](../evidence/kingston-matched-epochs/README.md))
### Waits before, between and after gates
- The first gate of a row is also the first gate after the preparing pulse; a wait before the first gate separates the two. ([kingston-cz-growth-case](../archive/reviews/kingston-cz-growth-case/README.md))
- Gates in an unbroken row need not measure a gate that stands apart: in one job of ibm_kingston, read after its verdict, a rest of 70 dt behind each of seven cz moves the turn from -0.30 to +0.05 rad at 109-118, and at 151-138 by 0.14 to 0.37 rad. ([2026-12-30](../../results/live/2026-12-30T021736.623400Z/RESULT.md))
- A pulse that starts in the instant a cz ends can turn otherwise than the same pulse later: at 151-138 a pair of opposite pulses there moves the phase by 0.04 rad a gate, and 294 dt later by nothing. An echo at that place needs a control of its own. ([2026-12-31](../../results/live/2026-12-31T061727.093428Z/RESULT.md))
- A short rest need not lie between none and a long one: at 151-138 a rest of 8 dt turns the qubit back by 0.71 and 0.53 rad over seven cz, where 310 dt turn it forward. A sweep of rests needs points under 20 dt. ([2027-01-01](../../results/live/2027-01-01T015934.681689Z/RESULT.md))
- A cz can know more than the rest just before it: at 151-138 short rests that alternate with long ones give, for each rest, 0.49 +- 0.05 of what they give in a row, and a remainder that decays in 81 dt, fitted without them, says 0.46. Vary the rest before the last one too before a turn is given to "a rest of R". ([2027-01-01](../../results/live/2027-01-01T214928.506292Z/RESULT.md))
- To ask whether a change belongs to the qubit or to the gate, put a cz of another coupler behind the rest and keep the time between the gates in question constant; else a slow memory of their coupler reads as the qubit. ([2027-01-01](../../results/live/2027-01-01T214928.506292Z/RESULT.md))
- The reading pulse follows the last gate at once in a row and not behind a wait; an effect of that contact reads as a frequency shift until a wait behind the last gate of a row is added. ([kingston-cz-growth-case](../archive/reviews/kingston-cz-growth-case/README.md))
- Waits that are all multiples of 10 dt miss an exchange with a period of 10 or 20 dt; one wait of 33 dt shows it. ([kingston-cz-growth-case](../archive/reviews/kingston-cz-growth-case/README.md))
- Without barriers IQM Garnet plays each pulse as early as it can, and an untouched leaf turns back during the first gate. ([iqm-garnet-idle-leaf](../evidence/iqm-garnet-idle-leaf/README.md))
### The partner's phase
- A partner without a wait circuit keeps its turn at rest in the reading; 4 added circuits take it off. ([kingston-cz-growth-case](../archive/reviews/kingston-cz-growth-case/README.md))
- A phase of 0.07 rad on each of two qubits reads as refuted in 0.78 to 0.80 of draws; the case states it as a limit. ([kingston-phase-correction-case](../archive/reviews/kingston-phase-correction-case/README.md))
### Busy neighbors
- Neighbors that stay in 0 show no phase, because they are never in a superposition. ([2026-12-29](../../results/live/2026-12-29T205902.175833Z/RESULT.md))
- A plan whose echoes start and end together on neighbors keeps their ZZ phase. Staggered echoes still leave 35.5 percent of the shared ZZ and 42 waits without an echo. ([kernel-echo-frames](../archive/reviews/kernel-echo-frames/README.md))
### Third level
- A readout of 0 or 1 shows no third level by itself, but two circuits that differ in the end state do: on Garnet the shared errors are 0.077 where the center ends in 0 and 0.011 where it ends in 1. ([iqm-garnet-level2-by-end](../evidence/iqm-garnet-level2-by-end/README.md))
- An estimator that takes level 2 to read as level 1 carries a bias; solving both readings for three levels closes it. ([qb8-gate-loss-case](../archive/reviews/qb8-gate-loss-case/README.md))
### Change between days and calibrations
- The phase of 53-39 goes from -0.14 to -0.01 rad between 2026-12-27 and 2026-12-29, and 53-52 shows +0.09 rad. ([2026-12-29](../../results/live/2026-12-29T205902.175833Z/RESULT.md))
- The phase of 53-52 changes its sign within five hours, +0.09 and -0.03 rad a gate, while 151-138 and 109-118 keep theirs. ([2026-12-30](../../results/live/2026-12-30T021736.623400Z/RESULT.md))
- A new time stamp of a calibration need not mean new gates: between two stamps five hours apart none of 352 cz entries and none of 156 sx entries of ibm_kingston differs, only readout values. Compare the entries. ([2026-12-30](../../results/live/2026-12-30T021736.623400Z/RESULT.md))
- Turns of two jobs compare only when both have the turn at rest taken off; one column without it made three couplers of 53 look as if they moved alike. ([kingston-cz-growth-case](../archive/reviews/kingston-cz-growth-case/README.md))
- A calibration that changes during the shots of one circuit voids the job; the analysis reads the execution of every circuit. ([kernel-echo-frames](../archive/reviews/kernel-echo-frames/README.md))
### Order of shots
- On Garnet the share of kept shots follows the circuit that ran before, with R squared 0.70 to 0.85, and equal copies scatter by 12 to 25 times the shot noise. ([pauli-frame-spread](../archive/reviews/pauli-frame-spread/README.md))
- At one coupler of ibm_kingston, 151-138, nothing carries over from the shot before, by at most 1.3 errors. ([2026-12-29](../../results/live/2026-12-29T205902.175833Z/RESULT.md))
- The raw shots are in order and the qubits are reset before each, so this check needs no new circuit. ([2026-12-29](../../results/live/2026-12-29T205902.175833Z/RESULT.md))
### Readout error of every qubit read
- Uneven readout of the center moves the gate phase by up to 0.018 rad; two readout circuits take it off. ([kingston-cz-phase-case](../archive/reviews/kingston-cz-phase-case/README.md))
- A simulation that reads the center and the prepared bits without error is unlike the job; readout error on every read qubit closes it. ([kingston-cz-phase-case](../archive/reviews/kingston-cz-phase-case/README.md))

## Controls that could not fail, and verdict rules that read wrong

- A control that asks for a rise that is met ninety times over cannot fail. ([kingston-phase-correction-case](../archive/reviews/kingston-phase-correction-case/README.md))
- A prediction that published errors alone satisfy cannot fail; contrasts read beyond the published value close it. ([loss-by-setting-case](../archive/reviews/loss-by-setting-case/README.md))
- A check of gate names passes a turn of the wrong sign; a comparison of angles closes it. ([kingston-phase-correction-case](../archive/reviews/kingston-phase-correction-case/README.md))
- A recovery of 0.65 rad per first gate loses a whole turn and reads "lasts"; a share counts only where one share fits. ([kingston-cz-growth-case](../archive/reviews/kingston-cz-growth-case/README.md))
- An exchange with a period of 2400 dt reads "fades" in 8 of 8 draws; four waits and a verdict "swings" close it. ([kingston-cz-growth-case](../archive/reviews/kingston-cz-growth-case/README.md))
- A cz that turns too far reads as the phase found; a verdict "mixed" with a planted error closes it. ([kingston-cz-phase-case](../archive/reviews/kingston-cz-phase-case/README.md))
- A phase of the other sign reads as "not present"; four states close it: found, other sign, absent, not read. ([kingston-phase-correction-case](../archive/reviews/kingston-phase-correction-case/README.md))
- A pulse 0.05 rad too long reads as the effect under test in 256 of 256 trials. Echo pulses of opposite sense cancel it at zero offset and leave a wrong reading in 0.12 of the trials at 20 kHz. ([kernel-echo-frames](../archive/reviews/kernel-echo-frames/README.md))
- Two programs that predict the same shifts give a job that tests the calibration and not the program. ([kingston-operand-angle](../archive/reviews/kingston-operand-angle/README.md))
- Compared circuits that place the measured bits on different qubits compare readouts too: at depths 1 and 2 this moves the result by 3 to 4 errors. ([a5-kernel-second-star](../archive/reviews/a5-kernel-second-star/README.md))
- A mirrored order cancels a linear drift and leaves a quadratic one, worth 2.8 and 3.6 errors in one plan. ([a5-kernel-second-star](../archive/reviews/a5-kernel-second-star/README.md))
- Send the circuits whose difference is read in a row, in every pass: 15 kHz of drift then moves a pair of passes by 0.01 rad where a random order gives 0.28. ([kingston-cz-short-rests-case](../archive/reviews/kingston-cz-short-rests-case/README.md))
- A circuit with an ideal share of 0.5 is blind to an error that acts alike on 0 and 1; whole bit strings, or pairs with complementary outcomes, see it. ([iqm-garnet-herald-share](../evidence/iqm-garnet-herald-share/README.md)) ([iqm-link-check](../archive/reviews/iqm-link-check/README.md))
- A rule that takes the size of an effect without its sign reads opposite effects in two states as one. ([kingston-cz-growth-case](../archive/reviews/kingston-cz-growth-case/README.md))
- A verdict that passes by a hair hides what the rule reads after it: "equal" at 59.8 against 60 left the rests of 109-118 unread. Every arm is reported, also behind an early verdict. ([2026-12-30](../../results/live/2026-12-30T021736.623400Z/RESULT.md))
- Pulses that part two causes can carry a third. Arms with the same pulses at places where they should change nothing caught it at 151; without them the job would have read "gates" there. ([2026-12-31](../../results/live/2026-12-31T061727.093428Z/RESULT.md))
- A check that stands before every verdict can be decided by one kind of circuit: a lift along z that only "both pulses at once" shows withheld 151 and came within 0.004 of withholding 109. Read each such check by kind, and give the circuits that remove the cz the same readings. ([2027-01-01](../../results/live/2027-01-01T015934.681689Z/RESULT.md))
- A floor on the calibrated T1 does not protect a long circuit: on ibm_kingston 118 kept a 1 in 0.59 of the shots after 17 us where the calibration said 218 us, and z of 151 passed a bound of 0.2. Bound the difference to a circuit without the gate at the same length. ([2027-01-01](../../results/live/2027-01-01T214928.506292Z/RESULT.md))
- A control along z must hold no pulses that the tested circuit lacks: pairs of opposite pulses lift z by 0.01 to 0.10 at four centers without any cz, so they say nothing of relaxation. ([2027-01-01](../../results/live/2027-01-01T214928.506292Z/RESULT.md))
- A test that passes with its comparison deleted checks nothing; single-value mutants close it. ([tess-background-box-variants](../archive/reviews/tess-background-box-variants/README.md))

## Simulations unlike the machine; error bars

- Drawn jobs with pure shot noise are quieter than Garnet, where equal copies scatter by 1.54 times that noise; on ibm_kingston they scatter by 0.90. The rule takes the scatter from equal copies in the job. ([kernel-echo-frames](../archive/reviews/kernel-echo-frames/README.md)) ([2026-12-26](../../results/live/2026-12-26T055754.280399Z/RESULT.md))
- Pulses 0.05 to 0.20 rad too long leave the gate phase at 0 and stay within the tolerance of a planted rz, so a planted rz is no test of the pulse length. ([kingston-cz-phase-case](../archive/reviews/kingston-cz-phase-case/README.md))
- A covariance error pooled over quiet cells drops the spread of the cell itself; the largest of three errors counts. ([loss-by-setting-case](../archive/reviews/loss-by-setting-case/README.md))
- Repeats of one circuit share its fixed offset, so averaging over them understates the error; with one offset for each circuit a contrast goes from resolved to undecided. ([loss-by-setting-case](../archive/reviews/loss-by-setting-case/README.md))

## Cost, custody and records

- On IBM each job carries about 2.3 s of charge that is not circuit time. ([qpu_run_economy.md](../notes/qpu_run_economy.md))
- A time estimate at a planned rate gives 31 s where the measured 9.2 microseconds per shot gives 40 s. ([kernel-echo-frames](../archive/reviews/kernel-echo-frames/README.md))
- A quoted 3.5 credits stands in no stored field, while the submit path computes 4.0; the case names both. ([qb8-gate-loss-case](../archive/reviews/qb8-gate-loss-case/README.md))
- On sixteen IQM Garnet jobs the runtime exceeds execution by exactly the compilation time. ([iqm-garnet-billing-v3](../evidence/iqm-garnet-billing-v3/README.md))
- On IBM the approval of a plan binds calibration values and not timestamps. ([qpu_run_economy.md](../notes/qpu_run_economy.md))
- A case edited after the send has other bytes than the approved one; restoring the sent bytes closes it. ([kernel-echo-frames](../archive/reviews/kernel-echo-frames/README.md))
- A retained job enters the acquisition record, the inventory and a replay gate when it is acquired; one job stood in none of them until a hosted review. ([kingston-phase-correction-case](../archive/reviews/kingston-phase-correction-case/README.md))
- A collection that ends on a network error is repeated and never answered by a new submission; on IQM it also returns 0 for a cancelled job. ([pauli-frame-spread](../archive/reviews/pauli-frame-spread/README.md))
- An analysis that reads a prediction the run does not bind can read another one; a checked digest closes it. ([loss-by-setting-case](../archive/reviews/loss-by-setting-case/README.md))

## Lessons of classical searches that carry over

- A cutout service scales the code of masked pixels like data, so masked blocks read as almost noise free. ([PREDICTIONS-ztf-second-stage-places.md](../evidence/tess-tglc-star-model/PREDICTIONS-ztf-second-stage-places.md))
- The reader of targets refuses to open them while the prediction, nulls and code are not committed. ([ztf_second_stage_read.py](../evidence/tess-tglc-star-model/ztf_second_stage_read.py))
- Neighboring tracks correlate at 0.71 to 0.95, so 84 tracks are far fewer independent readings. ([strap-or-scatter-results.md](../evidence/tess-tglc-star-model/strap-or-scatter-results.md))
- A rule that holds on one field fails on the second, with a median of +2.50 against a predicted -3 or lower. ([strap-or-scatter-results.md](../evidence/tess-tglc-star-model/strap-or-scatter-results.md))

## Code speed

- A dry run of 78 circuits falls from 603 to 204 CPU seconds. ([live-run-cost](../evidence/live-run-cost/RESULT.md))
- Six-qubit circuits side by side with one thread each take 46 CPU seconds against 120, and 20 s of wall time against 109. ([live-run-cost](../evidence/live-run-cost/RESULT.md))
- A batched fit takes 141 to 159 us per fit in blocks of 2048, against 3182 to 3491 us alone. ([vectorized-fits.md](vectorized-fits.md))
- One array in place of a rotation object per step makes a fit about 5 times faster, with equal verdicts. ([kingston-cz-growth-case](../archive/reviews/kingston-cz-growth-case/README.md))
- An exact swap in place of alternation takes a fit from 3.8 to 0.09 s; the statistic changes too, so the two are not like for like. (Source: commit bdccfd64f.)

Attempts that are slower, or give other bits:

- A pool over 12 CPUs takes 1.9 s against 1.7 s serial, and 3.7 s from a cold start. ([a5-stiefel-pfaffian-germs](../evidence/a5-stiefel-pfaffian-germs/README.md))
- A cold pool costs 113 ms for a loop of 1.1 ms; a warm one costs 2.9 ms. ([AGENTS.md](../../ci/AGENTS.md))
- A sweep with torch on the GPU takes 39.3 s where numpy on 4 workers takes 34.9 s; most of both is preparation on the CPU. ([ghost_error_scale_branching](../evidence/ghost_error_scale_branching/README.md))
- Unbatched GPU shots of the 7-qubit N = 21 feed-forward circuit take 11.0 ms per shot against 1.27 ms on CPU threads; at 14 qubits the GPU wins, 1.51 against 8.3 ms. ([aer_gpu_configuration](../evidence/aer_gpu_configuration/README.md))
- A Numba product loop differs from OpenBLAS in 62143 of 65536 values, so it cannot stand in a replay. ([vectorized-fits.md](vectorized-fits.md))

## Open

- Readers of fields are found by quoted name only, so an attribute access can hide a reader. ([fields.py](../evidence/ibm-recorded-fields/fields.py))
- With one kind of circuit, the phases of twelve pairs of coupler and neighbor state on ibm_kingston are known on two days. A rate of change needs more dates. ([2026-12-30](../../results/live/2026-12-30T021736.623400Z/RESULT.md))
