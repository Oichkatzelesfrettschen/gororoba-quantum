# Prediction: signed field control (record before the decisive run)

Status: prediction, written before any run of signed_field.py on the synthetic set or the real maps.
Class: proposed. Evidence class of every number below is the measured class the run will report.

## Inputs

- Seeds: the ANU QRNG draw docs/evidence/anu_qrng/draw-2026-12-27T230831Z.json (source aqn, 1024 uint16 values).
  Disk k takes value index k, k = 0 to 99. Each value is used once. The code reads the draw file; it holds no seed literal.
- Synthetic set: 100 disks, inclination uniform 30 to 70 degrees, position angle uniform 0 to 360 degrees,
  turnover radius 3 to 8 arcsec, beam FWHM 0.5 to 2 turnover radii, 30 percent of pixels masked at random,
  correlated noise (white noise convolved with a Gaussian of one beam sigma, rescaled to 5 km/s rms).
- Convention: velocity positive away from the observer; position angle from north through east to the receding side;
  the sky offsets come from astropy.wcs with CDELT1 negative (east to the left, columns increase to the west).
- Fit: scipy.optimize.least_squares, tanh rotation curve, multi-start over 8 position angles, center fixed at the
  reference pixel of the map.

## Controls

- Unmutated synthetic disks (the baseline of acceptance A and C).
- Mutation 1: velocity reflected about the systemic velocity (v to 2 vsys minus v).
- Mutation 2: image columns mirrored in the data array, header unchanged.
- Mutation 3: mutations 1 and 2 applied together.

## Predictions

Acceptance numbers are those of the brief (signed.md). Derivation note for mutation 3:
under the stated convention, mutation 1 turns the position angle by 180 degrees (PA to PA + 180),
mutation 2 reflects it (PA to minus PA), and the combination gives PA to 180 minus PA. The brief's
expectation for mutation 3 is "leave it" (PA unchanged); the derivation gives 180 minus PA, which differs from PA
except at PA = 90 or 270. This record predicts the derivation and keeps the brief's wording as a recorded
disagreement for the owner to settle.

- A: receding side correct (position angle within 90 degrees of truth) on at least 99 of 100 unmutated disks;
  median absolute position-angle error at most 5 degrees.
- B: mutation 1 gives PA + 180 (within 5 degrees) on at least 95 of 100; mutation 2 gives minus PA on at least 95 of 100;
  mutation 3 gives 180 minus PA on at least 95 of 100 (brief wording "unchanged" predicted to fail on this count).
- C: the central 68 percent interval (fit error, one sigma) covers the true position angle on 55 to 80 of 100 disks.
  Predicted: the interval undercovers because correlated noise is not in the covariance; the factor by which
  the errors are too small is reported as the 68th percentile of |z| divided by 1.

- D: real galaxies: stellar and gas fits give the same receding side (position angles within 30 degrees),
  for two or three MaNGA DR17 MAPS-HYB10-MILESHC-MASTARSSP galaxies with inclination 35 to 65 degrees.
  Predicted: not run unless the files pass the download limit (500 MB total) and an inclination source is identified.

## What counts against the prediction

- A fails if fewer than 99 of 100 unmutated disks give the correct receding side, or median PA error exceeds 5 degrees.
- B fails for a mutation with fewer than 95 of 100 matches to its derived change; a mutation 3 result of 180 minus PA
  supports the derivation and counts against the brief wording.
- C is outside 55 to 80 of 100 coverage; a coverage at or inside the band with the correlated noise still present
  would mean the noise does not inflate the errors at this beam size, which weakens the undercoverage prediction.
- D fails for a galaxy pair whose receding sides differ by more than 30 degrees.

No parameter is tuned on the held-out disks (indices 100 to 199 of the draw are reserved for a check after the
decision). A failure is reported as a failure.


## Addendum before the real-map run (recorded before any real map is fitted)

Supersedes the step-D line above for the real run; the original text stays as recorded.

- Data: MaNGA DR17 MAPS files already held read-only under gororoba-open/data/external/manga (maps_cache and
  maps_cache_b to _e). No download. The local files are SPX-MILESHC-MASTARSSP, not the HYB10 files the brief names;
  no HYB10 file is held locally, so the run uses SPX.
- Galaxies: the 40 fixed in real_galaxies.json (committed before this addendum's run), inclination from acos(nsa_elpetro_ba).
- Fields: stellar line-of-sight velocity (STELLAR_VEL) and the H-alpha gas velocity (EMLINE_GVEL channel C24, Ha-6564).
  Masks: nonzero mask flags or nonpositive inverse variance are excluded; errors are 1 over the root of the inverse variance.
- Beam: a Gaussian FWHM of 2.5 arcsec, assumed (hypothesis; the PSF is not read from the file).
- Prediction: stellar and gas position angles agree within 30 degrees on at least 30 of 40 galaxies (75 percent).
  Against: fewer than 30 of 40 agree, or more than 5 galaxies lack a converged fit.
- Limit recorded in advance: the on-sky X and Y of SPX_SKYCOO are taken as east and north offsets (the RA-offset
  reading). Both fields use the same axes, so the agreement test cannot detect a mirrored axis convention; it tests
  internal consistency only.

## Second addendum: noise area, before disks 100 to 199 are drawn

Check C failed: 4 of 100. The noise is smooth over the beam, and the fit counts every pixel as independent. Widening
each error by sqrt(0.7 x 4 pi s^2 + 0.3), s the beam's Gaussian width in pixels, gives 71 of 100 within one error and
96 within two. That reading was exploratory, on the disks that raised the question.

Prediction for disks 100 to 199 of the same draw, fitted once: 58 to 80 within one widened error and at least 90 within
two; as fitted, at most 15 within one. Outside those bands the explanation is refused or incomplete.

## Third addendum: slopes with explicit steps, before the reruns

Two readers found that the stated angle error collapses on disks 1, 87, 93, 100 and 199: the solver's steps of about
1e-8 meet rounding noise where the smoothed brightness is near 1e-12. The fit now takes central differences with fixed
steps. The five disks are known, so the rerun is a repair and no fresh test.

Prediction for the same 200 disks and the same 40 galaxies: within one widened error 58 to 80 of each hundred, within two
at least 90, and at most 15 within one error as fitted; no widened miss above 3.5 errors; at least 30 of 40 galaxies agree
within 30 degrees, and at most 5 lack a converged fit. Outside those bands the repair or its explanation is wrong.

## Amendment of the protocol

The fit starts from four position angles, not the eight named above; the code of the first run already had four. Checks A
to D are therefore passes of the four-start fit.
