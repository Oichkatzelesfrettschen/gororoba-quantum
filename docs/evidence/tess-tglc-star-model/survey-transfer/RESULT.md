# What transfers to another instrument, disk or sky?

[Design and falsifiers](DESIGN.md) distinguish a measurement on existing
photons from an unopened prediction. A change of sign, filter or fit
changes what the analysis conditions on. Count each exposure once.

## A second observatory sees the target at the predicted place

The eight ZTF seasons and three Pan-STARRS1 (PS1) groups set the
[SDSS coordinates](../blind_s19_ccd4_sdss.py) without SDSS target
measurements. The SDSS frames are already open. At the fixed coordinate
of each exposure on December 6, 2005, both bands exceed every supported
displaced control. This exploratory check gives a separate observatory
and green exposure for positional recovery. A new chromatic astrometry
test requires a fresh epoch.

[Green measurements](green.json) use [the image analysis](green.py).
With a stellar template p, pixel values d, and inverse variance w on
unmasked pixels, A = Σ w p d, Q = Σ w p² and S = A / √Q.
A positive template scaling cancels. Static screening uses deep PS1
images. Each offset repeats the complete selection rule, including
the maximum over the original draw grid for the two transfer rows.
Hold the second image out of that maximum. A sign reversal of the
second score leaves the selected index unchanged. Require over a tenth
of peak information independently in each scored band.

| Rule | Score | Largest displaced | Supported / missing of 53 |
|---|---:|---:|---:|
| Frozen r | 5.357 | 1.547 | 50 / 3 |
| Frozen g | 3.996 | 2.411 | 51 / 2 |
| r selects draw 187, measure g | 5.868 | 3.413 | 53 / 0 |
| g selects draw 245, measure r | 6.329 | 2.126 | 52 / 1 |

Both transfers clear 2.5. Using r to locate g raises S by 1.872 on
the same g photons. Selection, PS1 screening and nearby sky structure
limit independence. The [joint reading](../blind-s19-ccd4-sdss-results.md)
gets one vote with these reanalyses. The comparison scores are local
diagnostics. A missing control could exceed the target.

## Does one green shift work across instruments?

[The stamp builder](../blind_s19_ccd4_joint_orbit.py) retains 1,374
images. Its reference orbit, first derivatives, nightly scales, masks
and exposure list predate the split and can carry green information.
For the six displacement coordinates q, the image shift is J q.
Fit r alone by maximizing Σ max(A,0)²/(2Q), with A and Q summed
separately for each instrument. This follows by profiling a nonnegative
flux F in F A − F² Q/2. Powell starts at the reference. Its gains
over zero are 1.07, 1.54 and 4.50. These local optima lack a global
uniqueness or error guarantee.

Cubic interpolation of information produces negative weights, including
one red weight in both PS1 training fits in the exploratory run. Linear
interpolation of both surfaces leaves all three optimizers at the grid
knot q = 0. The replay uses a cubic numerator and bilinear information
for training, dropping zero weight. It retains cubic green diagnostics
and withholds scores on negative weights. The comparison below uses
bilinear evaluation on the positive intersection for all three shifts.
A step of 0.23 arcsecond probes sensitivity within the 0.5 arcsecond
grid. Each cell gives west, zero and east scores.

| Red training images | ZTF g (450/450) | PS1 g (11/14) | SDSS g (1/1) |
|---|---|---|---|
| ZTF, 866 | 16.83, 17.47, 17.25 | 3.38, 4.28, 4.89 | 2.78, 3.54, 4.41 |
| Add PS1, 885 | 16.83, 17.46, 17.25 | 5.35, 5.84, 5.59 | 4.67, 4.08, 3.25 |
| Add SDSS, 886 | 16.87, 17.46, 17.26 | 5.28, 5.80, 5.74 | 5.73, 5.24, 4.62 |

All nine central scores are positive. SDSS switches from east to west
when PS1 enters training. ZTF always favors zero. A global color offset
fails the transfer check. A score difference alone supplies neither
a position uncertainty nor a refraction coefficient. Use the
[visit inventory](../sky-anchors/visits.json) for later red support.
Additional winter IRSA queries yield a header-only result and timeouts.
They establish neither absence nor recovery. The archive census stays
incomplete.

## Which disk pole survives?

The [velocity test](../detector-controls/RESULT.md#which-side-recedes)
supports recession on two gas maps. In east, north, away coordinates,
let u = (sin θ, cos θ, 0) be the receding axis and
v = (cos θ, −sin θ, 0). The poles are s = sin i v + h cos i e_z
for h = ±1. The plane requires z = −h tan i (v · r). Both choices
leave the radius and (s × r) · e_z = sin i (u · r) unchanged.
An axial photometric angle modulo 180° can catch some frame errors
but supplies neither the approaching end nor h.

[The imaging test](disk.py) samples independent Legacy Surveys DR10
images using the fitted gas axes. Along the projected positive v side,
h = +1 puts the disk in front. Near-side reddening would then give a
positive color difference. The rotation at u points along −h v in
projection. For trailing arms a ridge φ = φ₀ + k log r therefore has
sign(k) = h, with φ increasing from u toward v in the disk plane.
These are two physical assumptions. [Iye, Tadaki and Fukumoto](https://arxiv.org/abs/1910.10926)
compare winding, the darker side and velocity in selected spirals.

Subtract each annular median, divide by median absolute deviation,
clip at ±4 and project onto exp(−2iφ). The two-arm ridge contributes
a phase −2k log r. Multiply by exp(2ik log r) to sum coherently.
Use k = ±cot(pitch) and compare the two peak amplitudes through
(P₊ − P₋)/(P₊ + P₋). Reflection across the major axis conjugates
the coefficient and reverses the contrast. Both 22° artificial ridges
recover their signs. The reflection is in disk coordinates, with an
arbitrary sky orientation.

[All 18 peaks](disk.json) hit the 45° edge of the 8° to 45° grid.
The exploratory extension to 89° tests almost stationary patterns.
Each range uses the same galaxy and overlaps the other range.

| Plate (IFU 1902) | Wider inner pitch g/r/z | Wider outer pitch g/r/z | Inner / outer g−z, mag |
|---|---|---|---|
| 10213 | 85, 82, 82 | 61, 68, 72 | −0.051 / −0.071 |
| 10215 | 89, 89, 85 | 56, 57, 59 | −0.046 / −0.242 |
| 10217 | 89, 89, 89 | 89, 89, 88 | +0.012 / −0.024 |

For 10213 the negative winding and bluer positive side suggest h = −1
under both assumptions. Yet a stationary quadrupole retains over 99%
of each inner peak amplitude. A bar or deprojection error can mimic
that signal. The earlier [Balmer contrast](../sky-anchors/RESULT.md#which-way-does-the-disk-point)
also opposes the continuum sign. The other two disks change winding
sign across bands or radii. Zero disks pass the original rule. Retain
both poles per galaxy. Independent foreground absorption against
sources of known depth could break the symmetry.

## What qualifies a survey?

[The block check](family.py) preserves all 273 complete translations.
Let bᵢ be each night's contribution at one position and cⱼ the sum
inside group j. Independent fair signs on groups give conditional
variance Σ cⱼ² = Σ bᵢ² + 2 Σ bᵢ bₖ over pairs i < k in the same
group. These cross terms change the rank without changing the observed
sum. A week spans seven dates from August 8, including empty weeks in
the calendar. A channel means field, CCD and quadrant together. It
approximates reference reuse. Neither grouping proves symmetry.

| Group | Fixed rank | Maximum rank | Conditional variance at center |
|---|---:|---:|---:|
| Night | 3/512 | 13/512 | 3.392 |
| Week | 1/8 | 2/8 | 6.419 |
| Channel | 1/8 | 1/8 | 7.840 |
| All | 1/2 | 1/2 | 15.814 |

[The counts](family.json) include identity and ties. Only the fixed
night comparison reaches 1%. A valid randomization test needs joint
invariance under the chosen group, as in
[Hemerik and Goeman](https://arxiv.org/abs/1411.7565).
[Two TESS sectors](../bin-order-results.md) also show the cost of
ignoring blocks. Single-bin scatter ratios of 1.89 and 1.62 fall to
0.93 and 1.09 with eight-bin blocks. Neither those offset tests nor
the [3,798,013 supported translations](../detector-controls/RESULT.md)
supply independent empty survey trials.

Define one flag as any survivor of a frozen complete search on a new
empty survey realization, including all operators, velocities, masks,
vetoes and follow-up choices. For f flags in n independent identical
trials the one-sided 95% upper limit is the 0.95 quantile of
Beta(f + 1, n − f) when f < n and one otherwise. At f = 0 it is
1 − 0.05^(1/n) for n > 0. The retained independent count is zero.
The upper bound is one. A 1% survey claim fails qualification.

| Repeated searches per survey | Independent trials needed with 0 / 1 / 2 flags |
|---|---|
| One complete survey | 299 / 473 / 628 |
| 16 equal-risk searches | 4,792 / 7,589 / 10,072 |
| 100 equal-risk searches | 29,956 / 47,437 / 62,956 |

The latter rows bound a **common** per-search risk at 0.01 divided
by the search count, using the union bound. They require identical
marginal risk and independent calibration draws. Heterogeneous strata
need simultaneous bounds with allocated confidence error, or direct
whole-survey maxima. A fixed sample size avoids optional stopping.

## Decisions and next tests in dependency order

1. **Register the sky.** The [Gaia plate](../sky-anchors/RESULT.md)
   reaches median errors of 0.0555 and 0.0561 pixel on 192 scheduled
   positions per bin. The raw medians miss 0.1 pixel. Freeze the plate
   and star profiles on separate fields, propagate color and motion,
   and count missing edge, blend and faint matches as failures. A free
   intercept can hide a shared zero point.
2. **Identify before scoring.** The [census](../sky-anchors/RESULT.md#which-movers-can-veto-a-candidate)
   finds 9,839 on-chip tracks. Eleven have precise replay tracks. Refine
   the remaining 9,828 with observer-specific ephemerides and error
   tubes. Flag a tube intersection as ambiguous. Test missed bodies on
   a later catalog. A catalog miss cannot prove empty sky.
3. **Measure selection.** [The crossed pilot](../inference-calibration/RESULT.md)
   scores 360/384 cases per profile. Faint stellar stamps produce twelve
   above the local background maximum and zero one-pixel hits. The
   faint velocity fit covers 31/31 issued but 31/36 scheduled. Freeze
   raw injection, subtraction, clipping, switching and mover vetoes.
   Compare static-sky and filtered fits on the same detector maxima,
   recording detection, one-pixel recovery and ellipse issuance over
   every scheduled case. Recalibrate after any change before applying
   the survey budget. The [clipping ceiling](../survey-response/INDEPENDENT_CONTROLS.md)
   makes a monotone flux-only localization curve unsafe.
4. **Predict outside the data.** [The arc tests](../sky-anchors/RESULT.md#does-an-orbit-require-the-catalog-state)
   preserve long-arc accuracy without a catalog state on two linked
   objects. The two XV50 starting radii also agree when both miss by
   about 24 arcseconds. [ADAM Core](../inference-calibration/RESULT.md#independent-checks-and-their-limits)
   checks numerical geometry. Require predictive error coverage on new
   observatories before extending the result to short arcs. For CCD 4,
   freeze training and independent green epochs at different zenith
   angles and camera orientations. Compare zero shift against a field-star
   refraction model by held-night prediction, accounting for common
   references. Withhold submission pending that comparison.
5. **Separate mechanisms.** The [projected covariance](../inference-calibration/RESULT.md)
   depends on how the fitted derivative weights noise. It cannot repair
   incomplete selection, a wrong orbit, or the exact pole symmetry.
   MaNGA checks orientation and identifiability. GWOSC offers an
   analogy for background trials only. Neither supplies TESS photons
   or an independent astronomical calibration sample.

## Replay and performance

Set RAW to the absolute directory matching [the eight input digests](inputs.sha256).
The SDSS frames and PS1 stacks follow the [SDSS analysis](../blind_s19_ccd4_sdss.py).
Use the original stamps.npz from the joint builder. The three plate
files come from the Legacy Surveys viewer fits-cutout service with
layer ls-dr10, bands grz, size 220, pixel scale 0.262 arcsecond.
Centers in degrees are (123.453117209, 41.6494790245),
(123.857378368, 37.3405186037) and (118.699364685, 14.6654215753)
in table order. Live headers and compressed archives can change.

~~~sh
PYTHON=${PYTHON:-python3}
export PYTHON RAW
E=docs/evidence/tess-tglc-star-model/survey-transfer
sh "$E/replay.sh"
~~~

[The driver](replay.sh) verifies inputs and [fixed outputs](outputs.sha256)
and regenerates [the direct import register](imports.tsv) from
[syntax trees and installed metadata](imports.py). Use the
[pinned interpreter](../../../PYTHON.md) with [two workers](profile.env).
The 2 GiB replay reads PS1 in strips of 256 rows, copies the relevant
columns with a 12-pixel halo, then reuses the full array for percentiles.
A separable Gaussian with radius ten replaces the full convolution.
Both SDSS transfer scores match the sequential check. The image fits
and three disk measurements use ordered worker pools. One run takes
15.02 s for green, 1.04 s for disk and 0.48 s for family including
interpreter startup and the job wrapper.

[The CPU benchmark](bench.py) compares all 273 columns. Put the
coefficient of group j on bit n−1−j in the low n qubits and the
position index in the high bits. Apply Hadamards to the low bits.
The sign is (−1) raised to the selected bit. Multiply by the input
Frobenius norm and √(2^n) to reverse normalization. One 18-qubit state
checks all 139,776 night sums to within 3.6e−15. Reversing group order
must change a coefficient when more than one group exists.
[Six timed rounds](bench.json) reverse order on alternate runs after
warmup. Median milliseconds including construction are 78.67 for a
batch of separate circuits, 25.42 for one packed CPU Aer circuit and
0.090 for NumPy including sign generation. Aer uses double precision,
one shot, up to two threads and a state save. NumPy remains the
production choice. Timings vary and stay outside the digest check.
