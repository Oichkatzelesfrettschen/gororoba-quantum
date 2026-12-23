# Decomposition of 25 retained acquisitions

[`result.json`](result.json) holds each acquisition's identity, file digests, budget, one row of integer counts per
circuit or setting, and estimates. [`scripts/acquisition_decomposition.py`](../../../scripts/acquisition_decomposition.py)
builds it from the retained run files alone, without network access. `--check` compares a fresh build byte for byte.
`--self-test` checks each estimator and the gate simulator against hand-derived values, then mutates a count, clock
reading or poll behind each stored estimate and requires the estimate to move.
[`predictions.md`](predictions.md) records the predictions written before the counts were read.

This record supersedes the ruling of 2026-12-03 that the IQM Garnet Grover-plane run stays unclaimed
([review record](../../archive/reviews/research-state-claim-links/README.md)). The seven acquisitions of pull request
1402 are outside this record.

## The 25 acquisitions

| Acquisition | Mode | Main figures |
|---|---|---|
| `iqm-garnet-grover-plane-mirrored-101` | hardware | kept 0.901; P(101) at k=1..4: 0.677, 0.755, 0.281, 0.044; billed 9 s, 4.5 credits |
| `iqm-garnet-mock-a5-complex-kernel-5800` | mock | kept 0.250; billed 4 s; estimate 7.76 s |
| `iqm-garnet-mock-a5-complex-kernel-6000` | mock | kept 0.250; billed 4 s; estimate 7.97 s |
| `iqm-garnet-mock-a5-complex-kernel-6500` | mock | kept 0.251; billed 4 s; estimate 8.50 s |
| `iqm-garnet-mock-a5-complex-kernel-replicate-3800` | mock | kept 0.251; billed 3 s; estimate 5.64 s |
| `iqm-garnet-mock-grover-plane-mirrored-101` | mock | kept 0.250; billed 4 s, 0 credits |
| `qd-ascella-associator-character-qpu` | hardware | contrast versus control 1.99732 (se 0.00038) |
| `qd-ascella-associator-character-simulator` | emulator | contrast versus control 2.00000 (se 0.00000) |
| `qd-ascella-associator-predecessor-first` | hardware | 262144 samples; verdicts in the retained report |
| `qd-ascella-associator-predecessor-repeat` | hardware | 653485 samples; verdicts in the retained report |
| `qd-ascella-predecessor-acquisition-pair-sim-ascella` | emulator | completed; 7 s; 262144 samples; 1 credit |
| `qd-ascella-two-photon-character-canceled` | hardware | canceled; 0 samples; 0 credits |
| `qd-bdsc-diagnostic-acquisition-pair-sim-belenos-b1-j1` | emulator | completed; 300 s; 960000 samples; 1 credit |
| `qd-bdsc-diagnostic-acquisition-pair-sim-belenos-b1-j2` | emulator | canceled; 305 s; 920000 samples; 1 credit |
| `qd-bdsc-timing-sim-belenos-slot1-p1` | emulator | completed; 159 s; 480000 samples; 1 credit |
| `qd-bdsc-timing-sim-belenos-slot2-p2` | emulator | completed; 161 s; 480000 samples; 1 credit |
| `qd-bdsc-timing-sim-belenos-slot3-p2` | emulator | completed; 156 s; 480000 samples; 1 credit |
| `qd-bdsc-timing-sim-belenos-slot4-p1` | emulator | error; 82 s; 0 samples; 0 credit |
| `qd-sim-ascella-signed-coherence-job-02-sim-replay` | emulator | one-photon samples 524286/524288 |
| `qi-provider-probe-qx-2026-11-24t0710` | emulator | qx-gate-max failed; qx-idle 256/256; qx-tuna-gates 256/256 |
| `qi-provider-probe-rydberg-2026-11-24t0710` | noisy emulator | ry-gate-max 217/256; ry-x-baseline 256/256 |
| `qi-provider-probe-tuna-17-2026-11-24t0710` | hardware | tuna-gate-cover 153/256; tuna-idle 164/256; tuna-x-q11 158/256 |
| `qi-replicated-q11-tuna-17-2026-11-24t0630-rep-00` | hardware | {"failed":3}; 0 shots |
| `qi-replicated-q11-tuna-17-2026-11-24t0700-rep-00` | hardware | {"failed":3}; 0 shots |
| `qi-replicated-q11-tuna-17-2026-11-24t0850-rep-00` | hardware | {"completed":2,"failed":1}; 32768 shots |

## Notation

A Wilson interval is the 95 % score interval of k successes in n trials. It treats shots as independent and omits
drift and calibration error. Settings of one job share the job, its calibration and its compilation.

## Estimator register

Every estimator of `result.json` has its formula in its family section. The table gives the rest.

| Estimator | Uncertainty | Dependence group | Falsifier |
|---|---|---|---|
| `acceptance` | Wilson | the circuits of one job | per-circuit totals that differ from the collected totals |
| `marked_by_depth` | Wilson | all depths of one job and calibration | counts that differ from the retained analysis |
| `durations`, `mock_against_hardware` | none; one reading per job | one job, or one mock and hardware pair | a provider record with other seconds |
| `character_contrast` | binomial, delta method | 16 settings of one job | a contrast at or below the control's sign |
| `predecessor_endpoints` | multinomial (d), Wilson (leakage) | 32 settings of one job | a replayed report that differs from the retained one |
| `homogeneity` | chi-square tail; assumes independent shots | two jobs, setting by setting | a summed p at or above 0.01 would keep one distribution |
| `returned_samples` | exact count | one job | a raw result that differs from the collected counts |
| `one_photon` | Wilson | 64 settings of one job | a sample with another photon number lowers it |
| `expected_fraction`, `read_one` | Wilson | circuits of one batch | a completed circuit whose simulated string differs from the declared one |
| `selector_terms` | multinomial with the measured selector covariance | two circuits of one batch | raw shots that differ in count from the request |
| `timing` | rms residual of the fit | polls of one job | a log whose progress does not advance linearly |
| `duration_spread` | sample standard deviation | jobs of one request shape on one day | a repeat of the shape outside the spread |

## IQM Grover plane, mark 101

- Acceptance: `A = sum(kept shots) / (circuits * requested shots)`, Wilson interval. Falsifier: per-circuit totals
  that differ from `shots_per_circuit`; the build stops.
- Marked probability at depth k: `P_k = sum(count of 101) / sum(kept shots)` over the circuits of depth k, Wilson
  interval. Pooling hides the spread between copies, which the retained analysis fits.
- Duration: `billed / estimate`, `execution / estimate`, `billed / case expected`, and execution milliseconds per
  thousand requested shots. One job does not separate a fixed part from a per-shot part.
- Prediction: `decisions.rule` of the run's `prediction.json`; the primary reading is the departure of mark 101 from
  the geometric law. The retained [analysis](../../../results/iqm/grover_plane_mirrored_101_analysis.json) reads "not
  evaluated: the reading depends on one mirror pair". The primary decision is inconclusive. Its replay gate
  `core-iqm-grover-plane-run-replay` passes on the retained bytes.
- The mock run is an acceptance and runtime control. It carries no hardware statement.
- Open: the record holds no mark 011 arms, so it reads no mark contrast. It does not separate a rotation from the
  mirror-pair effect.

## A_5 complex kernel, mock runs

- Estimators: acceptance and duration as above. No physical estimator reads mock counts.
- The four mocks keep 0.2495 to 0.2508 of the requested shots.
- Against the claimed hardware runs of the same shot counts (`cross.a5`): hardware bills 8 s at 5,800 shots and 6 s at
  3,800 shots, 1.031 and 1.065 times the mock's execution estimate and twice the mock's billed
  seconds. Hardware keeps about 3.6 times as many shots as the mock.
- Prediction: none registered for durations. Open: four mock points and two hardware points identify no duration law.

## Ascella associator character

- Per setting: `D = (N_omega - N_0) / (N_omega + N_0)` over one-click samples, where omega is the target mode.
- Contrast: `mean over pairs of (D_octonion - D_control)`, and the same against the diagonal null. Standard error:
  `sqrt(sum of 4 p (1 - p) / n) / pairs`. All 16 settings share one job.
- Rule status: `cases.json` registers the definitions and the ideal contrast 2.0. The threshold 1.5 enters the
  analyzer in commit `7d50c411e`, after the submission, so the hardware verdict is exploratory. The simulator returns
  the registered ideal values exactly.
- Replay: the current analyzer agrees with every shared figure of the retained job-00 report and adds diagonal-null
  and Clopper-Pearson fields.
- Falsifier: a contrast near the Clifford control's sign. Open: one job gives no drift or mesh estimate.

## Ascella associator predecessor

- Per target setting: `d = (plus - minus) / (plus + minus + other)` over two-click logical samples; standard error
  `sqrt(((plus + minus) / n - d^2) / n)`. Per role and predecessor: sentinel fraction with a Wilson interval.
- Preregistered rule: the `preregistered` block of each job's `cases.json`, whose digest the submission records.
  It fixes a joint weighted least-squares fit and two one-sided tests at margin 0.02. Both retained reports replay
  without a difference. The associator contrast is 1.6127 (se 0.0079) and 1.5859 (se 0.0030). The quaternion control
  is 0.0001 and 0.0100. The carryover tests read inconclusive in the first job and equivalent in the repeat.
- First against repeat (`cross.predecessor`): per setting, Pearson `chi2 = sum (observed - expected)^2 / expected`
  over both rows, with cells whose smaller expected count is below 5 pooled (a pooled cell that is still below 5 joins the
  smallest kept cell); chi2 and degrees of freedom add over the
  32 settings. The result is 577.8 on 155 degrees of freedom. The prediction of a common distribution fails. The target sentinel
  fractions of the cold and wrapped predecessors rise from 0.0028 and 0.0013 to 0.0057 and 0.0055; the hot ones, 0.0050
  and 0.0053, overlap within their 95 % intervals. A sentinel click is a click in modes 4 to 11 (`sentinel_modes` of
  the case file); the build requires the decomposed counts to equal each retained `analysis_report.json`.
- Confounded: the two jobs differ in time, calibration, sample budget and served mesh. The record does not name the
  cause.

## Signed-coherence simulator replay

- Estimators: the fraction of samples with exactly one photon; the largest complex-element difference between the
  replay's and the QPU job's requested unitaries; the same for the served unitaries decoded from
  `computed_circuit`.
- Result: 64 settings carry equal circuit parameters and equal requested unitaries (difference 0). The served
  unitaries differ by at most 2.447e-7, with no byte-equal circuit string. The long-horizon plan states
  "within 2.4e-7"; the measured maximum is 2.447e-7.
- Prediction: holds for the requested unitaries. The served comparison is exploratory.
- Not computed: the analyzer response z of the simulator counts.

## Two-photon character job-01

The job is canceled with zero samples, no start time and no usage credits, under the retained
`cancellation-authority.json`. It supports no physical statement. No estimator applies.

## Predecessor and diagnostic rehearsals

- Estimators: returned iterations and samples; over the status polls, the least-squares line
  `seconds = a + b * progress` through the first poll at each progress value, and the seconds after the last advance;
  over completed jobs of one shape, mean and sample standard deviation of the reported duration (`cross.rehearsal`).
- Three completed 12-iteration jobs report 159, 161 and 156 s (mean 158.7, sd 2.5). The fitted b is 158 to 167 s per
  unit of progress and a is 22 to 31 s. a includes queuing and start time.
- Slot 4 advances at the same rate to progress 0.5007, then holds it for 1,230 s until the "Worker timeout" error.
  Its reported duration, 82 s, is therefore not its elapsed time.
- The 24-iteration jobs report 300 s (complete, at the service limit) and 305 s (canceled, 23 iterations). Two shapes,
  one of them censored at the limit, do not identify a fixed and a per-iteration part.
- All duration statistics are exploratory.

## Quantum Inspire probes

- Expected fraction: `shots on the declared string / shots`, Wilson interval. The build derives each completed
  circuit's string by statevector simulation and requires it to equal the declared one. Bit order: the asymmetric
  circuits `ry-x-baseline` (qubit 0 leftmost) and `tuna-x-q11` (qubit 0 rightmost) return the declared majority.
- QX: two circuits give 256/256. `qx-gate-max` failed and has no shots; it is skipped, not read as zero.
- Ry: `ry-x-baseline` gives 256/256. `ry-gate-max` gives 217/256 where the noiseless value is 1. The emulator is no
  noiseless twin, so this is an exploratory reading and not a test of the circuit translation. Counted from the retained histogram, the wrong reads fall on qubits 0, 1, 2, 3 and 8
  (7, 8, 4, 9 and 22) and on none of 4 to 7. Qubits 0 to 3 and 8 are those that carry a CNOT target or a
  superposition.
- The [Ry emulator note](../../notes/quantum_inspire/ry-emulator.md) measures the noise on 2026-10-17: one CNOT on
  `10` leaves the target unflipped in 24 of 1024 shots (2.3 %), Bell pairs carry 0.6 % and 1.5 % of `10`, and a
  10-CNOT program puts 77 of 1024 shots (7.5 %) on wrong strings. `ry-gate-max` holds 6 CNOT gates and reads wrong in
  39 of 256 shots (15.2 %), above the 10-CNOT program. The programs differ in width and gates, so the CNOT count alone
  fixes no expected rate; a wrong translation of one gate is not excluded.
- Tuna-17: idle 164/256, gate cover 153/256, X on q11 158/256 on the full string. Per-qubit wrong reads are in
  `estimates.read_one`. Idle mixes preparation and readout error; X on q11 adds one gate. The gate-cover excess over
  idle confounds gate and readout error. No hardware limit is preregistered.

## Replicated q11 on Tuna-17

- The 06:30 and 07:00 batches: all three jobs of each fail with "No space left on device". They return no shots.
- The 08:50 batch: `witness-a` fails; `witness-b` and `readout-0` return 16,384 shots each.
- With `m4` and `m11` the read-1 frequencies of the two selectors, the partial term is
  `p_b1 - p_b2 = m11 - m4`, with variance `(m4(1-m4) + m11(1-m11) - 2 cov) / n`. It gives 0.0007 (se 0.0055).
- The ideal values of `witness-b` are m4 = 0.5 and m11 = 1. The device reads m4 = 0.516 and m11 = 0.517. The region-2
  dark selector therefore does not read dark, and the near-zero term does not indicate agreement with the model.
- The circuit file holds 177 CZ gates, 81 in region 1 and 96 in region 2. The dark selector keeps
  2 (0.517) - 1 = 0.034 of its ideal contrast of 1, the reading of a nearly mixed qubit. `readout-0` reads the same qubit
  wrong in 0.018 of shots, so readout alone does not cause it. The record does not separate gate error from idling.
- `readout-0` reads m4 = 0.011 and m11 = 0.018.
- Prediction: the [replicated design](../../design/tuna17-matched-response-replicated.md) needs 12 replicates and the
  residual of both witnesses. Neither exists, so the rule gives no verdict.

## What the records cannot answer

Within-iteration drift on Quandela, where the records keep histograms only, the origin of the Ascella job-to-job difference, the Ry gate-set deviation, a duration law
for either provider, and the matched-response residual.
