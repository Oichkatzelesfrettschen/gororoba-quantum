# Does the center of the star go to level 2 at the CZ gates? Prediction on retained shots

Written on 2026-12-28 after reading `analysis.json` of the job `2026-12-28T045422Z` and before any joint count of a center and a leaf was read by its end.

**What was seen.** In trains of gates alone over three couplers the center QB8 reads wrong in 0.238 of the shots when it should end in 0 and in 0.142 when it should end in 1. Without gates the two shares are 0.039 and 0.067. Decay to level 0 raises both alike.

**Idea.** A CZ on 11 passes through the state with one qubit in level 2 and the other in 0. A part that stays there leaves the center in 2 and the leaf in 0. The last pulse swaps 0 and 1 and leaves 2 alone, and level 2 reads as 1. So the center reads wrong at end 0 and right at end 1. The leaf, in 0 where it should be in 1, reads wrong at both ends.

**Prediction**, for QB8 in the trains bare-3-8 and bare-3-16, with C the covariance of the errors of the center and of one leaf, summed over the three leaves:

1. C at end 0 is above C at end 1 by more than 5 standard errors, where the error comes from the shots and from the spread between copies.
2. C at end 1 is below half of C at end 0.
3. In the trains without gates (idle, rest) the two values of C differ by less than 3 errors.

**What counts against it.** C alike at both ends. Then the errors of the center and the leaf come together for another reason, such as an exchange in which the leaf goes to level 2 and the center to 0, or a readout that depends on the neighbors.

The gap between the ends is not independent evidence: it is what led here.
