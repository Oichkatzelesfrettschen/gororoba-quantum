# Prediction record: the camera 3 CCD 2 forward peak in TESS sector 20

Written before any sector 20 pixel is requested. The peak is the forward maximum of the blind search of sector 19
camera 3 CCD 2 at raw column 213, row 1966, trial distance 77.812 au, tangential heliocentric velocity
(-3.172789e-04, 6.345577e-04) au/day east and north. It stands above the reversed maximum of that CCD at the four
background box sizes read (score 6.994 at 15 px; [background-box-size/RESULT.md](background-box-size/RESULT.md),
[admission-b15.tsv](background-box-size/tables-cam3-ccd2/admission-b15.tsv)),
and the census of catalogued bodies is empty at its place
([blind-s19-cam3-ccd2/known-bodies.tsv](blind-s19-cam3-ccd2/known-bodies.tsv)). The chance expectation of a larger
forward peak on that CCD is 0.59 at 15 px, so the prior of a body is low.

## Family and footprint

The 25-day arc fixes the sky rate against TESS and leaves the distance open: at 78 au the rate is almost all
parallax, and the curvature that separates 78 au from 104 au is under one pixel over the sector. The family
therefore keeps the peak's mean sky rate against TESS over the sector 19 bins at every distance (the tangential
velocity at distance d is (d / d0) v + (1 - d / d0) w, with w the mean velocity of TESS, 0.0174 au/day), with
offsets of half a grid step on each axis and every bound radial velocity. Under that rule a bound orbit exists
from 67.21 to 89.80 au (`blind_s19_cross_data.py bound`, a scan from 38.9 to 155.6 au in steps of 0.058 au, one
contiguous interval), and the family spans 67.3 to 89.7 au. An unbound body, or a bound one outside that interval,
is outside this read.

| Sector | Camera, CCD | Grid points on the CCD | Columns, rows over the sector (one-based) |
|---|---|---|---|
| 19 | 3, 2 | 16,875 of 17,500 (one daily time lies outside the sector's pointing table) | 184.9 to 238.9, 1962.0 to 1966.6 |
| 20 | 3, 4 | 17,500 of 17,500 | 1738.8 to 1798.7, 1877.6 to 1888.3 |

The rows come from `blind_s19_cross_data.py extent` (625 rows of a five-point grid on each axis of the family's
unit cube, daily times over each sector, tess-point 0.9.5.post1). The sector 20 cutout is the box of columns 1738 to
1799 and rows 1877 to 1889 with 32 pixels of margin: columns 1706 to 1831, rows 1845 to 1921, 126 by 77 pixels,
taken in one TESScut request. A family member whose track leaves the returned tile counts as unread, and the
result states the share of members read at every bin.

## Expected signal

At 80 au the faint injections of that CCD at 15 px give median peak scores of 8.72 at 0.50 e/s, 9.32 at 0.59,
10.17 at 0.68 and 9.93 at 0.77 e/s (16 injections each, factors 0.55 to 0.85 of 0.91 e/s;
[injections-grid7-b15.tsv](background-box-size/tables-cam3-ccd2/injections-grid7-b15.tsv)), and 13 of the 16 at
0.50 e/s exceed the peak's 6.994. The peak therefore reads as a body fainter than 0.50 e/s: about 0.40 e/s by
proportion to the 0.50 e/s median. A peak selected as the maximum of its CCD carries a positive noise draw (the
matched-copy flux of WD81 ran 1.57 times its photometric flux in the sector 19 camera 1 study), so the de-biased
reading is about 0.26 e/s. The read measures its own power at 0.50, 0.40 and 0.26 e/s.

## Method

- Data: one TESScut cutout of the box above, QUALITY 0 frames binned to 3 hours, background, matched filter
  (Gaussian kernel of sigma 0.8 px), Huber score and random-path normalization as in
  `blind_s19_cross_search.py search`, the scorer of the
  [camera 1 CCD 4 record](PREDICTIONS-blind-s19-candidate-cross-sector.md).
- Trials: the dense family of `blind_s19_cross_data.py family --candidate=cam3-ccd2-0,7`, in which a neighboring
  member lies within 1 px at every sector 20 bin; each trial is a member's integer shift sequence about its
  midpoint pixel, searched over the family's midpoint pixels dilated by 2 px.
- Statistic F: the largest forward score of those trials.
- Null draws, five: the largest score of the same trials in the time-reversed cube (R20), and the largest forward
  and reversed scores of the same trials moved by -20 and by +20 rows (`blind_s19_cross_data.py shifted`), places
  of the same cutout that the family's own tracks do not cross. The rank of F among the five gives
  p = (1 + number of draws at or above F) / 6. The five draws share one cutout and one background fit, so they
  are exchangeable with F under the null only as far as the cutout is uniform; a star brighter than G 8 within
  10 px of one place and not another is reported with the result.
- Power: `blind_s19_cross_search.py inject` at 0.50, 0.40 and 0.26 e/s, 16 family tracks each, evenly spaced over the
  usable members; an injection counts as recovered when the largest score of the whole search within 2 px of its
  midpoint exceeds R20. The injection tracks are chosen by rank, so the power takes no random seed.

## Predictions

- Z-1 (power): at least 12 of 16 injections at 0.40 e/s exceed R20, at least as many at 0.50 e/s, and between 2
  and 14 of 16 at 0.26 e/s. The family holds far fewer trials than a whole CCD, so R20 is expected below the
  sector 19 threshold of that CCD, 6.825. Against it: fewer than 12 of 16 at
  0.40 e/s, in which case the cutout cannot test a body of the peak's measured flux and the outcome is undecided
  whatever F reads.
- Z-2 (the peak): F does not exceed all five null draws (p above 1/6). This is the noise prediction.
- Outcomes, fixed here:
  - chance: F is at or below R20 and Z-1 holds at 0.40 e/s. The result then states the recovery rate at each flux
    as the bound on a body of the bound family.
  - undecided: Z-1 fails at 0.40 e/s; or F exceeds R20 and does not exceed all five draws.
  - survives: F exceeds all five null draws (p = 1/6). One further sector at this score does not name a body: under
    the null it happens once in six. A surviving peak goes to the sectors that the family census lists next
    (25, 26, 40 and later), where the family is narrower in distance because the sector 20 position selects it.
- No outcome is reported outside the repository.
