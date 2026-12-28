# Which signals survive the measurement procedure?

The answer changes with coverage. One ZTF night shows a repeatable positive
flux on the predicted track. The complete-track test lacks enough controls to estimate a false-alarm
rate. A separate bound rules out a top-one-percent rank on the full grid. The survey can measure
misses among its planted sources. The number of unseen bodies in the sky
still depends on the population and follow-up policy.

The [registration](PREDICTIONS.md) follows the eight-season fit
[PR 1535](https://github.com/Oichkatzelesfrettschen/gororoba-quantum/pull/1535)
and the box study
[PR 1530](https://github.com/Oichkatzelesfrettschen/gororoba-quantum/pull/1530).
Both merged before integration. The replay uses the final tables at
4c6c55528. Earlier openings remain retrospective. Both orbit fits use
the same seasonal measurements. The two position estimators below share
the images and point-spread functions. Count each pair as one observation.

## Can a night locate the body?

[Held seasons](held-seasons.json) refits six state coordinates from seven
seasonal positions, leaving out the entire season under test. The earlier
three-season orbit supplies the initial state and planetary correction.
Only 718 of 776 readable exposures in 2021-25 have positive weight at the
target. The weight at a different point on the map cannot supply a position.

For image numerator A and inverse variance Q, the fixed flux is ΣA/ΣQ
and its formal score is ΣA/√ΣQ. Common reference images can inflate that
score. Compare the maximum over nights with the same maximum on a displaced
track. With k controls reaching it out of N, the upper rank is (k+1)/(N+1).
A rank has a probability interpretation only under exchangeability.

- The largest score is 6.899 on 2022 August 10, five red images centered at
  JD UTC 2459801.986653. Alternating exposures give 5.831 and 3.761.
  Only two controls span all 308 nights. The registered test is unresolved.
- An exploratory restriction to exposures covering all 289 positions
  keeps 214 nights and the same maximum. Four controls reach it, rank
  5/289. This misses the 0.01 criterion. The change of support followed
  inspection and needs fresh validation.
- A [native detector fit](night-centroid.json) eliminates one constant
  background per stamp and shifts the instrument profile across the raw
  samples. All five fluxes are positive. Its peak is 0.00 arcsec east and
  0.25 south on a 0.25 arcsec mesh. The fixed and position-fitted scores
  are 7.452 and 7.469. Two displaced fits beat the latter. These local
  ranks condition on the selected night. The offset lacks an injected
  astrometric uncertainty. Check fresh nights, independent references
  and calibration against field stars before using individual positions.
  The Minor Planet Center decision remains with the observer.

### Can missing controls reverse the single-night decision?

For an exploratory bound, keep all 308 target nights. Treat a displaced
night as missing if any target exposure lacks weight there. A control
that already reaches 6.899 on one fully matched night must reach at least
that much over all nights, whatever its missing scores. Twelve distinct
controls do. Thus every completion gives a rank between 13/289 (4.50%)
and 289/289. Even the most favorable completion misses the 1% cut.
This is an inequality for the observed lattice. It needs no assumption
about why a score is missing. Interpreting the rank as a probability
still requires comparable noise and selection.

Scaling by nightly dispersion changes which night looks best. On the 214 complete nights
divide every score by the larger of one and the standard deviation of
all 289 scores that night. Including the target keeps the operation
symmetric. The maximum moves to BTJD 2906.836 with score 4.832 and
rank 18/289. Both halves stay positive. The earlier selection and
this exploratory scaling use the same data.

[The six-night comparison](https://github.com/Oichkatzelesfrettschen/gororoba-quantum/pull/1543)
at a78852f91 uses the fitted eight-season orbit and a local position
search. Its August 10 peak is 5.58 after division by 1.29, or about
7.20 before scaling, with an offset of −0.12 east and −0.22 north.
Our held-season detector peak differs by 0.12 and 0.03 arcsec. Both
use the same exposures. The other study's strongest motion comparison
uses 142 nights, scoring 21.94 along the orbit versus 9.18 or 11.11
at fixed sky positions. The penalty for choosing one night differs
from the test of motion pooled across nights. For the next comparison,
partition images by shared reference and estimate within-night
covariance before testing new data.

## Can color move the measured position?

The [known control](../blind-s19-ccd4/astrometry/known-body.txt) differs
from the catalog by −0.14 and +0.12 arcsec. Its green and red mean epochs
differ by 16.9 days. The pooled green-minus-red offset of −0.23 ± 0.12
arcsec east is a hint. A chromatic atmosphere predicts a shift proportional
to tan(z) toward the zenith. A fixed camera offset rotates with the detector.

[Paired gradients](refraction.json) compare signed green and red flux
gradients one arcsecond around the forced position on 161 shared nights.
Fitting on four seasons and testing on the fifth gives weighted losses
114.923 for zero, 115.286 for the zenith term and 116.569 for a fixed sky
vector. The zero model wins narrowly. These gradients depend on seeing
and are proxies for position. The camera-frame comparison with matched
stellar colors remains open.

[Star fits](star-transfer.json) use the listed IRSA catalogs and PS1 DR2
query. Regress catalog magnitude minus instrumental magnitude minus the
header zero point on stellar g−r. One quadrant gives slopes −0.124 and
+0.111 from 108 green and 45 red stars. For slopes b and intercepts a,
the inferred color is (g₀−r₀+a_g−a_r)/(1−b_g+b_r). Applying just this
pair to the signed five-season means moves the color from 0.722 to 0.608
and r from 22.137 to 22.198. This sensitivity estimate assumes constant
color terms. Repeat per exposure, with difference-image throughput and
stellar residuals, before assigning an absolute color.

## Which archive pixels constrain the orbit?

The [site calculation](archive-support.json) projects all six state
directions from ZTF alone. Its inventory status precedes pixel retrieval.
The propagated 2005 position lies about 15 arcsec from the old search
coordinate. The major-axis standard deviation is 3.81 arcsec. A catalog
search position is a prediction. It contributes no measurement
to the fit.

| Public archive | Pixel support | What limits inference |
|---|---|---|
| [SDSS 2005](archive-pixels.json) | All five nominal apertures, maximum 3.973 in i. Sky rank 7/317, post-read same-column rank 4/121. | Centers are 5.1 to 7.8 pixels from the physical edge. The uncertainty spans the edge. The five filters cover 287 seconds. |
| [PTF 2011 and 2014](ptf-pixels.json) | Three complete masked apertures, scores 1.45, 1.30 and 2.81, joint rank 5/277. | The 2014 position is 12.48 pixels from the edge. Check midpoint and calibrated depth. |
| [NEWFIRM 2013](archive-tnx.json) | Nine complete and fourteen outside after distortion correction. | Flat fields, masks and zero points are missing. |
| [Tautenburg 2023](tautenburg-pixels.json) | The CADC HTML inventory links four 15-second ESA frames. All four positions lie 75.84 to 102.02 arcsec beyond the detector. | The archive target 2023 AX falls inside every frame. Dropping distortion changes the predicted position by under 0.18 pixel per axis. The geometric miss supplies no flux limit. |

The original [joint maximum](archive-joint.json) uses identical angular offsets across
17 nominally complete apertures. Nine are uncalibrated NEWFIRM
measurements. Only 50 control tracks survive and four reach the target.
The registered archive rank is unresolved. Its best possible resolution
is 1/51. The optical subset alone gives 6/221. Neither extends the orbit.

The [distortion replay](archive-tnx.json) tests the [original approximation](archive-pixels.json).
The header supplies a cubic correction to each tangent coordinate in degrees.
Solve for the plane coordinates by subtracting that correction at each iterate.
The [WCSTools implementation](https://github.com/olebole/wcstools/blob/master/libwcs/tnxpos.c)
gives the polynomial order and sign. A second inversion through WCSLIB's
TPV representation agrees within 0.0001 pixel. Both use the same header.
Field stars must still verify the absolute positions.

All nine complete infrared apertures move 3.60 to 6.13 pixels, farther than
their radius of three. The one partial aperture moves outside. The two
most negative scores change from −10.26 and −9.18 to −5.56 and −0.50.
The largest infrared target score is 0.299. Of 204 infrared comparison
tracks, 198 reach it. Across all 17 images only 45 tracks remain, and
three reach the joint maximum. The corrected joint rank stays unresolved.
Apply flat fields and masks and test injected sources before assigning a depth.

IRSA supplied the PTF images and masks, SDSS supplied the five frames,
NOIRLab supplied 23 raw frames and MPC supplied site coordinates. The
records bind the image identifiers and file digests.

## What does the search miss?

[Record 25](selection.json) gives the response at one threshold per
detector and box size. A listed recovery means a nearby peak survives the
cut. A forced recovery scores the exact planted track. Searching a
neighborhood changes the statistic.

| Box width | Listed of 768 | Missed | Forced of 768 |
|---:|---:|---:|---:|
| 15 | 452 | 316 | 418 |
| 9 | 498 | 270 | 463 |
| 7 | 492 | 276 | 458 |

The fitted threshold is the modeled median of 64 reversed maxima.
The 95% Wilson intervals condition on fixed thresholds and a binomial
reference model. Removing each core and refitting the remaining 63 leaves
a gain of 12 to 17 and 20 to 28 for nine over fifteen pixels on the two
camera 1 detectors. The [mixture calculation](population.json) is stronger
in one narrow respect. All 32 measured camera 1 cells have a nonnegative
difference, so every shared nonnegative weighting preserves that sign.
The other camera breaks the ordering. Across all 48 cells the empirical
contrast can range from −1/16 to +1/4. Position and brightness remain
confounded. Preserve the prior study's known-object veto.

For expected cell counts w and listed fractions e, the supported yield
is Σwe. Unmeasured mass U adds anywhere from zero to U. Post-subtraction
plants at integer phase with zero intrinsic speed and a matched profile
leave much of a continuous population unsupported. Two discoveries from
different decisions cannot supply one numerator. The confirmed candidate
itself scored 5.28 below the V4 cut 6.376. The [population adapter](population.py)
requires projected CFEPS L7 or OSSOS resonant weights and an explicit
balance. Neither projected export is available. Sky density remains open.

The [held-detector tail check](tail-transfer.json) fits a Gumbel law to
128 reversed maxima and tests the remaining 64, separately by box.
The transferred median-maximum cut is exceeded by 2, 1 and 2 cores on
camera 1 CCD 4, four distinct cores in total. Neither other detector has
an exceedance. The reference expectation is 0.689 per detector and box.
These folds overlap. The empirical resolution is 1/129. A fitted tail
alone cannot validate a 0.001 false-alarm probability.

## Which distances and speeds escaped the far test?

The [window replay](far-windows.json) recovers 513 and 567 states.
The original grid starts at 45 au. A free transverse fit can exhaust the
energy budget before the track discrepancy is tested. Only nine states
on the second family at 71.8 au pass in 45–72 au. Rescaling transverse
speed to 99.99% of escape supplies four additional low-distance examples
within 10.5 arcsec. The 71.4 au example misses by 2.57 arcsec. A separate
zero-radial constrained fit at 69.8 au misses by 11.166 arcsec on 27
and 1,041 epochs. Other radial velocities remain open.

At the reference epoch the second reference track minus the first moves
−1.760 east and +1.504 north in arcsec/day. Extra rates of either sign
are relative to each refitted path. The audit adds 1.95 to 4.00 in 0.05
steps with zero added north rate. For the four new low examples only 54
of 168 added eastward paths accommodate the full forward lattice. Dropping
the 166-image night leaves that count unchanged. The historical joint
bar 8.848 recovers 64/64 at r=21.4 and 63/64 at 21.8 in each family.
The 80 shared offsets resolve only 1/81. The previous exclusion stays
confined to its strips.

The [registered pilot](FIXED_TRACKS.md) tests a narrower question on
the existing maps. Hold the starting position and north rate fixed.
Use 15 paths times 87 rate offsets, with the 166-frame night retained
and removed. Require at least 35 positive-weight nights at every point
on a grid spaced by 32 arcsec, in both time senses. All 1,305 survive.
The [controls](far-center-controls.json) include both senses at each
of 80 offsets and the reversed center. The largest score is 5.489.
The reversed center sets a lower bound on the bar. The rank counts only
the 80 displaced positions, which have both senses. The [forward maximum](far-center-home.json) is 3.415 on the second
reference path with added east rate. Omitting the dense night lowers
that window to 3.043. The largest low-distance score is 3.210 on the
west arm without that night. The target stays below the registered bar.
The descriptive upper rank is 64/81. Maximizing controls over both
senses while scoring the forward target alone favors the controls.

The [post-opening check](far-center-sensitivity.json) maximizes over the
forward sense alone at all 81 positions. The rank changes to 45/81.
The registration requires at least 35 supported nights per position
after the omission. Different positions can use different nights.
Restrict each trajectory to its intersection of nights across positions.
All 1,305 still qualify. The maximum becomes 3.189 against a displaced
maximum of 5.814 and ranks 66/81. Neither change reverses the decision.

Adding a perfectly aligned flux F to a fixed map changes its score by
F√ΣQ. All nine windows clear the bar in all 64 linear trials per
brightness and night selection, including r=22.2. The ordered trials
sample only two of thirteen low states in each extra-rate arm. This
exercise checks weights. It omits phase error, subtraction, masking
changes and unknown initial position. Extend the margins for the wide
lattice and plant in the original pixels before inferring completeness.

## What moved the TESS signal?

The [geometry replay](observer-geometry.json) uses 1,124 accepted headers
in 190 bins. A common translation cancels in target minus observer.
Omitting the Sun's barycentric vector on the spacecraft alone changes all
190 nearest pixels, with median displacement 1.501 pixels. Removing
the time correction at fixed membership changes three, median 0.02267
pixel. Consistent origins agree to 0.001 pixel. The archived 7.70 score
comes from the earlier correct pipeline. The replay tests geometry only.

## Reproduction and next discriminating observations

Run from the repository root with the pinned interpreter. DATA names the
sector 19 camera 1 CCD 4 directory. ARCHIVE contains the named survey files
plus ptf and tautenburg subdirectories. The archive records list source endpoints.

```sh
set -eu
PYTHON=${PYTHON:-python3}
export GLIBC_TUNABLES=glibc.rtld.optional_static_tls=4096
export GOROROBA_WORKERS=3 OPENBLAS_NUM_THREADS=1
D=docs/evidence/tess-tglc-star-model/survey-response
"$PYTHON" "$D/selection.py" --check "$D/selection.json"
"$PYTHON" "$D/population.py" --check "$D/population.json"
"$PYTHON" "$D/tail_transfer.py"
"$PYTHON" "$D/observer_geometry.py" --data "$DATA" --check "$D/observer-geometry.json"
"$PYTHON" "$D/far_windows.py" --data "$DATA" --check "$D/far-windows.json"
"$PYTHON" "$D/far_centers.py" "$DATA" --open
"$PYTHON" "$D/far_centers.py" "$DATA" --sensitivity
"$PYTHON" "$D/held_seasons.py" "$DATA/astrometry"
"$PYTHON" "$D/night_centroid.py" --data "$DATA" --check "$D/night-centroid.json"
"$PYTHON" "$D/star_transfer.py" "$ARCHIVE"
"$PYTHON" "$D/refraction.py"
"$PYTHON" "$D/archive_support.py"
"$PYTHON" "$D/tautenburg_pixels.py" --data "$ARCHIVE/tautenburg" --check "$D/tautenburg-pixels.json"
"$PYTHON" "$D/archive_joint.py" "$ARCHIVE"
"$PYTHON" "$D/archive_tnx.py" "$ARCHIVE" --check
```

Compare standard output with the corresponding JSON file using
`cmp` for tail_transfer, far_centers, held_seasons, star_transfer,
refraction and archive_joint. The other commands check their own
records. Keep the original archive inventory as a pre-retrieval record.

The next pilot crosses 384 site, phase, speed, flux and distance cases
per detector with stage, box and profile. Run it before transporting the
response to a population. Obtain independent stellar calibration before
comparing archival brightness. Reserve new nights for the final tail test.
The [CFEPS release](https://arxiv.org/abs/1108.4836) and
[OSSOS simulator](https://github.com/OSSOS/SurveySimulator) supply population
context. The [ZTF archive search](https://arxiv.org/abs/2110.13117) supplies
a survey comparison. Its use of known asteroids for depth and one
synthetic population across surveys motivates keeping selection
weights separate from the conditional recovery of a planted source. [KBMOD](https://github.com/dirac-institute/kbmod)
offers an independent moving-source search. [Photutils](https://pypi.org/project/photutils/)
and [SEP](https://pypi.org/project/sep/) supply independent photometry tools.
These are comparison candidates. The measurements here use the listed
local estimators.

The [review record](../../../archive/reviews/tess-survey-response/reconciliation.md) gives the control checks and their limitations.

The [independent controls](INDEPENDENT_CONTROLS.md) measure saturation, stellar transfer, reference covariance and mask-dependent sensitivity.
