# Written case: twirl targets of the complex map's residual offset, on ibm_kingston

Status: approved by the owner on 2026-11-30 after the red-team review: "1105 red team with neon, resolve issues and
findings: approved to run". The review (agy Neon low) found two gaps, resolved below: jobs after the first were not
bound to its placement, and rule 3 had no drift control and an unclassified outcome. Each job is a binding dry run and
`--submit` back to back through `scripts/approved_run.sh`, with this check, run from `gororoba_quantum/`:

```sh
"$PYTHON" ../scripts/pathion_kernel_map_check.py pathion_complex_kernel_map 4 20 &&
  "$PYTHON" ../results/live/2026-11-30T074018.802086Z/same_placement.py
```

`same_placement.py` admits a fresh plan only when it places the same replicas on the same qubits, with the same
per-member cz counts and the same compiled archive, as the baseline dry run beside this file. A recalibration that moves
the placement therefore stops every job before its send (exit 1), never after.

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
3. **Measurement term.** First the drift control: the paired difference c(e_1 + e_3)[job 6] - c(e_1 + e_3)[job 2] is the drift D. If D's interval excludes 0, or |D| is at least half of |job 4 - job 2|, rule 3 is reported as undecided (drift). Otherwise, on the paired difference c(e_1 + e_3)[job 4] - c(e_1 + e_3)[job 2]:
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
