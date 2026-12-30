# Ascella CZ gate: what the stored tomographies decide

[`design_study.py`](design_study.py) compares the two stored process tomographies and sizes three designs; `--check` recomputes
[`result.json`](result.json). Exploratory: written after both runs were read.

## The stored runs

The [ensemble case](../../../design/ascella-cz-compilation-ensemble-case.md) asks first whether the gate depends on the mesh that serves it. The tomographies of
2026-10-31 and 2026-11-09 ran the same 144 settings with no seed and no mesh in common.

- The outcomes of a setting differ between its two runs far beyond counting: chi-square 2,599 on 426 degrees of freedom. One common change of the
  control and the target rail, as a detector or loss drift gives, takes it to 1,903 on 424.
- The serving mesh is the leading explanation of the rest: on this chip a compilation seed kept most of its error over twelve days (claim
  `ascella-signed-coherence-long-horizon-persistence`, slope 0.815). The pair does not prove it. The two runs also differ by nine days, by 0.86 points of HOM
  and by their samples (4,000 a setting against about 27,600).
- For one mesh the correct fraction of the four stored truth-table settings spreads by 0.029.
- The two process fidelities agree: 0.849 (0.828 to 0.869) and 0.832 (0.824 to 0.839). A gate score from one compilation is repeatable at this level.

Open: a clean separation of mesh from drift, the stability of the chip inside one job, and the truth-table scores averaged over many meshes.

## The submission rules

- HOM above 90 %: none of the 55 retained qpu:ascella submissions meets it. They read 86.54 to 89.10 %.
- HOM within one point of the reference: it moved by up to 2.56 points within a day, so a reference and a test in different months meet the rule
  by chance. The rule serves the comparison with a tomography alone.

## Designs

Seconds use the measured 3.07 s an iteration at 4,000 samples, and 536 s for a tomography like that of November. The score error uses the spread 0.029, from four settings (3 degrees of
freedom), so it is uncertain by a factor near two.

| Design | Jobs | Seconds | Fits 600 s | Error of one table score | Can separate mesh from drift (power not computed) |
|---|---:|---:|---|---:|---|
| No job: record the stored pair as a claim | 0 | 0 | yes | | no |
| One job, with the 90 % rule lifted: 8 settings under 6 seeds, and the 4 stored truth-table settings under their seeds of November at 3 positions | 1 | 184 | yes | 0.0066 | yes |
| The present two jobs, with the 90 % rule lifted | 2 | 368 | yes | 0.0051 | yes |
| A new reference first, then the present two jobs | 4 | 904 | no | 0.0051 | yes |

In the one-job design the repeated stored settings serve twice: they read drift inside the job, and they compare with November under the
photon quality of the job itself. The job would first have to return the meshes of November for those seeds. The other four truth-table settings prepare the state |-> and have no stored run. No plan of
this repository waits for any of these answers. On 2026-12-22 about 352 s of the month were left, less than the two jobs need.

The owner chose the one-job design on 2026-12-22, to run after the maintenance of Ascella. The [built case](../../../design/ascella-cz-one-job-case.md) takes 24,000 samples a setting, since samples
cost little beside the fixed 3 s, and computes the power that this table leaves open.
