# Review of the operand search on ibm_kingston

Record of the readers of [`operand_angle.py`](../../../evidence/kingston-frame-angle/operand_angle.py) and its result.

## First reader: agy, Gemini 4 Neon high, on 01d68d427

It recomputed the wire map, the ideal laws, the counts from the raw shots and both records without a difference, and
asked for changes.

| Finding | Disposition |
|---|---|
| At 151 and four other placements both programs predict the same shifts for the chosen angle, so the fourth job tests a calibration and no second program | confirmed by a recomputation (difference below 1e-13); stated in the README and recorded as `transfer_prediction_differs_by` |
| The turns of the labels accept an error that follows one bit of the label in all operands; the power draws hold no such error | confirmed by reading; stated as a limit. The verdict names no angle, so no result rests on it |
| The three jobs differ in measurement twirling, and 33 loses its contrast | R2 by job added; 33 described |
| Echo pulses are not in the model, and `frame_angle.py` said that pairs of x pulses cancel their angle error | the sentence is corrected: equal pulses add it. The missing pulses are a stated limit |
| The gain of the second angle was given as 0.07 and is 0.074; joint pairs were not tried; twirling does not single out gate errors | README corrected |
| The noiseless check passes on a reversed sign; R2 was rounded before the comparison; agreement ignored the sign of the angle; the order of the circuits was assumed; no gate replays the record | all fixed; every earlier number stays the same |
| The operands of one pair of units predict those of the other pair at 151 | recomputed and added as a reading after the verdict |

Its fits of other error models (pulse errors of the echo, two phases on one coupler) are not retained here.

## Second reader: opencode, DeepSeek V4.1 Flash high, on d014298e7

It compared the raw shots of all six jobs with the retained counts (no difference), checked the dispositions above and
asked for changes.

| Finding | Disposition |
|---|---|
| Placement 105 is left out, yet the text counted it as a null result | the text says seven placements read; the numbers of 105 are recorded and decide nothing (R2 0.12 and 0.02) |
| One job of the search twirled its readout, which no text said | stated in the script and the README |
| The noiseless check accepts a program with every rz reversed | true and harmless: such a program is the complex conjugate and has the same law. The sign of an angle follows from the rz convention, which `first.shifts` and qiskit share, and the programs are read as compiled |
| Agreement of folds counts the angle and its sign, not its size | the rule fixed the angle alone before the counts were read; the docstring now says so. No verdict depends on it |
| The power draws use the wires of 105, another coupler than 151, and no error that operands share | stands as a limit of the power record |
| Readout errors are missing from the limits; the calibrated ones explain nothing at 151 | limit added, with the reader's number as the reader's |
| "Except for the lead at 151" claimed a cause | removed |
| The job without an echo is not mentioned | stated as left out |
| The record is not bound to the runner image; the power record has no gate | the record is bound; the power record is replayed by hand, as that of the echo search |
| A frequency shift during the gate reads the same as the phase | stated |

## Hosted Codex round, on fc0e7d83b

| Finding | Disposition |
|---|---|
| None of seven does not refute a prediction for eight placements while the eighth is declared unreadable | confirmed; the README calls the prediction unresolved |
| The placements ran one after another | they run through `parallel.ordered_map`; the record keeps its bytes |
