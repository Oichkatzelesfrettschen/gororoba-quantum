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
- The job runs six rounds of the eight settings, one new seed a setting in each round, in an order from the ANU draw. Every five settings hold one anchor at a drawn place, so a
  drift with any period moves seeds and anchors alike.
- Observable: the four eligible outcomes of a setting (one click on each rail pair).

## Readings, fixed before any run

| Condition | Reading | What follows |
|---|---|---|
| at least two settings differ between five of their seeds, and the scatter ratio is 1.5 or more | the serving mesh sets the outcomes | a gate score on Ascella needs several seeds; one-seed scores carry the mesh spread as error |
| no setting differs between its six seeds and no anchor differs | no mesh dependence seen | the job detects no change with the mesh, and the table below says which changes it would have shown. It sets no upper bound: a rare bad mesh can be missing from 48 seeds. One-seed scores keep an open mesh error |
| any other pattern, a setting whose six seeds return fewer than six meshes, or an incomplete job | undecided | nothing |

- Each setting is tested at 0.01 / 8 and each anchor at 0.01 / 4, by a homogeneity test whose p-value comes from 100,000 tables drawn from the exact conditional null.
- The first reading takes each setting without its most extreme seed. Retained Ascella jobs hold single settings that fall by 0.04 to 0.10 on one mesh, and two of them would
  otherwise read as a mesh effect.
- The scatter ratio divides the scatter of those five-seed tables, without the setting that scatters most, by the scatter of the anchors or by pure counting, whichever is larger.
- The anchors are also compared with their counts of 2026-11-09, only on the mesh of that day and within one point of its HOM (88.42 %). Every circuit that ran
  twice with the same parameters and seed on Ascella returned the identical mesh, up to twelve days apart. The maintenance and the newer compiler of December can end that.
- The two truth-table scores are reported beside the reading.

Prediction: the serving mesh sets the outcomes.

## What the job can see

From 20,000 synthetic jobs a row (`power.json`). A spread is the standard deviation of the fraction of correct outcomes; the stored runs give 0.018 over twelve settings and
0.029 over the four truth-table ones.

| What changes the outcomes | Reads "mesh" | Reads "none seen" | Undecided |
|---|---:|---:|---:|
| nothing | 0.000 | 0.981 | 0.019 |
| the mesh, spread 0.018 | 0.852 | 0.000 | 0.148 |
| the mesh, spread 0.029 | 1.000 | 0.000 | 0.000 |
| the mesh, spread 0.029, and a steady change of 0.03 | 0.909 | 0.000 | 0.091 |
| the mesh, spread 0.029, and time, spread 0.010 | 0.891 | 0.000 | 0.109 |
| the mesh, spread 0.029, on the four interference settings alone | 0.811 | 0.000 | 0.189 |
| the mesh, spread 0.018, on the four interference settings alone | 0.143 | 0.002 | 0.855 |
| the mesh, spread 0.029, on two settings alone | 0.267 | 0.000 | 0.733 |
| the mesh, one seed of every setting moved by 0.067 | 0.000 | 0.000 | 1.000 |
| time, setting to setting, spread 0.010 | 0.004 | 0.013 | 0.983 |
| time, setting to setting, spread 0.018 | 0.023 | 0.000 | 0.977 |
| time, setting to setting, spread 0.029 | 0.031 | 0.000 | 0.969 |
| a steady change, a step, or one to twelve waves | 0.007 or less | 0.007 or less | 0.983 or more |
| one to four bad settings, moved by 0.04 to 0.15 | 0.011 or less | 0.000 | 0.989 or more |
| photon quality, 1.5 points from setting to setting | 0.051 | 0.000 | 0.949 |
| weight of one rail, spread 0.12 | 0.007 | 0.002 | 0.991 |
| time, spread 0.018, on the four settings that no anchor repeats | 0.176 | 0.001 | 0.823 |

The rows start from one correct fraction of 0.87. With the fractions of the forecast (0.77 on the interference settings, 0.98 on the others) the row of 0.018 reads 0.994.

The ratio, the trimmed test and the samples were chosen on this model before any run. Two earlier rules failed on it (reviews of 2026-12-22): anchors in three blocks read "mesh"
under one or two waves of drift, and untrimmed tables read it in up to 59 % of jobs with two bad settings.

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
- A fast fluctuation of the photon quality reads as "mesh" in 5 % of the synthetic jobs, and one that touches only the four settings without an anchor (those that prepare |->)
  in 18 %. The preparation is part of the compiled mesh, so nothing known in the service would do that.
- A mesh effect that sits in one seed of each setting, or in two settings, mostly reads as undecided.

## Procedure

1. When Ascella reads available or running: `--check`, `qd_surface.py diff` and `qd_usage` for the seconds left of the month.
2. `scripts/ascella_cz_one_job_case.py --plan` plans the job read-only and holds the live figures to the gate: HOM 85 % or more, g2 5 % or less, a shot cap within 300 s
   (transmittance above about 4.6 %; the [read of 2026-12-22](../evidence/quandela/platform-surface-2026-12-22.json) is 4.84 %, 294 s), both source modes connected, enough
   eligible events, and a forecast of at least 0.72 correct outcomes on the four interference settings and 0.95 on the others (15 stored submissions give at least 0.754 and
   0.977). The figures of 2026-12-22 fail that last rule: 42,900 dark counts a second in the mean of the detectors leave 0.41 to 0.65 correct over the eight settings. The power
   table is computed at 0.77 and 0.98, so a chip admitted near the floors decides less often than it states. When the maintenance raised the compiler version and the service leaves out `specs.commands`, the plan refuses the seeds, and the retained catalogue is refreshed first.
3. On the owner's quoted approval: `--submit APPROVAL`, through the same gate; `qd_platform.py submit` refuses the case without it. Then `qd_platform.py collect` and
   `--analyze RUN`.
