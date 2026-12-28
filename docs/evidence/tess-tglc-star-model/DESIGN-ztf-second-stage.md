# Design: a ZTF stack as the second stage for TESS peaks under their bar

No image is fetched and no place is scored under this record. It derives the joint false-alarm rate of a TESS
peak followed by a ZTF stack on its track, measures what the retained tables already say about depth and cost,
and names the checks that run on retained data before a fetch is asked for. Every number below is recomputed
from a tracked table unless it is marked exploratory.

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
| ZTF stack, target cell against its nulls | 12.29 against 8.29 and 8.02 (CCD 3); 12.86 against 9.02 and 8.77 (CCD 4) | `blind-s19-ccd3/ztf-stack/target-cells.tsv`, `blind-s19-ccd4/ztf-stack/ccd4-cells.tsv` and the reversed tables |
| ZTF recovery, 64 injections each | 64 at r 21.0, 21.4 and 21.8; 30 (CCD 3) and 27 (CCD 4) at 22.2 | the two results records |
| Null cells of one place | mean 7.37, sd 0.31 (CCD 3 offset, 80 cells); mean 8.01, sd 0.30 (CCD 4 offset, 80 cells) | the cell tables |
| Images and bytes of one place, 100 days: whole quadrants of difference images, compressed | 280 files, 1.08 GB (CCD 3); 336 files, 1.33 GB (CCD 4); median file 3.3 MB | `target-manifest.tsv`, `ccd4-manifest.tsv` |
| Card time of one place with nulls and injections | about 30 minutes | exploratory, from the two runs |

Exploratory counts, from the retained 7 px tables of CCD 4 and not yet recomputed under a fixed rule: a local
score of 6.0 lists 142 forward places away from catalogued bodies and 173 reversed, and recovers 181 of the 256
faint injections where the shell bars recover 67; 6.5 lists 15 places and recovers 150; 5.5 lists 996 and
recovers 201.

## The joint false-alarm rate

Let N be the count of TESS places admitted on one CCD and p the probability that noise lifts the target cell
of one place over its ZTF bar. With independent noise in the two instruments the expected count of false joint
detections on the CCD is N p, and a family-wise rate of 0.05 needs p at or below 0.05 / N.

- **The rank bar alone does not pay for a lower TESS bar.** A target cell above all of its own 161 null cells
  has p at most 1 / 162 = 0.0062. With N = 142 that is 0.88 expected false detections on a CCD; with N = 15 it
  is 0.09.
- **The null cells of two places are not exchangeable.** The offset cells of CCD 4 and CCD 3 differ by 0.65
  in their means and by a Kolmogorov distance of 0.76, where 0.21 is the 5 percent value for 80 against 80. A
  null pooled over places in raw S is therefore invalid; a pooled null needs each place's cells standardized
  by its own mean and scale.
- **A fitted tail reaches the needed p at a small cost in depth, if the fit holds.** A Gumbel law fitted to one
  place's null cells puts the bar for p = 0.05 / 142 near the place's mean plus 5.7 of its sd, about 9.7 on
  CCD 4 and 9.1 on CCD 3, against rank bars of 9.02 and 8.29. Both retained detections pass (12.86 and 12.29).
  Raising the bar from 9.02 to 9.7 costs 2.5 log10(9.7 / 9.02) = 0.08 mag of ZTF depth. The extrapolation runs
  from 161 cells to a tail of 3.5e-4 and is the weakest term of this design.
- **The two instruments are not fully independent.** A star residual or a galaxy on the track is in both. The
  ZTF stack moves with the orbit over 100 days while a TESS peak spans 25, so a fixed source smears in the
  stack; the standard's point-source and two-halves tests carry that case, and about half of the null cells
  pass the width test, so it removes little noise.

## Depth of ZTF at a place, from image metadata

Each image's `maglimit` gives its noise; for a steady source the stack's 5 sigma limit is
1.25 log10 of the sum of 10^(0.8 maglimit) over the images, and the bar S_bar moves it by -2.5 log10(S_bar / 5).

| Place | r images, g images | Stack 5 sigma, r and g | Both filters at g - r = 0.65 | At the place's rank bar | Measured |
|---|---|---|---|---|---|
| CCD 3 | 52, 47 | 22.47, 22.70 | r 22.68 | r 22.13 | 30 of 64 at 22.2; the source at r 21.96 reads S = 12.29, which puts S = 8.29 at r 22.39 |
| CCD 4 | 69, 55 | 22.57, 22.79 | r 22.77 | r 22.13 | 27 of 64 at 22.2; the source at r 22.04 reads S = 12.86, which puts S = 9.02 at r 22.42 |

The predictor lands within 0.1 mag of the magnitude where half of the injections are recovered, and 0.3 mag
short of the scaling from the detected sources. Two places calibrate it; a third, the control field of 2007
XV50, is retained and untested here.

**Where ZTF binds.** On the scale of the CCD 3 record, 0.60 e/s in TESS reads V 21.8, so the faint grid of 0.50
to 0.77 e/s spans V 22.0 to 21.5. One season of ZTF is complete at r 21.8 and half complete near r 22.2. With
V - r of 0.2 to 0.4 for a distant body, ZTF is the deeper instrument across the faint grid and binds near
0.3 e/s in TESS. A TESS bar near 6.0 is therefore inside what one season confirms; a peak of 0.26 e/s is not.

## Cost of a place

- **Bytes.** 1.1 to 1.3 GB a place: the two stacks read whole quadrants of difference images, compressed. Their
  9 by 9 cells stand 72 arcsec apart, so a cutout that holds them and the rate margin is about 12 arcminutes
  and 2 MB uncompressed, which saves little. A cutout of 7.5 arcminutes holds 3 by 3 cells and the same margin
  at about 0.8 MB, 0.23 GB a place. The archive serves cutouts of science images, which the search of the
  (2015 AB309) region used ([ab309_ztf_region.py](ab309_ztf_region.py)); whether it serves cutouts of
  difference images is not verified, and science cutouts would need their own subtraction.
- **Cells.** 3 by 3 cells give 8 offset and 9 reversed null cells, too few for a place's own tail; they give a
  mean and a scale (the scale to about 18 percent), and the tail then comes from all places pooled after
  standardizing.
- **Injections.** A place without injections has no measured depth; the metadata predictor stands in, and a
  sample of places with injections checks it.
- **Totals for one CCD.** 15 places (bar 6.5): 18 GB in quadrants or 3.5 GB in small cutouts. 142 places (bar
  6.0): 170 GB or 33 GB.

## Expected yield

The forward list at 6.0 holds 142 places and the reversed list 173, so the band shows no excess of bodies and
most admitted places are noise. Two peaks of the sector have been confirmed by a ZTF stack so far, one a
catalogued body and one on no list read. The yield of a second stage is a small count, and the design is
judged by the depth it certifies, not by that count.

## Checks on retained data, before any fetch

Each is exploratory until a prediction record fixes it; none reads a new image.

1. **Does the fitted tail hold?** On the retained cutouts of one place, compute more null cells (other offsets
   and the reversed pass on a wider grid) and compare the empirical rate above mean + 3 sd and mean + 4 sd with
   the Gumbel fit from the first 161. Against the design: an empirical rate more than three times the fitted
   one.
2. **Does standardizing make places exchangeable?** Standardize the null cells of the three retained places by
   each place's own mean and sd and compare the laws. Against a pooled null: a Kolmogorov distance above the 5
   percent value between any two.
3. **Do 17 cells suffice?** Draw 8 offset and 9 reversed cells from a place's 161 many times, standardize the
   target cell by each draw, and read the spread of the result. Against the small cutout: a spread that moves
   a retained detection below the bar for p = 0.05 / 142 in more than 1 of 100 draws.
4. **Does the metadata predictor hold on the third place?** Predict the depth of the control field from its
   frame table and compare with its measured S at the catalogued magnitude. Against the predictor: an error
   above 0.3 mag.
5. **The admitted places under one rule.** Recount the forward and reversed places at 6.0 and 6.5 on both CCDs
   with one committed rule for "away from catalogued bodies", and list them with their tracks.

## What a fetch approval would cover

Two requests, in order, each with its own bound, both to the public ZTF archive at IRSA with no login.

1. **Metadata.** One frame-table query per admitted place, a few hundred rows of text each, and one request
   that shows whether the archive cuts a difference image. The tables give the depth of every place by the
   predictor, and the places ZTF cannot reach are dropped before any image is asked for.
2. **Images.** Cutouts along each remaining place's track, under a byte bound stated with the count of places
   and the cutout size chosen by checks 1 to 3.

The stack of the admitted places then runs under a committed prediction record, with the target cells
withheld until the nulls and injections are committed, as the two earlier records did.

## What would close this line

- Check 1 or 2 fails and no bar reaches p = 0.05 / N at a cost under 0.3 mag: the second stage lowers the TESS
  bar by less than it costs, and the line closes with that number.
- The metadata pass shows fewer than half of the admitted places within reach of one season.
- The owner declines the fetch.

## Limits

- One season of ZTF is assumed. More seasons deepen the stack by 1.25 log10 of their count if one orbit links
  them, at the price of more orbit trials; the linked fit of the CCD 4 body over several surveys is the
  precedent, and it is outside this design.
- The V 21.8 scale of 0.60 e/s comes from one body; a selected peak reads high and a red body is brighter in
  the TESS band.
- The exploratory counts come from one CCD at one box size.
- The card time is from two runs and was not profiled.
