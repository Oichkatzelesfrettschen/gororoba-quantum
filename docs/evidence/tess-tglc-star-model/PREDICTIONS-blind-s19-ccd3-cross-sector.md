# Prediction record: the CCD 3 core 5,7 peak in TESS sectors 59 and 73

Written before any sector 59 or 73 pixel of this region is fetched. The peak is the stage 3 forward snr maximum of
sector 19 camera 1 CCD 3 core 5,7 at raw (1433, 1998), 36.3 au, snr 7.657 against R = 7.167 under the V4 background
([blind-s19-ccd3-variants-results.md](blind-s19-ccd3-variants-results.md)). In-sector vetting finds no catalogued
body, stationary source or off-track structure behind it and cannot separate a mover from a noise maximum
([blind-s19-ccd3-candidate-vetting-results.md](blind-s19-ccd3-candidate-vetting-results.md)); the snr excess
survives larger null draws ([blind-s19-ccd3-null-scale-results.md](blind-s19-ccd3-null-scale-results.md)).

## Family and footprint

[blind_s19_candidate_family.py](blind_s19_candidate_family.py) at b3139113b with `--candidate=ccd3-5,7` propagates
two-body members at 34.65, 36.3 and 38.115 au (half a grid step on each side of the peak's shell, as for the CCD 4
candidate), tangential offsets of -1/2, 0 and +1/2 grid step per axis and nine radial velocities inside the bound
limit. The track moves at 0.97 of the escape speed at 36.3 au, so the bound limit keeps 81 members at 34.65 au, 81 at
36.3 au and 54 of 81 at 38.115 au: 216 in all. The TESS vector table of that run has sha256 prefix d1099860e96ff5e2
([family-census.tsv](blind-s19-ccd3/cross-sector/family-census.tsv), 0a1ae4cd971eb874;
[family-samples.tsv](blind-s19-ccd3/cross-sector/family-samples.tsv), 8e40762aa3a7b7d1). Extents over the sampled
days (one-based):

| Sector | Camera, CCD | Members on science pixels | Columns, rows |
|---|---|---|---|
| 59 | 1, 4 | 216 of 216 | 423 to 746, 1595 to 1667 |
| 73 | 1, 3 | 216 of 216 | 1165 to 1568, 1556 to 1672 |
| 86 | 1, 4 | 85 | 1909 to 2091, 1543 to 1634 |

The sector 19 member at 36.3 au with zero offsets maps to (1433.5, 1998.9), within a pixel of the peak. Sector 86 holds
under half the family at the CCD edge and stays outside this test.

## Expected signal

The V4 grid injections at 0.91 e/s (the grid unit) give median peak snr of 9.4 to 10.3 per shell, and the score
saturates above that (12.5 at 1.82 e/s) ([injections-grid7.tsv](blind-s19-ccd3/V4/injections-grid7.tsv)), so the
peak's 7.66 corresponds to roughly 0.6 to 0.75 e/s, and less after the Eddington correction of a peak selected at
its threshold. A body that bright sits near the single-sector threshold of a later search, as the CCD 4 candidate did.

## Method

- Data: TESScut cutouts of the two boxes above plus 64 pixels of margin, QUALITY 0 frames, binned to 3 hours, with the
  orbit gap's empty bins dropped, through [blind_s19_cross_data.py](blind_s19_cross_data.py) with a candidate
  selector added in the same way as the family tool's and the neighbour check of PR 1331.
- Background and score: the stage 3 window residual with 30 temporal modes (V2k30), the matched filter and the Huber
  robust score of [blind_search_ccd.py](blind_search_ccd.py). V4's column and box medians need full CCD columns, which
  a cutout lacks; the sector 19 peak is the rank-1 forward peak of its core under V2k30 too (snr 8.50).
- Trials: the dense family of the cross-sector tool, made for this peak by its lattice rule: every member has
  another within 1 px at every bin its mask covers (the neighbour check of PR 1331), each member a track in both
  cutouts. The member count and the covering radius of 3,000 test orbits are measured and reported; neither is chosen
  after the data.
- Statistic: for each member, the sector's robust score along its track, normalized by the mean and standard deviation
  of the same member's score at the null offsets below (S59, S73), and the joint score J = (S59 + S73) / sqrt(2). The
  test statistic is the largest J over the family, so the family carries one trial factor.
- Null: 1,000 realizations, each moving every member's track by one random integer offset in sector 59 and an
  independent one in sector 73, with each offset at least 8 px from the true position and the moved track inside the
  cutout's science area for the coverage that `MIN_COVERAGE` requires. Within each sector the 1,000 offsets are drawn
  without replacement from the valid ones (about 16,000 with the 64 px margin), and the family moves as one rigid set,
  which keeps the pixels its members share. Independent offsets keep each sector's noise
  and break the cross-sector coherence that only a body on the family carries. The joint p-value is
  (1 + the count of null maxima at or above the observed one) / 1,001. The offsets take a new seed from the QRNG
  ledger at launch, named in the results. A diagnostic, not a gate: the distribution of null maxima from offsets of 8
  to 24 px against that from offsets beyond 40 px, which shows whether nearby noise differs from distant noise.
- Power: injections one at a time, each into its own copy of both cubes, of 0.45, 0.68 and 0.91 e/s along 16 members
  spread evenly over the family, each scored like the data against its own copies' null.

## Predictions

- J-1 (power): at 0.68 e/s at least 12 of 16 injections reach a joint p at or below 0.01. Against it: fewer, which
  makes the test a bound only, stated through the recovery curve over the three fluxes.
- J-2 (the peak): the observed joint p exceeds 0.01. This is the noise prediction: a peak 0.49 above R in one core of
  64, with in-sector checks that cannot separate it from a noise maximum, is more likely noise than a body.
- Against J-2, and the discovery standard: a joint p at or below 0.001 with S59 and S73 each positive and each at or
  above its own sector's 95th null percentile, and a point-like shape in both sectors: the fitted Gaussian width of the
  stacked track stamp (`fit_gaussian` of [blind_s19_shape.py](blind_s19_shape.py)) inside the central 95 percent
  interval of the recovered injections' widths in the same sector, the rule of
  [blind-s19-shape-test-results.md](blind-s19-shape-test-results.md). The orbit then refits from three
  sectors and sector 86 becomes its first prediction.
- Between them: a joint p from 0.001 to 0.01 is reported as a follow-up target, not a detection.
- Bound: with J-2 holding, the injection recovery at p 0.01 states the flux above which a body on the family would
  have been found.

## Limits

The family spans the sector 19 fit's distance shell and grid step; a body outside them (an eccentric orbit faster
than the bound limit allows, or a distance outside 34.65 to 38.115 au) is not tested. The null keeps each sector's
spatial noise at other positions in the same cutout, so a defect fixed to the true position (a column, a star) would
raise J in data and null alike only where it lies.

## Amendments before data

The record at 31cc403ab named a 32 px margin, left the shape criterion and the family's density rule in words, and
drew offsets with replacement. The second review round of PR 1332 found the 32 px margin leaves about 4,000 valid
offsets per sector and the shape criterion open to judgment after the data; the amendments above (64 px margin,
offsets without replacement, the injection-interval shape rule, the lattice rule) were committed before any pixel of
the two regions was fetched.
