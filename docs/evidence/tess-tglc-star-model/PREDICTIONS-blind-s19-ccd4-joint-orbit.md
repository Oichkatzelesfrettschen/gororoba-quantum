# Prediction: one orbit of the CCD 4 body from every image at once

Written before the fit is run. Code: [blind_s19_ccd4_joint_orbit.py](blind_s19_ccd4_joint_orbit.py). The season fit first turns each season into one place; this fit keeps every image at its own time, with one flux for all.

Inputs: every ZTF image of 2018 to 2025 that covers the body, each night's weight divided by the square of its null cells' spread; the Pan-STARRS1 images; the two SDSS images. Baseline: the eleven-place fit, a = 39.391 +- 0.004 au and, with SDSS, 39.392 +- 0.004 ([after-opening.txt](blind-s19-ccd4/sdss/after-opening.txt)).

| Item | Prediction | Against it |
|---|---|---|
| O-1 | a between 39.379 and 39.405 au | outside: the two fits disagree and one is wrong |
| O-2 | error of a between 0.0005 and 0.0035 au | larger: a season's parallax adds nothing |
| O-3 | S at the best orbit at most 1.5 above S on the season orbit | more: the season orbit misses the images |
| O-4 | the two halves of the images, taken in turn, agree in a within 2.6 of their joint errors | further apart: the errors are too small |

The fit carries no error for the images' own astrometry, some 0.05 to 0.1 arcsec, so its errors are lower bounds.
