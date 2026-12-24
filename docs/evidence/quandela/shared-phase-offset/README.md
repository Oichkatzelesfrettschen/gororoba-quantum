# Do the Belenos meshes share a phase offset?

**No shared offset shows.** The held-out correlation is −0.226, below the critical value of 0.447 ([`result.json`](result.json)). Candidate C1 closes.

[`shared_phase_offset.py`](shared_phase_offset.py) asks whether one fixed offset for each phase shifter, fitted on some meshes, predicts the errors of others. It uses the runs after the outage of November 2026. It is the offline gate of candidate C1 in [the job candidates](../../../design/belenos-a5-job-candidates.md): the candidate stands only if a shared offset shows here. No job was sent for it.

## The rule, written before the fit

[`rule.json`](rule.json) comes from `--rule`, on synthetic counts alone. The script then reads the meshes, the input mode and the number of clicks of the stored settings; it reads their distances only to drop failed settings (0.4 and more).

- **Data.** 29 meshes, one photon into mode 20, jobs of 2026-11-28 to 2026-12-22, 1,999 to 79,985 clicks a mesh.
- **Statistic.** Each mesh is left out in turn. Output efficiencies, the mean effect of independent phase errors and a uniform background are fitted once on the others, for both models. The shared offsets are fitted on what remains and predict the mesh left out. The statistic is the correlation r of prediction and remainder.
- **Critical value.** r above 0.447, the largest 99.5 percent point over phase errors of 0.02 to 0.12 rad and a mixture of them, 4,000 draws each. A fresh null of 1,000 draws fired in 0.00 of the runs.
- **Reading.** Above it: a shared offset predicts meshes left out, and a written case for C1 follows. At or below it: C1 closes. A mean distance from ideal outside 0.037 to 0.217 leaves the question undecided.

| Part of the phase-error variance that all meshes share | Chance to fire at 0.03, 0.05 and 0.08 rad |
|---|---|
| all | 0.95, 0.95, 0.87 |
| three quarters | 0.63, 0.63, 0.53 |
| half | 0.26, 0.24, 0.17 |
| a quarter | 0.05, 0.05, 0.02 |

- **Limits.** A result below the critical value excludes a fully shared offset with good confidence and says little about half. Coupler errors that are the same in all meshes fire in 0.14 of the runs at 0.05 rad, so a positive result would not tell the two kinds apart.
- **Seen before the rule.** The distances of these meshes from their ideals, and an unretained reading that the errors of two of these meshes look alike in November and December. No fit of a shared offset on these runs.
- **Prediction.** r stays at or below 0.447 (about 80 percent sure): on Ascella the offset increment read 0.213 (ledger row A5-202). A value above it would count against this.

## The result

The rule was committed and pushed (93af08d76) before the one fit of the counts, 2026-12-24.

| Quantity | Value |
|---|---|
| Mean distance from ideal, 29 meshes | 0.081, inside the simulated range |
| Held-out correlation r | −0.226; critical value 0.447 |
| Shared parts of the tested grid (0.1, 0.25, 0.5, 0.75, 1) that hold r in their central 95 percent, phase errors alone | 0.1 |

**After the fit, a wider error model.** The rule simulates phase errors alone. The [noise model](../noise-model/README.md) cannot tell phase errors from coupler errors and advises 0.060 rad on every coupler. [`sensitivity.json`](sensitivity.json) (`--sensitivity`, written after the fit) repeats the intervals with independent coupler errors, at sizes that give the measured mean distance:

| Shared part of the phase-error variance | Lower end of the central 95 percent of r: phase 0.04 and coupler 0.04 rad | phase 0.03 and coupler 0.06 rad |
|---|---:|---:|
| 1 | 0.11 | −0.14 |
| 0.75 | −0.02 | −0.20 |
| 0.5 | −0.13 | −0.24 |
| 0.25 | −0.25 | −0.31 |

- r = −0.226 excludes a shared offset that carries three quarters or more of the phase-error variance in every mixture tested. Half is excluded unless coupler errors dominate, and a quarter is not excluded.
- With another error size in each mesh (0.02 to 0.12 rad, phase errors alone) the lower ends are 0.15, 0.03, −0.10 and −0.20, so the same reading holds.
- No map comes out of these runs that would correct the next mesh, which is what C1 needed.
- The level of 0.5 percent holds for phase errors. Coupler errors fixed over all meshes raise it (0.14 of the runs above the critical value at 0.05 rad), so they could have made a false positive; they do not explain a value below zero.
- The record covers one input mode and 24 days (2026-11-28 to 2026-12-22). It says nothing about Ascella (A5-202).
