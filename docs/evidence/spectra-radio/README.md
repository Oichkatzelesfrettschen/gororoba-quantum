# Radio-line record and measurement

`gororoba_quantum/spectra/radio.py` holds one radio-line spectrum on a uniform frequency axis. Rest frequency,
velocity convention (radio, optical, relativistic), rest frame (barycentric, heliocentric, lsrk, lsrd) and sky
direction are required, in an astropy `SpectralCoord`. It is separate from the optical record, which needs a
logarithmic wavelength grid.

`measure_line` takes a velocity window. The channels outside it give a degree-1 baseline, the channel noise and the
noise autocorrelation to lag 8, which widens every error. It returns integrated flux, centroid, midpoint and width of
the 50 percent crossings, each with an error, or a reason for refusal. Errors cover noise only.

[predictions.md](predictions.md) fixes the items before the data. Commit `b62529be0` holds the script that first wrote
`planted.json`. A later repair, described in the last addendum of the predictions, changes the convention swap and the
error of a masked channel at a window edge; the arm values and the frame swap are unchanged. The repair is a replay with
the answer partly known.

## Planted lines

[planted.json](planted.json), written by [planted.py](planted.py): 500 draws per arm, peak of 10 noise units,
5 km/s channels, correlated noise with true noise factor 2. Coverage is the share of draws with the truth within one
stated error. Evidence class: simulated.

| Arm | Flux | Centroid | Midpoint | Median noise factor |
| --- | --- | --- | --- | --- |
| Gaussian, correlated | 0.692 | 0.660 | 0.738 | 1.91 |
| Double horn, correlated | 0.692 | 0.660 | 0.732 | 1.91 |
| Gaussian, factor forced to 1 | 0.438 | 0.388 | 0.446 | 1 |
| Double horn, factor forced to 1 | 0.438 | 0.388 | 0.508 | 1 |
| Gaussian, white | 0.712 | 0.670 | 0.724 | 1.00 |
| Double horn, white | 0.712 | 0.670 | 0.754 | 1.00 |

Items 1a, 1b and 1c hold. The factor is bounded below by 1, so the white arm's median of 1.00 shows little by itself;
its coverage is the test. Flux and centroid are linear in the channels and both profiles share the window and the noise
rows, so their equal coverage for the two profiles is one test, not two. The double horn's midpoint scatter (4.9 km/s) exceeds its median stated error (2.7 km/s)
while coverage holds: a minority of draws err by much more than stated. A refused quantity counts as not covered. A
width refusal leaves flux and centroid measured, so that draw still enters their coverage; only its midpoint counts as
uncovered (5 double-horn correlated draws and 2 double-horn white draws). A first look with value 0 of the seed draw
and 200 draws was exploratory.

Lags stop at 8. For a 12-channel boxcar the true noise factor is 3.46, the exact correlations up to lag 8 give 3.32,
and the estimated median is 3.18, with flux coverage 0.64 (`lag_limit` in `planted.json`, descriptive, no prediction).
Noise that is correlated past 8 channels gets errors that are too small.

Width carries no prediction, and no test bounds its bias. The Gaussian median width is 141.9 km/s correlated and
137.0 km/s white, below the planted full width at half maximum of 150.7 km/s. hypothesis: the largest noisy channel
overstates the peak and so raises the half-peak level.

## Swapped declarations

| Swap | Difference | Closed form | Stated midpoint error | Verdict |
| --- | --- | --- | --- | --- |
| optical read for radio at 5000 km/s | 82.15 km/s | 82.13 km/s at measured midpoints; 82.02 km/s at planted velocity | 4.7 km/s | 2a holds at measured midpoints, misses at planted velocity |
| LSRK read for barycentric, RA 271, Dec +30 | -19.90 km/s | -20 km/s | 5.5 km/s | 2b holds |

Item 2a asks for more than 3 midpoint errors, which holds, and for agreement with v_opt v_rad / c within 0.1 km/s. The
prediction writes "about 82 km/s at v_opt = 5000 km/s" and does not say which velocities enter the form. The script
evaluates it at the two measured midpoints, where the difference is off by 0.018 km/s; this is close to the identity
between the two conventions at one frequency. At the planted velocity the form is 82.02 km/s, the difference is off by
0.13 km/s, and 2a misses. The second reading is computed after the first record. In this draw the noisy optical
midpoint is 5003.3 km/s. With the noise scaled by 1e-4 it is 4999.99 km/s, and the difference is 82.04 km/s, 0.02 km/s
from the form (`quiet_*` in `planted.json`). One midpoint error moves the closed form by 0.16 km/s, so the 0.1 km/s bound
does not separate noise from error at the planted velocity.

The first record, `planted.json` at commit `cb5361d64`, reads 81.91 km/s for this difference. Its script evaluated the flux on uniform optical velocities and
laid it on a uniform frequency axis, which moves the peak channel by -5.35 km/s
(`uniform_velocity_planting_offset_kms`). That record attributes the miss to noise, and the planting was a second cause.

The frame difference is 0.10 km/s short of 20 because a frame change scales the frequency, and the radio velocity of
the line is 1500 km/s.

## HIPASS J0249+02 (AGC 2302)

[observed.json](observed.json), written by [observed.py](observed.py). The spectrum is not kept here; the JSON gives
its URL and sha256. Evidence class: measured data.

Source statements on convention and frame:

- HIPASS [help page](https://www.parkes.atnf.csiro.au/research/multibeam/release/help.html): "The velocity scale of the
  HIPASS data plotted here is with respect to the solar barycentre (commonly, heliocentric) and in the usual optical
  (cz) convention."
- ALFALFA, Haynes et al. 2018 ([arXiv:1805.11499](https://arxiv.org/abs/1805.11499)), notes to Table 2, column 5:
  "Heliocentric velocity of the HI line source, cz in km s-1 in the observed frame", "Values adopt the optical
  convention", and "The statistical uncertainty on cz to be adopted is half the error on the width W50".
- The VizieR table of Northern HIPASS (VIII/89) was read for its columns, which name no convention. Optical and
  barycentric are inferred from the survey pages. A radio-convention value would differ by about 4 km/s, inside the
  13.2 km/s allowed.

The prediction states the ALFALFA convention and frame before the measurement. The paper itself, the source of these
quotes, is read after it.

The addendum calls the served spectrum unsmoothed. The request has `smooth=off`, and the download link the server
returns carries `hann=1`; with `smooth=on` it carries `hann=3`, so 1 is the unsmoothed width. `observed.py` was written after the file header, its first channels and its last three were
printed; the channel range and the window were fixed before the download.

| Quantity | Measured | Northern HIPASS (same survey data) | ALFALFA (Arecibo, independent) |
| --- | --- | --- | --- |
| Midpoint velocity, km/s | 1102.27 +/- 0.24 | 1104.7, difference -2.43, allowed 13.21 | 1104, difference -1.73, allowed 2.06 |
| Flux, Jy km/s | 45.05 +/- 0.62 | 55.6 | 50.86 |
| Width at 50 percent, km/s | 56.8 +/- 0.6 | 58.6 | 52 |

Prediction 3 holds for both velocities. The ALFALFA one holds by 0.33 km/s. The stated 0.24 km/s is the noise part
only: the channels are 13.2 km/s wide, and the error of fitting straight flanks to them is not measured. The HIPASS
comparison checks the code, not the sky. Flux and width carried no prediction; the served pixel lies off the source,
which lowers the flux by an amount not measured here.

## Terms and sources

The server asks users to acknowledge the ATNF: "The Parkes telescope is part of the Australia Telescope which is funded
by the Commonwealth of Australia for operation as a National Facility managed by CSIRO", and to cite Barnes et al.
2001, MNRAS 322, 486. Catalogs: Wong et al. 2006, MNRAS 371, 1855 (VizieR VIII/89) and Haynes et al. 2018, ApJ 861, 49
(ALFALFA alpha.100).
