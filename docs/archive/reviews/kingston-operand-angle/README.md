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
