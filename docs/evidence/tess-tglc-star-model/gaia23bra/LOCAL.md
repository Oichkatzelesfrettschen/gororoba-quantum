# Can Sector 64 distinguish the two positions?

**No unique assignment.** All 21 configurations fail the
[frozen follow-up rule](LOCAL-PREDICTIONS.md). The earlier
[temporal test](RESULT.md) used separate channel noise scales.
Here each hypothesis sees the same pixels, covariance and nuisance
space. The known exit remains withheld from noise training but was
examined in the earlier analysis. These are retrospective sensitivity
tests on one event. They do not calibrate a false alarm probability.

## Reproduce

Use the original four inputs and software versions in RESULT.md.
Set root to the input directory and add the following small files.

```sh
cd "$root"
curl -fsSL --max-time 15 --max-filesize 100000 -G 'https://gea.esac.esa.int/tap-server/tap/sync' --data-urlencode REQUEST=doQuery --data-urlencode LANG=ADQL --data-urlencode FORMAT=csv --data-urlencode 'QUERY=SELECT TOP 30 source_id,ra,dec,pmra,pmdec,pmra_error,pmdec_error,ra_error,dec_error,phot_g_mean_mag FROM gaiadr3.gaia_source WHERE 1=CONTAINS(POINT(ra,dec),CIRCLE(155.62945,-63.26392,0.006)) ORDER BY phot_g_mean_mag' -o motion.csv
for p in 1025-col0557 1025-col1069 1536-col1069; do
curl -fsSL --max-time 12 --max-filesize 600000 "https://archive.stsci.edu/missions/tess/models/prf_fitsfiles/start_s0004/cam3_ccd2/tess2019107181902-prf-3-2-row$p.fits" -o "$p.fits"
done
```

From this evidence directory run `python3 localize.py "$root"` with
an absolute input directory. [Source](localize.py) pins the additional
files. [Output](local-scores.txt) reports target before neighbor.
Two time shifts took 8.4 ms together and twelve position perturbations
took 56.3 ms together in a traced CPython 3.12.16 run.

## Common metric

Advance DR3 coordinates by 7.31 years in the tangent plane, leaving
two missing motions fixed. The target and bright neighbor move 0.0013
and 0.0017 pixel. Position and motion errors added in quadrature without
catalog covariances give rough radial errors of 0.000128 and 0.000009
pixel. These omit parallax and stamp registration. Use the cutout WCS,
interpolate four PRF nodes bilinearly at the target and sample each
source's own subpixel phase. Perturb either position or both by 0.05
pixel on each axis as a stress test, not a probability interval.

Fit the original exterior reference kernel and background plane on
every frame. Apply the same subtraction operator to each source
template to include lost wings. Outside both +/-1.5 day exclusions,
pool adjacent pixel residuals for one AR coefficient (hits the 0.95
cap). Shrink innovation covariance 20 percent toward its diagonal.
Freeze this separable model across sources and perturbations. Whiten
in time and space and project out a constant and slope per pixel.
Use the 0.20 day exit shape within +/-0.6 day. This local affine
background replaces the earlier channel-specific smooth fits.
Model errors in the kernel and noise are not marginalized.

For the two projected columns A and data y, the joint least squares
estimate is (A' A)^-1 A' y. The unscaled Gram determinant is 0.00005381.
Unit columns have correlation 0.91844, determinant 1-r² = 0.15647,
singular values sqrt(1 +/- r) = 1.3851 and 0.2856 and variance inflation
6.391. The signed amplitudes in template flux units are 28.02 and
-16.13 with formal errors 18.35 and 18.78, covariance -316.53.
The contrast is 1.214 formal errors. A negative coefficient in this
unconstrained fit need not represent physical dimming. Under the fixed
Gaussian model the 95 percent joint ellipse uses squared distance
5.991 in the Gram metric. It includes zero (4.219). These are conditional
uncertainties, without a coverage claim for the sky data.

## Falsifiers

- Single-position scores are 1.866 and 1.374. Projecting out the
  neighbor gives 1.527 for the target. At -0.005 and +0.005 day it
  gives -0.232 and -0.182 and the neighbor wins the single-source
  comparison. Position shifts give 1.432 to 1.613. The nearest PRF
  node, static coordinates, 80-frame reference and kernel without the
  Laplacian all fail. Four axial controls are included in every row.
- Project out the next two brightest catalog stars with the same
  temporal shape and the target score is 1.598. Including all 19
  other stars yields 0.214. The 21-column condition number is 10517.
  This full signed fit cannot resolve individual fluxes reliably.
- The algebraic injections check the exact design. Separately add
  fixed PRFs before kernel subtraction at the same exposure times
  and difference against the unaltered fit. Pure 12-unit injections
  recover 11.83 and 12.08 in the correct channels. The displaced
  injection prefers the displaced template. Equal 6-unit injections
  yield 5.84 and 6.10. Single-template ranking wrongly picks the
  neighbor for that mixture. The joint increments differ by less
  than the 1.2-unit tolerance. Paired subtraction cancels actual
  noise, so recovery validates transfer only.

## What compression preserves

For a fixed whitened and nuisance-projected design A = QR with
orthonormal Q, the Gaussian log likelihood relative to zero is
(Rb)'(Q'y) - ||Rb||²/2 at amplitudes b. The discarded component has
norm 254.285 but contributes the same constant at every b. Two
coordinates (-1.8660, -0.8587 with this QR convention) reproduce the
tested gains to 9e-16. A different timing, position, nuisance space
or covariance needs a new basis or a verified spanning union.

For the unit target template after projecting out the neighbor,
adjacent temporal pair means per pixel change 1.527 to 0.877.
The omitted product is 0.650 and its norm bound is 159.68. Both
scores miss three. With retained template squared norm k, a synthetic
copy scaled by 6/(1+k) scores 4.000 before and 2.000 after projection
at fixed normalization. The decision flips. Keep the classical data
and stop before encoding. Independent higher-resolution localization
or a separately validated crowded-field response would be needed.
