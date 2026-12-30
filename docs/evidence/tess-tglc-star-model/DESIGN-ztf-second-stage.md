# Design: a ZTF stack as the second stage for TESS peaks under their bar

No image is fetched and no place is scored under this record. It derives the joint false-alarm rate of a TESS
peak followed by a ZTF stack on its track, measures what the retained tables already say about depth and cost,
and names the checks that run on retained data before a fetch is asked for. Every number below is recomputed
from a tracked table unless it is marked exploratory. Checks 1, 2, 3 and 5, the metadata pass and the stacks of 97
places have run since: [results](ztf-second-stage-results.md). Those stacks refute the depth that metadata give for a
single place (5 of 9 places agree by the registered rule, 7 predicted); every depth by the predictor below is an estimate from before.

## Mechanism

The blind search admits a TESS peak when its score passes the bar of its distance shell, a bar set so that
noise alone passes about once per CCD. A peak under the bar is dropped. A second instrument with independent
noise can carry part of that false-alarm budget: TESS fixes a track to about a pixel (21 arcsec) and a distance
to about 20 percent, and a ZTF stack along that track pays trials for the orbits near it alone
([blind_s19_ccd3_ztf_stack.py](blind_s19_ccd3_ztf_stack.py): a disc of 24 arcsec, rates within 24 arcsec in
12.5 days, 20 to 60 au). The TESS bar can then drop, and the stack removes the noise peaks it lets in.

## Measured inputs

| Quantity | Value | Source |
|---|---|---|
| TESS shell bars, CCD 3 and CCD 4 | 6.05 to 7.17 and 6.38 to 7.27 | `blind-s19-ccd3/V4/thresholds.tsv`, `blind-s19-ccd4/V4/thresholds.tsv` |
| Faint injected fluxes of the TESS grid | 0.55 to 0.85 of 0.91 e/s, so 0.50 to 0.77 e/s | `background-box-size/tables-ccd4/injections-grid7-b7.tsv` |
| Of those 256 injections, recovered | 127 by the shell bars, 67 by the one bar over all shells; 181 at a local score of 6.0 (179 by the shell's score), 150 at 6.5, 201 at 5.5 | the same table |
| ZTF stack, target cell against its nulls | 12.29 against 8.29 and 8.02 (CCD 3); 12.86 against 9.02 and 8.77 (CCD 4) | `blind-s19-ccd3/ztf-stack/target-cells.tsv`, `blind-s19-ccd4/ztf-stack/ccd4-cells.tsv` and the reversed tables |
| ZTF recovery, 64 injections each | 64 at r 21.0, 21.4 and 21.8; 30 (CCD 3) and 27 (CCD 4) at 22.2 | the two results records |
| Null cells of one place, offset and reversed together (161) | mean 7.31, sd 0.28 (CCD 3); mean 7.94, sd 0.30 (CCD 4) | the cell tables |
| Offset against reversed cells within a place | means 0.12 (CCD 3) and 0.15 (CCD 4) apart; Kolmogorov distances 0.25 and 0.28, where 0.21 is the 5 percent value | the cell tables |
| Files of one place, 100 days | 140 difference images of whole quadrants, 1.08 GB, median 7.6 MB, and 140 PSF files of 5.8 kB (CCD 3); 168, 1.33 GB, median 7.8 MB, and 168 (CCD 4) | `target-manifest.tsv`, `ccd4-manifest.tsv` |
| Card time of one place with nulls and injections | about 30 minutes | exploratory, from the two runs |

Exploratory counts, from the retained 7 px tables of CCD 4 and not yet recomputed under a fixed rule: a local
score of 6.0 lists 142 forward places away from catalogued bodies and 173 reversed; 6.5 lists 15 places; 5.5
lists 996. Check 5 replaces them: by the shell's score at 6.0, 70 forward and 77 reversed places on CCD 3 and 49
and 79 on CCD 4. N = 142 stays below as an upper case.

## The joint false-alarm rate

Let N be the count of TESS places admitted on one CCD and p the probability that noise lifts the target cell
of one place over its ZTF bar. With independent noise in the two instruments the expected count of false joint
detections on the CCD is N p, and a family-wise rate of 0.05 needs p at or below 0.05 / N. This is a two-stage
screen with a Bonferroni bound over the admitted places.

- **The rank bar alone does not pay for a lower TESS bar.** A target cell above all 80 of its offset cells has
  p at most 1 / 81 = 0.012. The reversed cells do not tighten that bound, since offset and reversed cells
  differ within a place and are kept as two nulls, as the discovery standard has them. With N = 142 that is
  1.75 expected false detections on a CCD; with N = 15 it is 0.19.
- **The null cells of two places are not exchangeable.** The offset cells of CCD 4 and CCD 3 differ by 0.65
  in their means and by a Kolmogorov distance of 0.76, where 0.21 is the 5 percent value for 80 against 80. A
  null pooled over places in raw S is therefore invalid; a pooled null needs each place's cells standardized
  by its own mean and scale.
- **A fitted tail reaches the needed p at a small cost in depth, if the fit holds.** The code's tail, half
  times an exponential with the mean excess of the upper half (`tail_probability`), puts the bar for p = 0.05 /
  142 at 9.11 on CCD 3 and 9.96 on CCD 4 from all 161 cells (the 80 offset cells and the 81 reversed), against
  rank bars of 8.29 and 9.02. A Gumbel law fitted by moments puts it at mean + 5.75 sd, 8.92 and 9.65. Both
  retained detections pass either (12.29 and 12.86). The cost in ZTF depth is 2.5 log10 of the ratio of bars:
  0.10 and 0.11 mag by the exponential tail, 0.08 and 0.07 by the Gumbel law. Either fit extrapolates from 161
  cells to a tail of 3.5e-4, and the two families differ by 0.2 to 0.3 in the bar; this is the weakest term of
  the design. Pooling the offset and reversed cells for these fits is an assumption, since the two differ by
  0.12 to 0.15 in their means. On the retained injections the fitted bar costs more near the limit than the
  ratio of bars suggests: at r 21.8, 64 and 62 of 64 pass the exponential bar, and at r 22.2, 12 and 10 of 64
  pass it where 30 and 27 pass the rank bar.
- **What rank alone can certify.** A bar for p = 0.05 / N needs at least 20 N null cells exchangeable with the
  target. One place's own 80 offset cells serve N up to 4. Pooled over the N admitted places after
  standardizing, a grid of k null cells a place gives N k cells, so k of 20 or more suffices whatever N is, if
  standardizing makes places exchangeable (check 2). A fitted tail that survives check 1 at p = 0.01 is not
  validated at 0.05 / N and sets no detection bar by itself.
- **Each cell of the pool is standardized without itself.** A cell that enters its own place's mean and sd is
  held down by them: among k cells none can exceed (k - 1) / sqrt(k) sd, 4.69 at 24. The target enters
  neither, so such a pool passes noise too often. For normal cells and N = 119 it expects 0.45 false passes at
  24 cells a place and 0.11 at 80, against the nominal 0.05. Leaving each cell out should restore the nominal rate, and
  it carries the error of a place's mean and sd into the bar as a heavier tail.
- **The two instruments are not fully independent.** A star residual, a galaxy, or a ghost of a bright star on
  the track is in both. The ZTF stack moves with the orbit over 100 days while a TESS peak spans 25, so a fixed
  source smears in the stack; the standard's point-source and two-halves tests carry that case, and about half
  of the null cells pass the width test, so it removes little noise. The TESS list is also selected: a place
  admitted by a high noise peak carries no extra ZTF signal, but a place admitted by a subtraction residual
  may. N p therefore counts the independent part alone; the full count is the sum over places of the chance
  that the stack passes given that TESS admitted the place. The offset cells share the place's sky, so they
  bound noise of the stack better than a coincidence with a star or a ghost. The stack's prediction record
  must split the admitted places by a TESS-side flag fixed in advance (a catalogued star or galaxy above a
  stated brightness within a stated distance of the track) and report the two classes apart.

## Depth of ZTF at a place, from image metadata

Each image's `maglimit` gives its noise; for a steady source the stack's 5 sigma limit is
1.25 log10 of the sum of 10^(0.8 maglimit) over the images, the limit of a stack weighted by inverse variance,
and the bar S_bar moves it by -2.5 log10(S_bar / 5).

| Place | r images, g images | Stack 5 sigma, r and g | Both filters at g - r = 0.65 | At the place's rank bar | Measured recovery |
|---|---|---|---|---|---|
| CCD 3 | 52, 47 | 22.47, 22.70 | r 22.68 | r 22.13 | 64 of 64 at 21.8, 30 of 64 at 22.2 |
| CCD 4 | 69, 55 | 22.57, 22.79 | r 22.77 | r 22.13 | 64 of 64 at 21.8, 27 of 64 at 22.2 |

The predictor lands within 0.1 mag of the magnitude where about half of the injections are recovered. Part of
that agreement is a cancellation, so the predictor ranks places and certifies no depth. It fails where one night
holds most images: at the two orbits stacked at (1629, 1859) of CCD 4 it reads 1.1 mag deep, since 166 of 264
images share a night. The results record caps a night at six images, after which it lands within
0.05 mag of the injections on all four stacks. Its other limits:

- it sums every forward frame (99 and 124), while 89 and 112 images lie on the two paths;
- it assumes unit noise at `maglimit` and full flux, while injections return 90 to 95 percent of their flux
  and the search's rounding costs about 15 percent of S;
- it assumes g - r = 0.65, while the CCD 3 body has 1.0 +- 0.2.

Four stacks at three places calibrate it. The control field of 2007 XV50 stays unread for want of its color.

**Where ZTF binds.** On the scale of the CCD 3 record, 0.60 e/s in TESS reads V 21.8, so the faint grid of 0.50
to 0.77 e/s spans V 22.0 to 21.5. One season of ZTF is complete at r 21.8 and half complete near r 22.2. With
V - r of 0.2 to 0.4 for a distant body, ZTF is the deeper instrument across the faint grid and binds near
0.3 e/s in TESS. That scale may read 0.2 to 0.4 mag bright, since JPL gives the body V 22.0 to 22.1; ZTF then
binds nearer 0.36 e/s. A TESS bar near 6.0 is inside what one season confirms on either scale; a peak of
0.26 e/s is not.

## Cost of a place

- **Bytes.** 1.1 to 1.3 GB a place: the two stacks read whole quadrants of difference images, compressed
  (median 7.6 to 7.8 MB), and their PSF files, which add under 1 MB.
- **Geometry of a cutout.** One cutout per image, centered on the reference track at that image's time. The
  code's map has a half-width, in arcsec, of 320 for the 9 by 9 grid, plus the rate margin of 96 over 50 days,
  plus the largest displacement of the orbit family from the reference, plus 12 (`prepare_stage`), and
  `frame_maps` reads 40 px more on every side. With the tilt between map and detector that is 977 px a side
  without the displacement, at 1.012 arcsec a pixel. Over the 119 admitted places the displacement is 11 to 350
  arcsec, median 79 (CCD 3) and 75 (CCD 4).
- **Bytes with cutouts.** The archive cuts difference images, uncompressed: one probe returned the pixels of the
  retained quadrant exactly. One size for a whole place takes a median of 5.2 MB an image; a size fitted to each
  image's date, since the family spreads away from T0, takes 3.4 MB, against 7.6 to 7.8 MB for a compressed
  quadrant. The reversed track needs its own cutouts, 207 and 239 in all at the two stacked places against 140
  and 168 quadrants. At their own displacements and dates one size costs 1.72 and 1.60 GB, more than the quadrants'
  1.08 and 1.33 GB, and the fitted size 0.96 and 0.99 GB. The stack's code reads one size.
- **Cells.** 9 by 9 cells give 80 offset and 81 reversed null cells. 5 by 5 give 24 and 25, enough for the pooled
  rank bar by count, and fail check 3 as registered; 3 by 3 give 8 and 9, too few. None gives a place its own tail.
- **Injections.** A place without injections has no measured depth. The metadata predictor was to stand in, checked on a
  sample of places with injections; that check refuted it for a single place.
- **Totals for both CCDs, both senses, 9 by 9 cells, cutouts fitted by date.** At 207 to 239 cutouts a place and 3.5
  to 4.6 MB each: 9 to 14 GB for the 13 places at bar 6.5, and 86 to 131 GB for the 119 at bar 6.0, against about 16
  and 140 GB in quadrants. A field with a crowded night costs more: the stack at (1629, 1859) read 289 quadrants,
  2.17 GB. Quadrants are the simpler request unless most places turn out far and quiet.

## Expected yield

The forward lists at 6.0 hold 119 places and the reversed lists 156, so the band shows no excess of bodies (the
deficit is unexplained, see the results) and
most admitted places are noise. Two peaks of the sector have been confirmed by a ZTF stack so far, one a
catalogued body and one on no list read. The yield of a second stage is a small count, and the design is
judged by the depth it certifies, not by that count.

## Checks on retained data, before any fetch

Each is exploratory until a prediction record fixes it; none reads a new image.

1. **Is a fitted tail refuted at p = 0.01?** On the retained quadrants of one place, compute every offset cell
   of the 72 px grid that the target's images also cover; the tracked tables do not give that count M, since
   it needs the track on each image, and the 9 by 9 grid used 81 of them. Count the cells above the bar that
   each fit, made on the first 161, puts at p = 0.01, where a fit expects 0.01 M. Neighboring cells share
   pixels away from the middle of the window, so the count's error comes from a jackknife over blocks of 3 by
   3 cells and not from a Poisson law. Against a fit: an expected count more than two such errors from the
   count found. The check is unread below M = 500. A fit that fails is dropped. A fit that passes stays an
   extrapolation below 1 / M and sets no detection bar by itself; by rank the M cells reach p = 0.05 / N for N
   up to M / 20.
2. **Does standardizing make places exchangeable?** First drop every cell whose best track passes within 3
   arcsec of a catalogued body on any night, as the cell of the control field that reads 12.61 on 2007 XV50
   does. Then standardize the null cells of the three retained places by each place's own mean and sd, offset
   and reversed cells apart, and compare the laws pair by pair at 0.05 / 3. Against a pooled null: any pair
   beyond that value. The test has little power in the far tail.
3. **Do 24 cells fix a place's bar?** For each of the 25 blocks of 5 by 5 cells in a retained 9 by 9 grid,
   take the mean and sd of the block's 24 outer offset cells and set the bar at mean + 5.75 sd. Count the 64
   injections above each bar at r 21.4 and r 21.8. Against the 5 by 5 cutout: fewer than 58 of 64 at r 21.4 or
   fewer than 32 of 64 at r 21.8 in any block, the power standard of the two stack records, or bars whose
   range over the blocks exceeds 10 percent of their median, which is 0.1 mag of depth.
4. **Does the metadata predictor hold on the third place?** Predict the depth of the control field from its
   frame table, with the color of 2007 XV50 in place of 0.65, and compare with its measured S at the
   catalogued magnitude. Against the predictor: an error above 0.3 mag.
5. **The admitted places under one rule.** Recount the forward and reversed places at 6.0 and 6.5 on both CCDs
   with one committed score column (the local score or the shell's score) and one committed rule for "away
   from catalogued bodies", and list them with their tracks.

## What a fetch approval would cover

Two requests, in order, each with its own bound, both to the public ZTF archive at IRSA with no login.

1. **Metadata**, approved by the owner and run on 2026-12-28: 99 of 119 places are in reach. One frame-table query per admitted place, a few
   hundred rows of text each, and one request that showed that the archive cuts a difference image. The tables
   gave an estimated depth of every place, and the places ZTF cannot reach are dropped before any image
   is asked for.
2. **Images.** Cutouts along each remaining place's track, under a byte bound stated with the count of places
   and the cutout size that the 9 by 9 grid and each family's displacement fix.

The stack of the admitted places then runs under a committed prediction record, with the target cells
withheld until the nulls and injections are committed, as the two earlier records did.

## What would close this line

- Check 2 fails, so no null can be pooled over places: a place's own cells then serve N up to 4, the second stage
  lowers the TESS bar by less than it costs, and the line closes with that number. A failure of check 3 closes
  the 5 by 5 cutout alone, since the 9 by 9 grid holds 80 offset cells a place.
- The metadata pass shows fewer than half of the admitted places within reach of one season.
- The owner declines the fetch.

## Limits

- One season of ZTF is assumed. More seasons deepen the stack by 1.25 log10 of their count if one orbit links
  them, at the price of more orbit trials; the linked fit of the CCD 4 body over several surveys is the
  precedent, and it is outside this design.
- The V 21.8 scale of 0.60 e/s comes from one body; a selected peak reads high and a red body is brighter in
  the TESS band.
- The lists of check 5 come from two CCDs at one box size.
- The card time is from two runs and was not profiled.
