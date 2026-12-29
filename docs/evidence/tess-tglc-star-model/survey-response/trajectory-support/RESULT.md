# Bright trajectories and missing pixels in Sector 19

On the [second grid](repeat.json), 242 and 244 of 256 scheduled paths
meet the position and velocity limits. Both assignments pass 90% in
rows 131 to 537 of this CCD. Three blank alarms remove twelve trials per assignment.
At site 47 the second motion falls below threshold at both widths
only in the fixed assignment (ranks 3/42 and 4/42 versus 2/42 twice).
Every detected path passes. The second grid has 61 perfect represented
sites in each assignment and 60 and 61 perfect scheduled sites of 64.
These are bright, local, synthetic sources on previously examined images.

## What changed the tail?

The [original fixed](../phase-fixed.json) and [exchanged](../phase-swapped.json)
assignments each have 30 of 34 represented sites within the velocity limit.
The minimum is 31. The guard compares the size of a fitted correction
to the tolerated error. A correction from a poor seed can exceed the
limit and still land near the truth. Across the two schedules the guard
rejects seven valid fits that correct a miss. Five accepted corrections
spoil a passing seed. The schedules share pixels.

Keep the robust detector and its raw seed. Use all 56 bin means to
estimate a continuous path. Zero-fill pixels missing in any bin, center
each pixel in time, subtract column medians, then row medians, then the
temporal median. Incomplete pixels participate in both spatial medians
and stay out of the fit.
Divide residuals by temporal median absolute deviation times 1.4826,
floored at the median scale over complete pixels. Fit within seven
pixels of the seed path. The model has a two-coordinate displacement,
a linear velocity correction, Gaussian flux and width. SciPy minimizes
soft L1 loss at scale two with an analytic Jacobian and at most 40
evaluations. A failed or boundary fit returns the raw path. Flux and
width are nuisance parameters. The measured allocation of error across
epochs does not calibrate a confidence ellipse.

At the original component bounds the longer fit still misses three
development trials. In a diagnostic on sites 21 (swapped, motion zero,
width 1) and 33 (fixed, motion zero, both widths) extending position
alone to ±3.5 pixels leaves the x velocity correction at −1.5 pixels/day.
Extending velocity alone to ±3 permits interior corrections of −1.586,
−1.573 and −1.575. The selected fit extends both bounds. The improvement
also includes the longer time baseline, new nuisance model and loss.

Score the original supporting native epochs, plus a separate reference
point. Joint success requires detection, reference and maximum epoch
error at most 1.5 pixels, and endpoint velocity error at most
0.5568412831362575 pixels/day. A represented site has at least one
detection. Every detected velocity there must pass. For a scheduled
site count all four trials. Each phase changes the two motions'
subpixel offsets by exchange. The table gives median and nearest-rank
95th percentile of each detected path's maximum epoch error in pixels.
The guarded column uses the earlier fit on the indicated support.
The guarded comparator uses the raw seed on all 48 newly supported
bright trials across the two grids.

| Grid | Phase | Raw | Guarded | Continuous | Joint / scheduled |
|---|---|---|---|---|---|
| [Development](development.json) | fixed | .623 / 1.126 | .154 / 1.184 | .048 / .169 | 136/144 |
| Development | swapped | .548 / 1.055 | .154 / 1.219 | .043 / .133 | 136/144 |
| [Transfer](transfer.json) | fixed | .625 / 1.113 | .155 / 1.101 | .052 / .175 | 244/256 |
| Transfer | swapped | .554 / 1.374 | .190 / 1.071 | .050 / .152 | 244/256 |
| Second | fixed | .919 / 1.204 | .142 / 1.135 | .060 / .166 | 242/256 |
| Second | swapped | .690 / 1.444 | .147 / 1.353 | .061 / .165 | 244/256 |

### How much does the profile matter?

A [stress test](wings.json) on the opened second grid puts 70% of each
plant at its original width and 30% at twice that width. Each component
has unit sum before scaling within the same aperture. The fit still
uses one Gaussian. The prediction of fewer bright detections fails.
The same two fixed trials miss and every detected path passes. The
95th percentile increases from .166 to .241 and .165 to .225 pixel.
The maximum increases to .539 and .607 pixel. This exercise samples
one shape mismatch. Empirical stars and new exposures remain necessary.

## What changed coverage?

The initial transfer recovers 224/256 in each phase. Six sites fail
the whole-window mask and two trigger blank alarms. Even flawless
localization leaves the result seven hits below 231. The first transfer
therefore becomes development data for the footprint rule.

Only sites with insufficient geometric support take the alternate
branch. It omits the surrounding spatial median box. A bin qualifies
when every motion and translation retains at least half of the squared
Gaussian kernel on supported pixels. This measures geometric support,
not inverse variance. Keep at least 12 bins. Apply the same detector,
geometry and extra mask to each of 41 controls. Require identical bin
membership. Retain the inclusive rank and blank veto at 0.05. The
unplanted control at the injection site is available in a paired
experiment only. A blind survey cannot consult an empty copy of its sky.

| Transfer site | Whole bins | Footprint bins | Outcome |
|---|---:|---:|---|
| 7 | 5 | 24 | recovered |
| 14 | 0 | 5 | unavailable |
| 15 | 5 | 24 | recovered |
| 47 | 0 | 23 | recovered |
| 54 | 0 | 24 | recovered |
| 62 | 8 | 24 | recovered |

The [mask recount](support.json) recovers five sites. The second grid uses the first 64 positions
of the 300 blank study positions, in raster order. Those blanks had
already been selected for screening. The positive trials transfer the
revised rule on the same detector, with one additional supported site.
The [remaining 236](blanks.json) complete the blank sample. On the
original support 13 of 286 calibrated positions flag. The alternate
branch adds 11 clear positions and leaves three unavailable. The combined
13/297 measures local alarms. Eleven controls alone cannot resolve 5%.
The shared 41 control scores at complete sites yield steps of 1/42.
Even disjoint patches share exposures. The number of independent empty
whole-detector searches here is zero. With independent representative
fields and zero false alarms, the 95% upper limit is 1 − 0.05^(1/n).
A limit below 1% needs at least 299 such fields.

## Where does a completeness number fail?

[Rice and Laughlin, section 4.7](https://doi.org/10.3847/PSJ/abc42c)
vary brightness and path length with zero vertical shift and count
ambiguous preexisting maxima. The paired blanks here veto such alarms.
The local experiments add two projected velocity components. They use
335 calibrated exposures before binning and background subtraction,
fixed observed masks, no extra photon draw and two Gaussian widths.
They omit upstream detector response and a global search for the center.

The [first grid](population.json) crosses 16 sites on two low detector
rows with 35, 46 and 58 au, east fractions ±0.18 and north fractions
±0.31 of escape speed, two widths and four fluxes. Phase alternates
by site. The [spread grid](spread.json) chooses 16 evenly spaced ranks
of the 236 remaining blank locations and crosses both assignments at
every site. All 16 qualify, one by the footprint rule. Each cell gives
threshold crossings and joint hits per scheduled flux. At 3.64 on the
spread grid, 302 of 359 crossings have rank 2/42, one control from
failure. Of the 359, 104 fail both the path and velocity limits. Seven fail
only the path limit and twelve fail only velocity. Only the 236
joint hits count toward recovery.

| Electrons/s | Low rows / 384 | Spread / 768 |
|---:|---:|---:|
| 3.64 | 29 / 12 | 359 / 236 |
| 7.28 | 213 / 182 | 640 / 603 |
| 14.56 | 362 / 356 | 763 / 754 |
| 29.12 | 384 / 384 | 768 / 768 |

Faint spread sites range from 0 to 47 joint hits in 48. Changing phase
switches 125 of 1,536 paired decisions across fluxes (73 fixed only,
52 swapped only). The distance counts are 311, 309 and 314 of 512 on
the low rows and 792, 788 and 781 of 1,024 on the spread grid. The
prediction that off-bank 46 au ranks last fails to transfer. Speed
scales with distance. The two grids change both site selection and
phase coverage. A population average needs survey weights, real source
profiles, detector diversity, linking and orbit identification.

The small marginal distance differences conceal a flux interaction.
Each entry below counts detections and joint hits among 256 trials on
the spread grid. The final column removes one of the 16 sites at a
time, then subtracts the remaining 58 au joint count from the 35 au
count. The range measures sensitivity to a site, not sampling uncertainty.

| Electrons/s | 35 au | 46 au | 58 au | Paired difference range |
|---:|---:|---:|---:|---:|
| 3.64 | 131 / 98 | 116 / 78 | 112 / 60 | +26 to +48 |
| 7.28 | 215 / 193 | 209 / 201 | 216 / 209 | −28 to −7 |
| 14.56 | 251 / 245 | 256 / 253 | 256 / 256 | −11 to −5 |
| 29.12 | 256 / 256 | 256 / 256 | 256 / 256 | 0 |

At the lowest flux, the 35 au advantage of 38 splits evenly.
Detection contributes 19 and the difference in post-detection losses
contributes 19. At twice the flux 58 au leads by 16, only one from
detection. The sign change survives every single site deletion.
This exploratory contrast mixes angular speed and distance. A paired
experiment with equal angular rates would separate them.

## Replay

Run at the repository root with the pinned interpreter. DATA holds
ffi/ and stage2/19/tess-vectors.json. The first 432 of 1,155 frames
supply the 56 bins. Each chunk records the exposure and pixel digests.
The [tests](../../../../../tests/test_tess_trajectory_support.py)
recount ranks and injected phases. Reference comparisons allow 0.0001
pixel for the inverse WCS iteration. At first-grid site 9, changing the
projection batch changes the reference by about seven millionths of a
pixel. Tightening the inverse tolerance to 1e-10 removes that difference.
The replay preserves the original coordinate solver.

```sh
set -eu
PYTHON=${PYTHON:-python3}
. ./packaging/trajectory-support.conf
cd gororoba_quantum
for name in support development transfer repeat population spread blanks wings
do
    "$PYTHON" -B -W error -m tess.trajectory_support "$name" --data "$DATA" |
        cmp - "../docs/evidence/tess-tglc-star-model/survey-response/trajectory-support/$name.json"
done
```

For a geometry-only cross-check add `--verify-paths` to the module
command for each of development, transfer, repeat, wings, population
and spread. The check rereads the input batches and rebuilds the raw
and wide prediction errors from the actual motion, offset, phase and
fitted parameters. It compares radial maxima and endpoint velocities
with separate arithmetic. It shares the projection code and does not
rerun detection. The guard totals come from the original phase files.

The [review record](../../../../archive/reviews/trajectory-support/reconciliation.md) separates the arithmetic checks from independent sky evidence.

## What costs precision at fixed detection?

The repeat grid has 486 detections paired across the ordinary and
[broad](wings.json) profiles. The maximum radial error, including the
reference epoch, grows in 485 pairs. Only 83 seeds change. Among the 403
unchanged seeds, 402 errors still grow. The 34 development sites give
a largest within-site maximum of 0.224570 pixel. Five of 61 transfer,
four of 61 repeat and thirteen of 61 broad sites exceed that radius.
This is a retrospective stress threshold on detected paths.

For a unit-integral circular Gaussian of width a, the integral of its
x derivative times that for width b is 1 / (2π (a² + b²)²). Under
continuous sampling with uniform independent background noise,
information about x scales with this integral times flux squared.
Mixing 70% core and 30% twice as wide gives a ratio to core alone of
0.7² + 2 × 0.7 × 0.3 × 4/25 + 0.3²/16 = 0.562825.
The inverse square root gives a test flux multiplier of about 1.333.
The [pixel experiment](../../../../../gororoba_quantum/tess/profile_transfer.py)
holds the broad-profile detection seed fixed. It changes the fitted
profile and the injected flux separately. In this frozen-seed simulation,
the prediction favors the
flux intervention over shape alone in the count of improved site maxima.

| Injection flux | Fitted shape | Median site maximum (px) | Improved sites vs first row | Outside radius | Median path maximum (px) |
|---|---|---:|---:|---:|---:|
| Original | Core | 0.16174 | 0 | 13 | 0.08392 |
| Original | Mixture | 0.15891 | 34 | 12 | 0.08313 |
| Scaled | Core | 0.12699 | 61 | 5 | 0.06538 |
| Scaled | Mixture | 0.12333 | 61 | 4 | 0.06434 |

The [paired results](profile.json) keep each site, phase, motion and
width. Each row ends with four pairs in table order, maximum error
and fitted flux divided by injected flux. A null ratio denotes a fit
failure and retains the raw seed. All 1,944 fits succeed. The injected
profile is normalized on a finite footprint at each exposure. The fit
uses continuous normalization at bin centers. The calculation isolates
sensitivity to flux at frozen seeds. Pixel sampling, sky subtraction,
robust weights, masking and absence of added source shot noise limit
the physical interpretation. A brighter simulation does not recover
precision from an existing exposure.

## What changes with independent patch coordinates?

Use the exact 41-score array at spread site zero as the common support
selector. Among 236 [blank](blanks.json) patches, 197 have that array.
Excluding every spread position leaves 183 calibration patches. Check
disjoint footprints against the repeat and spread sites. Rank a score
by one plus the number of calibration scores at least that large,
divided by 184. Apply the same rule to the blank veto and detection.
The 1% and 5% cuts require scores strictly above 4.787643 and 4.218265
respectively, rounded here. The predicted 5% cut lies between 3.9 and 4.4.

| Local level | Flags on 55 repeat blanks | Joint hits at 3.64 | 7.28 | 14.56 | 29.12 |
|---|---:|---:|---:|---:|---:|
| 1% | 0 | 99 | 438 | 618 | 660 |
| 5% | 3 | 202 | 508 | 656 | 672 |

Every column of joint hits uses 672 trials on the 14 matching spread
sites. Nine repeat and two spread sites have other support. Even under
independent Bernoulli sampling, zero in 55 gives a one-sided 95%
upper bound of 1 − 0.05^(1/55), about 5.30%. Shared exposures and
previously inspected fields further limit transfer. The
[block calibration](../../bin-order-results.md) tests a different
statistic on later sectors. Neither supplies a whole-search error rate.

A second check omits each of 41 backgrounds in turn. Calibration
keeps the same ordered image IDs when masks change the scores. At
5%, at most one control can equal or exceed a passing score under
both denominators (42 and 41). A new admission therefore needs
exactly two such controls and the removal of either one. Backgrounds
24 and 36 (zero-based slots 18 and 29) rank highest on all 16 spread
sites. Removing either admits the same 113 additional detections.
Each of the other 39 deletions preserves admissions and blank flags.
This measures the worst single deletion on these samples.
The [omission replay](omission.json)
records site, row index and the recomputed fit after removing 24.
A separate refit after removing 36 must reproduce every row, including
the rank, fitted parameters and trajectory errors.
The replay checks each score against its original value. Of 58, 50,
five and zero new admissions in increasing flux order, 39, 41, five
and zero meet the joint limits. At 3.64 the sensitivity result
therefore moves from 236 to 275 of 768. Blank alarms move from 13 to
25 of 297 supported positions. Keep the original calibration for
the original claim. Both comparisons reuse examined backgrounds.

Run the following commands in the replay shell above from gororoba_quantum.
The [tests](../../../../../tests/test_tess_trajectory_support.py)
check both interventions and the disjoint calibration from retained data.

```sh
set -eu
PYTHON=${PYTHON:-python3}
records=../docs/evidence/tess-tglc-star-model/survey-response/trajectory-support
"$PYTHON" -B -W error -m tess.profile_transfer --data "$DATA" | cmp - "$records/profile.json"
"$PYTHON" -B -W error -m tess.control_transfer --data "$DATA" | cmp - "$records/omission.json"
```

The [calibration review](../../../../archive/reviews/score-calibration/reconciliation.md)
records the full noise classification checks and both omission replays.

## How much does a quiet evaluation batch tell us?

Zero of 55 above the 1% cutoff occurs with probability **183/238**
under a continuous exchangeable reference. The cutoff is the maximum
of 183 training scores. Zero flags means that the largest pooled score
comes from training. This probability averages over the training sample.
For an externally fixed threshold with independent 1% risks the probability
is 0.99^55, or 57.54%. The two calculations answer different questions.

The [transfer analyzer](../../../../../gororoba_quantum/tess/control_transfer.py)
accepts finite distinct Python float scores and an exact fractional
level α. Ties, missing scores and unattainable ranks stop the continuous
calculation. The original conservative rank still counts ties against
the source. Check every pair of retained training and reserved evaluation
footprints, including pairs on the same side of the split. The original
grid passes. A one-pixel separation within either side exposes the
gap in the earlier split check.

Sort m training and n evaluation scores from high to low. Write
k = floor((m+1)α). The kth training score sets the strict cutoff.
For j flags, k−1 training labels and j evaluation labels precede that
score. The remaining labels fill the suffix. With C denoting a binomial
coefficient, the probability mass under exchangeability is

    P(J=j) = C(k+j−1,j) C(m+n−k−j,n−j) / C(m+n,n).

This is the finite batch law for [split conformal coverage](https://arxiv.org/abs/2303.02770)
expressed in exceedances (Theorem 1, page 3). The m+1 gaps among training labels give
E[J] = nk/(m+1). At 5%, k = 9 and the mean is 2.690. The probability
of exactly three flags is 0.196465. This point mass is descriptive.
Both levels reuse the same labels.

For zero flags all first k labels must come from training. Thus
P(J=0) = C(m,k)/C(m+n,k). Holding m at 183, the smallest n making
this probability at most 5% is **3,477** at the 1% setting and **71**
at the 5% setting. When k = 1 the probability falls as m/(m+n).
The [independent field budget](../../survey-transfer/RESULT.md)
of 299 instead bounds a fixed common 1% risk after zero events with
one-sided 95% confidence. Neither budget counts more tracks in one
image as independent field searches.

An exploratory two-sample Kolmogorov–Smirnov scan checks all score
thresholds together. At pooled prefix counts i and j the signed gap
times mn is i × n − j × m. Count label paths
strictly inside the observed maximum absolute gap by adding the two
predecessor counts at each grid point. The complement includes equality.
The 238 distinct scores give distance 116/915 and exact two-sided tail
0.459026. Exhaustive label permutations for both sample sizes one
through five check the scan and every attainable flag distribution.
The scan has limited power for rare extremes. Spatial separation leaves
shared exposures and detector conditions in place. Exchangeability
remains an assumption.

## Which physical offset recovers more trajectories?

On [the spread grid](spread.json) the fixed assignment wins 73 pairs
and loses 52. Its physical offset alternates by site. Align each pair
by actual position A = (0.31, −0.19) or B = (−0.14, 0.43) pixels
before comparing the [injections](../../../../../gororoba_quantum/tess/trajectory_support.py).

| Joint recovery on 1,536 matched trials | B passes | B misses |
|---|---:|---:|
| A passes | 1,118 | 44 |
| A misses | 81 | 293 |

B leads by 37 even though the fixed assignment leads by 21.
A successful path alone overcounts 14 rows across both offsets.
Require the velocity limit too. Of 125 switches, 65 cross the detection
threshold. Both offsets detect in 60. The two seeds differ in 42 of
these 60. Cross the two seeds on the same pixels before assigning
causality. A survey average still needs a distribution over offsets,
detectors, speeds and missed footprints, followed through linking
and orbit identification.

Run the [retained split and offset tests](../../../../../tests/test_tess_trajectory_support.py)
from the repository root with the pinned interpreter.

```sh
set -eu
PYTHON=${PYTHON:-python3}
. ./packaging/trajectory-support.conf
"$PYTHON" -B -W error -m pytest -q tests/test_tess_trajectory_support.py
```

The [rank transfer review](../../../../archive/reviews/rank-transfer/reconciliation.md)
records the count, timing and overlap challenges.
