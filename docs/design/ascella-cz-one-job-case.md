# Ascella CZ gate: does the serving mesh set the outcomes?

Written case for one qpu:ascella job of 60 settings, about 204 s of the 600 QPU seconds a month. Nothing is sent. The owner chose the one-job design on
2026-12-22 and set it to wait for the end of Ascella's maintenance; the submission itself still needs the owner's approval.
[scripts/ascella_cz_one_job_case.py](../../scripts/ascella_cz_one_job_case.py) builds the request in `results/quandela/cases/ascella_cz_one_job/job-00/`, checks it and reads the run.
It replaces the two jobs of the [ensemble case](ascella-cz-compilation-ensemble-case.md), whose gate, settings and eligibility rule it keeps.

## Question

Two stored tomographies agree on the gate score and differ setting by setting ([design study](../evidence/quandela/ascella-cz-designs/README.md)). Every setting had another mesh in
each, but nine days and 0.86 points of HOM lie between them. This job compares meshes minutes apart.

## Why the chip has to answer

The service compiles each setting anew from its seed, and the error of a real mesh is not published. A simulation returns the scatter that is put into it.

## Design

| Block | Settings | What it reads |
|---|---:|---|
| Eight truth-table settings, each under 6 new seeds | 48 | change of the outcomes with the mesh |
| Four settings of 2026-11-09 under their seeds of that day, each at 3 positions | 12 | drift inside the job, and drift over the weeks when the chip returns the same mesh |

- Each setting takes 16,000 samples. The stored jobs took 3.07 s a setting at 4,000 samples and 3.72 s at 27,583, so four times the counts of the earlier design cost
  about 20 s more. They raise the chance to see the smaller stored spread from 0.10 to 0.87 at the threshold used here.
- The anchors open, halve and close the job. Each half holds three seeds of every setting in a random order from the ANU draw.
- Observable: the four eligible outcomes of a setting (one click on each rail pair).

## Readings, fixed before any run

| Condition | Reading | What follows |
|---|---|---|
| every anchor steady, at least one setting differs between its seeds, and the seeds scatter at least 2.5 times as much as the anchors | the serving mesh sets the outcomes | a gate score on Ascella needs several seeds; one-seed scores carry the mesh spread as error |
| every anchor steady, no setting differs | no mesh dependence seen | the difference of the tomographies is drift; one-seed scores stand |
| an anchor moves, the scatter ratio is smaller, or the job is incomplete | undecided | nothing |

Each anchor is tested at 0.01 / 4 and each setting at 0.01 / 8, by the exact conditional test of homogeneity. The four anchors are also compared with their counts of
2026-11-09, only where the chip returns the mesh of that day. The two truth-table scores are reported beside the reading.

Prediction: the serving mesh sets the outcomes.

## What the job can see

From 20,000 synthetic jobs a row (`power.json`). A spread is the standard deviation of the fraction of correct outcomes; the stored runs give 0.018 over twelve settings and
0.029 over the four truth-table ones.

| What changes the outcomes | Reads "mesh" | Reads "none seen" | Undecided |
|---|---:|---:|---:|
| nothing | 0.000 | 0.982 | 0.018 |
| the mesh, spread 0.018 | 0.866 | 0.000 | 0.134 |
| the mesh, spread 0.029 | 0.989 | 0.000 | 0.011 |
| the time, setting to setting, spread 0.010 | 0.013 | 0.099 | 0.887 |
| the time, setting to setting, spread 0.018 | 0.036 | 0.000 | 0.964 |
| the time, a steady change of 0.03 over the job | 0.000 | 0.124 | 0.875 |

The model changes one direction of the outcomes, the correct fraction, by normal amounts. The threshold 2.5 was chosen on this model before any run.

## The 90 % rule

The strategy asks two-photon blocks to wait for a HOM above 90 %. None of the 55 retained submissions reached it (86.54 to 89.10 %). This case lifts the rule for itself, since every
deciding comparison lies inside one job at one photon quality. The HOM is recorded with the run. The rule stays for other cases.

## Budget

204 s expected and 271 s when every setting runs to its shot cap; the job is cut at 300 s, and a cut job is undecided. A month grants 600 s, shared with Belenos.
`plan` prints a ceiling of 2.6 credits, the unit of the earlier plan.

## Limits

- Eight product inputs of one gate on one chip. The job gives no process fidelity.
- A recalibration can change the meshes of the November seeds. The comparison over weeks is then empty, and the main reading stands.
- A fluctuation from setting to setting that the anchors miss reads as "mesh" in at most 4 % of the synthetic jobs.

## Procedure

When Ascella reads available or running: `--check`, `qd_surface.py diff`, `qd_usage` for the seconds left, then a new shot estimate if transmittance fell below 4.8 %. Then
`qd_platform.py plan` with `--platform qpu:ascella --max-credits 2.6 --expected-seconds 204 --per-job-credits 1 --admit-status running`. On the owner's quoted approval, `submit`
with the same arguments and `collect`. Then `scripts/ascella_cz_one_job_case.py --analyze RUN`.
