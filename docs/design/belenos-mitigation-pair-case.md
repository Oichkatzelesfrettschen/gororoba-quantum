# Belenos mitigation-pair case

**Status, 2026-12-27: written, not approved, nothing submitted.** Two qpu:belenos jobs, one with `mitigations: []` and
one with the key omitted. [scripts/belenos_mitigation_pair.py](../../scripts/belenos_mitigation_pair.py) builds the
frozen requests in `results/quandela/cases/belenos_mitigation_pair/`, checks them and reads the collected runs. The
owner's answer of 2026-12-27 asked for this case and approves no job.

## Question

Does the server's default, DetectorBalancing, still divide each mode's count by the calibration's `t_out`?

The [retained runs](../evidence/belenos-mitigation-pair/README.md) show that it did on 2026-11-28 (`mosaiq-belenos`
2.9.5). The software reads 2.10.1.1 now, and the plan's surface read declares the same default. The December lit-mode
ratio moves as a division predicts, but the control of that comparison, October to November, failed. The pair tests
**today's default only**. It says nothing about which processing October, November or December results passed through.

## Why the chip has to answer

The processing runs in the service. Perceval's offline DetectorBalancing at unit-efficiency detectors is the identity,
so no local run shows what the server does.

## Design

- Each job repeats `belenos_input_override/override`: the circuit of belenos_mesh job-16 byte for byte, seeds 46667 and
  20 in turn, `input_mode` 20, six settings of 10,000 samples. The payload differs from the retained December body in
  the job name alone, and between the two arms in the job name and `mitigations: []`.
- No new seed: both are identifiers of retained meshes.
- Order: `[]` first, then the default, back to back. The second submit passes only after the first job ends, since an
  open job counts as 300 s against the month.
- A setting 0 that fails opens its job badly: settings 0 and 1 then leave both arms.

**Observable.** `k` in log(default share / `[]` share) = c_mesh - k log `t_out` on modes 20 to 23 of both meshes,
with one intercept a mesh, standard errors from the difference between the three settings of a mesh, and the `t_out`
of the default job's plan.

**Prediction.** `k` is 1. At the `t_out` of 2026-12-27 (94.2, 107.7, 115.1, 104.5 on modes 20 to 23) the default over
`[]` share then moves against mode 21 by 1.14 on mode 20, 0.94 on mode 22 and 1.03 on mode 23.

| Reading | Rule | What changes |
|---|---|---|
| divides | `k` within 2 standard errors of 1 and more than 2 above 0 | default counts of December and later are multiplied by `t_out` before a comparison; the December to November factor on modes 22 and 23 stays near 0.74, and no mitigation explains it |
| does not divide | within 2 of 0 and more than 2 below 1 | 2.10.1.1 changed the default; the December counts are then no reweighted estimate, and the factor on modes 22 and 23 is 0.6 |
| another processing | more than 2 from both | the default does something unread; comparisons across dates use `[]` |
| not read | neither rule, or a standard error above 0.25 | nothing |

The December rows assume that the server of 2026-12-22 behaved as today's.

**Secondary, no verdict.** Dark light, default over `[]`, with modes 22 and 23 apart from the other dark modes. The
dark light measured in December is 0.042 and 0.040 of the one-click counts, and modes 22 and 23 hold over 80 % of it.
The predicted ratio is near 0.9, so the factor 1.3 once proposed on dark light could not be reached.

**Void.** A judged setting with a distance from ideal above 0.20 (the pass band of the input-override case), a mesh
other than the seed's retained one, or a counts check that fails.

**Power** (computed by `--power`, record [power.json](../evidence/belenos-mitigation-pair/power.json)). The relative
scatter of a mode's share between settings, pooled over the November and December default runs, is 0.011, 0.019, 0.072
and 0.111 on modes 20 to 23. With three settings a mesh and arm, `k` has standard error 0.11 at December's `t_out`, so
1 and 0 lie 9 standard errors apart. The `[]` arm's scatter is assumed equal to the default arm's, which carries the
drawn noise of the regeneration and is therefore the larger.

## Limits

- Drift between the two jobs is not measured: two jobs give no bracket. The off-cone jobs of 2026-11-28 agreed within
  1 % on lit modes across a bracket of minutes, one date and one server version.
- One night, one input, two meshes of one error pattern (correlation 0.999): one line of evidence.

## Budget

| Basis | A job | Both |
|---|---:|---:|
| retained job of the same shape (3733c348) | 43 s | 86 s |
| runbook rate, the figure the plan sends | 51.96 s | 103.92 s |
| slowest retained rate | 65.76 s | 131.52 s |

309 s are left in December (`qd_platform.py month`, read 2026-12-27). The cap is 90 s a job; the credit ceiling 1.02.

## Records stay private

The publication hold (owner, 2026-12-24) keeps a new run out of this public repository. No mechanism of the repository
stores a run elsewhere: the runner accepts case directories under `results/quandela/` alone, and `collect` writes
into them. `.gitignore` therefore lists the receipts and results of this series, so `git add` refuses them. They exist
in the worktree only, and removing the worktree deletes them, so they move to private storage first.

## Digests

| Arm | cases.json sha256 | body sha256 without `process_id` |
|---|---|---|
| `[]` | `41165ceafd1573be04ef858fb87464b2fd7f77918134b74f606d2f5113680c64` | `20078c3683b939bcee37a79616d1da322a3287617104b1fa6a86b96cc552a6c1` |
| default | `102d4052f926015ed10323028c55a3facac3abbb16ec6527c5a348896d4c6d14` | `c73bf73043438d05a9e10bd5dc5d6976189626097a7e7ace8ed47d256e4af848` |

Both planned read-only on 2026-12-27 (status `running`, HOM 88.2 %, no open job). `qd_surface.py diff` exits 1 against
its 2026-11-27 baseline because the five processor fields returned and the server versions rose.

## Procedure

On the owner's approval, from the worktree, with the environment of the Quandela procedure and `A` the quoted approval:

```sh
C=results/quandela/cases/belenos_mitigation_pair
F="--platform qpu:belenos --max-credits 1.02 --expected-seconds 51.96 --per-job-credits 1 --admit-status running"
"$PYTHON" scripts/qd_platform.py submit $C/empty $F --approval "$A"
"$PYTHON" scripts/qd_platform.py collect $C/empty
"$PYTHON" scripts/qd_platform.py submit $C/default $F --approval "$A"
"$PYTHON" scripts/qd_platform.py collect $C/default
"$PYTHON" scripts/belenos_mitigation_pair.py --read $C/empty $C/default
```
