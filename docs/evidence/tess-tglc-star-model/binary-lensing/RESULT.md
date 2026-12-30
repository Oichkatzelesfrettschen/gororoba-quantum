# What a self-lensing pulse can hide

Run [replay.py](replay.py) with Python 3.12 or later. Pass the optional
[Sector 39 light curve](https://mast.stsci.edu/api/v0.1/Download/file?uri=mast:HLSP/tess-spoc/s0039/target/0000/0003/8204/4802/hlsp_tess-spoc_tess_phot_0000000382044802-s0039_tess_v1_lc.fits)
as the sole argument. [Predictions](PREDICTIONS.md) precede the replay.
The offline calculation and the one-file coverage check passed.
The serial replay including that file took 3.41 ms per iteration at best
on CPython 3.12.16 (three sets of ten in process).

## Joint-fit scale check

Inputs are selected medians and radius endpoints from Kawahara et al.,
[Table 1](https://arxiv.org/html/2612.16695v1) ([CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)).
The paper credits an earlier identification of SLB5 to Aryg. Both systems
are known. The following approximations reuse the fit and cannot establish
an independent mass or test general relativity.

| System | TIC | Gaia DR4 | Period (d) | Uniform / fitted peak (ppm) | Computed / fitted K1 (km/s) | Dark reflex (mas) |
|---|---|---|---:|---:|---:|---:|
| SLB5 | 272090787 | 5213080743808714112 | 79.603105 | 977.27 / 1030 (+74, -73) | 22.021 / 22.029 | 1.312 |
| SLB6 | 382044802 | 4763604543604790272 | 21.705295 | 276.77 / 302 (+/-18) | 43.916 / 43.932 | 0.379 |

Kepler's law gives relative axes 0.43332 and 0.20473 au. With mass ratio
q, primary axis a1 = a q/(1+q), K1 = 2 pi a1 sin(i)/(P sqrt(1-e^2)).
Multiply a1 in au by parallax in mas for a dark secondary. With flux ratio
f the photocenter instead scales as a |q/(1+q) - f/(1+f)|. Equal light
cancels equal mass motion on the sky, while component velocities persist.
A blended spectrum can hide those velocities.

At central foreground conjunction take separation a, RE^2 = 4 G M2 a/c^2.
The uniform small-lens net contrast is D (2 eta RE^2 - R2^2)/R1^2,
with target fraction D. Eta = 1 gives lensing, 0 occultation alone and
-1 a sign mutation. The last two cannot brighten the star here.
The SLB6 approximation falls below the fitted 16th percentile. The
15 percent scale check omits limb darkening, impact parameter, exposure
integration, exact conjunction separation and correlated fit errors.

At fixed joint masses, profile the absolute peak residual by allowing
each radius its marginal 16th to 84th percentile range and D in [0.8,1].
Inverting at the two monotone corners gives zero residual throughout
eta = 0.907 to 1.441 and 0.961 to 1.503 respectively. These illustrative
boxes ignore covariance and the cooling relation used for R2. They are
neither credible intervals nor mass measurements. An independent test
would fit RV and astrometry without pulse information and propagate
their uncertainties along with radii, flux ratios and orbital geometry.

## Cancellation and complementary measurements

For eta = 1 the zero occurs at acrit = c^2 R2^2/(8 G M2). The predicted
solar-twin example gives 0.065731 au and 4.86623 days. At half, one and
twice that separation the contrasts are -72, 0 and +144 ppm. A constant
dilution preserves exact zero. Ingress, a finite lens and limb structure
can change the waveform. RV, astrometry and secondary eclipse can carry
information even at cancellation.

For independent blocks whiten the Jacobian J and nuisance columns N by
the same inverse covariance square root. Sum J' (I - N N+) J over blocks
with separate nuisances, where + denotes pseudoinverse. Stack shared
nuisances first and project once. In the fixed-geometry toy experiment
normalized deflection and mass derivatives both equal the pulse vector s
after projecting pixel constants. Rank is one. Add an independent unit
mass row (0,1) and the determinant becomes s's > 0. Free dilution at
nonzero amplitude projects out s and leaves rank one. Real dynamics
also depend on inclination and stellar mass. The pulse is a signal
hypothesis. Nonnegative matched cosines for pulse, dip, asymmetric
flare, phase shift and other pixel are 1, 0, 0.661, 0 and 0 in these
five synthetic fixtures. No false alarm rate follows.

## Archive boundary

[MAST](https://archive.stsci.edu/hlsp/tess-spoc/searchbytic) returned
55 TESS-SPOC observations for the two target names. Observation 66047816
has a 432000-byte LC. The digest in the replay pins its fixed layout.
Of 4024 rows, 3864 have finite time and PDCSAP flux and zero quality
flags, spanning 27.931 days. Sector 39 was chosen for the paper's
reported large centroid offset. No pixel attribution or pulse fit was
attempted. A phase fixed outside this sector and matched pixel controls
are still needed.

A two-ID synchronous query for has_epoch_astrometry in gaiadr4.all_source_flags
returned HTTP 503 (queue full) and timed out on retry. No epoch velocities
or positions entered the calculation. [Gaia DataLink](https://gea.esac.esa.int/archive/documentation/GDR4/Gaia_archive/chap_datamodel/sec_dm_astrometry/ssec_dm_epoch_astrometry.html)
groups CCDs by source and transit. Model within-transit covariance
(the paper uses 681 CCD measurements in 77 transits for SLB6).
Do not combine a fitted orbit and its source epochs as independent data.

## Other observables

[Kepler](https://doi.org/10.3847/1538-3881/aaaaaf) and
[KIC 12254688](https://arxiv.org/abs/2401.01477) supply precedents.
[KOI-3278](https://arxiv.org/abs/1904.11063) compares lens and RV masses.
[Gaia23bra](https://arxiv.org/abs/2607.01853) involves a separate background
source and binary-lens caustics. [Transit timing variations](https://arxiv.org/abs/2606.17218)
can probe even nontransiting perturbers. A line-of-sight acceleration
produces Rømer timing curvature d²(O-C)/dt² = az/c to first order for
positive receding velocity. Intrinsic period drift can mimic it. Compare
the RV slope and common versus differential primary and secondary timing.
Beaming traces velocity, ellipsoidal modulation traces tides, and proper
motion anomalies probe sky acceleration. Asteroseismic density plus an
independent radius constrains mass and compactness. Light deflection
probes spacetime geometry. None of these TESS checks detects gravitational waves.

See the separate [V541 Cyg timing check](TIMING.md) for a historical forecast.
