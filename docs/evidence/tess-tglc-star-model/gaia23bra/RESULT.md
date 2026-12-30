# Gaia23bra at native cadence

The [predicted](PREDICTIONS.md) temporal contrast passes on real Sector 64
pixels at the two times in [Harris et al.](https://arxiv.org/abs/2607.01853).
Attribution remains open. A nearby star scores almost as well, and the
ordering depends on timing and the spatial metric. This is retrospective
recovery with a simple crossing template. Both centers were published.
There is no blind detection, binary orbit inference or planet mass estimate.

## Reproduce the inputs

Use an empty input directory. The [replay](crossing.py) checks SHA256
of each file and the single uncompressed FITS member. A changed archive
product needs a separate review. The 21 by 21 request exceeded an
88000000 byte ceiling. The 13 by 13 ZIP was 39174022 bytes.
No full sector is needed.

```sh
curl -fsSL --max-filesize 78000000 'https://mast.stsci.edu/tesscut/api/v0.1/astrocut?ra=155.62945&dec=-63.26392&x=13&y=13&units=px&sector=64' -o s64.zip
curl -fsSL --max-filesize 500000 'https://gsaweb.ast.cam.ac.uk/alerts/alert/Gaia23bra/lightcurve.csv' -o alert.csv
curl -fsSL --max-filesize 600000 'https://archive.stsci.edu/missions/tess/models/prf_fitsfiles/start_s0004/cam3_ccd2/tess2019107181902-prf-3-2-row1536-col0557.fits' -o prf.fits
curl -fsSL --max-filesize 100000 -G 'https://gea.esac.esa.int/tap-server/tap/sync' \
  --data-urlencode REQUEST=doQuery --data-urlencode LANG=ADQL --data-urlencode FORMAT=csv \
  --data-urlencode 'QUERY=SELECT TOP 30 source_id,ra,dec,phot_g_mean_mag FROM gaiadr3.gaia_source WHERE 1=CONTAINS(POINT(ra,dec),CIRCLE(155.62945,-63.26392,0.006)) ORDER BY phot_g_mean_mag' -o close.csv
```

From this evidence directory run `python3 crossing.py INPUT_DIRECTORY`.
Tested with Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0 and Astropy 8.0.3.
Seven small window scores took 13.6 ms together. Kernel fitting and
template matching operate on batches. [Full output](scores.txt) orders
channels as target, bright neighbor, +x, -x, +y, -y and target conditional
on neighbor. The four offsets are three pixels from the target.

## Time and support

Camera 3 CCD 2 supplies 11356 frames, nominally 200 seconds apart.
[Sector 64 notes](https://heasarc.gsfc.nasa.gov/docs/tess/data_release_notes.html)
report absent Earth Point bits at the two mid-orbit downloads and a
missed FFI (789392). Cutout cadence numbers are zero. Require quality
zero and finite flux, then trim 0.10 day on both sides of each interval
longer than 0.003 day and at sector edges. Breaks begin at CCD BTJD
3048.115, 3054.754, 3055.080 and 3062.219. Retain 10866 frames, including
518 in each crossing window. No sector stitch or 1.5-day binning enters.

Undo TIMECORR in TDB, then project Earth's barycentric vector on the
target direction at the resulting times. The change from CCD times
ranges from -20.88 to -9.61 seconds. This neglects the spacecraft's
geocentric displacement. Treat the two published JD centers as BJD TDB
minus 2457000 for the comparison. Their printed precision alone motivates
the +/-0.005 day check. Convert [alert](https://gsaweb.ast.cam.ac.uk/alerts/alert/Gaia23bra/)
JD(TCB) to TDB, discarding null and untrusted magnitudes. Of 136 usable
epochs none lies within 1.5 days of exit. A clock conversion alone does
not establish identical photon arrival conventions. No subcadence Gaia
coincidence or shared timing fit is assumed.

## Measurement

Exclude 1.5 days either side of both centers from the reference, smooth
trend and noise estimates. Stack the 20 training images with lowest
median counts by pixel median. Outside a three-pixel radius fit the
reference, two central differences, Laplacian and a background plane
to each frame. This images the reference into each exposure. Apply the
same fitted kernel to the [interleaved response](https://spacetelescope.github.io/mast_notebooks/notebooks/TESS/interm_tess_prf_retrieve/interm_tess_prf_retrieve.html)
at grid row 1536, column 557, with linear interpolation in subpixel phase.
Use the inner 11 by 11 residuals and profile a constant for each spatial
fit. The nearest grid model and static stamp WCS approximate a changing
field. A full field interpolation and a joint fit of all 21 catalog rows remain
outside this pilot.

Profile a nonnegative gain and constant against a coarse point-lens
grid independently in each channel and in Gaia relative flux. The grid
uses BTJD 3052, 3057, 3062 and 3067, impact parameters 0.03, 0.1 and
0.3, and timescales 30, 100 and 300 days. These are smooth nuisance fits.
Blending and the sector zero point cannot be separated without additional
information. Gaia and TESS scores are never summed.

Estimate lag-one correlation on adjacent training residuals only, clipped
to +/-0.95. Whiten both data and model with the innovation dispersion,
restarting across gaps. In each +/-0.6 day window project out a constant
and slope by QR. Score the signed inner product with a unit projected
one-sided exponential. Entry decays after the center, exit rises before
it. This tests a localized residual against a smooth point lens without
a physical binary-lens fit. Post-download controls can overlap training.

## Results and falsifiers

- Entry scores 5.064, 7.542 and 8.546 select 0.20 day. At exit the
  signed score is 5.90156. Profiling a positive amplitude gives a
  conditional Gaussian log likelihood gain of 17.414. Reversing time
  gives -0.362, changing sign gives -5.902 and moving by -0.75 and
  +0.75 day gives 0.222 and 0.043. The three post-download scores
  are 0.075, 0.806 and 0.012. The largest positive axial control is
  0.746. These few controls cannot calibrate a false alarm probability.
- Target lag correlation is 0.869. Diagonal noise gives 34.57 at
  exit. Neither scale is a calibrated significance. Pair averaging
  after projection gives 5.41903 with original normalization. For
  orthogonal pair projector P the error is bounded by the product
  of the norms of (I-P)h and (I-P)y. The observed error 0.483 is
  below 10.982, too loose to certify a threshold of three. Retain
  the full score. No quantum encoding was selected.
- The Table 1 position of DR3 5252141822116891648 lies about 0.28 pixel from the brightest
  cone neighbor 5252141822134176896. The response cosine is 0.918.
  The neighbor scores 5.641. A simultaneous fit gives a conditional
  target score of 18.784 with its own noise model. Adding 12 units to
  withheld frames at target or neighbor returns 11.975 or -0.102 in
  that channel. This checks response separation under the assumed PRF.
- A follow-up comparison uses the same whitened local contrast on
  each difference pixel and the corresponding kernel-matched templates.
  Target and neighbor image cosines are only 0.144 and 0.127. The
  nominal spatial ordering passes but both fits are weak. At -0.005
  day the individual scores are 6.385 versus 6.614 and at +0.005 day
  5.942 versus 6.111. The common image metric still slightly favors
  the target. Require independent localization before attribution.

Euclid inner-bulge fields offer separate crowded-field tests. No Euclid
measurement of this event or hardware evidence enters the score.

[Common pixel likelihood](LOCAL.md) tests the bright blend with shared noise.
