# HAT-P-32 b across two instruments

Thirteen separate TESS visits recover the event seen on Cecilia. The first
qualifying transit has a model depth of 2.609% and a center 1.04 seconds
early against the reference clock. Its 20-minute-block standard error is
23.45 seconds. The offset falls inside that uncertainty. The full set spans 2.572% to 2.646%.
The Cecilia fit gives 2.368%. Those depths include the stellar intensity
profile. The [window contrast](README.md) measures a different average.
The independent visits test recurrence. They share one TESS pipeline and
cannot validate Cecilia's gain or absolute clock.

## Identification and prior observations

HAT-P-32 b is a known hot Jupiter in the Milky Way, in the direction of
[Andromeda](https://exo.mast.stsci.edu/exomast_planet.html?planet=HAT-P-32b).
The [NASA Exoplanet Archive](https://exoplanetarchive.ipac.caltech.edu/overview/HAT-P-32)
places its host at 02h 04m 10.26s, +46° 41′ 16.26″, about 289 pc
(943 light-years) away. Lowercase b denotes the planet. Uppercase B
denotes the companion star.

[Hartman et al. (2011)](https://arxiv.org/abs/1106.1212) report the
discovery and a period of 2.150008 days. [Fowler et al., page 4](https://arxiv.org/pdf/2007.13381#page=4)
include December 20, 2017 among 43 MicroObservatory transits. Their
epoch 1042 and cycle 857 here identify the same event with different
cycle origins. Both centers use BJD TDB. Subtracting their printed
2458107.7118 from 2458107.7118586265 and multiplying by 86,400 gives
about +5 seconds. Their last printed decimal spans 8.64 seconds and
their quoted uncertainty of 0.0014 days equals 121 seconds. This
agreement identifies the event. It cannot establish five-second clock
accuracy or independent observations of that night. The TESS visits
test recurrence at a known period. They add evidence about model
sensitivity and timing precision without establishing a new planet.

### A pulsating star in the same field

[Fowler et al., page 8](https://arxiv.org/pdf/2007.13381#page=8)
identify a variable at J020549.64+470040.9. Its great-circle distance
from the target is 25.80 arcminutes. The angular separation alone
tests whether either comparison could be that star, even when the
camera rotation is unknown. Across all 142 frames the target-to-A
range is 9.703–9.714 arcminutes and target-to-B is 8.050–8.064.
Even increasing the header scale by 20% as a stress test leaves
the maximum below 11.66 arcminutes. The farthest target-reference pair
would need at least 13.83 arcseconds per pixel to match the variable.
This excludes that identification given the target assignment and
an approximately uniform 5.21 arcsecond scale. The geometry leaves
other sources of variability open.

Run from the repository root in the replay environment.

```sh
"$PYTHON" -B -W error - <<'PY'
import json
from pathlib import Path
import numpy as np
from astropy.coordinates import SkyCoord

record = json.loads(Path("docs/evidence/microobservatory/cecilia.json").read_text())
xy = np.array([frame["xy"] for frame in record["frames"]])
assert xy.shape == (142, 3, 2)
pixels = np.linalg.norm(xy[:, 1:] - xy[:, :1], axis=2)
distance = pixels * record["metadata"][5] / 60
target = SkyCoord(31.0427614, 46.6878512, unit="deg")
sep = target.separation(SkyCoord("02h05m49.64s +47d00m40.9s")).arcmin
print(sep, distance.min(axis=0), distance.max(axis=0), 60 * sep / pixels.max())
assert 1.2 * distance.max() < sep
PY
```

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
at one count in both folds. Under this additive correction alone, depth changes by −0.0235 percentage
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

Weighting by inverse squared 20-minute-block timing errors moves the
sector period by +0.94 seconds to 2.15000439 days. The weighted mean
cycle is 1688.92657. The weighted residual sum of squares divided by
11 degrees of freedom sets the variance scale. Dividing by the weighted
sum of squared cycle deviations and taking a square root gives 2.33 seconds
of formal period error. Uncertainty in the estimated weights remains
outside that calculation. The difference between fits stays below one
equal-weight standard error.

For the long baseline, adding the independent endpoint variances and
dividing their square root by 832 gives 0.248 seconds of conditional
period error. A 30-second ground-clock shift separately moves the
period by 0.036 seconds. This sensitivity test supplies no upper bound
on the actual shutter error. The 0.102-second difference from the
reference period lies inside the conditional uncertainty.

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

### Optional cross-check environment

Use a disposable copy at the repository root with the replay environment
and Python 3.14.10. The second interpreter uses 3.13.18 for the binary
batman wheel. The trial writes benchmark.npy. The measured standard output
follows the replay commands. The numerical assertions tolerate different
floating-point libraries.

```sh
set -eu
uv pip install --target cross --only-binary :all: --no-deps \
  skyfield==1.55 skyfield-data==7.0.0 jplephem==2.24 sgp4==2.27
uv venv --python 3.13.18 comparison
uv pip install --python comparison/bin/python --only-binary :all: \
  batman-package==2.5.3 numpy==2.5.5 setuptools==80.10.2
export PYTHONPATH=cross:$PYTHONPATH
"$PYTHON" -B -W error - <<'PY'
import hashlib
import json
from pathlib import Path
import numpy as np
from skyfield.api import load, load_file, wgs84
from tess.microobservatory import utc
from tess.transit_profile import barycentric, profile

kernel = Path("cross/skyfield_data/data/de421.bsp")
raw = Path("docs/evidence/microobservatory/cecilia.json").read_bytes()
assert hashlib.sha256(raw).hexdigest() == "5a41699605f2fb21a5545ffa43da9a990fe466bb50ccd42fa670aa56ae8149eb"
assert hashlib.sha256(kernel.read_bytes()).hexdigest() == "a20a7139da04cbc462454634918e9a9ca69127044e2cc9d4f9c16e238d2deedc"
stamps = [utc(row["mid_utc"]) for row in json.loads(raw)["frames"]]
ra, dec = np.deg2rad([31.0427614, 46.6878512])
n = np.array([np.cos(ra)*np.cos(dec), np.sin(ra)*np.cos(dec), np.sin(dec)])
de421 = load_file(str(kernel))
obs = de421["earth"] + wgs84.latlon(31.68, -110.88)
t = load.timescale(builtin=True).from_datetimes(stamps)
a = barycentric(stamps, 31.0427614, 46.6878512, -110.88, 31.68, 0)
d = (a-t.tdb)*86400 - n @ obs.at(t).position.km/299792.458
de421.close()
print("seconds", d.min(), d.max())
assert np.max(abs(d)) < .01
h = np.linspace(-2, 2, 4001)
np.save("benchmark.npy", profile(h, .15, 6.05, .12, 2.150008197, 120, (.4, .2)))
PY
sha256sum benchmark.npy
PYTHONPATH= comparison/bin/python -B -W error - <<'PY'
import numpy as np
import batman
p = batman.TransitParams()
p.t0, p.per, p.rp, p.a = 0., 2.150008197, .15, 6.05
p.inc = np.rad2deg(np.arccos(.12/p.a))
p.ecc, p.w, p.u, p.limb_dark = 0., 90., [.4, .2], "quadratic"
h = np.linspace(-2, 2, 4001)
t = (h[:, None]/24 + np.arange(-2, 3)*24/86400).ravel()
y = batman.TransitModel(p, t).light_curve(p).reshape(-1, 5).mean(1)
delta = np.max(abs(y-np.load("benchmark.npy")))
print("ppm", delta*1e6)
assert delta < 5e-6
PY
```

```text
seconds -4.3429431798358564e-05 2.148021530956612e-05
c6c6d74e46a9befc9017d64377b55a041eccd2057353121911ae918c0800b86e  benchmark.npy
ppm 0.0045793228098389704
```
