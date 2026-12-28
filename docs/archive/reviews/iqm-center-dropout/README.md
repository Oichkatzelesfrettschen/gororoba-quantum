# Reviews of the center model of the first Garnet star

Subject: `docs/evidence/iqm-garnet-center-dropout/`, `scripts/iqm_center_dropout.py` and the claim `iqm-garnet-first-star-center-loss`, gororoba-quantum
pull request 1487, tier T3. Each reader worked in a separate worktree of the named commit and ran the check, the tests and its own computations.

## Gemini 4 Neon (high), head eceafb823: fix first

| Finding | Disposition |
|---|---|
| A dropout that reads 1 in 0.70 of its shots, a share of scrambled shots, and a loss of QB8 per CZ by coupler each fit better than the first version | Adopted: they are the revised model, fitted again by likelihood |
| The fit minimizes one sum and the record reports another | Fixed: the revised models minimize the deviance, which the record reports. The three models of the first prediction keep their parameters, since the prediction names them |
| By the registered two-error rule the framed e_1 + i e_10 cells give no order; the kernel contrasts were known before | Fixed: the README states both |
| A loss per pulse and a loss per CZ can be told apart on the compiled circuits | Adopted as the second registered test (PREDICTION-compiled.md, 8ce8e1b3b). It holds on e_1 + i e_18 and fails on e_1 + i e_10 |
| "After the start" does not follow from readout circuits that never pulse QB8 | Fixed: the time of the event is stated as open |
| The leakage model lacks the way back; one line has no effect; the time of a PRX ignores its pulse count | Fixed: a model with leaving and return is in the record and has the lowest deviance (5,852); the line is gone, the time follows the pulse count, and the comparison with the pulse model now includes compiled circuits |
| Errors of the leaves come together (0.07 to 0.10), three wrong leaves with QB8 right in 299 shots against 75 | Adopted: the scrambled share, which expects 368. A coherent exchange of \|11> with the second excited state gives a correlation of 0.01 and is refused |
| The lean of QB8 to 1 grows with the depth | Confirmed for the compiled circuits; it led to the model that leaks, which does not join the operands either |
| The dropout cancels only as an equal share | Fixed: the README states the condition and what it does not bound |
| The coupler loss of QB3 does not fall, so "reallocates" is wrong | Fixed: "part of it belongs to QB8" |
| The two jobs share no coupler circuit, so "equal circuits agree" holds for the kernel and readout circuits alone | Fixed |
| Trains on qubits in 0 neither pulse QB8 nor hold \|11>, and a flat share fits an excited QB8 as well | Adopted: the measurement has these arms and a half turn on QB8 |
| The tests pass with the dephasing line removed | Fixed: a test turns on the dephased neighbor |
| 56 percent of the first Pearson sum lies in rare outcomes and one circuit holds 16 percent of it | Recomputed for the revised model: 17 percent of the deviance lies in outcomes expected below 0.005, 72 percent in the circuits on basis states, 6 percent in the largest circuit; the README states the last two |
| The leaves take a T2 of a third of the published one, and the center terms stop at 0 | Stated in the README for the revised model (5.2 to 5.6 against 11.7 to 17.3 microseconds). The center terms belong to the first models and are gone from the revised ones |
| The readout drifts between the jobs | Stated: about 0.01 for a 1 on QB3 |
| The wrong readings of QB8 follow the number of CZ gates with leaf and center in 1 (correlation 0.51 for QB13) | Recomputed for the revised model over the 32 circuits on basis states: 0.09, −0.13 and 0.09, within the error of 0.18. No structure is left there |
| Missing prior work: transitions driven by the measurement | Adopted: Sank et al. was opened and is cited with what the readout circuits say. Shillito et al. (arXiv:2203.11235), opened as well, is a simulation of the same effect and adds no test here |
| The published losses in the README have no record | They are the calibration set of the runs, which the script reads; the claim of the coupler check holds them |
| Authors missing; the statement on the two-state discriminator is too general | Fixed |

## Iceman contributor (OpenCode Go, free), head a7dc5b610: fix first

The DeepSeek seat before it was closed by its weekly allowance. The reader refitted all seven models with equal parameters.

| Finding | Disposition |
|---|---|
| A model with a loss per pulse and per CZ may carry both operands | Tested and refuted: the coupler circuits give the pulse 0.003, the deviance falls by 3, and e_1 + i e_10 stays with the pulse model. The model is in the record |
| One start per fit | Fixed: four starts, equal deviance for each model, guarded by a test |
| The revised model expects 368 shots with three wrong leaves, 299 are seen, and the text does not say so | Fixed in the README and the claim |
| "No pulse: none" contradicts the reading of 0.008 without a pulse; the rows with qubits in 0 mix two causes | Fixed: the table gives the share that keeps its reading, its floor and one cause per row |
| The heralding has no support in the text | Fixed: both jobs herald the start in 0; it can act only through the first pulse or CZ |
| "Refused in this search" rests on code that is not retained | Stated there: leads, and no claim rests on them. The drift figures moved into the record |
| "Reads 1 in 0.75" is the share before the readout error | Stated |
| The test of the record compares inequalities and not the README's numbers | Kept: `--check` recomputes every number of the record, and the test guards the verdicts that the text draws from them |
| Compare the wrong readings by the number of \|11> states | Done, see the row on QB8 above |
| The registered models are not refitted by `--fit` | Kept: their parameters belong to the prediction |
| The papers were not opened | The author opened each cited paper before writing the table |

## Advisor, head 9d0b59c2a: not ready for the hosted round

| Finding | Disposition |
|---|---|
| The model that leaks has the lowest deviance, yet stood under "Refused" without its code, and it moves the stated values | Fixed: it is a model of the record with four starts, has its own section, and the claim states the values that move |
| Several findings of the two readers had no row | Added above, with the recomputed figures |
| "About 0.11" and "below 0.03" named no statistic | Fixed: L = P(1) + P(1 after a half turn) − 1, the values expected of it, and what it cannot see |
| Were the figures written before the refit from four starts? | Compared: every cell of both tests is equal before and after |
| Merge main and run the checks on the merged tree; measure the gate again | Done before the pull request was marked ready |

## Hosted Codex review, head ae502efab: three findings, all confirmed

| Finding | Disposition |
|---|---|
| With a loss per pulse the script also raised the losses of the three leaves to the number of their pulses | Fixed, with a test on a leaf alone. The coupler and framed circuits hold quarter turns alone, so every fit stands. On the compiled circuits the sums of the models with a pulse term move by at most 17, and each reading of the two predictions stays |
| Scatter without a correlation between neighbors does not place the cause in the pulses | Fixed: the README names both causes and the copies that would tell them apart |
| The models are scored one after another | Fixed: `score` runs through `parallel.ordered_map` |
