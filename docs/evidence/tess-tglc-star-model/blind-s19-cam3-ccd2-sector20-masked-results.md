# Results: the camera 3 CCD 2 peak in sector 20 with the bright pixels masked

The masked read does not see the peak, and the four predictions of
[the record](PREDICTIONS-blind-s19-cam3-ccd2-sector20-masked.md) hold. With 939 of 9,702 pixels masked the
family's place ranks at p 0.136 forward and 0.048 time reversed, against a threshold of 0.005. Test places clear
of masked pixels recover 7, 13 and 15 of 16 injections at 0.26, 0.40 and 0.50 e/s under the mask and 5, 14 and 15
without it: the bright pixels on a track explain the losses of the registered ring, the mask changes nothing
beyond a track's own pixels, and the cutout does not test 0.26 e/s, the flux the sector 19 cutout assigns the
peak, masked or not.

## Runs

- Record: first text at `4eaa62c26` (2026-12-28T05:44Z), revised at `a70dbb5a6` (05:54Z) after one outside
  read, with a type repair at `5a6fcaddd` (05:55:44Z). The reads started at 05:55:47Z by the run's log, which
  is not tracked, with the scorer at `5a6fcaddd`.
- Mask: `mask DIR OUT 1000 2` on the pinned cutout; 939 pixels
  ([mask.json](blind-s19-cam3-ccd2/cross-sector/20-3-4-masked/mask.json));
  [large-files.sha256](blind-s19-cam3-ccd2/cross-sector/large-files.sha256) pins the masked cube.
- Reads: the three of the record, each at 0, 0.26, 0.4 and 0.5 e/s, on the card. Tables of the masked cube:
  [20-3-4-masked/](blind-s19-cam3-ccd2/cross-sector/20-3-4-masked/); of the unmasked cube at the clear places:
  `injections1-clear-places-*.tsv` in [20-3-4/](blind-s19-cam3-ccd2/cross-sector/20-3-4/).

## The predictions

| Read | Uninjected at p at or below 0.01, forward and reversed | 0.26 e/s | 0.40 e/s | 0.50 e/s |
|---|---|---|---|---|
| unmasked, registered places (the first read) | 0, 1 | 5 | 10 | 12 |
| masked, registered places | 0, 0 | 4 | 11 | 16 |
| unmasked, clear places | 0, 2 | 5 | 14 | 15 |
| masked, clear places | 0, 0 | 7 | 13 | 15 |

Recovered of 16 at p at or below 0.01.

- **M-1 holds.** Every place of the three reads has a finite rank in both directions, and no read exceeds 2
  uninjected places forward or reversed; the unmasked clear places sit at the bound with 2 reversed.
- **M-2 holds, both parts.** Local: the clear places recover 15 of 16 at 0.50 e/s on the unmasked cube, where
  the registered ring recovered 12. Global: over the three fluxes the clear places recover 35 of 48 on the
  masked cube and 34 of 48 on the unmasked one, a difference of 1.
- **M-3 holds.** 7 of 16 at 0.26 e/s on the masked cube at the clear places; the record expected 6 to 10.
- **M-4 holds.** Forward score 3.1628, p 0.136 (177 of 1,312 places at or above it); time reversed 3.5084, p
  0.048. Not seen.

## What the mask changes (descriptive)

- At the registered ring the seven places with dy at or above 8 recover 1, 5 and 7 of 7 under the mask, against
  1, 3 and 3 unmasked, although the mask removes the injected flux in 30 to 98 of their 200 bins; the seven with
  dy at or below -8 recover 2, 5 and 7 (3, 5 and 7 unmasked) and the two with dy 0 recover 1, 1 and 2 (1, 2 and
  2).
- Scores rise at every place. The median forward score by rows of the offset is 2.25, 2.49 and 2.53 for dy at
  or below -8, from -7 to 7 and at or above 8, where the unmasked read gave 2.03, 2.24 and 1.89: the lower rows
  no longer score low.
- The places within 5 px of the family's place have a median 0.49 above the places beyond 15 px forward (2.89
  against 2.40) and 0.12 reversed (2.68 against 2.56); unmasked the excess was 0.40 and 0.30. Those 121 places
  read overlapping pixels and are about one draw in each direction, and both medians lie below the 90th
  percentile of the far places (3.19 and 3.27).
- The reversed rank of the family's place, 0.048, is the lowest of the four ranks of the two reads. It is above
  the threshold, in the time direction a body does not raise, and no registered rule reads it.
- The clear places are two groups. The nine at dx -16 recover 6, 9 and 9 of 9 under the mask (3, 9 and 9
  unmasked); the seven at dx 16 recover 1, 4 and 6 of 7 (2, 5 and 6).

## What the counts decide

- Fewer than 12 of 16 at 0.26 e/s: the cutout does not test that flux, and the decision on a further read went
  back to the owner with these counts. The read chosen next is a star model fitted on the cutout, rehearsed
  first on a sector 19 stand-in; the full-frame download stays undecided behind it.
- Read by the same level of 12 of 16, which the record fixed for 0.26 e/s alone, the clear places recover 0.40
  e/s at 13 of 16 under the mask and 14 of 16 without it, and 0.50 e/s at 15 of 16 on both cubes.

## Limits

- The pixels are those of the first read; the ranks of the two reads are dependent, and the second took half
  the first's threshold for that reason.
- The sixteen clear places are two groups of neighbors and stand for far fewer than sixteen noise draws; the
  groups differ at 0.26 and 0.40 e/s.
- The injections follow members' exact tracks; a body between members stays unmeasured. One mask was read.

## State of the peak

The peak remains undecided. Two reads of the sector 20 cutout do not see it; tracks clear of bright pixels are
recovered at 0.40 e/s and above at 13 or more of 16, and at 0.26 e/s at 7 of 16. No registered statistic favors
a body.
