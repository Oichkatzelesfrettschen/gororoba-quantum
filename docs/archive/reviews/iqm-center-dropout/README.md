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
| The leakage model lacks the way back; one line has no effect; the time of a PRX ignores its pulse count | Fixed: that model and the line are gone, the time follows the pulse count, and the comparison with the pulse model now includes compiled circuits |
| Errors of the leaves come together (0.07 to 0.10), three wrong leaves with QB8 right in 299 shots against 75 | Adopted: the scrambled share, which expects 368. A coherent exchange of \|11> with the second excited state gives a correlation of 0.01 and is refused |
| The lean of QB8 to 1 grows with the depth | Confirmed for the compiled circuits and recorded as a lead; a dropout that builds up does not join the operands |
| The dropout cancels only as an equal share | Fixed: the README states the condition and what it does not bound |
| The coupler loss of QB3 does not fall, so "reallocates" is wrong | Fixed: "part of it belongs to QB8" |
| The two jobs share no coupler circuit, so "equal circuits agree" holds for the kernel and readout circuits alone | Fixed |
| Trains on qubits in 0 neither pulse QB8 nor hold \|11>, and a flat share fits an excited QB8 as well | Adopted: the measurement has these arms and a half turn on QB8 |
| The tests pass with the dephasing line removed | Fixed: a test turns on the dephased neighbor |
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
| The registered models are not refitted by `--fit` | Kept: their parameters belong to the prediction |
| The papers were not opened | The author opened each cited paper before writing the table |
