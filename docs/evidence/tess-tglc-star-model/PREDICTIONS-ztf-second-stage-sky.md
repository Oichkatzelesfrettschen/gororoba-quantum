# Prediction for the depth of the ZTF stacks on their targets' sky

Recorded 2026-12-31T16:46Z, before any body is planted at a target or at the five places named below. The stacks of the 97 places,
their null cells, the bodies planted at nine places and the opened targets are known
([results](ztf-second-stage-results.md)).

## Questions

1. How deep are the stacks at the five places whose null cells scatter most: ccd3-002, ccd3-004, ccd3-027, ccd4-025
   and ccd4-039?
2. Is the sky of a target as deep as the null cells about it, where all bodies were planted so far?
3. What are the two null cells above the pooled bar: ccd3-017 at (-288, -288) arcsec, S 12.39, and ccd3-001 at
   (144, -288), S 7.79?

## Method

[ztf_second_stage_sky.py](ztf_second_stage_sky.py) plants one body at a time in a patch of each image about the body's
own track, filters it with the bits of the stack's own maps (tested), divides each night as the stack does and takes the
largest S of the trials that stay within 8 arcsec of the body, within 3 arcsec of its place. The bodies are the
registered draw of the stack, 64 at each of r 21.4, 21.8 and 22.2, once in their null cells and once each moved to the
target's cell. No new random number is drawn and nothing is downloaded. The places are the nine that took bodies before
and the five above. A body passes over the bar of its place, 6.58 sd over the mean of its null cells.

**Control.** At the nine places the whole stack has scored the same bodies in the null cells. The new reading stands for
the stack when the median difference in S is within 0.3 and the shares that pass differ by at most 0.05 over all 27
sets. Otherwise none of the numbers below is read.

**The two cells.** Each night's part of S is read along the trial that gave it. A cell is named

- *one night* when a single night gives more than half of S;
- *fixed sky* when the place its strongest night reads holds a sum of 4 or more in S, of either sign, over the other
  nights at that same place of the sky;
- *steady* when no night gives over half and the nights scatter about one flux with a chi-square within 3 sd of its
  mean; such a source would be a lead of its own;
- *unexplained* otherwise.

## Known

The bars of the five places are 17.63, 17.64, 13.84, 14.78 and 17.81 in S, and the metadata put half recovery there at r
21.57, 21.55, 21.94, 21.54 and 21.43, with a night counted as six images at most. At the nine places three of the four
crowded ones went deeper than such a number says, and the quiet ones shallower by up to 0.29 mag.

## Predictions

- **Z-1.** At three or more of the five places half recovery lies fainter than the metadata say. Against it: two or
  fewer.
- **Z-2.** At each of the five, 0.9 or more of the bodies of r 21.4 would pass a bar of 10.4, that of a common place,
  and at three or more under 0.9 pass their own. Their nulls cost the depth and not their images.
- **Z-3.** Over all 42 sets the share that passes on the target's sky lies within 0.05 of that in the null cells, and at
  no more than two of the 14 places does it differ by over 0.15 at r 21.8.
- **Z-4.** Neither cell is steady.

**What follows.** The null result of the 97 places is then stated with a depth on the target's own sky at 14 places. A
steady cell goes to a record of its own before anyone calls it a body.
