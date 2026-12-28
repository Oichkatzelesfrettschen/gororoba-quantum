# HAT-P-32 b across two instruments

Thirteen separate TESS visits recover the event seen on Cecilia. The first
qualifying transit has a model depth of 2.609% and a center 1.04 seconds
early against the reference clock. The full set spans 2.572% to 2.646%.
The Cecilia fit gives 2.368%. Those depths include the stellar intensity
profile. The [window contrast](README.md) measures a different average.
The independent visits test recurrence. They share one TESS pipeline and
cannot validate Cecilia's gain or absolute clock.

## Inputs and replay

Use the [sample archive and environment](README.md#replay-and-audit).
The [MAST product](https://mast.stsci.edu/api/v0.1/Download/file?uri=mast:TESS/product/tess2022302161335-s0058-0000000292152376-0247-s_lc.fits)
is TIC 292152376, sector 58. Save it as sector.fits. The
[image directory](https://waps.cfa.harvard.edu/microobservatory/MOImageDirectory/ImageDirectory.php)
lists the December 2026 Cecilia darks. Each filename in
[darks.sha256](darks.sha256) follows the base URL
`https://mo-www.cfa.harvard.edu/ImageDirectory/`. Save the original FITS
files under darks. The directory rotates. The retained hashes and
[dark measurements](darks.json) identify the input after expiration.
The [timing replay](timing.py) binds the byte digests of the original
frame record and TESS product and checks the archive against that record.

```sh
export PYTHON=${PYTHON:-python3} PYTHONPATH=gororoba_quantum
export GLIBC_TUNABLES=glibc.rtld.optional_static_tls=4096
export GOROROBA_WORKERS=2 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
d=docs/evidence/microobservatory
"$PYTHON" -B -W error -m unittest discover -s tests -p 'test_microobservatory*.py'
"$PYTHON" -B -W error "$d/darks.py" darks
"$PYTHON" -B -W error "$d/timing.py" sample.zip sector.fits
```

The [per-visit record](timing.json) gives all solutions, including the
sensitivity runs. Compare cycles, dates, counts and labels exactly.
Allow differences of 0.1 second in centers and 0.00001 in radius ratios
across numerical libraries. A larger discrepancy requires a replay audit.

## Detector evidence

A raw pixel records offset B, exposure t times dark rate D and sensitivity
g times incident source plus sky. For the same exposure and temperature,
the median opaque frame M estimates B + tD. Each illuminated flat minus M,
divided by its own spatial median, measures relative sensitivity. The
[calibration routine](../../../gororoba_quantum/tess/ccd_response.py)
normalizes their pixelwise median G to unit median and returns (raw − M)/G.
Its caller supplies an unsaturated region on the same pixel grid, a camera
key including configuration and epoch, filter, seconds and kelvin. Darks
use Opaque. A second bias subtraction would remove B twice. Three frames
per stack support a median against a single outlier. An injection checks
recovery, clipping and mismatched temperatures. The procedure assumes
linearity and adequate illumination. Those are separate experimental tests.

The [20 darks](darks.py) cover December 18–27 UTC, Main, Opaque, 60 seconds,
261–274 K. Zero pixels reach 4095. The five same-temperature pairs give
0.995–1.212 counts for SD(D1 − D2)/√2. The divisor follows from adding
two equal independent variances. Shared noise cancels, so the statistic
measures repeatability. It includes dark noise and any changing structure.
Only December 19 and 20 have a second complete pair at the same temperature,
270 K. A two-image average from the other date tests the pattern separately
from the three-frame production minimum.

| Held-out date | Spatial SD before | Other date subtracted | Same map mirrored horizontally |
|---|---|---|---|
| Dec 19 | 7.39, 7.47 | 1.78, 1.75 | 8.32, 8.39 |
| Dec 20 | 7.86, 7.65 | 1.83, 1.70 | 8.45, 8.26 |

The reciprocal tests reuse four frames. The mirrored map preserves its
histogram and breaks pixel identity. A spatially constant subtraction
preserves the starting SD. The improvement therefore requires registration.
The 2026 header gives 5.000 arcseconds per pixel and the 2017 header gives
5.210. The nine-year interval and uncertain configuration preclude transfer.

The 142 science frames supply a narrower 2017 test. Split by time-order
parity, subtract each frame's median on the union of stellar stamps, mask
all three stamps in the training frame, learn the median additive residual
per pixel and apply it to the opposite parity at fixed centroids. Every
pixel has at least 60 training samples. Sky median absolute deviation stays
at one count in both folds. The fitted depth changes by −0.0235 percentage
points and the center by +15.5 seconds. Neighboring frames share sky
conditions. The test leaves multiplicative response, unmasked stars and
nonlinearity open. Matched flats, darks, shutter tests and a linearity
sequence remain necessary for calibrated 2017 photometry.

## Clock, selection and model

The [NASA Exoplanet Archive](https://exoplanetarchive.ipac.caltech.edu/cgi-bin/DisplayOverview/nph-DisplayOverview?objname=HAT-P-32&type=PLANET_HOST)
lists the Kokori et al. 2023 ephemeris T(E) = 2456265.154123 + 2.150008197 E
in barycentric Julian days on the TDB scale. The Hartman et al. 2011
circular solution supplies a/R★ = 6.05, inclination 88.9 degrees and
R★ = 1.219 ± 0.016 solar radii. The measurements use the target coordinates
31.0427614 and +46.6878512 degrees. The FITS pointing center differs.
Cecilia's start plus 30 seconds uses the explicit local offset. The
header site gives latitude 31.68 and east longitude −110.88 degrees.
An assumed zero elevation costs at most 10 microseconds for a 3 km height
error. Astropy converts UTC to TDB and adds the projected light time.
The full correction spans 380.904–382.375 seconds. DATE-END minus DATE-OBS
rounds to 62.0 seconds to one decimal on every frame. Averaging those
timestamps would move the midpoint about one second. The shutter remains
unverified. A start versus midpoint error contributes 30 seconds.

TESS TIME plus BJDREFI and BJDREFF already gives BJD TDB at mid-cadence.
A second correction would count light travel twice. Keep finite positive
PDCSAP flux and error with QUALITY zero within 3.5 hours of prediction.
Each side beyond two hours needs ten points. The central hour on each
side together needs 45. Each band within 0.2 hours of ±1.4 hours needs
ten. Cycle 1682 fails coverage. Cycles 1683–1695 qualify. Cycle 1689
has 186 points, the others 210. Predictions before the fit specify the
first qualifying event, 1–3% depth and a midpoint within 15 minutes.
The first event satisfies both. Ingress band widths implement the
coverage requirement. The ephemeris helps select events, so the test
measures recovery at a known period. It supplies no blind-search false
alarm probability.

The [model](../../../gororoba_quantum/tess/transit_profile.py) uses circular
phase φ = 2π(t − T)/P and separation z² = b² + [(a/R★)² − b²] sin²φ,
with b = (a/R★) cos i. The planet covers a fraction of each ring set by
the cosine rule for radii r, z and k = Rp/R★. The blocked light integrates
the covered angle times r I(r) dr. The intensity
I = 1 − u(1 − μ) − v(1 − μ)² uses μ = √(1 − r²).
Disk integration gives π(1 − u/3 − v/6). Full rings integrate analytically.
Partial rings use 32 Gauss nodes. Five equal midpoint samples average
each 60 or 120 second exposure window. TESS sampling approximates a
uniform duty cycle. A contaminant fraction f multiplies the loss by 1 − f.
First and last contact solve z = 1 + k. The duration follows from the
positive arcsine root times P/π.

Each visit fits center, k and a multiplicative linear baseline with equal
Cecilia weights or inverse TESS flux variance. The assumed limb coefficients
(0.4, 0.2) and f = 0 define the primary solution. They serve as reference
values across bands. Alternate fits vary one assumption at a time. The
cluster_se arrays follow center in hours, k, baseline coefficients in
ascending powers of scaled time and optional a/R★. For each 10, 20 or
40 minute block sum the columns of the Jacobian pseudoinverse times their
standardized residuals. The quadrature sum across B blocks times √(B/(B−1))
gives a local standard error. Long correlations and misspecified baselines
can evade every block size.

## Timing and physical limits

Cecilia cycle 857 gives 2458107.71186 BJD TDB with a 20-minute-block
standard error of 3.43 minutes. Individual comparisons move the center
from 2458107.71081 to 2458107.71353. A quadratic baseline raises depth
to 3.017% and moves the center by 12 seconds. The fitted depth therefore
depends more strongly on baseline curvature than the center does.

Centering the 13 TESS cycle numbers at their mean 1689 makes the constant
and slope columns orthogonal. The unweighted fit gives epoch
2459896.517701 BJD TDB and period 2.14999351 days. Equal independent
visit errors give formal standard errors of 8.18 and 2.19 seconds
respectively. Deleting one visit multiplies its residual by 1/(1 − h),
where leverage h = 1/13 + (E − 1689)²/Σ(E − 1689)². The largest absolute
deleted residual is 60.03 seconds rounded upward. The 832-cycle baseline
to Cecilia gives 2.15000702 days. A one-minute offset at one end moves
that period by 60/832 = 0.072 seconds. The long baseline improves leverage
while retaining the ground clock error. Neither fit establishes a period
change or supports submission as a calibrated ephemeris.

| TESS assumption | Mean k | Visit SD of k | Mean a/R★ | Rp in Jupiter radii | Circular stellar density in kg/m³ |
|---|---|---|---|---|---|
| Fixed geometry | 0.14771 | 0.00057 | 6.05 fixed | 1.752 | 906 imposed |
| Fitted scale | 0.14761 | 0.00056 | 5.999 | 1.751 | 883 |
| Fitted scale, b = 0.35 | 0.14962 | 0.00056 | 5.670 | 1.775 | 746 |
| Fixed geometry, limb (0.2, 0.15) | 0.15154 | 0.00056 | 6.05 fixed | 1.798 | 906 imposed |

Rp = k R★ uses nominal solar and equatorial Jupiter radii. The external
stellar radius alone contributes about 0.023 Jupiter radii. The limb
change moves k by 6.7 times its primary visit scatter. Kepler's circular
law and spherical volume give ρ★ = 3π(a/R★)³/(G P²) for negligible planet
mass. The density evaluates at the mean scale. A change in impact parameter
moves density by 16% despite small visit scatter. Independent stellar
constraints, passband-specific limb profiles, blend estimates and an
eccentricity constraint carry more information here than more digits in
the mean. Photometry alone leaves the planet mass unidentified.

## Independent numerical checks

A Skyfield 1.55 check uses the DE421 file from skyfield-data 7.0.0,
the same WGS84 position and all 142 UTC midpoints. Project the barycentric
observer vector in kilometers on the ICRS target unit vector and divide
by 299792.458 km/s. Subtract that delay from (Astropy BJD − Skyfield TDB)
in seconds. Residuals span −43.43 to +21.49 microseconds. Single-float
Julian dates here have spacing near 40 microseconds. The agreement tests
software and ephemerides with shared inputs. It leaves shutter delay and
coordinate accuracy outside its scope.

An independent batman-package 2.5.3 run uses Python 3.13.18 and NumPy 2.5.5.
For 4001 equally spaced times from −2 to +2 hours it evaluates the five
subtimes at offsets −48, −24, 0, 24 and 48 seconds with k = 0.15, b = 0.12,
a/R★ = 6.05, the reference period, zero eccentricity and the primary limb
coefficients. Averaging the five fluxes gives a maximum absolute difference
of 0.00458 parts per million from the ring integration. The shared exposure
rule limits the comparison to the occultation law. The
[regression tests](../../../tests/test_microobservatory_transit.py)
also check uniform disks, contact, dilution, a known clock shift, a flat
series, an injected event and deletion of a visit.
