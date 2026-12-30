# Switching the input mode inside a Belenos job

[`input_switching.py`](input_switching.py) reads every retained qpu:belenos setting that sends one photon into the 24-mode chip: 900 settings on 303 meshes.
`--check` recomputes [`result.json`](result.json). Exploratory: written on 2026-12-24 after the runs were read. No job was sent for it.

On 2026-11-28 three jobs alternated between input modes 20 and 22, and all 45 settings from mode 20 gave a wrong routing. The question was whether the switching or a change of the chip caused it. The
stored runs show that neither is enough alone.

Distances are total variation distances from the ideal of the mesh that the service returned.

| Jobs | Form | Input | Settings | Distance from ideal |
|---|---|---|---:|---|
| four cases in five runs of 2026-10-18 | another mesh in each setting | switches at every setting, 12 modes | 80 | 0.074 to 0.448 |
| of these, the settings from mode 20 | | | 6 | 0.171 to 0.251 |
| three jobs of 2026-11-28, 03:46 to 03:54 UTC | one circuit, seed 20; the service returned mesh 29dc6ef8 for input 20 and 500c4fab for input 22 | switches between 20 and 22, 15 times a job | 45 from mode 20 | 0.643 to 0.898 |
| the same three jobs | | | 45 from mode 22 | 0.189 to 0.241 |
| replay of 2026-11-28, 06:26 UTC | the same circuit, seeds 20 and 46667 in turn (meshes 29dc6ef8 and 14a96ca6) | 20 throughout | 10 | 0.106 to 0.619, one opening above 0.4 |
| two jobs of 2026-12-14 | another mesh in each setting | 20 throughout | 38 | 0.011 to 0.177 |
| one job of 2026-12-22 | the same circuit, seeds 46667 and 20 in turn | 20 throughout, named in each setting | 6 | 0.064 to 0.083 |

- **Switching alone does not break the routing.** The October jobs switched 75 times and no setting reached the failing range, which starts at 0.643; two of the 80 lie above 0.4, at 0.401 and 0.448. Their meshes are random and lie farther from their ideals than the later ones.
- **The chip of that day alone does not break it either.** Two and a half hours after the failing jobs, nine of ten settings from mode 20 passed on the same circuit, four of the five on mesh 29dc6ef8 among them.
- What remains is the form of the failing jobs on the service of that time: one circuit with a compilation seed whose settings name their input, two of them in turn. The input and the mesh changed together there, so the neighbor mesh 500c4fab is a possible cause of its own. The replay named no input, so the naming alone may have
  been the fault that day; on 2026-12-22 it was harmless. A fault that lasted less than two and a half hours is not excluded.

## What the failing settings are not

| Reading | Least distance among the failing settings | Verdict |
|---|---:|---|
| the photon entered another mode of the same mesh (45 settings) | 0.299 | no |
| the chip still held the other mesh of the setting before, photon in mode 20 (21 settings after the other mesh) | 0.280 | no |
| the counts of the setting before were returned again (the same 21) | 0.811 | no |

Passing settings from mode 20 on this circuit lie within 0.165.

## The setting that follows the one before it

The claim `belenos-operator-repeat-counts-and-compilation-boundary` records one Fourier setting of 2026-10-22 (`transform-repeat-block-0`, indices 6, 14 and 22) whose counts match the circuit of the setting before it in all three rounds: 0.031 to 0.034
from that one and 0.996 to 0.997 from its own, while the returned circuit is the one requested. That claim leaves open whether the applied controls or the assignment of the result caused it, and so does this record.

New here: among the 900 stored one-photon settings no other does this, and the failures of 2026-11-28 are not of this kind (table above). An analysis can test for it by comparing each setting with the ideal of the one before.

## Consequence

A job of one circuit with compilation seeds keeps one input mode. Several inputs go into the parameterized form, one mesh for each setting, which carried them in October; it has not been tried since. Settling the cause needs a job
that alternates 20 and 22 on the seeded circuit again. The one candidate that could need several inputs in one job, C1 of [the job candidates](../../../design/belenos-a5-job-candidates.md), closed on 2026-12-24 ([shared-offset test](../shared-phase-offset/README.md)), so no plan needs such a job and none is proposed.
