# Prediction: the CCD 3 core 5,7 peak in sectors 59 and 73 at any distance the sector 19 arc allows

Status: prediction, committed before any pixel of the strips below is read. The narrow record,
[PREDICTIONS-blind-s19-ccd3-cross-sector.md](PREDICTIONS-blind-s19-ccd3-cross-sector.md), stands unchanged and runs
on the same pixels; this record adds a test whose family the sector 19 data sets, in place of the search grid's
distance band and the bound-orbit speed cut.

## Why

The family census at 6f22026fd ([family-census-wide.tsv](blind-s19-ccd3/cross-sector/family-census-wide.tsv),
[family-samples-wide.tsv](blind-s19-ccd3/cross-sector/family-samples-wide.tsv)) shows the 25-day sector 19 arc
constrains distance weakly: with each distance's tangential velocity scaled to the peak's t0 sky rate, the central
track departs from the 36.3 au track by at most 0.67 px at 30 au, 1.09 px at 55 au, 1.45 px at 25 au and 4.57 px at
15 au. A body on the peak's track could therefore lie anywhere from about 25 to beyond 55 au, bound or unbound, and
the narrow band covers a small part of that range. The owner chose one fetch serving both tests (2026-12-21).

## Data

Calibrated full-frame images of the public archive, read as row strips by HTTP range through
[tess_ffi_strips.py](tess_ffi_strips.py), QUALITY 0 frames binned to 3 hours exactly as the TESScut path of
[blind_s19_cross_data.py](blind_s19_cross_data.py) bins them. The strips (one-based, inclusive) are the wide census's
extent plus 64 px of margin, clipped to the science area:

| Key | Rows | Columns |
|---|---|---|
| 59-1-4 | 1492 to 1739 | 45 to 2092 |
| 59-1-3 | 1519 to 1744 | 852 to 2092 |
| 73-1-3 | 1413 to 1810 | 45 to 2092 |
| 73-1-4 | 1286 to 1678 | 45 to 2092 |

The narrow record's boxes (sector 59 CCD 4 columns 423 to 746, rows 1595 to 1667; sector 73 CCD 3 columns 1165 to
1568, rows 1556 to 1672, each plus 64 px) lie inside the 59-1-4 and 73-1-3 strips. Before the strips are read, the
reader is calibrated against the retained TESScut cube of the CCD 4 candidate's sector 59 box: bins 20 to 23 must
agree within 1e-3 e/s wherever both are finite (the bins first named, 100 to 103, fall in the orbit gap; see the
amendments), and the results report the largest difference.

## Family

- Members: heliocentric two-body orbits within 1 px per axis of the peak pixel at t0 (column 1433, row 1998 of sector 19
  camera 1 CCD 3), over distances 15 to 300 au (logarithmic), tangential velocity within 3 grid steps per axis of the
  peak's t0 sky rate at that distance, and radial velocity such that the total speed is at most twice the local escape speed (a member whose tangential
  speed alone exceeds that is excluded): six parameters.
- Admission, set by the sector 19 data: a member enters when its sector 19 track lies within 1 px of the peak's
  track (the 36.3 au grid trial at the peak's velocity) at every bin with weight in the stage 3 score. The admitted
  distance range is measured and reported, not chosen.
- Density: per distance slab, a lattice with steps of 0.7 px along the principal directions of the later-sector
  response; the lattice rule of the cross-sector tool, every member with another within 1 px at every bin its
  coverage mask holds in each later-sector strip; and the covering requirement of the amendments (median at or below
  1 px, 90th percentile at or below 1.5 px over 3,000 test orbits per strip).
- Coverage: a member scores in a sector only where every covered bin of its track lies at least 64 px inside the
  strip; the others are counted by distance slab and reported as untested in that sector.

## Statistic, null and power

As in the narrow record, with its null exclusion: per-member robust scores along each track under V2k30 (S59, S73,
each normalized by the member's own null offsets), J = (S59 + S73) / sqrt(2), the maximum of J over the admitted
family, 1,000 offset realizations of 8 to 64 px drawn without replacement in each sector with offset pairs that carry a moved
member onto an unmoved member's track in both sectors redrawn, and p = (1 + count of null maxima at or above the
observed) / 1,001. A member present in one sector only scores that sector alone, J = S, and enters the maximum. The
offsets take a new seed from the QRNG ledger at launch. Injections one at a time, each into its own copy of both
strips, at 0.45, 0.68, 0.91 and 1.36 e/s along 16 off-lattice test orbits drawn in the admitted parameter space, spread
evenly over its distance range.

## Predictions

- W-1 (power): at 0.91 e/s at least 12 of 16 injections reach p at or below 0.01. Against it: fewer; the family's
  larger trial factor then bounds rather than tests, and the recovery curve states the flux it needs.
- W-3 (power at discovery): at 1.36 e/s at least 12 of 16 injections reach p at or below 0.001.
- W-2 (the peak): the observed p exceeds 0.01, the noise prediction, for the reason the narrow record gives.
- Against W-2: the discovery standard of the narrow record (p at or below 0.001, both sectors positive and above
  their 95th null percentiles, point-like by the injection-interval shape rule in both).
- Between: p from 0.001 to 0.01 is a follow-up target.
- Consistency: both p-values are reported. The narrow family is built separately and need not be a subset of this
  one; a narrow p at or below 0.01 with a wide p above 0.01 reads as the trial factor only when the wide admission
  rule admits the narrow maximizing member, which the results check and report.

## Limits

Distances below 15 or above 300 au (the size check admits none below 20 au), speeds above twice escape (hyperbolic
excess above about 12 km/s at 36 au, interstellar speeds among them), tangential rates more than 3 grid steps from
the peak's, positions more than 1 px from the peak at t0, and members whose tracks do not keep 64 px inside a strip
stay untested. Sectors 47, 60, 72 and 86, which the wide census also reaches, are left for a later record.

## Amendments before any score

Committed after the strip fetch began and before any score, injection or null is computed.

- Calibration: the registered bins 100 to 103 fall in sector 59's orbit gap and hold no accepted frame in either cube,
  so that comparison was empty. Bins 20 to 23 replace them: the strip reader equals the retained TESScut cube bit for
  bit over 71,622 pixels (largest difference 0.0, identical finite pattern), with the same 11,142 frames, 10,623
  accepted, 212 bins and first-bin time. After the fetch, each strip's overlap with the three retained TESScut cubes
  (sector 59 CCD 4, sector 73 CCDs 3 and 4) is compared for values, bin times, WCS pixel positions and accepted
  counts (8,152 for sector 73), and the results report every difference.
- Scored members: the strips reach the science area's column edges, so a rigid offset can move a track off the data.
  A member is scored in a sector only where every covered bin of its track lies at least 64 px inside the strip;
  elsewhere that sector is untested for the member, and the results count the members tested in both sectors, in one,
  and in neither. Offsets stay within 64 px (about 12,700 integer offsets from 8 to 64 px), so a moved scored track
  keeps its coverage.
- Density: set by a covering requirement, not a member budget. On 3,000 Halton test orbits drawn in the admitted
  parameter space, the worst-bin distance to the nearest member has a median at or below 1 px and a 90th percentile at
  or below 1.5 px in each strip. A family that cannot meet it on the available hardware is reported with its achieved
  covering, and the test then counts as a bound.
- Injections: drawn from those off-lattice test orbits, not from members, so the recovery includes the covering loss.
- Size check: one null realization over the scored family is timed before the full null. If 1,000 realizations need
  more than 24 GPU-hours on the build host and the workstation together, the null uses the largest count N that fits;
  p is then reported to 1/(N + 1), and the discovery standard at 0.001 is unreachable when N is below 999.

## Amendments before any score: parameter space

Committed before any score, from an exploratory size check (Halton samples of the parameter space, sector 19 tracks
at the binned times, later-sector tracks every 3 hours over each sector's span, angular offsets read at 21 arcsec per
pixel; TESS positions from the daily Horizons table of the wide census, sha256 a964fe79).

- The family as first written (position fixed at the peak pixel at t0, tangential offsets within half a step) admits
  only 25 to 60 au under the sector 19 rule: its narrow offsets, not the arc, cut both ends. The family therefore
  takes six parameters: distance 15 to 300 au (logarithmic), tangential offsets within 3 steps on each axis (one
  step is 21 arcsec over the 24.98-day span at the member's distance), position offsets at t0 within 1 pixel on each
  axis, and radial velocity up to twice the escape speed. The sector 19 rule alone decides admission.
- Measured on 40,000 samples: no member below 20 au passes the rule (the best reaches 1.38 px at 15 to 20 au), so the
  arc's curvature excludes those distances for this peak at the rule's 1 pixel; admission runs from 20 au to about
  150 au and thins beyond 55 au (fractions of samples admitted: 0.006, 0.037, 0.062, 0.067, 0.041, 0.018 and 0.004 in
  the slabs 20-25, 25-30, 30-36.3, 36.3-45, 45-55, 55-80 and 80-120 au; none of 20,000 samples beyond 120 au).
- A lattice with 0.7 pixel steps along the principal directions of the later-sector response holds about
  2.3 x 10^8 admitted members (8.5 x 10^7 of them at 30 to 36.3 au). The builder recomputes this count; the covering
  requirement above sets the final density.
- Scoring runs over member chunks: each chunk's tracks are computed once and scored at the data's offset and at every
  null offset, keeping each realization's running maximum, so the null costs one pass over the family.
- The strips were chosen from the first family. A wider member whose later-sector track leaves a strip is untested in
  that sector under the scoring rule above, and the results count those members by distance slab.

## Amendments before any score: review

Committed after the first adversarial read of the record (agy on gemini-4-neon-low) and before any score, injection
or null; the reconciliation is in the review record of the pull request that lands the scorer.

- Normalization: every realization, the data included, normalizes each member's sector score by the mean and
  standard deviation of the same member's scores over the other 1,000 realizations (leave one out over 1,001). The
  first wording normalized the data out of sample and each null realization in sample, which shrinks the null's
  tails and favors the data.
- Statistic: J and its maximum run over the members scorable in both sectors. Members scorable in one sector form a
  secondary statistic, the largest S over them in that sector, with its own p from the same realizations; it yields
  follow-up targets only and cannot meet the discovery standard. A rigid offset that carries a body in one sector is
  not excluded; it can only raise null maxima, so it costs power, not validity.
- Outcomes, exclusive and exhaustive: W-2 holds when p exceeds 0.01; a follow-up target is a p above 0.001 and at or
  below 0.01, or a p at or below 0.001 that misses any condition of the discovery standard; the discovery standard
  is a p at or below 0.001 with S59 and S73 each positive and each at or above its sector's 95th null percentile, and
  point-like in both sectors. Against W-3: fewer than 12 of 16 recover at 1.36 e/s, and the discovery standard is
  then out of reach for bodies at or below that flux. With fewer than 999 null realizations, W-3 and the discovery
  standard are reported as unreachable.
- Shape: `fit_gaussian` of [blind_s19_shape.py](blind_s19_shape.py) on the stacked track stamp of the maximizing
  member in each sector; the interval is the central 95 percent of the widths of the recovered W-1 and W-3
  injections in the same sector.
- Density, in order: the 0.7 px lattice is the starting density, the lattice rule must hold, and the covering
  requirement is the acceptance; a family that misses it is reported with its achieved covering and the test counts
  as a bound.
- Size check, corrected: the exploratory script kept samples whose tangential speed exceeds twice escape at zero
  radial velocity instead of excluding them, admitted on every sector 19 bin (stricter than the weighted bins), and
  read later-sector offsets on the t0 tangent basis; about 12,200 of its 40,000 samples lie beyond 120 au (the
  sentence above that names 20,000 is wrong). The builder recomputes every count under this record's rules.
- Reader checks after the fetch, before any score: the 59-1-4 strip equals the retained TESScut cube bit for bit over
  its overlap (201 bins with data, 70,584 pixels per bin, the same finite pattern, 10,623 accepted frames in both;
  the two WCS solutions within 0.04 px). Independently of TESScut, bin 68 of the 59-1-3 and 59-1-4 strips, rebuilt
  from its 54 accepted full frames read by astropy, equals the strip's bin exactly, and each strip's WCS agrees with
  that full-frame header within 0.081 px across the strip's whole width. The sector 73 strips take the same checks.
- Null border: offsets move tracks up to 64 px into strip margins the data's scored tracks never enter, so an edge
  artifact there raises null maxima (conservative).

### Limits added

Two-body heliocentric propagation without planetary perturbations; members whose sector 19 track departs more than
1 px from the peak's; a covering requirement missed on the available hardware (the test is then a bound); members
scorable in one sector only (follow-up targets at most); and, as in the narrow record, a stationary source at the
true position, which the offsets do not sample.

### Reader checks, sector 73 (before any score)

The 73-1-3 and 73-1-4 strips equal the retained TESScut cubes bit for bit over their overlaps: 156 bins with data of
215 in both (the empty bins are empty in TESScut too), 25,986 and 61,047 pixels per bin, the same finite pattern,
8,152 accepted frames in both, the two WCS solutions within 0.039 and 0.038 px. Bin 61 of each, rebuilt from its 54
accepted full frames read by astropy, equals the strip's bin exactly, and each strip's WCS agrees with the full-frame
header within 0.036 and 0.038 px across the whole width. The four strip cubes have sha256
d9fbfa309fc5a04b... (59-1-3), 2b3b2ed981b7fab8... (59-1-4), 85ce82ee62ae292d... (73-1-3) and 4cb248a9b89be50f...
(73-1-4); their full digests and shapes are in the scorer's provenance.

## Amendments before any score: family size

Committed before any score, injection or null, from score-free measurements on the workstation at
`blind_s19_ccd3_cross_score.py` commit 72d70143b (Halton volume estimates of 400,000 points per slab; the enumerator
matched the estimate to 1.0005 on a slice of 4.34 million members with unique, sorted keys).

- Size: about 1.0e11 admitted members, of which about 3.3e10 are scorable in both sectors, nearly all at 25 to 45 au.
  The 15 to 20 au slab admits none, and every member of the 80 to 120 and 120 to 300 au slabs exceeds twice the escape
  speed, so those slabs leave the family.
- Cost: the gather scorer takes 1.7e-6 s per member per realization (random images on the GPU, real geometry), so
  1,000 realizations of the two-sector members take about 5.7e7 s.
- Route (the owner's standing instruction for the afternoon of 2026-12-21: take the recommended option): the lattice
  and the covering rule stay, and the wide record scores only through a pattern-stack scorer. Each sector's distinct
  integer-shift patterns are stacked once over the strip, and a member's score, and each null offset's, is read at its
  t0 pixel, so a track's per-bin pixels become the rounded t0 pixel plus the rounded shift in place of the rounded
  position, at most 1 px apart in any bin, the stage 3 construction. Before any wide score, the pattern scorer's
  largest difference from the gather scorer on a sampled subset, its timing and its projected wall time for 1,000
  realizations are recorded here.
- Stop condition: a projected wall time above 7 days on the GPUs available to the session returns the wide record to
  the owner before any score.
- Choices the record left open, as the scorer implements them: null offsets by the Euclidean metric (12,660 offsets
  from 8 to 64 px); the sector 95th null percentile of S taken at each realization's J maximum; the injection J taken
  over the members near the injected track; the null-offset exclusion tested on 32 sampled base members per slab, so its
  rejected fraction is a lower bound.

## Closure at the narrow null

The owner closed the wide record at the narrow null on 2026-12-23, after the census stop verdict
([census results](blind-s19-ccd3-wide-pattern-census-results.md)) and the fused-scorer projection
([fused scorer](blind-s19-ccd3-wide-fused-scorer.md)). No wide score runs under this record; the cross-sector result for
core 5,7 rests on the narrow null of [the cross-sector results](blind-s19-ccd3-cross-sector-results.md). The cost line
above (1.7e-6 s a member a realization, 5.7e7 s) used a unit timed at 11 columns; at 1,001 columns the merged scorer
costs 2.2e-7 to 2.3e-7 s. The member count and a decomposition of the score's cost continue apart from this record, and
a later wide score needs a new prediction record.
