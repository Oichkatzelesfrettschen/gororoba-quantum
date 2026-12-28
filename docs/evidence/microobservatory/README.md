# Differential photometry with MicroObservatory

## Where the measurement belongs

A single image measures spatial structure. A transit needs a time series with a
baseline on both sides. The [survey analysis](../tess-tglc-star-model/survey-response/RESULT.md)
asks whether a source follows a moving track. Here the stars share a moving
detector frame. A stellar flux ratio needs all three stars in the same exposure.
The aperture and local sky calculation in `tess.archive_photometry.aperture`
applies to both. Its finite-pixel check alone admits clipped counts.
`tess.warp_controls.photometry` uses a different radius, mask and variance model
for PS1. A PS1 zero point has no role in a within-frame ratio.

The transit comparison in gororoba-open at 1a2323d7e
(`experiments/identifiability/transit-history.txt`) holds out 182 hosts
among 896 current rows. Its linear and hinge losses are 0.166552 and
0.167467. The reported paired interval spans zero. That test concerns catalog
selection and radius prediction. The rows supply neither a nightly error
model nor a transit recovery rate. A shared FITS extension also says little
about the observable. [SALSA](https://salsa.oso.chalmers.se/about) measures
neutral hydrogen near 1420 MHz. The optical image axes here both measure position.

## Acquisition and limits

The [CfA overview](https://mo-www.cfa.harvard.edu/OWN/pdf/MicroObservatory_Overview.pdf)
describes five six-inch reflectors, sites in Massachusetts, Arizona and Chile,
and 650 by 500 pixel images. The [target menu](https://mo-www.cfa.harvard.edu/cgi-bin/OWN/Own.pl)
lists the Crab Nebula, Rosette, Delta Cephei and SS Cygni among its choices.
Menu presence alone does not establish visibility at a particular site and time.
Choose a listed object, camera, recommended exposure
and filter. A submitted email request enters the overnight queue. Weather and
target visibility limit delivery. Save FITS promptly. The overview gives three
weeks and the [directory description](https://mo-www.cfa.harvard.edu/OWN/) gives
30 days. Use GIF for display, and register separate red, green and blue images
on common stars before combining. Color frames do not supply a spectrum.

For an extended object, measure a width of n pixels at calibrated scale s
arcseconds per pixel. The angular width is θ = nsπ/648000 radians since
180 degrees spans π radians. A transverse segment at distance D from its
midpoint spans 2D tan(θ/2), approximately Dθ with relative correction θ²/12.
A nominal horizontal field of 1 degree gives 3600/650 = 5.54 arcseconds
per pixel. Half a degree gives 2.77 under the same assumption.
Check the actual plate solution. The 2017 Cecilia main camera header
IM_SCALE gives 5.21, or 0.941 degrees across 650 columns.

[NASA checkout](https://science.nasa.gov/citizen-science/exoplanet-watch/how-to-contribute/data-checkout/)
describes ten years of DIY Planet Search data and requires an email with a
waiting period. The [EXOTIC release data](https://github.com/rzellem/EXOTIC_sampledata/releases/tag/1.0.0)
allow offline analysis directly. Fowler et al. ([2007.13381v2](https://arxiv.org/abs/2007.13381v2))
report 43 complete transits and a pulsating field star. That finding motivates
a comparison check. It does not identify either selected comparison as variable.

## Replay and audit

Download [the tagged ZIP](https://codeload.github.com/rzellem/EXOTIC_sampledata/zip/refs/tags/1.0.0)
as sample.zip. Run from the repository root with the scientific dependencies in
[requirements.txt](../../../requirements.txt). The [predictions](PREDICTIONS.md)
precede the window calculation. The [frame record](cecilia.json) contains
derived measurements and input digests. Compare numerical outputs within
floating-point tolerance and counts exactly.

```sh
export PYTHON=${PYTHON:-python3} PYTHONPATH=gororoba_quantum
export GLIBC_TUNABLES=glibc.rtld.optional_static_tls=4096
export GOROROBA_WORKERS=2 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
"$PYTHON" -B -W error -m unittest discover -s tests -p test_microobservatory.py
"$PYTHON" -B -W error -m tess.microobservatory sample.zip \
  4e4f8747dbfedbebaa6dcb81a8009202e8941d0f20e6e972ea12f9fb01c22152 \
  --xy 424 286 465 183 512 263 --ceiling 4095 \
  --utc 2017-12-20T03:00Z 2017-12-20T04:00Z 2017-12-20T06:00Z 2017-12-20T07:00Z
```

[The reader](../../../gororoba_quantum/tess/microobservatory.py) accepts a local
ZIP with 30 to 300 distinct .fit or .fits members. The first name in lexical
order anchors the seeds. Use a single instrument, object, exposure, filter
and scale. Metadata lists these in object, telescope, camera, band, seconds,
arcseconds per pixel order. The reader requires unscaled 16-bit storage
with codes in [0,4095]. The largest code is a conservative rejection
threshold. A measured nonlinearity limit can require a lower ceiling.
DATE-OBS plus half EXPTIME gives a nominal UTC midpoint after the explicit
offset conversion. The clock accuracy and shutter delay remain uncalibrated.
These times lack the barycentric correction and time-scale conversion for
a timing publication.

Registration uses linear cross-correlation on the smoothed, clipped field.
The 0.25 peak minimum and 0.9 rival fraction are sample-specific quality cuts.
A nine-pixel-wide patch refines each center. A 17 by 17 stamp tests clipping.
A failed star rejects the triplet. Failure in the reference frame stops the run. Inspect the shifts and centroid tracks for
rotation, confusion or hot pixels before interpreting the residuals.
The algorithm assumes isolated stars and translation. It performs neither
flat-field nor dark-frame calibration. Verify those separately on new inputs.

## What the coefficients measure

For a radius-three disk with N pixel centers, the estimate is
F = sum(counts) - N median(sky), with sky radii 5 through 8 pixels.
A residual sky error e enters as -Ne. For an ideal source
F_i = g(t) q_i(t) S_i(t), log(F_T/F_A) cancels common throughput g.
Color extinction, blending, position-dependent sensitivity and aperture
losses enter the star-specific q. An unremoved additive offset generally survives.
Five magnitudes span a factor 100, so the coefficient is -5/log10(100) = -2.5.
For natural logs it is -2.5/ln(10), about -1.086.

For each log ratio y, let L and R denote the two outside windows and I the
inner window. With bars denoting means, w = (t̄_I - t̄_L)/(t̄_R - t̄_L).
The contrast c = ȳ_I - (1-w)ȳ_L - wȳ_R annihilates a constant and a linear
drift exactly. Fractional drop is 1 - exp(c). Arithmetic on log ratios
gives equal weights to A and B in the geometric reference. At every time,
y_TA - y_TB = -y_AB. The same identity holds for c. Two target estimates
and one comparison contrast therefore contain only two independent coordinates.

### One known event

The Cecilia sample has 142 accepted frames and zero rejects. The 29, 40 and
33 selected frames leave 40 shoulder frames for inspection. The interpolation
weight is 0.49097. The entries below are descriptive percentages.

| Ratio | Linear baseline drop | Constant baseline drop | Outside log scatter times 100 |
|---|---:|---:|---:|
| Target / A | 1.999 | 1.939 | 0.953 |
| Target / B | 2.259 | 2.229 | 0.950 |
| A / B | 0.265 | 0.295 | 0.973 |
| Target / geometric reference | 2.129 | 2.084 | 0.818 |

The registered sign and comparison checks pass. The directed fractional
check compares the smaller target drop with the absolute A/B drop.
Reversing A and B maps a drop d to -d/(1-d). For a 10% smaller target drop
and a 9.2% comparison drop, the reversal has magnitude 10.13% and changes
the decision. The record keeps the original as `directed_fractional_check`.
The additional `passes_contrast` uses min(-c_TA, -c_TB) > |c_AB|, which
preserves the decision under reference reversal. Both pass here. The last column measures
frame scatter with sample divisor n-1. Temporal correlation and shared-star
noise prevent interpreting it as an uncertainty on c. Even a perfectly flat
A/B permits a common change in A and B or a defect confined to the target.
A fully interior opaque disk crossing a uniform star blocks
πRp²/(πRstar²). A radius ratio 0.1 then gives 1%. Limb darkening, partial
coverage, exposure averaging and contaminating light change the mapping.
The window statistic alone gives neither a radius nor a fitted midtime.

### Detector motion limits attribution

The shift ends at (-273,18) pixels. An exploratory support check after the
window comparison counts 673 distinct inner target core pixels. Zero appear
in the other cores or their sky annuli across the three selected windows.
Yet 635 also sample the inner target's own sky over the sequence.
A claim of complete pixel isolation fails. At fixed centers in a model of
source throughput after sky subtraction, a gain of 0.97871 on that target
footprint can mimic the ensemble drop. A change to the raw pixels can also
move sky estimates and centroids. Contamination below 50% can still move a
median. Changing one value in (1,2,3) to give (1,0,3) moves it from 2 to 1.
Smooth vignetting along a curved path also needs a calibrated flat.
The reference seeds define the same translated search boxes on every frame,
including the first. Large rotations require a different registration model. The [synthetic control](../../../tests/test_microobservatory.py)
demonstrates the degeneracy at the flux layer only. The observation supplies
no measurement of such a gain defect.

### A static detector can pass the comparison check

Run the [pixel control](response_control.py) with the replay environment.

```sh
"$PYTHON" -B -W error docs/evidence/microobservatory/response_control.py
```

This post hoc stress test places three constant Gaussian profiles on the
rounded tracks, with width one pixel, peaks of 1000, 900 and 800 counts
and uniform sky of 300 counts. Integer centers yield a 680-pixel union
for the inner target disks, different from the 673 measured at subpixel
centers. Set the response there to 0.99 throughout the entire night.
This deliberately chooses the patch from the event window and holds the
track fixed. It tests susceptibility after registration. It provides
neither a false-alarm rate nor evidence for a particular camera defect.

| Simulated gain model | Fixed centers | Refined centers | A/B drop |
|---|---:|---:|---:|
| Uniform | 0% | 0% | 0% |
| Sources alone | 0.998% | 0.998% | 0% |
| Sources and sky | 2.312% | 2.577% | 0% |

For a source with total F over N pixels and sky S per pixel, a local gain
g and an unaffected sky estimate give g(F+NS)-NS. The fractional loss
is (1-g)(1+NS/F). Here N=29, F=6212 and NS=8700. A 1% defect therefore
predicts about 2.40% loss in the ideal isolated case. The discrete model
rounds counts and lets the patch touch the sky annulus. With centroid
refinement the disk contains 26 or 27 pixels in 42 of 142 frames instead
of 29 throughout. Moving the binary boundary changes the recovered flux.
The reference ratio stays flat through both effects. An independent flat
and paths revisiting the same pixels give information that an additional
reference elsewhere on the chip cannot supply.

### Aperture sensitivity

The 05:06:42 UTC exposure has the lowest primary target/geometric-reference log residual
(-0.07332). A post hoc measurement widens all three disks to 4.5 pixels at
the same centers, holding the sky annuli and frame set fixed. The target
counts rise from 5694 to 6307. The preceding and following wide counts
are 6326 and 6268. The wide log residual is -0.02085. Differential
aperture loss can explain much of this excursion. A tracking cause remains
unverified. The wider ensemble drop is 2.171% and A/B changes by 0.399%.
The wider aperture recovers more light but increases the comparison
contrast. Both estimates use the same photons.

Keep the primary estimate. Omitting each exposure in turn and calling
`contrasts` again gives an ensemble drop range of 1.999% to 2.178%.
This is an influence diagnostic, not a confidence interval. The record's
`wide_flux`, `wide_log_residuals` and `wide_aperture` fields carry the
second calculation. The support counts refer to the primary disks.
The replay uses Python 3.14.10, NumPy 2.5.5, SciPy 1.18.1 and Astropy
8.0.3. A second replay with the pinned NumPy 2.5.4 produces byte-identical JSON.

## Detector and timing follow-up

[Dark frames, independent transits and physical estimates](TIMING.md)
test the spatial correction on separate nights and the transit on a second
instrument. The original window measurements remain the uncorrected control.

## Roadmap and acceptance tests

1. **Detector response.** Bind bias, dark, linearity and flat exposures to the
   same camera configuration. Inject constant sources along measured paths
   before centroiding. Compare recovered contrast with control paths that
   cross the same pixels outside transit. A repeatable position effect
   comparable with the dip blocks astrophysical attribution.
2. **Comparison stability.** With detector calibration, select additional
   isolated stars by brightness and color outside the event. Freeze choices
   before opening a held-out night. Rotate each reference into the target role.
   Retain misses and measure block scatter at transit duration. A comparable
   control dip invalidates that night's depth estimate.
3. **Timing.** With verified shutter convention, location and coordinates,
   convert midpoints to BJD_TDB and compare with an independent conversion.
   Integrate a limb-darkened model over each exposure. Compare to
   [EXOTIC](https://github.com/rzellem/EXOTIC) on identical frames and masks.
   Test coverage with blind shifted injections and withhold timing when the
   residuals exceed a predeclared uncertainty budget.
4. **Independent nights.** Hold out entire nights and telescope identities.
   Predict future events with T(E) = T0 + EP. Propagate variance as
   V(T0) + 2E Cov(T0,P) + E² V(P). Compare observed residuals against
   predictions made before the holdout. Count reused frames once.
5. **Other products.** For a variable star, keep the same filter and test
   period aliases against the observed cadence on separate nights. For
   RGB, check alignment on unused stars. For angular sizes, verify pixel
   scale on catalog pairs and report distance and boundary errors separately.
   Each product needs its own calibration and evidence before release.
