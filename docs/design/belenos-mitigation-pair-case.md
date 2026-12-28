# Belenos mitigation-pair case

**Status, 2026-12-28: rebuilt as three jobs, not approved, nothing submitted.** Three qpu:belenos jobs: the
`mitigations` key omitted, `mitigations: []`, the key omitted.
[scripts/belenos_mitigation_pair.py](../../scripts/belenos_mitigation_pair.py) builds the frozen requests in
`results/quandela/cases/belenos_mitigation_pair/`, checks them and reads the collected runs. The first form had two
jobs; a reviewer showed that a drift of 4 % between the two lit modes would move its reading by the width of a band.
The owner's answer of 2026-12-28 asks for the third job and approves none.

## Question

Does the server's default, DetectorBalancing, still divide each mode's count by the calibration's `t_out`?

The [retained runs](../evidence/belenos-mitigation-pair/README.md) show that it did on 2026-11-28 (`mosaiq-belenos`
2.9.5, server Perceval 1.3.0). The surface reads of 2026-12-22 and 2026-12-27 give 2.10.1.1 and Perceval 1.3.2, the
library that holds DetectorBalancing, and declare the same default list, `[DetectorBalancing]`. No retained pair
since that change differs in the key, and the retained lit-mode ratios do not decide it. The pair tests **today's
default only**. It says nothing about which processing October, November or December results passed through.

The server accepts `[]`: 48 retained qpu:belenos jobs sent it, the latest on 2026-12-14.

## What the job adds

Either answer keeps one operating rule: send `[]` where counts are compared. The job adds how to read the default
counts already retained and yet to come from software 2.10.1.1: corrected by `t_out` or not.

## Why the chip has to answer

The processing runs in the service. Perceval's offline DetectorBalancing at unit-efficiency detectors is the identity,
so no local run shows what the server does.

## Design

- Each job repeats `belenos_input_override/override`: the circuit of belenos_mesh job-16 byte for byte, seeds 46667
  and 20 in turn, `input_mode` 20, six settings of 10,000 samples. The payload differs from the retained December body
  in the job name alone, and between the arms in the job name and `mitigations: []`.
- No new seed: both are identifiers of retained meshes.
- Order: default, `[]`, default, back to back. Each submit passes only after the job before it ends, since an open job
  counts as 300 s against the month.
- A setting 0 outside the pass band on its own mesh opens its job badly: settings 0 and 1 then leave all three jobs.

**Observable.** `k` in log(default share / `[]` share), the default share from both outer jobs, = c_mesh - k log
`t_out` on modes 20 to 23 of both meshes, with one intercept a mesh and the `t_out` of the first plan. The error of a mode
is the scatter between settings of the retained default runs or of the arm itself, whichever is larger. **Drift** is the
same `k` read from the first default job over the last. A drift that runs one way moves `k` by at most half of it, so the
verdict needs `k` and `k` plus and minus half the drift in one band.

**Prediction.** `k` is 1. At the `t_out` of 2026-12-27 (94.2, 107.7, 115.1, 104.5 on modes 20 to 23) the default over
`[]` share then moves against mode 21 by 1.14 on mode 20, 0.94 on mode 22 and 1.03 on mode 23. **Falsifier:** `k`
outside 0.7 to 1.3.

| Reading | Rule | What changes |
|---|---|---|
| divides | `k` within 0.3 of 1 | a default count of software 2.10.1.1 is a count divided by `t_out` and redrawn |
| does not divide | within 0.3 of 0 | 2.10.1.1 changed the default; its counts are read as served |
| another processing | any other `k` | the default does something unread; comparisons use `[]` |
| not read | standard error above 0.12, a drift beyond 0.5 in size, or `k` and `k` plus and minus half the drift in different bands | nothing |

**Calibration of the reading** (computed, retained off-cone jobs of 2026-11-28, mesh 500c4fab). Those three jobs stand in
the order of this case, and that server divided. The reading gives `k` 0.95 ± 0.07 with a drift of -0.03: divides. The
whole rule would void them, since their routing misses the pass band of 0.20. With the retained scatter alone `k` was
0.85; mode 20 of that mesh scatters more, which the scatter of the arm now carries. The bands of 0.3 were set on the
earlier figure and stay.

**What the rule does under drift and noise** (simulated, [record](../evidence/belenos-mitigation-pair/drift_and_noise.json)).
Modes 20 and 21 move against each other between settings (correlation -0.86 to -1.0), which the simulation carries and the
fit leaves out, so the stated error is too small. Most wrong band for a true `k` of 1 or 0:

| Case | `t_out` of 2026-12-28 | of 2026-12-27 | of 2026-12-22 |
|---|---:|---:|---:|
| one-way drift up to 1.2, any place | 0.2 % | 0.7 % | 2.3 % |
| jobs 2 to 10 times as noisy as the retained ones | 3.4 % | 2.6 % | 1.0 % |
| each job shifted as a whole by as much as its settings scatter | 2.8 % | 8.1 % | 9.8 % |

The gate therefore admits a day like 2026-12-28 and neither of the others. On such a day a quiet series is read, a drift
of 0.35 leaves 44 % unread and one of 0.5 leaves 84 %. A model bias of 0.15 in `k` is not simulated in the record; a
reviewer found 5 to 11 % for it.

**Secondary, no verdict.** Dark light, default over `[]`, with modes 22 and 23 apart from the other dark modes. The
dark light measured in December is 0.042 and 0.040 of the one-click counts, and modes 22 and 23 hold over 80 % of it.
A division predicts 0.89 ± 0.04 (14a96ca6) and 0.89 ± 0.03 (29dc6ef8) on modes 22 and 23, and 1.02 ± 0.23 and 1.04 ±
0.19 on the other dark modes. The factor 1.3 once proposed on dark light could not be reached.

**Void.** A judged setting with a distance from ideal above 0.20 (the pass band of the input-override case), a mesh
other than the seed's retained one, a full mesh digest that differs between the jobs, a `t_out` of modes 20 to 23 that
moves by more than 1 % between the three plans, a job that does not complete, a missing setting, or a counts check that
fails.

**Power** (computed by `--power`, record [power.json](../evidence/belenos-mitigation-pair/power.json)). The relative
scatter of a mode's share between settings, pooled over the November and December default runs, is 0.011, 0.019, 0.072
and 0.111 on modes 20 to 23. At December's `t_out`, `k` has standard error 0.10 with three settings a mesh and job and
0.12 with two, so 1 and 0 lie 8 to 10 standard errors apart. At the `t_out` planned on 2026-12-28T06:05Z (102.3, 123.3,
109.4, 98.9 on modes 20 to 23) the standard error is 0.06.

**Stop before the send.** The error of `k` depends on the spread of the day's `t_out`. `--gate PLAN.json` reads the
saved plan output and refuses above 0.07.

**Stop between the jobs.** `--next PLAN.json RUN...` reads the runs so far and the plan of the next job, and refuses
when any void rule already holds. `collect` alone does not stop: it exits 0 for a job that ended in an error.

## Limits

- The outer jobs show a drift that runs one way. A jump that comes and goes within the middle job stays unseen and can
  give a wrong verdict: 4 % on mode 20 alone moves `k` by about 0.3.
- The service may divide by a calibration that it reads when the job runs. The plans before each job bound a change of
  `t_out` to the minutes between them and do not show the value that was used.
- `submit` refuses a second send by the receipts in the case directory. Another checkout does not have them: the
  series is sent from this worktree only.
- One night, one input, two meshes of one error pattern (correlation 0.999): one line of evidence.

## Budget

| Basis | A job | Three |
|---|---:|---:|
| retained job of the same shape (3733c348) | 43 s | 129 s |
| runbook rate, the figure the plan sends | 51.96 s | 155.88 s |
| slowest retained rate | 65.76 s | 197.28 s |

309 s are left in December (`qd_platform.py month`, read 2026-12-28). The cap is 90 s a job, 270 s in all; the
credit ceiling is 1.02 a job.

## Records stay private

**Open: the repository has no mechanism that keeps a run out of its checkout.** The publication hold (owner,
2026-12-24) keeps a new run out of this public repository. The runner accepts case directories under
`results/quandela/` alone, and `collect` writes into them. `.gitignore` keeps git from adding the receipts and results
of this series, and nothing more: they sit in the worktree, and `git worktree remove` deletes ignored files without
refusing. They are copied to a private store, named by the owner, before the worktree is removed. A month count in
another checkout then rests on an older usage report and reads the seconds left low, not high.

## Digests

| Job | cases.json sha256 |
|---|---|
| `default_1` | `f70e283b9720a55edeaf8426054c8215d28bd3b210b646111d71b5e30568470f` |
| `empty` | `17f4307aefad99f967c963a1e04a8715d303b90e2e518a0afd52df128170301e` |
| `default_2` | `4df70a1fe0c84014a177f016c349091378abe37dfc42b1381370f2c723a931c2` |

All three planned read-only on 2026-12-28 (HOM 88.6 %, empty queue, no open job). `qd_surface.py diff` exits 1 against
its 2026-11-27 baseline because the five processor fields returned and the server versions rose.

## Procedure

On the owner's approval, from the worktree, with the environment of the Quandela procedure, `A` the quoted approval and
`T` a scratch directory:

```sh
C=results/quandela/cases/belenos_mitigation_pair
F="--platform qpu:belenos --max-credits 1.02 --expected-seconds 51.96 --per-job-credits 1 --admit-status running"
done=
for job in default_1 empty default_2; do
    "$PYTHON" scripts/qd_platform.py plan "$C/$job" $F > "$T/$job.json" || exit 1
    "$PYTHON" scripts/belenos_mitigation_pair.py --gate "$T/$job.json" || exit 1
    [ -z "$done" ] || "$PYTHON" scripts/belenos_mitigation_pair.py --next "$T/$job.json" $done || exit 1
    "$PYTHON" scripts/qd_platform.py submit "$C/$job" $F --approval "$A" || exit 1
    "$PYTHON" scripts/qd_platform.py collect "$C/$job" || exit 1
    done="$done $C/$job"
done
"$PYTHON" scripts/belenos_mitigation_pair.py --read $done
```

If a step dies between a send and its result, do not start the loop again, since `submit` refuses the sent job. Run
`qd_platform.py recover` and `collect` on that job's directory, then the remaining turns of the loop by hand with `done`
holding the finished jobs in order.
