# Written case: twirl targets of the complex map's residual offset, on ibm_kingston

Status: approved by the owner on 2026-11-30 after the red-team review: "1105 red team with neon, resolve issues and
findings: approved to run". The review (agy Neon low) found two gaps, resolved below: jobs after the first were not
bound to its placement, and rule 3 had no drift control and an unclassified outcome. Each job is a binding dry run and
`--submit` back to back through `scripts/approved_run.sh`, with this check, run from `gororoba_quantum/`:

```sh
"$PYTHON" ../scripts/pathion_kernel_map_check.py pathion_complex_kernel_map 4 20 &&
  REFERENCE=../results/live/2026-11-30T185916.031035Z \
  "$PYTHON" ../results/live/2026-11-30T074018.802086Z/same_placement.py
```

`same_placement.py` admits a fresh plan only when it places the same replicas on the same qubits, with the same
per-member cz counts and the same compiled archive (`isa.qpy.sha256`, which every fresh dry-run directory carries),
as the reference plan. A recalibration that moves the placement or the routing therefore stops a job before its send
(exit 1), never after. Controls: the five re-planned dry runs below are admitted; the PR 1088 decoupling run
2026-11-30T014017.250890Z (same qubits, permuted replicas, other routing) and the 07:40Z baseline are refused, exit 1.

## Re-plan before the first send (2026-11-30T18:59Z)

A fresh dry run of job 1 at 18:59Z kept the 8 replicas on the same qubits but routed pair B and the real twins
differently after a recalibration: 155 cz per replica against 147, and 125 against 117; archive 8b96eaa6... against
2915661b.... The 07:40Z dry runs therefore no longer describe the circuits that would run. Five fresh dry runs replace them
as the binding reference (same flags, seeds and exclusions):

| Arm | Dry run |
|---|---|
| baseline | 2026-11-30T185916.031035Z |
| `--dd XX` | 2026-11-30T190105.948187Z |
| `--dd XX --twirl gates` | 2026-11-30T190148.084154Z |
| `--dd XX --twirl measure` | 2026-11-30T190243.224404Z |
| `--dd XX --twirl` | 2026-11-30T190325.440514Z |

All five share archive 8b96eaa6ccdc and every PUB's per-qubit cz partner order. `precheck.py` on them
(`precheck-2026-11-30T1859Z.json`) reproduces the mechanism the case rests on: measurement-only twirling keeps the
decoupling schedule exactly (15,101 pulses against 15,101; total delay within 0.1 percent; 1,458 template parameters),
and gate twirling and full twirling share one denser schedule (59,028 pulses, 160,512 parameters each). The 07:40Z
numbers below (14,925 and 58,900) stay as the record of the first plan.

## What it measures

The coherent-phase case of PR 1088 left two candidates for the real twin's offset c(e_1 + e_3) that its twirled arm
removed (0.023 [0.003, 0.042] with XX decoupling, 0.007 [-0.002, 0.017] with decoupling and twirling;
`results/live/2026-11-30T012150.797374Z/CASE-approval.md`, "Correction"):

- **Twirling.** The arm twirled gates and measurements together, so a gate term and a measurement term were not separated.
- **Denser decoupling.** Twirling boxes the circuit into layers before decoupling pads it, so the twirled arm also ran about four times the decoupling pulses.

The earlier arms also compiled under different transpiler seeds.

This case removes the seed confound and separates measurement twirling at a fixed decoupling schedule. It runs five jobs on one placement under one transpiler seed:
1. baseline;
2. `--dd XX`;
3. `--dd XX --twirl gates`;
4. `--dd XX --twirl measure` (flag of PR 1105);
5. `--dd XX --twirl`.

The pre-check `precheck.py` (beside this file, output `precheck.json`) rebuilds each arm's program through the runtime's own `prepare()`. It measures, with nothing submitted:

- All five dry runs compile the same ISA circuits: every PUB's per-qubit cz partner order equals the baseline's.
- Measurement-only twirling keeps the decoupling schedule of job 2: 14,925 pulses (x gates beside a delay) against 14,925, and a total delay equal to 0.1 percent. Its templates carry 1,458 parameters.
- Gate twirling (job 3) and full twirling (job 5) share one denser schedule: 58,900 pulses, and 157,248 parameters each.

Job 4 against job 2 therefore isolates measurement twirling at a fixed schedule. Job 5 against job 3 isolates it at the dense schedule. Job 3 against job 2 still confounds gate twirling with denser decoupling. The runtime builds no layered program without randomization, so that confound stays.

Why a noise simulation cannot answer it: the calibrated Aer model is incoherent and gives these circuits a uniform V(y)
(replayed_statistics of PR 1077); the quantity is which device-side mechanism the twirl removes.

## Jobs, shots, seconds

- Account and backend: primary account (370 s remaining at the dry runs, instance sha256 e3de05b6901e), ibm_kingston.
- Settings: 16,384 shots (512 per randomization in the twirled arms), repetition delay 20 us, replica floor 0.5, exclusions 0-4 and 16, `--max-execution-seconds 40` per job.
- Seeds: transpiler seed #272 and simulator seed #273 of draw 2026-11-28T081947Z, shared by every job.
- Placement: the five dry runs place the same 8 replicas on the same qubits (first replica 73, 74, 79, 72, 75, 71; calibration 2026-11-29T23:25:58-08:00).
- Cost reference: the three jobs of PR 1088 billed 11, 11 and 12 s.

| Job | Dry run | Options | Expected billed |
|---|---|---|---|
| 1 | 2026-11-30T074018.802086Z | none | 11 to 13 |
| 2 | 2026-11-30T074110.044558Z | `--dd XX` | 11 to 13 |
| 3 | 2026-11-30T074201.118187Z | `--dd XX --twirl gates` | 11 to 14 |
| 4 | 2026-11-30T074251.004108Z | `--dd XX --twirl measure` | 11 to 14 |
| 5 | 2026-11-30T074340.429803Z | `--dd XX --twirl` | 11 to 14 |
| 6 | as job 2 | `--dd XX` (drift control) | 11 to 13 |

Submission order: 1, 2, 4, 3, 5, 6. Job 4 follows job 2 directly, so the pair rule 3 reads is the closest in time, and
job 6 repeats job 2 last, so the job 6 minus job 2 difference bounds drift over the whole sequence.

Total: expected billed 66 to 81 s, worst case 240 s (six jobs at 40 s), against 370 s with a 20 s reserve.

## Preregistered readout and decision rules

The readout follows `scripts/pathion_complex_map_coherent_record.py` (PR 1100), over non-void replicas. A replica is void when its pair-A visibility c(e_1 + i e_3) + c(e_1 + e_3) is at or below 0. Intervals are Student t at 95 percent over the replicas. Paired differences pair the same replica index, which is the same qubits in every job.

0. **Compilation.** Enforced before each send by `same_placement.py`: the plan's replicas, cz counts and compiled archive equal the baseline dry run's. After collection, each submitted run's `isa.qpy` must share the baseline's per-qubit cz partner order on every PUB. A job that fails enters no comparison.
1. **Resolution.** Each twin pair's pooled c_C + c_R must exceed 4 pooled standard errors. An unresolved job reports and enters no comparison.
2. **Offset present.** In job 2, c(e_1 + e_3) lies more than 2 replica standard errors above 0. Otherwise rules 3 and 4 are reported, not decided.
3. **Measurement term.** On the paired difference c(e_1 + e_3)[job 4] - c(e_1 + e_3)[job 2], gated by the drift D = c(e_1 + e_3)[job 6] - c(e_1 + e_3)[job 2] (paired, same Student t interval). A branch whose job 4 - job 2 interval excludes 0 is decided only when D's interval contains 0 and |D| is below half of |job 4 - job 2|; otherwise it is reported as undecided (drift). The branch whose interval contains 0 needs no drift gate:
   - interval below 0 and job 4's c(e_1 + e_3) within 2 replica standard errors of 0: a measurement-channel term carries the offset at a fixed decoupling schedule;
   - interval below 0 and job 4 more than 2 replica standard errors above 0: a measurement-channel term carries part of the offset;
   - interval containing 0: measurement twirling does not remove it;
   - interval above 0: measurement twirling raises the offset, reported as a surprise.
4. **Dense-schedule arms.**
   - If job 3 brings c(e_1 + e_3) within 2 replica standard errors of 0 while rule 3 fails, the offset goes with gate twirling or the denser decoupling, which this case cannot separate.
   - Jobs 5 and 3 share one schedule. A paired difference of job 5 minus job 3 whose interval excludes 0 adds a measurement term on top.
5. **Replication.** Job 2 against job 1 repeats the decoupling effect on pair B: job 2's pair-B N_C_hat (+i) is closer to 12 than job 1's. This is reported, as on the PR 1088 placement.
6. **Stopping rule.** One job per row, in the submission order above. No resubmission after a failed rule, and exit codes 4 and 5 of `approved_run.sh` are never rerun. A job whose check refuses sends nothing and is reported. A refusal by `same_placement.py` means the calibration moved the placement: the case stops there, and a fresh set of dry runs and a rebound reference go back to the owner.

## Predictions (written before any submission)

- **Rule 3 fails** (measurement twirling alone does not remove the offset). The readout-corrected contrast of PR 1088's DD arm, 0.0230 against 0.0226 raw, argues against a calibrated assignment asymmetry.
- **Job 3 and job 5 both bring the offset to 0 within 2 replica standard errors.** Their paired difference contains 0.
- **Rule 5 holds** on this placement.
- **The drift D's interval contains 0**: job 6 repeats job 2 within the stated replica errors.


## Result (2026-11-30, six jobs submitted 19:06Z to 19:16Z)

Submitted through `approved_run.sh` from commit d44fc34fc, in the order 1, 2, 4, 3, 5, 6; every job exited 0. Job 1 billed
11 s before the rest were sent; the six jobs together spent 68 s (370 s remaining before, 302 s after). Every binding dry
run passed both checks. All six submitted runs carry archive 8b96eaa6ccdc, and `precheck.py` on them
(`precheck-submitted.json`) reproduces the re-planned schedules (15,101 / 15,101 / 59,028 pulses). `readout.py` computes
the rules below into `readout.json`; no replica is void. The readout was corrected after review (both readings of
rule 1, predictions on undecided rules not scored, the exploratory paired differences); the numbers are unchanged.

| Job | Options | Run | c(e_1 + e_3) [95% interval] | Pair-B N_C_hat (+i), pooled |
|---|---|---|---|---|
| 1 | none | 2026-11-30T190654.033086Z | 0.0311 [0.0171, 0.0452] | 10.37 |
| 2 | `--dd XX` | 2026-11-30T190902.960695Z | 0.0182 [-0.0065, 0.0429] | 11.63 |
| 4 | `--dd XX --twirl measure` | 2026-11-30T191025.779596Z | 0.0178 [-0.0024, 0.0380] | 11.92 |
| 3 | `--dd XX --twirl gates` | 2026-11-30T191214.401663Z | 0.0035 [-0.0030, 0.0101] | 12.18 |
| 5 | `--dd XX --twirl` | 2026-11-30T191420.408613Z | 0.0006 [-0.0095, 0.0107] | 12.09 |
| 6 | `--dd XX` (repeat) | 2026-11-30T191603.857846Z | 0.0199 [0.0031, 0.0367] | 11.83 |

- **Rule 0** holds for every job: each run's per-qubit cz partner order equals job 1's on every PUB.
- **Rule 1** names a "pooled standard error" without a formula, and the two readings differ.
  - Over the replica scatter of c_C + c_R, job 1 fails on pair B (3.0 standard errors; the rule asks for 4) and enters no
    comparison, while jobs 2 to 6 resolve every pair (5.1 to 11.5).
  - Over pooled shots, the reading PR 1088's case applied (its baseline counted as resolved with a pair-B replica
    interval of [-29.8, 26.0]), shot noise bounds the standard error of c_C + c_R by 0.0078 at 16,384 shots and 8
    replicas, and every job resolves (job 1's pooled pair-B visibility is 0.20).
- **Rule 2** fails narrowly: job 2's c(e_1 + e_3) is 0.0182 against a bar of 2 replica standard errors, 0.0209. Rules 3
  and 4 are therefore reported, not decided.
- **Rule 3 (reported):** job 4 minus job 2 is -0.0004 [-0.0111, 0.0103]; measurement twirling at the fixed
  decoupling schedule leaves c(e_1 + e_3) where it was. Drift D (job 6 minus job 2) is 0.0017 [-0.0075, 0.0109].
- **Rule 4 (reported):** job 3 lies within 2 standard errors of 0, and job 5 minus job 3 is -0.0029 [-0.0139,
  0.0080].
- **Rule 5** is undecided under the replica reading of rule 1 and holds under the pooled-shot reading: job 2's pair-B
  N_C_hat (11.63) lies closer to 12 than job 1's (10.37).

Exploratory, not preregistered (paired by replica index, `readout.json` "exploratory"): gate twirling moves
c(e_1 + e_3) by -0.0146 [-0.0420, 0.0127] against job 2 and by -0.0164 [-0.0361, 0.0033] against job 6, and full
twirling by -0.0176 [-0.0370, 0.0018] against job 2. Each interval contains 0, so this case does not establish that gate
twirling removes the offset either; it shows a point estimate near -0.015 for the gate arms and near 0 for the
measurement arm.

Predictions: the drift prediction (D contains 0) holds. The predictions on rules 3 and 4 are not scored, since those
rules are reported, not decided. The rule 5 prediction is not scored under the replica reading of rule 1 and holds under
the pooled-shot reading. The reported pattern points away from the measurement channel at a fixed schedule: there the
paired change is -0.0004 with an interval about 0.011 wide. Job 6 alone places the decoupling arm's offset above 0
(interval 0.0031 to 0.0367); pooling jobs 2 and 6 is not a preregistered reading.
