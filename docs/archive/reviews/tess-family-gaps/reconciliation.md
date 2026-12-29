# Reconciliation: the sector 20 read at the gaps of its orbit family

## First reader (agy, Gemini Neon high, on `855378e6b`)

| Finding | Disposition |
|---|---|
| Thinning by the plain gap leaves near copies one pixel aside, renormalizes the scores and hides loss under the score of the empty place | survives: a third record, committed before its runs, removes the nine pixel steps of each member too, keeps the whole family's normalization, takes 16 other members and measures gains; 0.934 is left at 1 px |
| No body on the cutout lies more than 0.424 px from a member | survives: the 34 of 3,000 orbits at 0.5 px or more are injected and gain 1.033 of what their nearest members do |
| The reasons given for the formula's error fail on the real family | survives: rewritten as a table of steps that the summary carries |
| 48 orbits at 16 places weigh as about 21, and the use of the rule on them was chosen after the count | survives: the share per place, its standard error and the order of the choice are stated |
| The response drops the midpoints of members that share their shifts; the tests miss broken parts | survives: repaired, and the replayed tables are byte-identical; nine mutations now fail the tests |
| A serial loop over 3,000 orbits | survives: `parallel.ordered_map` |
| Three stale sentences | survives: corrected |

## Second reader (`opencode-go/deepseek-v4.1-flash`, high, on `987c93e75`)

| Finding | Disposition |
|---|---|
| "Loses nothing" is contradicted by 0.934 at 1 px | boundary: that is a stand-in with every member within 1 px removed; the loose orbits of the real family gain 1.033. The 7 percent now stands in the text beside the headline |
| 39 of 48 at 0.60 e/s lies within one standard error of the rule | survives: the exclusion is stated at 0.70 e/s, and 0.60 as a pass of the bare count |
| The reasons mix two baselines, and the pixel steps add nothing for the loose orbits | survives: one table on stated baselines, with that zero named |
| The equal counts of the two arms are driven by the place | survives: GL-2 is called weak, and the gains carry the statement |
| The new test fails on a rounding boundary and has no step in y | survives: the members lie on a slant off the boundaries |
| The older result contradicts its correction | survives: its opening is rewritten |
| 1.014 in the prediction and 1.020 in the result | refuted: the first is a ratio of sums and the second a median |

## Last reviewer (the Advisor, from a fresh session with a packet, on `6a8b9710a`): proceed after fixes

No disposition is reversed.

| Finding | Disposition |
|---|---|
| The second record's own rule returns 0.60 e/s, and the stricter criterion came after the counts; GL-5 could hardly fail | survives: both stated in the result and the corrected record |
| The odds factors of the older record rest on the 16 injections alone | survives: 1.2, 1.9 and 2.8 from the 48 stand beside them |
| "Scores as one, out to 1.05 px" is wider than the data | survives: narrowed to the median and the sum, with the count beyond 0.9 px, in all five places |
| The exclusion is stronger by places, and (16, 16) recovers nothing at any flux | survives: 15 of 16 places stated, and the exception under Limits |
| Four figures are not in the summary | survives: the report prints them |
| Two loops over 3,000 orbits are serial | survives: `parallel.ordered_map` |
