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
- **Seen before the rule.** The distances of these meshes from their ideals, and that the error of two meshes keeps its pattern from November to December. No fit of a shared offset on these runs.
- **Prediction.** r stays at or below 0.447 (about 80 percent sure): on Ascella the offset increment read 0.213 (ledger row A5-202). A value above it would count against this.

## The result

The rule was committed and pushed (93af08d76) before the one fit of the counts, 2026-12-24.

| Quantity | Value |
|---|---|
| Mean distance from ideal, 29 meshes | 0.081, inside the simulated range |
| Held-out correlation r | −0.226; critical value 0.447 |
| Shared parts that hold r in their central 95 percent | one tenth of the variance; a quarter and more do not |

- In the model, r would fall this low in fewer than 2.5 percent of runs if a quarter or more of the error variance were one fixed offset for each shifter. For a quarter the margin is small (−0.19 to −0.21 is the edge).
- So most of the phase error of a mesh belongs to that mesh. This agrees with the recurrence of an error with its mesh ([seed recurrence](../seed_recurrence.json)) and gives no map that would correct the next mesh.
- The conclusion holds for the linear model above, one input mode and these seven weeks at most; it says nothing about Ascella (A5-202).
