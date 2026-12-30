# What survives a change of field, detector or orbit?

The [predictions](PREDICTIONS.md) separate the signs of measured features
from the statistical calibration of a search. The two [archived](../blind-s19-ccd/admit-summary.txt)
forward peaks above the reversed maximum both follow known bodies.
[Detector measurements](detector.json) and [sky measurements](sky.json)
record the populations and failed controls.

## What a full detector measures

The old robust search covers 64 cores. Its largest reversed peak is
13.3091. Propagating the two larger forward peaks from their recorded
reference pixels with the fitted distance and tangent velocity puts
14.6241 within two pixels of 2010 WD81 and 18.1216 within two pixels of
84922 (2003 VS2), both in 190 of 190 bins. The exact replay triggers
the veto. A ten-pixel translation of the latter escapes it. The
[screen](detector.py) flags even one encounter for contamination.
An isolated encounter need not identify the source. Ten usable
[tracks](../known-body-gate/bodies.tsv) cover only part of the sky
population. A clean screen cannot clear all movers.

A separate [experiment](DESIGN.md) translates one fixed motion over
the whole CCD. Pair 18 bins in time order. Smooth the late minus early
image D with a Gaussian of width 0.8 pixel and radius three. At each
translation take D at the late predicted position minus D at the early
one. Normalize the nine differences by their joint Euclidean norm.
Require both time orders, every footprint, finite data and unsaturated
pixels. This leaves 3,798,013 translations of 4,194,304. Each sign
choice multiplies an entire block at once before taking the maximum
over all supported translations. The observed maximum uses the original
images (all signs positive). Rank that maximum against all 512
assignments, including the original.

| Time order | Observed maximum | Assignments at least as high |
|---|---:|---:|
| Forward | 2.77692 | 469 / 512 |
| Reversed | 2.77523 | 489 / 512 |
| Either | 2.77692 | 512 / 512 |

The predicted ordering holds by 0.00170. The forward score is ordinary
under this conditional comparison. The rank requires independent sign
symmetry of the difference fields under the null. The same sky appears
512 times and 84922 is known in advance. Zero independent empty-field
trials qualify here. The [binomial bound](../../../../gororoba_quantum/tess/detector_controls.py)
requires independent trials of a frozen production search and threshold.
With zero flags the upper limit is 1 − 0.05^(1/n), first below 1% at
299. Distinct identifiers alone cannot certify that design.

## Where the stellar response transfers

Use isolated local peaks above the 99th percentile, no other such peak
within ten pixels, complete nine-pixel squares, an outer-ring pedestal
and positive light. Require the measured photocenter to be within half a
pixel along each axis. Predict the normalized stamp by a renormalized
median of 16 neighbors. The Gaussian also receives the measured phase.

| Exposure bin and split | Train | Test | Gaussian | Phase | Phase and position |
|---|---:|---:|---:|---:|---:|
| 95, opposite halves | 1390 | 1156 | 0.010765 | 0.011319 | 0.008453 |
| 124, guarded cells | 1043 | 1034 | 0.012241 | 0.008317 | 0.007005 |

Entries give median sums of squared pixel differences. Phase alone wins
644 individual comparisons in bin 95 and loses on the specified median.
The [local extension](LOCAL.md) lowers the median by 42.8% relative
to the Gaussian in bin 124. The local entry at 95 is retrospective.
This measures conditional shape prediction. The estimated phase comes
from the test stamp itself. A moving source at a known subpixel location
still needs the relation between actual position and photocenter.
Blends, stellar identity and the direction of transfer to source
localization remain unverified.

## Which dynamics transport an orbit?

The [force comparison](DYNAMICS.md) holds the osculating elements
fixed at June 9, 2026 TT. The heliocentric model propagates a central
Sun. The barycentric models add both solar position and velocity to
the initial state and solar position to the observing spacecraft at
reception. The analytic orbit in seasons.sky combines the Sun and
planets into a single central mass. The numerical model in dynamics
uses the solar and giant-planet masses from the CCD 4 orbit calculation
at separate locations with cubic interpolation of ten-day positions.
All use light travel
time. Values are median separations from JPL Horizons in units of
21 arcseconds.

| Object | Epochs | Solar | Barycentric central | Separate giants |
|---|---:|---:|---:|---:|
| 2007 XV50 | 26 | 2.2584 | 0.00148 | 0.00116 |
| 2018 PO175 | 109 | 2.6626 | 0.00399 | 0.00250 |

The original one-pixel prediction fails. Most improvement already
appears with the barycentric approximation. The comparison changes
the central force as well as the origin. A consistent translation of
coordinates alone preserves relative directions. Halving the maximum
integration step from 20 to 10 days changes the sky by less than
1e-10 pixel. This bounds a numerical sensitivity only.

The [observation split](DESIGN.md) instead minimizes unweighted
unit-vector residuals at a single station per object. On measured F51
positions of XV50 the 84 training and 28 later positions give median
and maximum test errors of 0.158 and 0.287 arcsecond. For PO175 at I41,
37 training and nine later positions give 0.476 and 1.575 arcseconds.
Both medians pass. Perturbing the starting state by 0.01 au and
1e-5 au/day on each component moves the held-out predictions by less
than 0.000002 arcsecond. Published positions can contribute to the
catalog and Horizons solutions. The original split tests one station at a time.

### Does the catalog supply the answer?

Two additional checks during review use the same [MPC inputs](inputs.sha256)
and fit as [observed](sky.py). The first prediction at 18:37 UTC on
December 28, 2026 calls for a larger median error outside F51 for
XV50, still under one arcsecond, with less than 0.01 arcsecond
sensitivity to the start. Keep the F51 training sample fixed.
Score all CCD positions from other stations since January 1, 2016.
Station 275 supplies an occultation and falls outside this sample.
The 17 positions give a median of 0.250 arcsecond and a maximum
change of 0.0000073 arcsecond between the original starts.

The second prediction at 18:38 UTC keeps both upper thresholds and
removes the catalog state from both fits. Place the epoch at the first
training observation in TDB. For its barycentric site vector s and
unit sightline n, start at p = s + d n with d equal to 35 and 50 au
in separate fits. Rotate the north pole about x by +84381.448
arcseconds to obtain the ecliptic pole k. Give the state velocity
sqrt(GM / ‖p‖) (k × p) / ‖k × p‖ using the combined central mass.
Start the six scaled offsets at zero. Keep the same objective,
optimizer, light time and rank check. Withhold all test directions
from initialization and fitting.

For the additional sites use the [MPC observatory list](https://minorplanetcenter.net/iau/lists/ObsCodes.html).
Convert longitude L in degrees and parallax constants u and v to
geocentric meters as 6378137 (u cos L, u sin L, v). Apply the same
Earth rotation and barycentric translation as for F51.

| Test station | L | u | v | Positions | Median (arcsec) | Maximum (arcsec) |
|---|---:|---:|---:|---:|---:|---:|
| W67 | 285.10211 | 0.759453 | 0.648444 | 6 | 0.196 | 0.316 |
| 705 | 254.17942 | 0.841945 | 0.538563 | 4 | 0.243 | 0.307 |
| G37 | 248.57779 | 0.822900 | 0.566927 | 7 | 0.450 | 0.851 |

Both circular starts reproduce these rounded values, the pooled
0.250 arcsecond median and the original same-station medians of
0.158 and 0.476 arcsecond. The two predictions differ by less than
0.00000007 arcsecond at every test position. At G37 the two 2017
errors are below 0.20 arcsecond and both 2022 errors exceed 0.75.
The different time spans confound a comparison of observatories.
PO175 has only I41 in the archive. These supplementary fits check
catalog dependence on identified objects. The circular fits reproduce
with only the two observation files and the observatory list in the
input directory. They share the propagator
and leave formal covariance coverage and blind linking untested.
The JSON and the replay commands below cover the original splits.

## Which side recedes?

Use the celestial WCS of the SDSS DR17 spectral cube and project along
each fitted position angle east of north. Omit the central strip within
1.5 arcseconds. Measure the positive H-alpha excess around redshifted
6564.61 angstroms within 400 km/s. The continuum and its scatter use
the two flanks between 470 and 610 km/s. Require a peak over five times
that scatter and at least five qualifying spectra per side. The scatter
is a selection heuristic. The [second check](ABSORPTION.md) compares
full spectral windows along the stellar axis.

| Galaxy | Strong spectra on the two sides | Gas difference (km/s) | Stellar lags (samples) |
|---|---:|---:|---:|
| 10213-1902 | 130, 129 | +205.92 | 3, 0 |
| 10215-1902 | 144, 101 | +74.23 | 1, 1 |
| 10217-1902 | 1, 5 | withheld | 1, 0 |

Longer measured wavelengths support the gas convention on two disks.
Only 10215-1902 passes both stellar windows. The raw features share
the underlying spectra with the fitted maps. They check the assignment
of positive velocity to recession independently of the map values.
The weak gas sign, a population calibration and the near side needed
for three-dimensional spin remain undetermined.

## What the extra green visits test

Seven new native ZTF image pairs give 374 repeated star-night pairs
against the local Pan-STARRS1 catalog. Fit the existing detector, color,
seeing and band-dependent zenith model on six nights. Score the green
minus red residuals on the seventh. Weight nights equally. Every fold
has full column rank. East RMS changes from 37.79 to 36.63 milliarcseconds.
North changes from 46.47 to 46.54. Extra green camera terms give 36.84
and 46.50. The band model lowers east mean squared error on three
of seven nights (September 25, September 27 and October 4). The gains
on these nights outweigh the losses on the other four.
The projected zenith east component spans −0.651 to −0.036. Camera
orientation spans only 0.052 degree. Stars repeat across nights and
these visits already supplied difference images. The stellar gain
cannot establish the target's proposed 0.23 arcsecond shift.

[DR24 section 2](https://irsa.ipac.caltech.edu/data/ZTF/docs/releases/ztf_release_notes_latest)
lists a public single-exposure cutoff of October 22, 2025 in the
January 21, 2026 edition. IBE and TAP searches for 2026 visits timed
out. The [retained visits](../blind-s19-ccd4/astrometry/astrometry-frames.csv)
include 46 later exposures through February 4, 2026. The
[season records](../survey-response/held-seasons.json) already score 45 of
them over 26 nights, including nine nights in January and February 2026.
A [separate later sample](../sky-anchors/RESULT.md#an-additional-season-for-the-ccd-4-target)
adds twelve red images from August 8 to September 2 on nine different
nights. The [individual night scores](../sky-anchors/visits.json) peak
at 2.630. The stack scores 3.977 and ranks first at the prediction
among 273 positions covered in each exposure. An unopened target
epoch with different orientation and an independent observatory remains
necessary. Nothing was submitted to the Minor Planet Center.

## Replay

Use Python 3.14.7, NumPy 2.5.4, SciPy 1.18.1 and Astropy 8.0.3.
Set X to the directory containing the [listed files](inputs.sha256),
S to the Sector 19
camera 1 CCD 4 [field root](field.sha256) and TABLE to the same
redshift table as the [disk replay](../inference-calibration/RESULT.md).
Both drivers check the two directories and the sky driver checks TABLE.
Live service responses can change. Preserve the original response bytes.

- SDSS DR17 uses the three named LOGCUBEs under
  `sas/dr17/manga/spectro/redux/v3_1_1/PLATE/stack/` at data.sdss.org.
- IRSA uses the indexed native science filenames under
  `ibe/data/ztf/products/sci/2022/MMDD/FFFFFF/` with the six fractional
  digits from the filename. Use the [October catalog](../survey-response/chromatic_fit_local_protocol.json).
- MPC get-obs supplies ADES_DF for one designation per request.
  Use Distant.txt from the orbit replay. Horizons observer tables
  use TESS at reception, JD UTC and decimal ICRF angles. The ten
  track queries cover November 27 through December 26, 2019 every
  three hours with quantities 1 and 36 and extra precision.

~~~sh
PYTHON=${PYTHON:-python3}
D=docs/evidence/tess-tglc-star-model
E=$D/detector-controls
export PYTHONPATH="$PWD/gororoba_quantum:$PWD:$PWD/$D:$PWD/$D/survey-response:$PWD/$D/inference-calibration"
export GOROROBA_WORKERS=2 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
export GLIBC_TUNABLES=glibc.rtld.optional_static_tls=4096
"$PYTHON" -W error "$E/sky.py" "$X" "$S" "$TABLE"
"$PYTHON" -W error "$E/detector.py" "$X" "$S"
jq -e '.color.nights | length == 7 and ([.[] | .band_zenith[0] < .zero[0]] == [true,true,false,true,false,false,false])' "$E/sky.json"
~~~

The two replays with input checks take 11.53 and 14.35 seconds under
2 GiB caps and 600-second timeouts. Both reproduce the JSON exactly.
