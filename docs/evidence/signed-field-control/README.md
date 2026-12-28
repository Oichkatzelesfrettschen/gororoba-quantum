# Signed field control

This directory fits a rotating disk's line-of-sight velocity field and tests that the sign of the velocity and the position angle come out right under projection, beam smearing, masking and correlated noise. It does two things: a synthetic set of 100 disks with known truth, under three mutations (velocity flipped, columns mirrored, both), and a read-only check of 40 MaNGA DR17 galaxies, comparing the stellar and the H-alpha gas field of each.

Convention: velocity is positive away from the observer; the position angle runs from north through east to the receding side; the sky offsets come from the header WCS (CDELT1 negative, so columns increase to the west).

The inference steps carry over to moving objects in images: the sign and angle controls, the mutation tests, and the check of whether the fit's own errors cover the truth. The physics does not: a rotation curve in a galaxy says nothing about the orbit of a trans-Neptunian object.

## Files

- `signed_field.py`: the model, the fit, the synthetic run (`--n`, `--out`) and the real run (`--real`, `--out`, with `MANGA_MAPS_ROOT` naming the held MaNGA directory).
- `PREDICTION.md`: the prediction and its addendum, committed before the decisive runs.
- `noise_area.py`, `fresh_disks.json`: the widened errors, and the 100 fresh disks that tested them.
- `synthetic_record.json`, `real_record.json`: the retained records.
- `real_galaxies.json`: the fixed list of 40 galaxies, committed before the real run.
- `tests/gororoba_quantum/test_signed_field.py`: convention and noiseless-fit checks.

## Seeds

Disk k takes the uint16 value at index k of the ANU QRNG draw `docs/evidence/anu_qrng/draw-2026-12-27T230831Z.json`. The code holds no seed literal.

## Results (measured)

Synthetic, 100 disks (`synthetic_record.json`):

- A: receding side correct on 100 of 100; median absolute position-angle error 0.27 degrees. Passes (at least 99 and at most 5 degrees).
- B: velocity flip gives PA + 180 on 100 of 100; mirrored columns give minus PA on 100 of 100; both give 180 minus PA on 100 of 100. The brief's wording "unchanged" for the combined case holds on 5 of 100; the derivation in `PREDICTION.md` gives 180 minus PA, which the data follow.
- C: one-sigma interval covers the truth on 4 of 100 (the band was 55 to 80). Fails. The fit's errors are too small by a factor of about 13.7 (68th percentile of |z|). The covariance uses white-noise pixels; the correlated noise is not in it.

Errors widened by the noise area (`noise_area.py`): each error is multiplied by sqrt(k 4 pi s^2 + 1 - k), with s the beam's
Gaussian width in pixels and k the share of pixels kept. On the first 100 disks, where the question arose, 71 truths lie
within one error. On 100 fresh disks, with the prediction committed first (58 to 80), 71 lie within one error and 97
within two, where the fit's own errors hold 6 and 10 (`fresh_disks.json`). The failure is the pixel count. The factor
is exact where the model changes slowly over the beam. With the full noise covariance, ten disks need 81 to 97 percent of
it, least at the widest beams, so the widened error is somewhat too large there. The two worst widened misses of the
first 100 (disks 1 and 93, at 4.7 and 6.8 errors) come from the stated error: the brightness at the map's corners falls
below the floor of `smeared_velocity`, and the fit's error comes out 4 and 3 times too small. With the error of the model's
own slopes they lie near 1 and 2 errors. Another estimator needs its own factor; a measured noise spread is the safe choice.

Real, 40 MaNGA galaxies (`real_record.json`, SPX-MILESHC-MASTARSSP files, held read-only):

- D: stellar and gas position angles agree within 30 degrees on 32 of 40 galaxies; median difference 8.2 degrees. Passes the recorded threshold of 30 of 40.

## Limits

- The on-sky axes are read as east and north from SPX_SKYCOO; the stellar and gas fields share those axes, so D cannot detect a mirrored axis convention. It is equally blind to a sign flip of both velocities: D shows that stars and
  gas turn the same way, and says nothing about the absolute sign.
- In 17 of the 40 galaxies a fit stops at a bound of the inclination, speed or turnover radius. Of those, 11 agree;
  of the other 23, 21 agree. The inclination is fitted, and the value from the axis ratio is only recorded beside it.
- The fit starts from four position angles, where `PREDICTION.md` names eight.
- The real beam is assumed as a 2.5 arcsec Gaussian; the PSF is not read from the file.
- The local files are SPX, not the HYB10 files the brief names; no HYB10 file is held.

## Reproduce

```
OMP_NUM_THREADS=1 $PYTHON docs/evidence/signed-field-control/signed_field.py --out docs/evidence/signed-field-control/synthetic_record.json
MANGA_MAPS_ROOT=<held MaNGA directory> OMP_NUM_THREADS=1 $PYTHON docs/evidence/signed-field-control/signed_field.py --real --out docs/evidence/signed-field-control/real_record.json
sh ci/pr_checks.sh tests tests/gororoba_quantum/test_signed_field.py
```
