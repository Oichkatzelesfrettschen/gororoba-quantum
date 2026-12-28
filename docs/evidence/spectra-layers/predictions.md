# Predictions for the layered spectrum analyzer

Written before any held-out spectrum is fetched and before any analyzer code runs.
The analyzer is `gororoba_quantum/spectra/`; the spectra are SDSS DR17 legacy `lite`
files and the templates the public SDSS DR2 set `spDR2-000` to `spDR2-032`
(000 to 022 star, 023 to 028 galaxy, 029 to 032 quasar). The reference class and
redshift are the SDSS pipeline's. They share the pixels with the analyzer, so
agreement checks the code and is no independent measurement.

`selection.json` fixes 30 development and 60 held-out spectra (10 and 20 per
class), drawn from `zwarning = 0` rows. Code and thresholds are set on the
development spectra only, then committed; the held-out spectra are read once
after that commit.

## Acceptance

| Item | Prediction | Counts against it |
| --- | --- | --- |
| A | Held-out class equals the reference on at least 85 percent (51 of 60). "undecided" counts as wrong. | 50 or fewer |
| B | Held-out redshift lies within 0.003 (1 + z_ref) of the reference on at least 85 percent (51 of 60). A spectrum without a redshift counts as wrong. | 50 or fewer |
| C | Of 200 noise-only spectra with held-out inverse variances and masks, at most 2 percent (4) get a class other than "undecided". | 5 or more |
| D | Three mutants are each caught by a test: reversed flux array (class or redshift changes), air wavelengths read as vacuum (velocity moves by about +/-80 km/s with the sign fixed by the direction of the swap), sign-flipped shift. | a mutant that passes |
| E | Shifts from -500 to 500 km/s injected into star spectra are recovered with their sign and a median absolute error below 30 km/s, measured as the shifted-minus-unshifted velocity. | median 30 km/s or more, or a wrong sign at an injected magnitude of 100 km/s or more |

## Decision rule fixed in advance

- A spectrum is "undecided" when the best template-plus-polynomial fit improves
  chi-square over the polynomial alone by less than `T_detect`, or when the best
  and second-best classes differ by less than `T_margin = 9`.
- `T_detect` is the smallest value that leaves at most 0.5 percent of at least
  1000 noise-only spectra with development inverse variances classified. Its
  draws use a different seed and different inverse variances from item C.
  Expected value: between 20 and 60.
- Seeds are fixed development seeds taken from a retained ANU draw
  (`docs/evidence/qrng_seeds/allocations.json`).

## Expected weak points

- A quasar redshift near a line confusion (one strong line in the window) can
  miss by more than the B window.
- Galaxies with strong narrow lines and quasars can lie within `T_margin`.

## Addendum: sky fibers and template offsets, before any of these files is fetched

`fresh_checks.py` lists 200 empty-sky fibers, 60 stars and 30 galaxies that no earlier run read
(`fresh-selection.json`), from catalog rows alone. Code, thresholds and templates stay as they are.

| Item | Prediction | Counts against it |
| --- | --- | --- |
| F, sky fibers given a class | more than 4 of 200, and probably 20 to 150: item C used independent noise, and sky fibers hold line residuals and correlated noise | 4 or fewer, which would show that independent noise was a fair test |
| G, one velocity offset a template, read from the held-out set, taken off the fresh stars | the median velocity difference falls by at least half, and the median distance falls below 5 stated errors | a fall of less than half, which would refuse offsets of the templates as the main cause |
| H, the same for the fresh galaxies | the median distance falls below 2 stated errors | 2 or more |

The offsets came out of a look at the held-out answers, so that look is exploratory and G and H are its test.

Changed after this addendum and before any fetch: the catalog gave 40 sky rows with specObjID % 997 = 0, too few for 200,
so the sky list uses % 97.
