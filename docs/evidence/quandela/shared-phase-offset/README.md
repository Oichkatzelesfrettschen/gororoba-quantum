# Do the Belenos meshes share a phase offset?

**No shared offset shows.** The held-out correlation is −0.226, below the critical value of 0.447 ([`result.json`](result.json)). Candidate C1 closes.

[`shared_phase_offset.py`](shared_phase_offset.py) asks whether one fixed offset for each phase shifter, fitted on some meshes, predicts the errors of others. It uses the runs after the outage of November 2026. It is the offline gate of candidate C1 in [the job candidates](../../../design/belenos-a5-job-candidates.md): the candidate stands only if a shared offset shows here. No job was sent for it.

## The rule, written before the fit

[`rule.json`](rule.json) comes from the `--rule` mode of the script at commit 93af08d76, on synthetic counts alone; the script now pins its digest. It reads the meshes, the input mode and the number of clicks of the stored settings; it reads their distances only to drop failed settings (0.4 and more).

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

**After the fit, a second calibration.** [`calibration.json`](calibration.json) repeats null and power with a seed from a quantum random number generator, 4,000 draws a row, and adds coupler errors. The [noise model](../noise-model/README.md) cannot tell coupler errors from phase errors and advises 0.060 rad on every coupler. The null points agree: 0.445 against 0.447.

| Independent errors, rad | Lower end of the central 95 percent of r when the shared part is 1 / 0.75 / 0.5 / 0.25 | Chance to fire at 1 |
|---|---|---:|
| phase 0.05 | 0.40 / 0.19 / −0.01 / −0.18 | 0.95 |
| phase 0.02 to 0.12, another size in each mesh | 0.13 / 0.03 / −0.09 / −0.21 | 0.44 |
| phase 0.04, coupler 0.04 | 0.09 / −0.02 / −0.14 / −0.25 | 0.44 |
| phase 0.03, coupler 0.06 | −0.15 / −0.19 / −0.24 / −0.30 | 0.07 |
| phase 0.015, coupler 0.06 | −0.29 / −0.29 / −0.32 / −0.32 | 0.01 |

- For the first four rows r = −0.226 excludes a shared offset that carries three quarters or more of the phase-error variance. In the first three it excludes half as well.
- The last row is the limit of the test: when the phase errors are small beside the coupler errors, even a fully shared offset stays hidden. These runs do not settle which kind dominates.
- So the rule closes C1: no map comes out of these 29 meshes that would correct the next one. It does not prove that the chip has no fixed offset.
- The level of 0.5 percent holds for independent errors of both kinds. Coupler errors fixed over all meshes raise it (0.13 of the runs at 0.05 rad), so they could have made a false positive; they do not explain a value below zero.
- The record covers one input mode and 24 days (2026-11-28 to 2026-12-22). It says nothing about Ascella (A5-202).
