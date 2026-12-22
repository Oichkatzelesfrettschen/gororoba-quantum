# Ascella CZ gate: what the stored tomographies decide

[`design_study.py`](design_study.py) compares the two stored process tomographies and sizes three designs; `--check` recomputes
[`result.json`](result.json). Exploratory: written after both runs were read.

## The stored runs answer the first question of the ensemble case

The [ensemble case](../../../design/ascella-cz-compilation-ensemble-case.md) asks whether the gate depends on the mesh that serves it. The
tomographies of 2026-10-31 and 2026-11-09 ran the same 144 settings with no seed and no mesh in common.

- The outcomes of a setting differ between its two meshes: chi-square 2,599 on 426 degrees of freedom.
- The differences have no common direction. Outcomes of ideal probability 0.25 and 0.50 change by 0.0000 and -0.0002 in the mean and
  scatter by 0.031 and 0.042 for one mesh. A change of the source between the two days would move them together.
- Drift of one mesh over the nine days is a weaker explanation: on the same chip a seed kept most of its error over twelve days
  (claim `ascella-signed-coherence-long-horizon-persistence`, slope 0.815). It is not excluded here.
- The two process fidelities agree: 0.849 (0.828 to 0.869) and 0.832 (0.824 to 0.839).

Two questions stay open: whether the chip holds still inside one job, and the score of the truth tables averaged over many meshes.

## The submission rules

- HOM above 90 %: none of the 26 retained qpu:ascella submissions meets it. They read 86.86 to 89.10 %.
- HOM within one point of the reference: it moved by up to 1.82 points within a day, so a reference and a test in different months meet
  the rule by chance.
- The rule of one point serves the comparison with a tomography alone. The tomography of 2026-11-09 reads 88.42 %, and the chip read 88.24 %
  on 2026-12-22, in maintenance.

## Designs

Seconds use the slower measured rate, 3.7 s an iteration. The error of a score uses the spread 0.018 of settings with one ideal outcome.

| Design | Jobs | Seconds | Fits 600 s | Error of one table score | Finds a mesh effect |
|---|---:|---:|---|---:|---:|
| No job: write up the stored pair | 0 | 0 | yes | | found (chi-square above) |
| One job: 8 settings under 5 seeds, 12 anchors, 8 replays of stored reference settings under their own seeds | 1 | 223 | yes | 0.0050 | 0.83 |
| The present two jobs against the stored reference, without the 90 % rule | 2 | 447 | yes | 0.0035 | 0.99 |
| A new reference first, then the present two jobs | 4 | 983 | no | 0.0035 | 0.99 |

The one-job design holds its reference inside: the replays return the meshes of 2026-11-09 under the photon quality of the job itself, so no
rule on the HOM between two dates is needed. It answers both open questions at a third of a month. No plan of this repository waits
for either answer.
