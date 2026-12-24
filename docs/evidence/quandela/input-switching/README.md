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
| three jobs of 2026-11-28, 03:46 to 03:54 UTC | one circuit, two compilation seeds | switches between 20 and 22, 15 times a job | 45 from mode 20 | 0.643 to 0.898 |
| the same three jobs | | | 45 from mode 22 | 0.189 to 0.241 |
| replay of 2026-11-28, 06:26 UTC | one circuit, two compilation seeds | 20 throughout | 10 | 0.106 to 0.619, one opening above 0.4 |
| two jobs of 2026-12-14 | another mesh in each setting | 20 throughout | 38 | 0.011 to 0.177 |
| one job of 2026-12-22 | one circuit, two compilation seeds | 20 throughout, named in each setting | 6 | 0.064 to 0.083 |

- **Switching alone does not break the routing.** The October jobs switched 75 times and no setting reached the failing range. Their meshes are random and lie farther from their ideals than the later ones.
- **The chip of that day alone does not break it either.** Two and a half hours after the failing jobs, nine of ten settings from mode 20 passed on the same circuit and seeds.
- What remains is the combination: naming two inputs in a job of one circuit with compilation seeds, on the service of that time. A fault that lasted less than two and a half hours is not excluded.

## What the failing settings are not

| Reading | Least distance among the failing settings | Verdict |
|---|---:|---|
| the photon entered another mode of the same mesh | 0.302 | no |
| the chip still held the mesh of the setting before, photon in mode 20 | 0.280 | no |
| the counts of the setting before were returned again | 0.827 | no |

Passing settings from mode 20 on this circuit lie within 0.165.

## A setting that repeats the one before it

One job of 2026-10-22 (`transform-repeat-block-0`, 24 settings, eight circuits three times over) shows another fault. Its seventh circuit gave, in all three rounds, the distribution of the sixth:
0.031 to 0.034 from the setting before and 0.996 to 0.997 from its own ideal. The other 21 settings pass. Either the chip kept the mesh of the setting before or the service returned
the wrong circuit; the counts do not tell which. No other stored one-photon setting does this.

An analysis that takes the returned circuit as what ran misreads such a setting. Compare each setting with the ideal of the one before it, too.

## Consequence

A job of one circuit with compilation seeds keeps one input mode. Several inputs go into the parameterized form, one mesh for each setting, which carried them in October; it has not been tried since. Settling the cause needs a job
that alternates 20 and 22 on the seeded circuit again. No plan needs that form, so none is proposed.
