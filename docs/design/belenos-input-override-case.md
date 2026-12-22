# Belenos input-override case

Written case for one qpu:belenos job of about 52 s, and a second of the same length that is sent only when the first reads wrong. No job of it
has been sent; each waits for the owner's approval. [scripts/belenos_input_override.py](../../scripts/belenos_input_override.py) builds
the frozen requests in `results/quandela/cases/belenos_input_override/`, checks them and reads the collected runs. It carries out the next check that the
[replay case](belenos-job16-replay-case.md) names (pool row QPU-43).

## Question

Does naming the input mode in each setting of a job still route the photon correctly?

One job reads several columns of a matrix block when each setting names its own input mode. In the three jobs of 2026-11-28 that did so, all 45 settings from mode 20 of
mesh 29dc6ef8 read a wrong routing. Without the field, all 16 retained settings that followed another mesh in their job read it correctly
([opening states](../evidence/quandela/opening-states/README.md)). The failing jobs also switched between two input modes, so the field and the switching are
confounded. The answer decides whether a Belenos job may pack inputs, or needs one job, or a preparation inside the mesh, for each.

## Why the chip has to answer

The fault is in the service or the chip. No simulator shows it: sim:belenos serves other meshes and returns the ideal one, and random mesh error of the
measured size does not reach the failing states ([noise model](../evidence/quandela/noise-model/README.md)). No retained job names the circuit's own input mode.

## Design

- Six settings of 10,000 samples on the circuit of belenos_mesh job-16, byte for byte, with seeds 46667 and 20 in turn. The first setting loads the other mesh, so every
  seed-20 setting follows a load.
- The override job adds `input_mode` 20, the mode the circuit already uses, to every setting. Nothing else differs from the control job, and nothing but the length
  and the starting seed differs from the retained replay, which reads its four such settings at 0.11 to 0.13.
- Observable: `tvd_cone_from_ideal` of the three seed-20 settings. A setting passes at or below 0.20 and fails at or above 0.50; no retained
  setting lies between 0.165 and 0.619.

| Override job | Control job | Reading | What changes |
|---|---|---|---|
| all three pass | not sent | override works | the switching between inputs is the next suspect; one fixed input may be named |
| all three fail | all three pass | override breaks the routing | no Belenos job names input modes; the skill and strategy notes say so, and a report to Quandela can be drafted |
| all three fail | all three fail | chip or service | the chip no longer routes this mesh as in November; the retained healthy settings lose their value as a reference |
| any other pattern | | undecided | nothing |

Prediction, recorded before any job: the override breaks the routing.

## Budget

52.0 s a job at the runbook rate and 65.8 s at the slowest retained rate, so at most 132 s of the 600 QPU seconds a month. The manifest caps the
job at 90 s, in case the service reserves the whole cap at launch. `plan` prints a ceiling of 1.02 credits, the unit of the earlier
plan.

## Limits

- One mesh, one input mode, one circuit. A pass leaves the switching untested.
- The override job is read first against a control of 2026-11-28. A change of the chip since then is told apart only when the control job runs.
- The settings on mesh 14a96ca6 are reported beside the reading and decide nothing.

## Procedure

Before each job: `qd_surface.py diff`, `qd_usage` for the seconds of the month, then `qd_platform.py plan`; the platform must read available or running. On the owner's quoted
approval, `submit` with `--platform qpu:belenos --max-credits 1.02 --expected-seconds 51.96 --per-job-credits 1 --admit-status running` and `collect`. Then
`scripts/belenos_input_override.py --read RUN [CONTROL_RUN]`, whose `send_control` says whether the second job is due.
