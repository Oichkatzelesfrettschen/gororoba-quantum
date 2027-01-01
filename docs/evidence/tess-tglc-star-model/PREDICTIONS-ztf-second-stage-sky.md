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

## Amendment

Recorded 2026-12-31T23:31Z, after the first reading ([sky-bodies.tsv](ztf-second-stage/sky-bodies.tsv)) and before any body of the
second. The text above stands as it was recorded.

**The first reading fails its control.** Over the 27 sets S lies 0.75 above that of the whole stack in the median, where
0.3 was allowed, so Z-1 to Z-4 were not read from it. Its numbers were seen. Three differences from the stack are known:

- The noise of an image is measured in blocks of 32 pixels counted from the corner of a cut. A patch counted them from
  its own corner, and a pixel near the clip can then fall on the other side of it. At ccd3-017 this removed the night of
  1787.88 whole, and S fell from 12.39 to 2.34.
- The stack rounds each trial twice, once within a group of nights and once between groups. The first reading rounded
  once, so its trials follow a body more closely.
- The whole maps held 64 bodies at once. They widen the spread that a night is divided by, which a lone body does not.

**Second reading.** Patches have the pixels and the blocks of the whole map, and trials the arithmetic of the search; both
are tested against the stack. With the numerator and weight of the whole maps the two null cells give 12.390 and 7.786,
the scores of the stack. The control reads the registered bodies again, divided by the factors of the maps that held all
of them, under the same two limits. Z-1 to Z-3 are read from **fresh bodies**, 64 at each magnitude and place from the
seed at index 8 of the draw of 2026-12-28T19:41:32Z, divided by the factors of the bare maps. The cells are read from the
whole maps.

The predictions and their limits stay as they are. Two are now less open than they were: the first reading had all five
wide places deeper than the metadata, which favors Z-1, and nearly every body of r 21.4 over the bar of its own place,
which speaks against the second half of Z-2. The night of ccd3-017 is known to give 8.5 of its 12.39, so Z-4 is settled
for that cell.

Seed of the fresh bodies: 26018, value 8 of docs/evidence/anu_qrng/draw-2026-12-28T194132Z.json.
