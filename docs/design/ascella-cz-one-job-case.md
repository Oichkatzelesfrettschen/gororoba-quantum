# Ascella CZ gate: does the serving mesh set the outcomes?

Written case for one qpu:ascella job of 60 settings, about 217 s of the 600 QPU seconds a month. Nothing is sent. The owner chose the one-job design on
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

- Each setting takes 24,000 samples. The stored jobs took 3.07 s a setting at 4,000 samples and 3.72 s at 27,583, so six times the counts of the earlier design cost
  about 33 s more.
- The job runs six rounds of the eight settings, one new seed a setting in each round, in an order from the ANU draw. An anchor sits in the middle of every five settings, so a
  drift that peaks between two anchors moves seeds and anchors alike.
- Observable: the four eligible outcomes of a setting (one click on each rail pair).

## Readings, fixed before any run

| Condition | Reading | What follows |
|---|---|---|
| at least two settings differ between their seeds, and the scatter ratio is 2.5 or more | the serving mesh sets the outcomes | a gate score on Ascella needs several seeds; one-seed scores carry the mesh spread as error |
| no setting and no anchor differs | no mesh dependence seen | the difference of the tomographies is drift; one-seed scores stand |
| any other pattern, or an incomplete job | undecided | nothing |

- Each setting is tested at 0.01 / 8 and each anchor at 0.01 / 4, by a homogeneity test whose p-value comes from 100,000 tables drawn from the exact conditional null.
- The scatter ratio divides the scatter of the seeds, without the setting that scatters most, by the scatter of the anchors or by pure counting, whichever is larger. One bad
  setting therefore cannot give the first reading.
- The anchors are also compared with their counts of 2026-11-09, only on the mesh of that day and within one point of its HOM (88.42 %). Every seed that ran twice on Ascella
  returned the identical mesh, up to eleven days apart. The maintenance and the newer compiler of December can end that.
- The two truth-table scores are reported beside the reading.

Prediction: the serving mesh sets the outcomes.

## What the job can see

From 20,000 synthetic jobs a row (`power.json`). A spread is the standard deviation of the fraction of correct outcomes; the stored runs give 0.018 over twelve settings and
0.029 over the four truth-table ones.

| What changes the outcomes | Reads "mesh" | Reads "none seen" | Undecided |
|---|---:|---:|---:|
| nothing | 0.000 | 0.982 | 0.018 |
| the mesh, spread 0.018 | 0.924 | 0.000 | 0.076 |
| the mesh, spread 0.029 | 1.000 | 0.000 | 0.000 |
| the mesh, spread 0.029, and a steady change of 0.03 | 0.959 | 0.000 | 0.041 |
| the mesh, spread 0.029, and time, spread 0.010 | 0.942 | 0.000 | 0.058 |
| the mesh, spread 0.029, on the four settings that need interference alone | 0.874 | 0.000 | 0.126 |
| time, setting to setting, spread 0.010 | 0.004 | 0.011 | 0.985 |
| time, setting to setting, spread 0.018 | 0.025 | 0.000 | 0.975 |
| time, setting to setting, spread 0.029 | 0.043 | 0.000 | 0.957 |
| a steady change of 0.03 or 0.06, one or two waves, or one bad setting | 0.000 | 0.007 or less | 0.993 or more |
| photon quality, 1.5 points from setting to setting | 0.068 | 0.000 | 0.932 |
| weight of one rail, spread 0.12 | 0.008 | 0.002 | 0.990 |

The rows start from one correct fraction of 0.87. With the fractions of the forecast (0.77 on the interference settings, 0.98 on the others) the row of 0.018 reads 0.999.

The ratio 2.5 and the samples were chosen on this model before any run. A first design with its anchors in three blocks read "mesh" in 69 to 96 % of jobs under one or two waves
of drift (review of 2026-12-22), which the spread anchors remove. A change that moves the seeds of the settings and spares the anchors would still read as "mesh".

## The 90 % rule

The strategy asks two-photon blocks to wait for a HOM above 90 %. None of the 55 retained submissions reached it (86.54 to 89.10 %). This case lifts the rule for itself, since every
deciding comparison lies inside one job. A floor of 85 % replaces it, just below the least stored value, since a weaker source shows too little interference. The rule stays for
other cases.

## Budget

217 s expected and 280 s when every setting runs to its shot cap at the transmittance of the stored read; the job is cut at 300 s, and a cut job is undecided. A month grants 600 s, shared with Belenos.
`plan` prints a ceiling of 3.4 credits, the unit of the earlier plan.

## Limits

- Eight product inputs of one gate on one chip. The job gives no process fidelity.
- A recalibration can change the meshes of the November seeds. The comparison over weeks is then empty, and the main reading stands.
- A fast fluctuation of the photon quality reads as "mesh" in up to 7 % of the synthetic jobs.

## Procedure

When Ascella reads available or running: `--check`, `qd_surface.py diff`, `qd_usage` for the seconds left, then `qd_platform.py plan` with `--platform qpu:ascella --max-credits 3.4 --expected-seconds 217 --per-job-credits 1 --admit-status running`, its output
saved and held by `scripts/ascella_cz_one_job_case.py --admit PLAN`: it refuses a HOM below 85 % and a transmittance at which the shot cap passes 300 s (about 4.6 %; the read of
2026-12-22 is 4.84 %, 294 s). On the owner's quoted approval, `submit`
with the same arguments and `collect`. Then `scripts/ascella_cz_one_job_case.py --analyze RUN`.
