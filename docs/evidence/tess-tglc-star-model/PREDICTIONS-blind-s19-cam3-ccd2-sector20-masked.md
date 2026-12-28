# Predictions: the camera 3 CCD 2 peak in sector 20 with the bright pixels masked

Written 2026-12-28T05:43Z, before any score of the masked sector 20 pixels is computed. The unmasked read of the same
cutout is done and known: [results](blind-s19-cam3-ccd2-cross-sector-results.md). This record fixes one mask, the
statistic, four predictions and what the counts mean for the next decision.

## What is known before the read

- The unmasked read: the family's place ranks at p 0.239 forward and 0.353 time reversed; the registered places
  recover 5, 10 and 12 of 16 injections at 0.26, 0.40 and 0.50 e/s. The seven places with dy at or above 8
  recover 1, 3 and 3 of 7; the nine others 4, 7 and 9 of 9.
- The cutout holds 232 pixels whose median over the bins exceeds 1,000 e/s, 169 of them in rows 44 and up,
  below the family's rows; the median pixel is 93 e/s.
- Rehearsal (exploratory, sector 19 pixels): on one stand-in of the earlier rehearsal, cut from the sector 19
  cutout with the sector 20 bundle's shape, the mask below covers 870 of 9,702 pixels, every registered place
  stays read, the uninjected places give 0 forward and 1 reversed at p at or below 0.01, and the recovery is 2
  and 12 of 16 at 0.26 and 0.50 e/s against 1 and 12 unmasked. The stand-in holds no saturated column.

## Inputs and method

- Pixels: the pinned sector 20 cutout and family of
  [large-files.sha256](blind-s19-cam3-ccd2/cross-sector/large-files.sha256); no request, no download.
- Mask: `blind_s19_cross_search.py mask DIR OUT 1000 2`. A pixel whose median over the bins exceeds 1,000 e/s,
  and every pixel within 2 px of one, is empty in every bin. 1,000 e/s is about ten times the median pixel: the
  photon variance of such a pixel is ten times the background's, so it carries a tenth of the weight in a
  matched stack while its pointing residual grows with its flux. 2 px is the core of the point-spread function.
  The mask is a function of the pixels' medians alone and is computed once; another threshold or growth is
  exploratory.
- Read: `inject1 OUT 0 16`, `forced OUT`, then `inject1 OUT FLUX 16` at 0.26, 0.4 and 0.5 e/s, with the scorer at
  the commit of this record: the registered statistic, the sixteen registered places, the rank among the places
  beyond the exclusion. A masked pixel has no weight in the temporal modes, the matched filter or a stack, and
  a place is read while half of a track's bins keep weight.
- Seed: the normalization takes its 24 trial tracks by the engine's fixed seed; the read takes no other draw.

## Predictions

- **M-1, the control.** All sixteen registered places are read on the masked cube, and at most 2 of them rank
  at or below 0.01 uninjected, forward and time reversed. Otherwise the read is unread and states nothing.
- **M-2, the cause.** If the bright pixels damp the places with dy at or above 8, those seven places recover at
  least 5 of 7 at 0.50 e/s (3 of 7 unmasked), and the median forward score of the places with dy at or above 8
  lies within 0.18 of the median of the places with dy from -7 to 7 (0.35 lower unmasked). Counts against the
  cause: at most 3 of 7 at 0.50 e/s and a difference above 0.26. Any other pair of numbers is undecided.
- **M-3, the reach.** Fewer than 12 of 16 injections are recovered at 0.26 e/s; the count expected is 5 to 8.
  Counts against: 12 or more, the level at which the first record let a read exclude a flux.
- **M-4, the peak.** The family's place ranks above 0.005 forward. This is a second read of the same pixels, so
  its threshold is half the first read's. Counts against: a forward rank at or below 0.005 with the reversed
  rank above it, which would name the place a candidate to test on fresh pixels and nothing more.

## What the counts decide

- 12 or more of 16 at 0.26 e/s: the masked cutout tests the flux the sector 19 cutout assigns the peak, and a
  rank above 0.005 excludes a body of that flux at the recovered share for the tracks injected. The full-frame
  download is then not needed for this question.
- Fewer than 12 of 16 at 0.26 e/s: the cutout does not test that flux, masked or not, and the decision on the
  full-frame download returns to the owner with the counts of this read.

## What the read cannot show

- It is no second sample: the pixels are those of the first read, and the two ranks are dependent.
- The sixteen injections share one cube and one normalization and follow members' exact tracks; a body between
  members and the dependence between places stay unmeasured.
- One mask is read. A gain or loss at another threshold is not a result of this record.
