# Where does a source disappear?

At high flux, the largest robust score can select a worse path as more
samples reach the clipping threshold. At low flux the same clipping can
protect a track from field structure. A second failure occurs after
location. A full-rank fit can underestimate its error.

The [earlier survey measurements](RESULT.md) at c9b489a2d in
[PR 1541](https://github.com/Oichkatzelesfrettschen/gororoba-quantum/pull/1541)
supply the original search, reference-frame checks, archive inventory
and 45–72 au rate tests. [PR 1543](https://github.com/Oichkatzelesfrettschen/gororoba-quantum/pull/1543)
measures the same selected night. A different estimator on those images
tests the measurement procedure. It adds zero independent nights.

## Which step loses bright sources?

The [first experiment](moving_plants_protocol.json) plants sources before
local subtraction in three-hour bins made from 335 calibrated images.
Twenty-seven calibration sites and seven test sites return scores. The
[three flux levels](moving_plants.json) yield 0, 0 and 3 recoveries
among 42 available cases each at 0.5915, 0.6825 and 3.64 electrons/s.
All three successes share a site. The [bright control](moving_plants_bright.json)
detects 42 of 42 but follows only 33 paths within 1.5 pixels. This refutes
the predicted minimum of 38. The [conditional fit](moving_plants_localization.json)
recovers all nine misses when both clipping and frame scaling are removed.

For positive weights w and measurements z in formal error units, let s
be 1.4826 times the frame median absolute deviation. The detector sums
clip(z/s, ±c)√w and divides by √Σw. When every bin clips positive, the score
is c Σ√w / √Σw. Cauchy-Schwarz bounds it by c√n, with equality for equal
weights. For 24 bins and c = 1.345 the ceiling is 6.589. Beyond saturation
the score measures weight uniformity. Twenty-eight winners clip in all
24 bins, including three misses. All nine misses have a unique peak.
Six miss with partial clipping. In the next experiment the one remaining
bright miss after unclipping has 15 clipped bins and a 1.513 pixel error.
Dropping the frame scale as well recovers it.

The [fresh factorial experiment](pixel_localization_protocol.json) moves the
injection point back to each individual exposure. It crosses two distances,
each sign of each velocity component, two phases and two fluxes on six new
sites. One site lacks support. The 41 valid calibration maxima remain
separate from the five usable unplanted sites, which yield zero alarms.
All six zero-flux copies reproduce their originals. Each search tests 200
templates. Distinct paths can round to identical detector pixels.

| Electrons/s | Scheduled | Available | Detected | Robust path | Remove clipping only | Raw filter | Joint pixel fit |
|---|---:|---:|---:|---:|---:|---:|---:|
| 3.64 | 96 | 80 | 15 | 13 | 12 | 10 | 9 |
| 29.12 | 96 | 80 | 80 | 45 | 79 | 80 | 80 |

Each [path count](pixel_localization.json) requires a reference error and
maximum live-exposure discrepancy at most 1.5 pixels. The joint fit removes
the best static pixel levels and exposure offsets by double centering,
then fits two positions, two velocity corrections, flux and Gaussian width.
For bright sources the median reference error falls from 0.444 to 0.0315
pixel relative to the raw peak. Curvature ellipses labeled 95% cover only
57 of 80 positions and 54 velocities. Two faint fits fail the convergence
or boundary check. The nominal errors cannot support an astrometric report.

The [site measurements](site-selection.json) show all 15 faint detections
at the two usable sites with lowest temporal scatter. Nine at site 27 yield
nine correct joint paths. Six at site 47 yield zero. Static contrast, noise
and position share the same six site intercepts. Adding those covariates
cannot raise the design rank. The 192 trials give six spatial sampling units.
Injected flux lacks extra photon noise. The local bank omits the full detector
search, linking, follow-up and orbit identification. The population integral
needs those conditional stages, a distribution over observing conditions
and probability mass outside the sampled grid.

## Which covariance transfers to a second region?

The [detector control](control-transfer.json) reserves camera 3 CCD 2 after
fitting 128 reversed maxima on camera 1. Zero of 64 cores pass the empirical
one-percent cut. The training floor is 1/129. Even assuming independent
Bernoulli draws, the one-sided 95% upper limit is 4.57%. Shared images can
weaken that bound.

For ZTF, 776 image pairs give 718 on-target exposures. Each night needs 80
complete points on each side of a 20 arcsec central gap. Of 308 nights, 275
pass, 203 have multiple images and 59 share a candidate reference. Each of
47 field, filter, CCD and quadrant keys has one older [IRSA match](ztf-references.json).
Subtraction provenance remains unverified. Common references, unresolved
stars and interpolation can all produce shared residuals.

[Variance transfer](control_design.json) estimates the variance of the sum
west of the track and checks it to the east. Grouping by candidate reference
reduces median absolute relative error from 0.184 to 0.136 on shared nights.
The [separate GLS test](gls_design.json) uses d = A/√Q and p = √Q for
matched-filter numerator A and weight Q. Subtract the west mean per image.
Whiten d, p and any nuisance columns by a Cholesky factor of the western
covariance. Project the whitened template off the nuisance span. For the
result u and whitened measurements y, flux is uᵀy / uᵀu, with conditional
standard error 1/√(uᵀu). A unit injection must raise the estimate by one.
Ten percent shrinkage toward the diagonal regularizes the two correlated fits.

| [Noise model](gls.json) | Median absolute east variance error on shared nights | Highest score | Minimum rank among 120 tracks |
|---|---:|---:|---:|
| Diagonal | 0.222 | 6.010 | 14/120 |
| Reference blocks | 0.133 | 5.020 | 17/120 |
| All cross terms | 0.135 | 5.340 | 16/120 |

August 10 remains strongest for blocks. The unrestricted covariance selects
a different night. Each minimum counts every displaced maximum already at
least as large as the target, even if other epochs are missing. Only 21 of
119 controls span all nights. Every possible completion misses the one-percent
criterion. The earlier 13/289 bound concerns a different grid and statistic.

## Can calibrated stars account for the color shift?

The [native fit](exposure_stars.json) uses a circular Gaussian and tilted
background in place of the instrument profile. Two stellar folds yield
median absolute errors of 0.0123–0.0167 mag per August exposure. The
[subpixel refinement](exposure_stars_refinement.json) gives median radial
errors of 0.040–0.056 arcsec on field stars. Direct and difference fits peak
0.25 arcsec west of the omitted-season prediction, 0.354 arcsec from the
previous fit. Local fitted ranks are 8/81 and 2/81. Forced fluxes of 2.064
and 1.930 in units of r = 22.5 correspond to r = 21.71 and 21.79 for
assumed g−r = 0.72. Static light affects the direct image. Difference
throughput, shared pixels and night selection limit the second measurement.
The second individual difference peak lies near the search boundary.

The [original calibration](chromatic_fit.json) extrapolates 23 arcmin to
October. A [new local catalog](chromatic_fit_local.json) brings the nearest
standards within 44 arcsec. Nine of 39 reserved color pairs pass support
checks. The reserved-pair fit predicts an October green-minus-red
displacement of +0.0062 arcsec east and −0.0076 north. The full fit gives
+0.0059 and −0.0102. On 299 supported local stellar validation rows the
band zenith model loses its predicted advantage. Its summed squared error
is 0.99445 square arcsec versus 0.98723 for seeing and color, 0.98530 for
detector and color, and 0.98869 for zero. The original distant field also
favors zero over band zenith (1.19467 versus 1.24907 on 386 rows).
Holding out exposure 0, 5 or 6 leaves zero supported validation rows.
The stellar replay checks the first grid digest on the sorted JSON
with the exploratory member removed. East RMS is 0.0236 arcsec uncorrected, 0.0216 with
the band zenith model and 0.0207 with detector and seeing terms. Omitting
the only green exposure drops the design rank to 17 of 18. Independent
green visits at different zenith angles and detector orientations must
separate the terms before interpreting the pooled −0.23 ± 0.12 arcsec.

## Can retained partial tracks recover information?

The [frozen y predictions](y-prediction.json) precede opening 27 distinct
Pan-STARRS exposures excluded from the earlier griz analysis. Require the
same sky transform for the image, mask and weights. Undo the archive flux
encoding and use local stellar aperture zero points. Eleven frames lack an
intact aperture and six lack five usable stars. The [registered test](y-recovery.json)
keeps ten epochs on seven nights and 67 complete controls. Even first
place gives 1/68. The registered one-percent test is unresolved. Widening
the grid after opening gives [154 controls](y-wider.json), 1.40 ± 1.64
nanomaggies and rank 33/155. The wider test supplies no orbital extension.

The eight-arcsec grid lets adjacent sky annuli touch.
The [partial likelihood](partial-tracks.json) retains 461 eastern tracks
with at least five measurements versus 63 complete tracks. Use each observed
subset and its own formal variance. Group empirical ranks by coverage.
At level α the minimum control count is ceil(1/α) − 1. A group reaching
this floor can still lack power. Among 33 complete test tracks, adding four
formal errors yields zero Gaussian detections at the five-percent cut.

The [outer test](outer_design.json) reserves new sky centers in these same
images. For standardized flux z and a fixed four-error source template h,
the Student log likelihood ratio sums 2 log[(3+z²)/(3+(z−h)²)]. A single
very large residual contributes nearly zero. A coherent moderate shift
accumulates over exposures. The [southern tests](outer-controls.json) use
northern thresholds and western training pixels. At five percent the
Gaussian and Student rules flag 43 and 35 of 779 unshifted tracks and recover
658 and 765 shifted tracks. At one percent the two eligible coverage groups
give 13 and 648 recoveries of 724, with 10 and 5 unshifted flags. In the
eight-to-nine group one exposure supplies 98.55% of the positive contribution
at the largest Gaussian calibration peak. The heavy-tailed rule targets the
planted amplitude. Other fluxes, source-dependent mask losses and independent
images need validation. Spatial neighbors and shared exposures limit precision.

The [buffered test](buffered-controls-protocol.json) separates the training,
calibration and test regions by 48 arcsec. The nearest projected centers
are 47.95 pixels apart, beyond the 32 pixel sky annulus diameter. Both
models estimate nonnegative flux. At five percent the [Gaussian and Student
profiles](buffered-controls.json) flag 18 and 20 of 415 unshifted tracks.
Adding 3, 6 and 9 nanomaggies recovers 58, 241 and 382 tracks with Gaussian
errors and 215, 394 and 414 with Student errors. At six nanomaggies 155
pass only Student and two only Gaussian. At one percent the two eligible
groups yield 4 and 311 recoveries of 383 with three unshifted flags each.
Four Gaussian fits reach the upper flux bound. The same images share zero
points. Adding flux after masking excludes source noise and mask feedback.
Even zero flags in 64 independent trials would give a one-sided 95% upper
bound of 4.57%. Validating one percent that way needs 299 independent
trials with zero flags. These grouped measurements leave that gate open.

## Does the switch transfer?

The [transfer rule](position_transfer_protocol.json) freezes the previous
41 calibration maxima and switches only if a candidate clips positive
in every usable bin. It uses the 77th of 80 bright normalized errors
to scale the larger principal standard deviation. The calibration sites
share noise, so this order statistic has no independent coverage guarantee.

The [new sample](position_transfer.json) crosses two coupled motion and
phase pairs with two brightnesses and two widths at 20 new sites.
Sixteen sites support photometry. Zero trigger an unplanted alarm.
Of 64 available bright plants, all trigger and 57 switch. Full paths
succeed 34 times with the robust peak, 63 with the raw peak, 52 with
the joint fit, 59 with switched raw and 51 with switched joint. Of 64
available faint plants, 16 trigger and zero switch. Both switched rules
retain ten correct paths versus five with the raw peak alone.

Among 53 valid bright fits the scaled circles contain 51 positions
and 45 velocities. The velocity result refutes the 90% prediction.
Including failed fits, position coverage is 51/64 and velocity coverage
is 45/64. Six hit the evaluation cap, one hits the width bound and four
at site 18 approach zero flux. Each geometric derivative contains the
flux as a factor, leaving rank one there. Keep the detector and all
location estimates separate. The raw switch improves both the bright
count relative to robust alone and the faint count relative to raw alone.
These sites share observing times and detector conditions. Independent
sectors, different source profiles, calibrated velocity errors and a
full search with linkage remain necessary.

## Why did the velocity intervals miss 90 percent?

The [protocol](velocity_coverage_protocol.json) requires 48 successes
among the original 53 valid predictions. The observed 45 fall three short.
Changing the truth to the central derivative flips zero decisions.
Using the same shorter time span on both sides also flips zero.
Changing the span on one side alone flips twelve, a units check.

The [paired intervention](velocity_coverage.json) permutes the unplanted
backgrounds and restores each source at its original times. Median lag-one
correlation changes from +0.956 to −0.405. Median radial velocity error
falls from 0.09423 to 0.00904 pixel/day on 53 pairs. Coverage rises to
53/53 and eleven more fits become valid. This implicates temporal alignment.
The permutation also changes trends and creates anticorrelation, so it
cannot identify a single physical cause.

The old multiplier 6.268 uses 80 errors on five sites. Taking one maximum
per represented site in the transfer sample gives rank 15 of 15 and a
multiplier of 19.241. The new validation spans 30 disjoint sites and 240
scheduled sources on the same exposures. Of 120 bright trials, 12 lack
data, 12 trigger a paired null veto and three fall below threshold.
Fifteen of 93 detections hit the evaluation cap.

| Velocity rule | Covered among valid fits | Covered among detections | Median radius in pixels/day |
|---|---:|---:|---:|
| Previous scale | 63/78 | 63/93 | 0.258 |
| Site scale | 71/78 | 71/93 | 0.793 |
| Discrete template with site radius | 93/93 | 93/93 | 0.557 |

The site scale reaches 91.03% on valid fits and 59.17% per scheduled
bright trial. Only 19 of 22 represented sites cover every issued estimate.
The 90% site prediction requires 20. All seven misses occur among 26
fits with formal flux signal to noise at least 30. The other 52 cover.
The raw template covers all 24 sites with bright detections but only
14 of 21 faint detections. Only seven faint joint fits are valid.
The score threshold and this detector patch limit the inference.

## Does correcting the noise model improve motion estimates?

The [next protocol](velocity_refinement_protocol.json) keeps a common
radius of 0.556841 pixel/day. The raw template calibration on earlier
sites sets this radius. Compare point estimates without enlarging the
tolerance. The new fit subtracts 0.95 times the preceding residual from
each residual and scales the first by √(1−0.95²). Project the static
pixel and exposure terms out of the transformed data, source and
derivatives. The model treats successive selected exposures as equally
spaced. Gaps and spatial covariance remain unmodeled.

The [diagnostic and new validation](velocity_refinement.json) separate
more solver iterations from a new objective. Of 15 historical evaluation
failures, raising the limit from 40 to 120 yields three valid solutions
but zero inside the fixed radius. Whitening at 40 yields seven valid
solutions and four inside the radius. All seven earlier valid misses
move inside. At [site 18](velocity_refinement_site18.json), projecting
the background alone on the true paths gives −111 to −53 electrons/s.
The 29.12 electron/s plant cannot offset that projection. Whitening makes
two of those four unconstrained flux estimates positive. A positive
flux step at the four old terminal coordinates would lower the objective.
The near-zero flux solutions fail the rank and boundary checks.

| Rule on fresh bright detections | Inside radius | Sites covering every detection | Median error on 52 common fits in pixels/day |
|---|---:|---:|---:|
| Raw template | 58/59 | 14/15 | 0.14457 |
| Independent noise | 51/59 | 11/15 | 0.14913 |
| Temporal whitening | 55/59 | 12/15 | 0.07283 |
| Temporal whitening with raw fallback | 59/59 | 15/15 | 0.07283 |

Use the raw estimate only when the whitened solution fails its validity
checks. Four detections use this route. The median over all 59 is 0.08407.
The two widths give 29/29 and 30/30. Of 80 trials scheduled at 20 sites,
12 lack support, eight encounter an unplanted alarm and one falls below
threshold. The combined recovery is 59/80. The common radius approximates
the raw grid error scale. It does not calibrate the fitted covariance.

Both observed fractions clear the 90% threshold among detections and
sites with detections. Even for independent, exchangeable sites the
one-sided exact 95% lower bound after 15 successes in 15 trials is
0.05^(1/15) = 0.819. Reaching 0.90 this way requires at least 29 perfect
independent sites. The shared detector epochs further limit this inference.
The measured gain in coverage over raw alone amounts to one detection.
A different sector, a wider motion bank and faint cases remain open.

## Numerical replay and computation under load

The [wall-time amendment](velocity_refinement_retry.json) and [accounting](velocity_refinement_accounting.json)
retain the original timeout and successful 1,035-second double replay.
The CPU allowance stays at 300 seconds per process. The optimized single replay takes 251.15 s under a different load and
reproduces the reference bytes exactly on the original machine. The reference uses
CPython 3.14.7, NumPy 2.5.4, SciPy 1.18.1 and Astropy 8.0.3. The default
historical check also tests the terminal flux of invalid fits. System
Python 3.14.10 with NumPy 2.5.5 and a separate machine with the pinned
versions both fail this strict check. Check the registered vector file
before comparing platforms.

For cross-platform diagnostics only, use `--audit-terminal --verify-twice`
with `--out` and a fresh filename in place of `--check`. This retains flux
differences for invalid historical solutions. All valid historical fluxes,
fit states, seed errors and valid historical velocity checks still have
to pass. The separate machine differs by up to 14.60 electrons/s at
nonconverged endpoints. Fresh valid whitened error magnitudes differ by
up to 0.01293 pixel/day across machines. Every fixed-radius decision and
validity flag agrees. Retain machine-specific results separately.

The solver builds six contiguous derivative planes with one scratch plane
and restores the original row layout. On a synthetic 335 by 24 by 24
patch the traced peak falls from 37.0 to 20.3 MB. A workstation replay
of two downstream passes changes from 86.77 to 76.39 seconds in a single
comparison. Both calculations produce identical serialized fit values,
failures, counts and decisions after removing diagnostic fields. The two
drivers record invalid endpoints differently. Repeated timing on the
same host would test the speed estimate.

## Reproduction

Use the original sector inventory and astrometry manifest under DATA.
Download the exact URL entries in [August](exposure_stars_inputs.json)
and [October](exposure_stars_extra.json) into STARS by entry name. Store
the [local October query](chromatic_fit_local_protocol.json) as october.csv.
The reference inventory includes the IRSA query and key columns.

For each y prediction with image name S, use dot-separated fields four and
five (one-based) as the two directories under
`https://ps1images.stsci.edu/rings.v3.skycell/`. Download S.fits, S.mask.fits
and S.wt.fits. Query `https://catalogs.mast.stsci.edu/api/v0.1/panstarrs/dr2/mean.csv`
with the recorded ra and dec in degrees, radius=0.08, pagesize=5000,
columns=[raMean,decMean,yMeanPSFMag,yMeanKronMag,yMeanPSFMagErr] and
nDetections.gte=8 in that order. Save S.csv alongside the images under Y.
The [input record](y-inputs.json) binds all 108 files. A changed response
needs separate qualification.

Run with the pinned interpreter at the repository root. CACHE names a
new file. The first pass checks the variance record and the reference
groups and saves the 718 supported exposure lattices. The second reads
exactly the registered bytes. The cache reproduces flux inference on the
fixed grid and cannot support a new orbit or aperture.

```sh
set -eu
PYTHON=${PYTHON:-python3}
D=docs/evidence/tess-tglc-star-model/survey-response
export GOROROBA_WORKERS=2 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MALLOC_ARENA_MAX=2
export GLIBC_TUNABLES=glibc.rtld.optional_static_tls=4096
(
  cd gororoba_quantum
  "$PYTHON" -m tess.moving_plants --data "$DATA" --check "../$D/moving_plants.json"
  "$PYTHON" -m tess.moving_plants --data "$DATA" --bright --check "../$D/moving_plants_bright.json"
  "$PYTHON" -m tess.moving_plants --data "$DATA" --localize --check "../$D/moving_plants_localization.json"
  "$PYTHON" -m tess.pixel_localization --data "$DATA" --check "../$D/pixel_localization.json"
  "$PYTHON" -m tess.velocity_refinement --data "$DATA" --check "../$D/velocity_refinement.json"
  "$PYTHON" -m tess.velocity_coverage --data "$DATA" --check "../$D/velocity_coverage.json"
  "$PYTHON" -m tess.position_transfer --data "$DATA" --check "../$D/position_transfer.json"
)
"$PYTHON" "$D/site_selection.py" "$DATA"
"$PYTHON" "$D/score_cache.py" "$CACHE" --from-images "$DATA/astrometry"
"$PYTHON" "$D/score_cache.py" "$CACHE"
"$PYTHON" "$D/exposure_stars.py" --data "$DATA" --stars "$STARS" --check "$D/exposure_stars.json"
"$PYTHON" "$D/chromatic_fit.py" --stars "$STARS" --check "$D/chromatic_fit.json"
"$PYTHON" "$D/chromatic_fit.py" --stars "$STARS" --local-october --check "$D/chromatic_fit_local.json"
"$PYTHON" "$D/y_prediction.py"
for module in y_recovery y_wider partial_tracks outer_controls buffered_controls
do
  "$PYTHON" "$D/$module.py" "$Y"
done
```

[Zackay, Ofek and Gal-Yam](https://arxiv.org/abs/1601.02655)
derive optimal subtraction under specified image noise assumptions.
The covariance here acts on already subtracted matched-filter measurements.
[Lawler et al.](https://arxiv.org/abs/1802.00460) and
[Brown and Batygin](https://arxiv.org/abs/2110.13117) motivate applying a
survey response to an explicit population before interpreting the misses.
The corresponding publication digests in citation order are
`c7ed4a6146184b12c51dc1125428fd75e0ef7ab4bb49cc3cfa4672bc42048d22`,
`6402cee70d7d4e502a0fbed9f079103245db9f4f1cdb0646d9fca2c3b228b97e` and
`28821389bcfb309fd08ba809e2504c58b1d13f3055faf6ba984a193dab974106`.

## How much computation repeats?

One three-worker FITS pass takes 139.37 seconds on the shared Linux
replay host. The cache contains 718 × 2 × 289 little-endian doubles.
It preserves the matched-filter numerator and weight for every location
with the original missing data. It omits the images, so a cache replay
cannot validate the original subtraction.

The first serial cached replay takes 1.58 seconds including imports.
Loading the image dependencies only for image runs, sharing identical
within-night factorizations, checking a unit shift with the same Cholesky
factor and dispatching nights through the ordered pool changes this cost.
Three fresh invocations take 0.38, 0.31 and 0.27 seconds at one worker,
and 0.28, 0.31 and 0.31 at four. All six reproduce gls.json byte for byte.
The shared CPU, process startup and page cache affect these times.
A separate warm benchmark on the same 308 nights in individual files
takes 0.462 seconds with one worker and 0.153 with four at one native
thread each. Use a resident pool for repeated fits. Avoid extrapolating
these savings to FITS decompression or the trajectory fits.

## Python acceptance checks for this workload

The unit of work is a registered exposure, a paired site or a galaxy.
Keep that unit intact in validation. Keep detector coordinates, angles,
flux reference, exposure times, calibration membership, masks and the
order of results explicit. Validate input identity, shape and support
before combining measurements. Preserve missing observations, ties,
failed fits, and tested denominators. Use finite likelihoods, a rank
check and positive definite covariance before reporting formal errors.
Retain controls that fail on missing centers, unequal supports, invalid
weights, changed input bytes, and signal absorbed by a nuisance term.

Run the repository's pinned formatter, linter, type checker and focused
tests with the pinned interpreter. The reference calculations use float64.
Retain the scalar implementation as a numerical oracle. Batch equal-length
exposure groups and solve systems instead of forming explicit matrix
inverses. Keep ordered parallelism across nights and set native thread
counts before importing NumPy. Benchmark resident computation and cold
input-to-result latency separately. Record workers, versions, precision,
memory limit, array dimensions and validation outcomes. Require agreement
in masks, night ordering and rank counts as well as a score tolerance.
Use the original registered JSON for qualification.

The [score benchmark](score_benchmark.py) consumes the cache above.

```sh
GOROROBA_WORKERS=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 "$PYTHON" "$D/score_benchmark.py" "$CACHE"
```

On Python 3.14.10 with NumPy 2.5.5, twenty repetitions of 275 eligible
nights give 5,500 nightly evaluations on 275 distinct nights. Each has
three noise models and 289 positions before masking. Grouping by exposure
count gives a median 9.75 ms per resident score pass. Maximum discrepancy
from the serial oracle is 3.56e-15 or smaller, below the 1e-10 bound.
Each pass preserves missing scores, center order and the number of controls
reaching the peak. The score-only pass omits coefficient errors, condition
estimates, unit-response tests and image extraction.

An independent accelerator comparison on a Ryzen 9 7945HX and RTX 4090
Laptop uses Python 3.14.10, NumPy 2.5.4 and PyTorch 2.16.0 with CUDA 13.2.
Nine rotated trials include device transfers and synchronization.
Compact CPU float64 takes 8.938 ms, GPU float64 9.043 and GPU float32
6.347 on resident host arrays. Including reads of 308 separate files
gives 69.226, 68.826 and 66.002 ms with overlapping times. The GPU float32
error reaches 1.37e-6. Multiplying a scalar by a Boolean mask before the
double covariance silently rounded 0.9 to 0.8999999761581421. Multiplying
the double array first restores double accuracy. The float16 tensor
covariance reaches 9.85e-4 and changes the nightly order. It fails even
a relaxed 1e-4 target. The calculation contains no ray traversal.
Keep float64 CPU scoring for this evidence. These timings describe the
specific score replay and leave the rest of the pipeline unbenchmarked.

The [CPU sweep](score_sweep.py) runs the complete cached calculation in
fresh interpreters. Every run must reproduce the reference JSON before
the sweep ranks medians. Give the job an explicit CPU and memory allocation.
Choose a cap that accommodates the parent and each spawned interpreter.
The process helper also respects affinity, CPU quota and GOROROBA_WORKERS.
Native thread settings request upper limits. Verify actual library behavior
separately when comparing BLAS builds.

```sh
GOROROBA_WORKERS=4 "$PYTHON" "$D/score_sweep.py" "$CACHE" --cores 4 --rounds 3
```

In a second shared-host run all 15 full replays agree. One worker with a
native limit of two takes 0.365 seconds at the median, four single-thread
workers take 0.634. The earlier warm pool benefits from four workers.
A one-shot command includes process startup and can reverse that ranking.

Under higher CPU contention the [sweep](score_sweep.py) records all 25
exact replays with per-run wall and child CPU times, context switches,
faults, block I/O and system pressure when available. Median wall time
increases from 1.330 s at one worker and one native thread to 1.933 s
at four workers and one native thread each. Median child user time rises
from 0.367 to 0.955 s. Median involuntary switches rise from 1,503 to
3,919. Median block inputs and major faults are zero for both layouts.
System CPU pressure includes peers. A separate aggregate syscall trace
counts 854 reads and 488 open calls in serial versus 4,705 and 2,640 at
four workers. Tracing changes timings. Use one process for a loaded cold
replay, then compare resident execution on the actual allocation.

The [review record](../../../archive/reviews/tess-independent-controls/reconciliation.md) gives the checks and their limits.
