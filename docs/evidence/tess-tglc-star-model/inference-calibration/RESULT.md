# When does a direction carry a usable error?

The [predictions](PREDICTIONS.md) fail for a covariance estimated from
the fitted disk residuals. Independent noise information matters even
when the geometry and the fit derivatives are available. The [extension](EXTENSION.md)
tests a brighter source and independent numerical controls on opened data.

## What the fit removes

For fixed diagonal weights W and an interior linearized fit with full
column rank, write A = (Jᵀ W J)⁻¹ Jᵀ W. The perturbation is A ε, so its
covariance is A Σ Aᵀ. The ratio of its diagonal to that of A W⁻¹ Aᵀ
gives a **variance** ratio. Its square root scales a standard error.
The [implementation](../../../../gororoba_quantum/tess/inference_calibration.py)
uses a thin singular value decomposition and includes nuisance columns.
The condition and participation ratio depend on parameter units.

The same fit leaves residuals (I − JA) ε. In particular A(I − JA) = 0.
A stationary lag average can interpolate across the missing directions,
but the residual alone has lost precisely the fitted component. Zero
extension and a single denominator preserve positive semidefiniteness
and attenuate lags with few observed pairs. Compare the same estimate
on the input noise before fitting to isolate the cost of residualization.

[Disk replay](field_projection.json), one standard error around a linear
shift at truth, out of the same 100 disks in each row.

| Support | Diagonal | Gaussian kernel | Fitted residual | Input noise |
|---|---:|---:|---:|---:|
| Random | 3 | 69 | 33 | 47 |
| Circle | 3 | 69 | 45 | 57 |
| Bar | 3 | 69 | 47 | 60 |
| Lane | 3 | 69 | 53 | 63 |
| Circle, heavy tails | 6 | 76 | 44 | 65 |

The last row maps the original field through the normal CDF and a
variance-scaled t₃ quantile. Edge taper and sample normalization already
perturb Gaussian marginals. The Gaussian kernel ignores those edges and
the transformed correlations. Its 69 hits on four masks are paired
counts. Fresh independent fields remain necessary. The scalar comparison
in the signed-field record uses nonlinear refits and different support.
Two nonlinear refits with the 0.001 light cut give 0.02030 to 0.03922
degrees and 0.01873 to 0.03355 degrees. Both miss the doubling prediction.

All 40 MAPS column steps agree with the WCS matrix, including the negative
PC factor when CDELT is positive. Median axial distances to NSA photometry
are 6.91 versus 34.31 degrees for stars and 14.77 versus 47.73 for gas
under east reflection. Axial angles leave a 180-degree ambiguity. A
spectral sign check needs a velocity standard. Only 9 of 25 interior
pairs lie within the quadrature residual scale under an independence
assumption. Gas and stars can be physically misaligned and share noise.
Their difference cannot measure coverage against truth.

## Detection, admissibility and precision

For gap Δ in units of one cadence, the correlation is a = 0.95^Δ.
Divide each difference by √(1 − a²) and retain the first observation at
unit scale. Apply spatial inverse Cholesky factors and project off the
transformed constant on each axis. This removes static pixels and frame
levels from both data and derivatives. The long-run mean factor √39
does not predict the error of a moving template or a radial quantile.

[Sector 20](sector_velocity.json) uses 36 disjoint stamps from one cutout,
72 exposures, a deliberate gap, a supplied path and a sampled Gaussian
source. The joint arm assumes separable spatial correlation 0.25 per
pixel along each axis. Errors are medians over all attempted fits in
pixels per day. Coverage counts only valid ellipses in the numerator.

| Flux (e/s) | White | Gap | Joint | Joint covered / issued / scheduled |
|---|---:|---:|---:|---:|
| 3.64 | 0.3431 | 0.3346 | 0.3250 | 31 / 31 / 36 |
| 29.12 | 0.0514 | 0.0421 | 0.0407 | 35 / 36 / 36 |

The faint schedule fails 90% even with perfect conditional coverage.
A supplied seed excludes detection and switching errors. The check
cannot calibrate a selected catalog. Shared epochs also limit independence.

[Sector 19](crossed.json) crosses the 16 sites in the selection design
with six motions, two phases and two faint fluxes. Fifteen sites supply
enough complete bins. Each profile scores 360 of 384 scheduled trials.
At the two faint fluxes together, stellar stamps yield 12 scores above
the largest unplanted local peak and zero one-pixel path hits. The same
sites set that cut. A flux-only efficiency fit has no localized successes
there. At 29.12 e/s, the 192 stellar trials give 176 exceedances, 88
robust hits, 136 raw hits and 135 switched hits. The matched profile
gives 180 switched hits. Both schedules fail 95%.

The stellar proxy uses a separate patch's brightest interior peak,
including possible blends. It integrates over individual exposure
locations before adding the binned signal to unsubtracted bin means.
The Gaussian comparison samples bin centers. Timing and profile both
change. Fixed saturation masks, a seven-pixel box, deterministic flux,
a local bank and missing mover veto limit the result. The full crossed
subtraction comparison needs a phase-calibrated stellar response, source
noise, recomputed masks and a time-matched mover catalog on this detector.
No detector-wide false-alarm rate follows. An exchangeable rank floor
1/(B+1) and the independent zero-flag upper bound 1 − 0.05^(1/B)
answer different questions.

## Independent checks and their limits

- [Orbits](arc_control.json) use catalog elements for 2007 XV50 and 2018
  PO175 with the internal solar two-body propagator. ADAM Core 0.8.0
  receives heliocentric ecliptic observer positions and equatorial
  directions. Gauss misses the withheld epoch by at most 0.000021 pixel
  at 21 arcseconds per pixel. Lambert uses exact 3D endpoints and misses
  by less than 4e-10 pixel. Endpoint sigma points agree with finite
  differences within 3.3e-6 relative Frobenius error. These are geometric
  solver checks without light time. Measured arc errors and independent
  many-body injections remain open. The separate observer replay matches
  all 190 bins with the pinned spacecraft table. A second table gave
  the same numerical report but a different input digest.
- [Ramp](ramp.json) measures the ratio of late to early spatial median
  absolute deviation on 16 CCD 4 patches. Eight polynomial modes fitted
  outside the track strip lower its median from 1.63 to 0.60. The
  injection follows background fitting. Median versus mean coadds beat
  the largest reverse score on 9 versus 8 patches. A one-patch difference
  leaves transfer to CCD 3 and source survival through fitting unresolved.
- [Season transfer](season_transfer.json) joins 719 images by time and
  band to unique reference candidates. Removing overlapping keys leaves
  559 training and 122 test images. Separate green and red means give
  weighted mean squared standardized error about 1.090 versus 1.098 for
  a common mean with diagonal GLS. The 0.1 block correlation raises the
  separate result to 1.100. A block t₃ profile gives 1.103 at 0.1.
  The keys are candidates. This photometry cannot close the CCD 4 centroid
  or chromatic test. That needs unopened positions from separate nights
  and observatories with green visits at distinct zenith and camera angles.

## Replay

Use Python 3.14.7, NumPy 2.5.4, SciPy 1.18.1 and Astropy 8.0.3.
Set D to the directory of this record and X to an input directory.
Use the signed-field-control and draw files exported from 8e4c2b153
under X/docs/evidence, with dapall_selection.csv and the MaNGA map
directories under X. Put the Sector 19 camera 1 CCD 4 ffi, binned and
stage2 directories under X/matched. Use the table whose digest appears
in [observer geometry](../survey-response/observer-geometry.json).
Place the MPC Distant.txt and Sector 20 camera 3 CCD 4 cutout under X.
Use an isolated ADAM Core installation for the orbit check.

~~~sh
export PYTHONPATH="$PWD/gororoba_quantum:$PWD:$X/docs/evidence/signed-field-control"
export GOROROBA_WORKERS=2 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
export GLIBC_TUNABLES=glibc.rtld.optional_static_tls=4096
PYTHON=${PYTHON:-python3}
"$PYTHON" "$D/field_projection.py" "$X"
"$PYTHON" "$D/sector_velocity.py" "$X/s20.fits"
"$PYTHON" "$D/crossed.py" "$X/matched"
"$PYTHON" "$D/../survey-response/observer_geometry.py" --data "$X/matched" --check "$D/../survey-response/observer-geometry.json"
PYTHONPATH="$PYTHONPATH:$ADAM_SITE" "$PYTHON" "$D/arc_control.py" "$X"
"$PYTHON" "$D/ramp.py" "$X/matched/binned"
"$PYTHON" "$D/season_transfer.py"
~~~

Input SHA-256 values follow in catalog, photometry and cutout order.

~~~text
cecdbbbe88531f14b024b433207002a1e7bf74086598a733edab428f4149271c  Distant.txt
53d10bde89d6dd38e64c1c06c37378dc2881ef466699a4463311876d1fb5dbf1  dapall_selection.csv
386460c2ce56828ef13806b8d1ccbc6f4a2eeeaa9bc3372fd8004e68fba32883  s20.fits
~~~

The seven commands took 16, 8, 100, 2, 3, 4 and 1 seconds respectively
in 2 GiB scopes with 600-second timeouts. Peak memory in KiB was
363596, 546076, 449508, 186976, 200768, 2077608 and 31376.

The crossed replay with the search implementation from aff86d69e gives
byte-identical JSON. The 33 targeted tests also pass on that combination.
The two-body control takes 22 to 28 ms after imports. Forecasting the
season serially takes 152 to 163 ms. Dispatching its six independent
fits through the process pool reproduces the same JSON within one second
at 94380 KiB peak memory.

At e79e3196e the signed-field producer maps the starting angles over a
worker pool and the search partitions finite temporal samples directly.
Both the disk and the crossed JSON records reproduce byte for byte using
these two updated modules. All 33 tests pass with the updated search.
The disk driver accepts either recorded producer digest. Use a trusted
export with the map files inside the input root.
