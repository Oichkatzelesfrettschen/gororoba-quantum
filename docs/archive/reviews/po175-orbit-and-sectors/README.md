# Review record: 2018 PO175 in Pan-STARRS1 and in later TESS sectors

First reader: agy, Neon high, on d14d8bc15. Each finding was tested against the source.

## Places and orbit

| No. | Finding | Disposition |
|---|---|---|
| 1 | Claim 1 and defect 5: times are TAI | Fixed in 0e5bd5ba9 |
| 2 | Claim 1: signs, frame, no doubled warp | Boundary: the reader confirms them; no change |
| 3 | Claim 2: parallax and plate offset | Boundary: confirmed; the daily-track term now also holds the 35 s timing |
| 4 | Claim 3: "upper bounds" | Fixed in 0e5bd5ba9: assumptions stated, both sensitivities retained |
| 5 | Defect 6: zero-weight nearest exposure | Fixed in 0e5bd5ba9 |
| 6 | Defect 6: drift within a season | Boundary: 0.022 arcsec (0.47 of the error) remains; correcting it moves elements at most 0.26 sigma |
| 7 | Defect 7: between-exposure scatter | Fixed in 0e5bd5ba9; ratios do not reproduce the reader's 4.87, 4.21, 3.23 (possibly raw scatter against standard error) |
| 8 | Defect 7: weight with no tie; star count | Fixed in 0e5bd5ba9 |
| 9 | Defect 7: stars shared between exposures | Boundary: their common error is in neither term |
| 10 | Defect 8: UTC/TDB epoch, 3 s of UTC steps | Boundary: stated in the results |
| 11 | Defect 8: repeated stacks in `plate_check` | Fixed in 0e5bd5ba9; key test in e7237bd4f |
| 12 | Defect 8 and recount: 1.295 rounding, omitted floor, warp against stack medians, O-6/O-11 weighting | Fixed in 0e5bd5ba9 |
| 13 | Tests: vertex, held-out coverage, proper motion, `finish`, seven elements, covariance, UTC | Fixed in 0e5bd5ba9 |
| 14 | Tests: `sites_a` never tested | Refuted: fitter A calls it and recovers places generated through `sites_b` |
| 15 | XV50 control cannot separate causes | Boundary: stated, with its untied weight and unstable 2014 peak |
| 16 | O-1 was already known | Boundary: the record's "Known before" lists it; not a blind test |
| 17 | Harder test: per-night PS1 places against the MPC covariance | Boundary: not run |
| 18 | Intra-night ZTF correlation not estimated | Fixed in 0e5bd5ba9 (exploratory): -0.29, -0.30 over 32 pairs |

## Sector scores and positions

| # | Finding | Disposition |
|---|---|---|
| 1 | A noise maximum passes the growth rule | Fixed in 2488b7054: 7.167 gives D 4.17 against 3.51; 27 of 64 noise maxima pass; outcome and title narrowed |
| 2 | Sector 19 and sectors 59/73 use different scales | Boundary: stated, not rescaled |
| 3 | V4k3/V4k10 peaks fall below their reversed maxima; V4 choice | Boundary: stated; the variants record does not separate V4 from V4k3 |
| 4 | Backgrounds-plus-detector row unreported | Fixed in 2488b7054 and 67ede420f: D 3.54; noise 3.51 |
| 5 | The 1.88 gap depends on pairing | Fixed in 2488b7054: 1.15 over all pairs |
| 6 | Controls carry unequal selection; 64 and 4096 columns mixed | Fixed in 2488b7054: selection and both counts per row |
| 7 | Repeated constant controls inflate D | Fixed in 2488b7054: 3.851 to 3.821 |
| 8 | `check` ignores most of `localize.json` | Fixed in 2488b7054. Boundary: `close_bins` needs the cube |
| 9 | Displaced maps overlap; "4 in 65" ignores the edge rule | Fixed in 2488b7054: 2, 3, 2 of 64; overlaps counted. Boundary: not a calibrated rate |
| 10 | "No orbit covariance"; sector 86 "holds" unqualified | Fixed in 2488b7054: sector 59 at 1559 orbit sigma; sector 86 at least 227, but 1.6 of its own radii |
| 11 | Sector 86 more than 230 sigma at 28.4 arcsec | Refuted: at least 227 at 27.4, using 20.29 arcsec/px read from the retained track |
| 12 | Tests miss sky matrix, filter, plants, repeated controls, `localize.json` | Fixed in 2488b7054 |
| 13 | Tests miss `load_strip`, the real WCS and scale matching | Boundary: not covered |
| 14 | A-5 is algebra on opened values | Boundary: verdict stands; the record already says so |
| 15 | No whole-detector null or blind-target test | Boundary: not run; the null is listed under Open |

The last reader of the disk review asked that the two fitters be called what they are. Row O-10 now says that they share the residual, the solver
and the covariance. The first reader's own fit agreed with the elements and is not retained. No mutation test of the orbit code was run by a
checker; the author's planted defects are in the test files.

## Second reader

opencode, deepseek-v4.1-flash at high effort, on the head that answers the first reader. Its verdict was to fix first.

| Finding | Disposition |
| --- | --- |
| "Localizes the body" contradicts the sector 59 distance | Fixed: the rule accepts a peak |
| The column "Daily track less exact" has the opposite sign | Fixed: it is the exact track less the daily one; the numbers stand |
| `repair.tsv` does not cover every table of the first run | Fixed: seven tables |
| The 2.4e-6 has no retained key | Fixed: the text names the tolerance that the check enforces |
| The north error and the detection limit of a season are untested | Fixed |
| The edge limit itself is untested | Fixed: a peak on the limit is inside |
| The synthetic orbit test passes with errors ten times too large, or with east and north exchanged | Boundary: the retained ratios are recorded and not held by a unit test |
| The tie test uses equal weights | Boundary: unequal weights are untested |
| The Gaia test has one noiseless field, without blends, cuts or distortion | Boundary: untested |
| The time test covers two leap dates and not the 3 s inside the fit | Boundary: the results state the 3 s |
| The error-factor test is one-dimensional, the season test linear, and the vertex is clipped on one side | Boundary: untested |
| The weight test empties a bin at every grid point | Boundary: the rule at a single grid point is untested |
| The plant-count test has both sets under 16 | Boundary: one set under 16 is untested |
| The sky-matrix test is linear; `load_strip` is not reached | Boundary: untested |
| The false-localization test has no overlap and no correlated noise | Boundary: untested |
| The growth-rule test shares its rule with the code | Boundary: the retained table holds the 27 and the 7.167 |
| The check leaves out `close_bins` and trusts the stored epochs | Boundary: they need the pixels and the orbit fit; the distance script recomputes the epochs |
| The orbit-distance test omits a shift larger than the offset | Boundary: untested |
| The controls overlap or share the pipeline | Boundary: stated in the results |
| The Pan-STARRS1 errors have no outside check | Boundary: stated; a fit that leaves out a season is `not run` |

## Found while answering

With two workers the orbit fit failed: a pool worker took the package's own `rebound.py` for the installed library. Earlier runs used one worker.
The import now leaves the package's directory out, a test holds it, and the sector distances come out unchanged with two workers.


## Last reader (the Advisor)

| Ruling | Result |
| --- | --- |
| The pull-request text counted three failures of the repair | Fixed there: five, R-2, R-3, R-4, R-6 and R-8 of the orbit part |
| One PO175 test file was not run | Run, passes |
| List each test finding | Done, above |
| Search for digests of the rewritten files | Done; see the commit that adds this table |

## Hosted round (Codex)

| Finding | Disposition |
| --- | --- |
| Replays of retained records run in the nightly workflow | Fixed: they carry the audit marker, gate `core-tess-po175-sector` runs the check, and a synthetic test covers the comparison |
| The three sectors are filtered one after another | Fixed: one pool item a sector; reproduce, peaks, explore and localize rewrite each table they produce byte for byte |
| A sector without a calibration stops the coverage by flux | Fixed: counts stay and the coverage is absent, with a test |
