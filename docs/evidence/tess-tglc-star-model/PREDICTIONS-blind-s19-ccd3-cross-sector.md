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

- Data: the two boxes above plus 64 pixels of margin, QUALITY 0 frames, binned to 3 hours, with the orbit gap's empty
  bins dropped, cropped from the full-width row strips of the wide record
  ([PREDICTIONS-blind-s19-ccd3-cross-sector-wide.md](PREDICTIONS-blind-s19-ccd3-cross-sector-wide.md)), which the
  calibrated-image reader `tess_ffi_strips.py` bins exactly as the TESScut path of
  [blind_s19_cross_data.py](blind_s19_cross_data.py) does (bit-identical on a calibration box); the owner chose one
  fetch for both tests (2026-12-21).
- Injections, here and below: along off-lattice test orbits drawn in the family's parameter space, not along members,
  so the recovery includes the family's covering loss.
- Background and score: the stage 3 window residual with 30 temporal modes (V2k30), the matched filter and the Huber
  robust score of [blind_search_ccd.py](blind_search_ccd.py). V4's column and box medians need full CCD columns, which
  a cutout lacks; the sector 19 peak is the rank-1 forward peak of its core under V2k30 too (snr 8.50).
- Trials: the dense family of the cross-sector tool, made for this peak by its lattice rule: every member has
  another within 1 px at every bin its mask covers (the neighbor check of PR 1331), each member a track in both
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
- Null exclusion: a rigid move can carry a body on the family in both sectors, through a member m' whose moved track
  lands on member m's true track in sector 59 while the independent sector 73 offset does the same for the same m'.
  The family's density makes that likely (several members within 1.5 px of any point of the sector 59 footprint, each
  then needing one of about 16,000 sector 73 offsets: about 4e-4 each), and each such realization caps the joint p
  near the fraction of them, above 0.001. An offset pair is therefore rejected and redrawn, before any score is read,
  when some member moved by it stays within 2 px of some unmoved member's track at every covered bin in both sectors;
  the check uses the family geometry alone, and the results report the rejected fraction.
- Power: injections one at a time, each into its own copy of both cubes, of 0.45, 0.68 and 0.91 e/s along 16 off-lattice
  test orbits spread evenly over the family's parameter space, each scored like the data against its own copies' null.

## Predictions

- J-1 (power): at 0.68 e/s at least 12 of 16 injections reach a joint p at or below 0.01. Against it: fewer, which
  makes the test a bound only, stated through the recovery curve over the three fluxes.
- J-3 (power at discovery): at 0.91 e/s at least 12 of 16 injections reach a joint p at or below 0.001. Against it:
  fewer, which means the discovery standard below cannot be met by a body at or below 0.91 e/s, stated with the
  recovery curve; a null-exclusion fraction above 1 percent is reported beside it.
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

The family's distance band (34.65 to 38.115 au, half a grid step around the 36.3 au shell) and its speed cut (the
local escape speed) are limits of the sector 19 search grid, not constraints the data or physics set. A census at
6f22026fd (`--speed=2 --distances=15,...,80`, with each distance's tangential velocity scaled to keep the t0 sky
rate; [family-census-wide.tsv](blind-s19-ccd3/cross-sector/family-census-wide.tsv), sha256 prefix 1f2e1a1e4c84ff9b,
[family-samples-wide.tsv](blind-s19-ccd3/cross-sector/family-samples-wide.tsv), dd9f16a4b1471e4f) measures how little the
25-day arc constrains distance: the central track at 30 au departs from the 36.3 au track by at most 0.67 px over
the arc, at 55 au by 1.09 px, at 25 au by 1.45 px and at 15 au by 4.57 px. A body on the sector 19 track at 25 to 55
au, bound or not, spreads in sector 59 over CCD 4 columns 46 to 2091 and CCD 3 columns 916 to 2040, and in sector 73
over most of CCDs 3 and 4. This record tests the narrow band only, so its J-2 outcome bounds a body in that band and
says nothing about one elsewhere on the arc; a free-distance test needs its own record, trial factor and fetch. The null keeps each sector's
spatial noise at other positions in the same cutout, so a defect fixed to the true position (a column, a star) would
raise J in data and null alike only where it lies.

## Amendments before data

The record at 31cc403ab named a 32 px margin, left the shape criterion and the family's density rule in words, and
drew offsets with replacement. The second review round of PR 1332 found the 32 px margin leaves about 4,000 valid
offsets per sector and the shape criterion open to judgment after the data; the amendments above (64 px margin,
offsets without replacement, the injection-interval shape rule, the lattice rule) were committed before any pixel of
the two regions was fetched.

## Amendments before any score: review

Committed before any score, injection or null, after an adversarial read of the wide record found the same defect
here: every realization, the data included, normalizes each member's sector score by the mean and standard
deviation of the same member's scores over the other 1,000 realizations (leave one out over 1,001). The wording
above normalized the data out of sample and each null realization in sample, which shrinks the null's tails and
favors the data. The outcome classes of the wide record's review amendment apply here with J-2, J-3 and the
discovery standard in place of W-2, W-3 and the same standard.

## Amendments before any score: family size

Committed before any score, injection or null, from score-free measurements on the workstation at
`blind_s19_ccd3_cross_score.py` commit 72d70143b.

- Size: about 8.0e7 members by Halton volume (admitted fraction 0.533 of its one slab), every member scorable in both
  sectors; the enumerator emits about 58,000 members per second, about 23 minutes for the family.
- Cost: at 1.7e-6 s per member per realization, 1,000 realizations take about 1.4e5 s (38 h) on one GPU. The family
  runs as registered. Realizations may split across GPU hosts; each member's leave-one-out mean and standard
  deviation then come from per-shard sums of the score and its square, which differ from a single pass only in
  floating-point summation order.
- Choices the record left open, as the scorer implements them: null offsets by the Chebyshev metric (16,416 offsets
  from 8 to 64 px); the sector 95th null percentile of S taken at each realization's J maximum; the injection J taken
  over the members near the injected track; the null-offset exclusion tested on 32 sampled base members per slab, so its
  rejected fraction is a lower bound.
