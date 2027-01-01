# Review of the results of the joint width

Material: [po175-joint-width-results.md](../../../evidence/tess-tglc-star-model/po175-joint-width-results.md), its records and two scripts. Tier T3, by more than 300 changed lines. The prediction has [its own record](reconciliation.md).

| Reader | Head | Verdict |
|---|---|---|
| the Advisor | d6c21a397 | the verdict and eleven rows match; six corrections |
| agy, Neon high | 1475b6860 | fix first |
| Andorra, Qwen 4 35B | cd7d23299 | proceed |
| vibe, Mistral 5 Flash at max | cd7d23299 | fix first |
| OpenCode, DeepSeek V4.1 Flash high | cd7d23299 | fix first |

Every reader recomputed the verdicts or ran their check, and none moves a call. vibe did so with code of its own, without a difference.

| Finding | Reader | Disposition |
|---|---|---|
| The gain over the height alone is said to hold across the interval | agy | Fixed: at the high end the outermost interval reaches 1; counts of both records, intervals and the recovery at the old cutoffs stand in after.json |
| The outermost of three block shapes is not named | DeepSeek | Fixed in the header and the text |
| `wing` compares stars of equal light and one body, and its share of the excess is taken of eight | agy | Fixed: stated for 2003 VS2 alone, with the height it loses and the value at equal height |
| `wing` has no band gate and no test | agy, vibe | Fixed: gate, count of whole peaks, test |
| 2007 XV50 is singled out | agy | Fixed: all eight readings are given, with a common hypothesis |
| The signal is clipped and is no measure of light | DeepSeek | Fixed: the column gives the light of the planted star of like signal |
| The detector of the calibration differs | DeepSeek | Fixed: named as the first cause to test |
| The planted light ends at 2.0 in sector 86 | DeepSeek | Fixed |
| The heights over the listed light have no retained source | agy | Fixed: po175_width_after.py writes and checks them |
| Peaks that are not whole enter those medians | agy, DeepSeek | Kept for the heights, with the value over whole ones beside it in after.json; the light uses whole ones |
| Three to four times the readings gives an even chance only | agy | Fixed: both chances and the effective number of 1.9 |
| "Changed nothing" leaves out the limit on the orbit error | agy | Fixed |
| "The interval does not include it" is unclear | Andorra, vibe, DeepSeek | Fixed |
| The time and the digests of the read have no record | all | Fixed: read-log.txt |
| The origin of 0.075 px is not on the page | Andorra | Fixed |
| No check recomputes stars-59.json and wing.json | vibe | Stated |
| Three bodies lie under the least height of a stack | vibe | Stated |
| The neighbors stand in the prediction alone | vibe | Stated |
| The moves of sector 59 are not in its sums | DeepSeek | Boundary: `moves_on` derives them from the strip's corner and size without a pixel |
| The interval leaves out the width error of the body | DeepSeek | Refuted: the spread of the planted widths is that error; the page now states the form of the interval |
| The ends of the interval have an error from 36 reused places | agy | Recomputed and stated: 0.014 px, under the 0.035 px between the upper end and the limit |
| Width rises with height among the planted stacks beside the body | agy | Recomputed and stated: 0.028 px (-0.060 to 0.106) with the rise taken out |
| A blur widens the scatter as well | agy | Stated |
| The error of `wing` takes the places as independent | agy | Stated |
| The prediction does not tie the veto to the exploratory run | vibe | Fixed |
| The slope of 0.009 px comes from the low rows | vibe | Stated |

On c889e0c73 the Advisor let the verdict stand and asked for the last six rows, the intervals of each block shape in after.json, and what the exploratory fields say on the detector. The commit that adds this line holds them.

## The hosted round

Codex reads 1f695f876.

| Finding | Disposition |
|---|---|
| The planted stacks are fitted in one process | Fixed in the commit that adds this row: the stacks and the intervals without a place go through parallel.ordered_map, and `check` passes on the same record |
