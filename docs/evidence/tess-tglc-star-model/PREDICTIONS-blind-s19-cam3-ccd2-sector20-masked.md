# Predictions: the camera 3 CCD 2 peak in sector 20 with the bright pixels masked

Written 2026-12-28T05:43Z and revised 2026-12-28T05:53Z after one outside read of the first text, both before any
score of the masked sector 20 pixels is computed. The unmasked read of the same cutout is done and known:
[results](blind-s19-cam3-ccd2-cross-sector-results.md). This record fixes one mask, the test places, the
statistic, four predictions and what the counts mean for the next decision.

## What is known before the read

- The unmasked read: the family's place ranks at p 0.239 forward and 0.353 time reversed; the registered places
  recover 5, 10 and 12 of 16 injections at 0.26, 0.40 and 0.50 e/s. The seven places with dy at or above 8
  recover 1, 3 and 3 of 7.
- The mask and the test places below, which read the pixels' medians and the tracks and no score
  ([mask.json](blind-s19-cam3-ccd2/cross-sector/20-3-4-masked/mask.json),
  [clear-places.tsv](blind-s19-cam3-ccd2/cross-sector/20-3-4-masked/clear-places.tsv)): 939 of 9,702 pixels are
  masked. At their registered places 12 of the 16 injected tracks meet a masked pixel in 30 to 98 of 200 bins;
  the four that meet none recovered 2, 4 and 4 of 4 unmasked. The family's members at the family's own place
  meet one in 0 to 21 bins, median 4.
- Rehearsal (exploratory, sector 19 pixels): on one stand-in of the earlier rehearsal, cut from the sector 19
  cutout with the sector 20 bundle's shape, the mask covers 870 of 9,702 pixels, every registered place stays
  read, the uninjected places give 0 forward and 1 reversed at p at or below 0.01, and the registered places
  recover 2 and 12 of 16 at 0.26 and 0.50 e/s against 1 and 12 unmasked. Its sixteen clear places recover 16 of
  16 at 0.50 e/s on the masked cube, the one flux run there. The stand-in holds no saturated column.

## Inputs and method

- Pixels: the pinned sector 20 cutout and family of
  [large-files.sha256](blind-s19-cam3-ccd2/cross-sector/large-files.sha256); no request, no download.
- Mask: `blind_s19_cross_search.py mask DIR OUT 1000 2`. A pixel whose median over the bins exceeds 1,000 e/s,
  and every pixel within 2 px of one, is empty in every bin. 1,000 e/s is about ten times the median pixel: the
  photon variance of such a pixel is ten times the background's, so it carries a tenth of the weight in a
  matched stack while its pointing residual grows with its flux. 2 px is the core of the point-spread function.
  The mask is computed once; another threshold or growth is exploratory.
- What a masked pixel does: it adds no data to the temporal modes, the variance floor or the matched filter.
  The filter still gives it a score from the unmasked pixels inside its 11 by 11 kernel, at the weight they
  carry, and such a bin counts toward a track's coverage. A flux injected onto a masked pixel is lost with it.
  The mask also changes the temporal modes and the normalization of every place, masked or not.
- Test places: `clear OUT 16`. For each of the sixteen injected members, the place of the registered ring
  (Chebyshev distance 16) nearest its registered place where the 3 by 3 pixels about its track hold no masked
  pixel in any bin, each place taken once. All sixteen exist. They lie in two groups, at dx 16 and dx -16 with
  dy from -12 to 5, in the rows of the family's own place.
- Reads, with the scorer at the commit of this record:
  1. masked cube, registered places: `inject1 OUT 0 16`, `forced OUT`, `inject1 OUT FLUX 16`;
  2. masked cube, clear places: `inject1 OUT FLUX 16 --places=OUT/clear-places.tsv`;
  3. unmasked cube, clear places: `inject1 DIR FLUX 16 --places=OUT/clear-places.tsv`;
  each at FLUX 0, 0.26, 0.4 and 0.5 e/s. The statistic and the rank are the registered ones.
- Seed: the normalization takes its 24 trial tracks by the engine's fixed seed; the reads take no other draw.

## Predictions

- **M-1, the controls.** Uninjected, at most 2 places rank at or below 0.01 forward and at most 2 time
  reversed, counted apart, in each of the three reads, and every place has a finite rank in both directions. A
  read that fails this is unread and states nothing.
- **M-2, the cause.**
  - Local: on the unmasked cube the clear places recover at least 14 of 16 at 0.50 e/s, where the registered
    ring recovered 12. Counts against: 12 or fewer; the bright pixels on a track then do not explain the ring's
    losses.
  - Global: over the three fluxes the clear places recover within 4 injections of the same count on the masked
    and the unmasked cube (48 injections each). A gain of 8 or more under the mask says the bright pixels act on
    the whole cutout through the temporal modes and the normalization; a loss of 8 or more says the mask harms
    the read; a difference of 5 to 7 is undecided.
- **M-3, the reach.** On the masked cube the clear places recover fewer than 12 of 16 at 0.26 e/s; the count
  expected is 6 to 10. Counts against: 12 or more, the level at which the first record let a read exclude a
  flux.
- **M-4, the peak.** On the masked cube the family's place ranks above 0.005 forward: not seen. The threshold is
  half the first read's because this is a second read of the same pixels; among 1,312 places it means more than
  5 places at or above the family's score. A forward rank at or below 0.005 with the reversed rank above 0.005
  names the place a candidate to test on fresh pixels and nothing more; both at or below 0.005 is structure.

## What the counts decide

- 12 or more of 16 clear places at 0.26 e/s on the masked cube: the masked cutout tests the flux the sector 19
  cutout assigns the peak in the rows of the family's place, and a rank above 0.005 excludes a body of that
  flux at the recovered share for the tracks injected. The full-frame download is then not needed for this
  question.
- Fewer than 12: the cutout does not test that flux, masked or not, and the decision on the full-frame download
  returns to the owner with the counts of this read.
- The registered places on the masked cube are reported beside these as the mask's net effect, which includes
  the injected flux the mask removes; no prediction rests on them beyond M-1.

## What the read cannot show

- It is no second sample: the pixels are those of the first read, and the ranks are dependent.
- The sixteen clear places are two groups of neighbors, so their noise draws overlap and a count of 16 stands
  for far fewer independent draws. The injections share one cube and one normalization and follow members'
  exact tracks; a body between members stays unmeasured.
- One mask is read. A gain or loss at another threshold is not a result of this record.

## Revision before the read

The first text (commit `4eaa62c26`) injected at the registered places alone and tested the cause by their
recovery under the mask. One outside reader computed the mask and showed that 12 of those 16 tracks cross masked
pixels, so the mask removes injected flux and the test could fail with the cause true, and that 146 of the 232
bright pixels lie in columns the tracks never reach, so a gain could come through the temporal modes with the
cause false. The revision adds the clear places and reads them on both cubes, splits M-2 into a local and a
global part, counts the controls of M-1 apart by direction, gives M-4 its three cases, and states what a masked
pixel still does. No score of the masked pixels existed at either text.
