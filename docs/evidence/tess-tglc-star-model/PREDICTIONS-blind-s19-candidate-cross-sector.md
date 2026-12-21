# Prediction record: the stage 3 candidate in TESS sectors 59 and 73

Written before any sector 59 or 73 pixel is fetched. The candidate is the stage 3 forward peak of sector 19 camera 1
CCD 4 at raw (117, 1901), 33 au, normalized score 7.078 against R3 = 7.013
([blind-s19-ccd-stage3-results.md](blind-s19-ccd-stage3-results.md)); in-sector checks found no static structure
([blind-s19-candidate-null-structure-results.md](blind-s19-candidate-null-structure-results.md)) and a point-like shape
at weak odds of about 1.9 ([blind-s19-shape-test-results.md](blind-s19-shape-test-results.md)).

## Family and footprint

[blind_s19_candidate_family.py](blind_s19_candidate_family.py) at 43c03e810 propagates 243 two-body members (distance
31.5, 33 and 34.65 au, tangential offsets of -1/2, 0, +1/2 grid step per axis, nine radial velocities inside the bound
limit) and maps five days per sector through tess-point
([family-census.tsv](blind-s19-candidate/family-census.tsv), sha256 prefix ba115a6ba6e5c3e0;
[family-samples.tsv](blind-s19-candidate/family-samples.tsv), 3874d407fa0505b8):

| Sector | Camera, CCD | Members on science pixels | Columns, rows over the sector (one-based) |
|---|---|---|---|
| 59 | 1, 4 | 243 of 243 | 1240 to 1694, 1522 to 1595 |
| 73 | 1, 4 | 136 | 46 to 369, 1450 to 1556 |
| 73 | 1, 3 | 78 | 1942 to 2092, 1498 to 1575 |

The sector 19 member at 33 au with zero offsets maps to (117.6, 1902.1), one pixel from the candidate, which bounds the
tess-point convention offset; tracks in the stack come from each sector's own FFI WCS, not from tess-point.

## Expected signal

At 33 au the stage 3 grid injections give median peak scores of 8.37 at 0.72 e/s and 13.16 at 1.43 e/s
([injections-grid.tsv](blind-s19-ccd-stage3/injections-grid.tsv)), so the candidate's 7.08 corresponds to about 0.5
to 0.65 e/s. A peak selected at its threshold carries a positive noise draw (WD81's matched-copy flux runs 1.57 times
its photometric flux), so a real body may be fainter still, near the single-sector threshold of any later search.
The test therefore measures its own power by injection, and the decisive step joins two sectors.

## Method

- Data: TESScut cutouts of the sector 59 and 73 boxes above plus 32 pixels of margin, QUALITY 0 frames, binned to
  3 hours, background by the stage 3 window residual and 30 temporal modes (V2k30), matched filter with a Gaussian
  kernel of sigma 0.8 px (Han et al., arXiv 2611.18452, as in
  [PREDICTIONS-fast-movers-s19.md](PREDICTIONS-fast-movers-s19.md)), Huber robust score, empirical random-path
  normalization, all as in `blind_search_ccd.py`.
- Trials (sector 59): a family dense enough that neighbouring members' sector 59 tracks differ by at most 1 px at every
  bin; each trial is the member's integer shift sequence about its midpoint pixel, searched over the family's
  midpoint pixels dilated by 2 px.
- Threshold R59: the largest normalized score of the same trials over the same pixels in the time-reversed cube.
- Follow-up (sector 73): for each sector 59 peak above R59, and for the three highest sector 59 peaks in any case, the
  members whose sector 59 track passes within 1 px give their sector 73 tracks; the forced score along each is
  normalized by the distribution of 1,000 random family-shaped tracks in the same sector 73 cube, giving a single-track
  p-value p73 (the smallest over a peak's members, multiplied by their count).
- Power: injections of 0.36 and 0.72 e/s along 16 family tracks each into copies of the sector 59 and 73 cubes,
  scored by the same rules; the null's random-track positions take a new seed from the QRNG ledger at launch.

## Predictions

- X-1 (power): the 0.72 e/s injections clear R59 in at least 12 of 16, and the 0.36 e/s injections in between 2 and 12
  of 16. Against it: under 12 of 16 at 0.72 e/s, which means the sector 59 cutout cannot test a body of the
  candidate's flux and the result is a bound only.
- X-2 (candidate): no sector 59 peak above R59 has p73 at or below 0.001. This is the noise prediction: the margin of
  0.065 over R3, the weak shape odds and the null tail at 33 au favor a noise peak.
- Against X-2, and the discovery standard: a sector 59 peak above R59 whose members give p73 at or below 0.001, with
  a point-like shape in both sectors, names a body; its orbit then refits from three sectors.
- Bound: with X-2 holding, the injection recovery at R59 states the flux above which a body on the family would have
  been found in sector 59.
