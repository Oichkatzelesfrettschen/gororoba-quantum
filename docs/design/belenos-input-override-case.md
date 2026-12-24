# Belenos input-override case

**Result, 2026-12-22: naming the input mode that the circuit already uses works after a load of another mesh.** Job 3733c348 ran on the owner's approval at 21:01Z (HOM 88.6 %, 43 s). All six settings passed at 0.064 to
0.082 from the ideal, so the control job was not sent. The reading refutes the prediction below.

The case was written for one qpu:belenos job of about 52 s, and a second of the same length that is sent only when the first reads wrong. [scripts/belenos_input_override.py](../../scripts/belenos_input_override.py) builds
the frozen requests in `results/quandela/cases/belenos_input_override/`, checks them and reads the collected runs. It carries out the next check that the
[replay case](belenos-job16-replay-case.md) names.

## Question

Does naming the input mode in each setting of a job still route the photon correctly?

One job reads several columns of a matrix block when each setting names its own input mode. In the three jobs of 2026-11-28 that did so, all 45 settings from mode 20 of
mesh 29dc6ef8 read a wrong routing. Without the field, all 16 retained settings that followed another mesh in their job read it correctly
([opening states](../evidence/quandela/opening-states/README.md)). The failing jobs also switched between two input modes, so the field and the switching are
confounded. The answer decides whether a Belenos job may pack inputs, or needs one job, or a preparation inside the mesh, for each.

## Why the chip has to answer

The fault is in the service or the chip. No simulator shows it: sim:belenos serves other meshes and returns the ideal one, and random mesh error of the
measured size does not reach the failing states ([noise model](../evidence/quandela/noise-model/README.md)). Retained jobs that name inputs on a parameterized mesh
(belenos_mesh job-02 to job-07, October) routed near their ideal, on other meshes and before the outage. No retained job names the input mode on this fixed circuit
without also switching it.

## Design

- Six settings of 10,000 samples on the circuit of belenos_mesh job-16, byte for byte, with seeds 46667 and 20 in turn. The first setting loads the other mesh, so every
  seed-20 setting follows a load.
- The override job adds `input_mode` 20, the mode the circuit already uses, to every setting. Nothing else differs from the control job. The
  control differs from the retained replay in its length, its starting seed and its cap of 90 s; the replay reads its four such settings at 0.11 to 0.13.
- Setting 0 opens the job, the position that fails for reasons of its own. It is reported and decides nothing; when it does not pass, setting 1 is left out too.
- Observable: `tvd_cone_from_ideal` of the judged settings. A setting passes at or below 0.20 and fails at or above 0.50; no retained
  setting lies between 0.165 and 0.619.

| Override job | Control job | Reading | What changes |
|---|---|---|---|
| every judged setting passes | not sent | override works | the switching between inputs is the next suspect; one fixed input may be named |
| every judged seed-20 setting fails | every judged setting passes | override breaks the routing | no Belenos job names input modes; the skill and strategy notes say so |
| every judged seed-20 setting fails | the same | chip or service | the chip no longer routes this mesh as in November; the retained healthy settings lose their value as a reference |
| any other pattern | | undecided | nothing |

The job also bears on the size of an opening. In jobs without the override all six openings at 10,000 samples failed and both at 1,500 passed; the three failing
openings at 1,500 sit in override jobs. If the override breaks the routing, those three say nothing about the size and the rule stands at eight of eight. If the override
works, the opening of 2026-11-28 at 1,500 samples counts against it.

A judged void or intermediate setting on mesh 14a96ca6 makes its job undecided, since the setting after it then has no known predecessor. Prediction,
recorded before any job: the override breaks the routing. Its rival is the switching between inputs, which the October jobs keep alive.

## Budget

52.0 s a job at the runbook rate and 65.8 s at the slowest retained rate, so at most 132 s of the 600 QPU seconds a month. The manifest caps the
job at 90 s, in case the service reserves the whole cap at launch. `plan` prints a ceiling of 1.02 credits, the unit of the earlier
plan.

## Limits

- The reading "chip or service" also covers an effect of the 90 s cap, which no retained job used.
- One mesh, one input mode, one circuit. A pass leaves the switching untested.
- The override job is read first against a control of 2026-11-28. A change of the chip since then is told apart only when the control job runs.
- A fault that comes and goes with rate q gives "override breaks the routing" by chance with probability q (1 - q), at most 0.25, and a later job inherits the state
  of the one before it. A report to the provider therefore waits for a second pair with the control job first.

## Procedure

Before each job: `qd_surface.py diff`, `qd_usage` for the seconds of the month, then `qd_platform.py plan` with
`--admit-status running`; the platform must read available or running (it read calibration on 2026-12-22 at 20:07Z). On the owner's quoted
approval, `submit` with `--platform qpu:belenos --max-credits 1.02 --expected-seconds 51.96 --per-job-credits 1 --admit-status running` and `collect`. Then
`scripts/belenos_input_override.py --read RUN [CONTROL_RUN]`, whose `send_control` says whether the second job is due.

## What the result changes

| Setting | Mesh | Distance from ideal | Verdict |
|---:|---|---:|---|
| 0 (opening, reported only) | 14a96ca6 | 0.076 | pass |
| 1 | 29dc6ef8 | 0.072 | pass |
| 2 | 14a96ca6 | 0.064 | pass |
| 3 | 29dc6ef8 | 0.080 | pass |
| 4 | 14a96ca6 | 0.082 | pass |
| 5 | 29dc6ef8 | 0.069 | pass |

- A Belenos job that opens on another mesh may name one fixed input mode, the one its circuit already uses. An opening on mesh 29dc6ef8 with the field, and a named mode
  that differs from the circuit's, are untested.
- The switching between modes 20 and 22 is the next suspect for the 45 failures of 2026-11-28. A change of the chip since that day is the other: those jobs and this one lie
  24 days apart, and this job holds no switching to compare. The service version of the chip also changed, from mosaiq-belenos 2.9.5 in the last retained
  surface read to 2.10.1.1 in the [read of 2026-12-22](../evidence/quandela/platform-surface-2026-12-22.json). A job that packs several inputs stays untested, and no further job is planned here.
  The [input-switching record](../evidence/quandela/input-switching/README.md) of 2026-12-24 adds that 80 settings of October switched inputs and stayed below the failing range (at most 0.448 from the ideal, against 0.643 and more), on another form of job.
- The opening of job-00 on 2026-11-28, at 1,500 samples, failed before its job had switched anything. It counts against the rule that a small opening is safe only if
  the service prepares settings one by one and the chip has not changed since; neither is shown.

The surface diff before the job exited 1. Its rows were new string fields of a later surface schema, software versions and the maintenance of Ascella; input modes, commands and
the 300 s limit of Belenos were as the case assumes. The usage report rose by 43 s, the duration of the job, and not by its 90 s cap.

Run: `results/quandela/runs/2026-12-22T205956Z-qpu_belenos-belenos_input_override-override`. Read it with `scripts/belenos_input_override.py --read`.
