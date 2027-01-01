# Predictions: (2015 AB309) in single exposures of Subaru's Hyper Suprime-Cam of 2016

Written 2027-01-01T20:38:04Z, before any pixel near a place of the body was fetched. Seen before: the list of exposures with date, pointing and seeing, the headers of
the files, and one CCD half a degree from the body, opened for its layout. Code: [ab309_hsc_frames.py](ab309_hsc_frames.py).

## Question

Stacks of ZTF images of 2018 and 2019 and of Pan-STARRS exposures of 2010 to 2013 ([result](ab309-ps1-warps-results.md)) show the lost body on one family of
orbits, and no single exposure shows it. On 2016-10-06, 2016-10-07 and 2016-11-24 that orbit and the catalogued one lie 12 arcsec apart. Exposures of
a telescope of 8.2 m then ask two things: does one frame show the body, and on which orbit?

## Data

Calibrated single exposures (`CORR`) of the HSC Legacy Archive, release HSCLA2020, program o16137 on Taurus, read on the owner's account.
[plan.tsv](ab309-hsc-frames/plan.tsv) lists the 21 exposures with the body's place on a CCD: 7 in Y of 150 s on two nights, 14 in z of 100 s in two groups
of one night, 3.5 h apart, between which the body moves 18 arcsec.

## Statistic

S is that of a star of the archive's seeing in the frame that moves with the best ZTF orbit, seen from Subaru, summed over the exposures of a group. A place where two
exposures of the other group of the same filter show a source is out. A box is a circle of 1.5 arcsec, its value the largest S in it.

- **Home boxes.** One about the best ZTF orbit, one about the catalogued orbit.
- **Null.** Boxes on a lattice of 4 arcsec out to 56, clear of both home boxes by 6.
- **Power.** 60 planted bodies for each group, z 22.5 and Y 22.4, in control boxes.
- **Order.** Nulls and planted bodies are committed with both home boxes withheld; these are opened once.

## Predictions

The body has r 22.3 to 22.5 and g - r 0.42, so z and Y near 22.0 to 22.3; the Gaussian star loses some tenths of that.

| Id | Prediction | What counts against it |
|---|---|---|
| HF-1 (power) | at least 54 of 60 planted bodies exceed the largest control box in each of z early and z late | fewer |
| HF-2 (the body) | the ZTF box exceeds every control box in z early, in z late and in Y of 2016-10-07 | one of the three where it does not, while HF-1 holds: the orbit of the two stacks is wrong |
| HF-3 (the catalogued orbit) | its box exceeds the largest control box in no group | one group where it does |
| HF-4 (one body) | the places of the three groups of HF-2 agree within 0.3 arcsec and lie within 1 arcsec of the ZTF orbit | a wider spread |
| HF-5 (single frames) | at least 8 of 14 single z exposures reach S 5 in the ZTF box within 0.3 arcsec of their group's place | fewer |
| HF-6 (brightness) | z 21.8 to 22.7 in both z groups, equal within 0.3 | outside |

## Second test: one orbit without a stacked image

Written 2027-01-01T21:01:18Z, after the home boxes were read and before any orbit was fitted to the new places. Stage `orbit` of the same code fits six numbers to the 21 published places of
the Minor Planet Center, all from Pan-STARRS between 2015-01-14 and 2016-02-02 (0.2 arcsec an axis), and the 21 fitted Subaru places (0.05 arcsec an axis), and starts from the
catalogued orbit. Neither stack enters. The fitted orbit then has a place at the dates of both stacks.

| Id | Prediction | What counts against it |
|---|---|---|
| HO-1 (one orbit) | the published places keep an rms of at most 0.25 arcsec an axis and the Subaru places at most 0.05 | either above: the body of 2016-10 is not the published one, or a time or a plate is off |
| HO-2 (both stacks) | the orbit passes within 1 arcsec of the best ZTF orbit at every Pan-STARRS night of 2010 to 2013 and within 0.5 arcsec in the ZTF months of 2018 and 2019 | a wider gap that the fit's own error does not cover |
| HO-3 (the test can fail) | with the November places moved by 1 arcsec to any of the four sides, chi-square rises by at least 50 or the orbit leaves the ZTF one by more than 1 arcsec at the stacks | a moved set that fits as well and lands as near |

## Third test: a month left out, and the plates

Written 2027-01-01T21:27:41Z, after the second test and its readers, who named both checks. Neither was run before.

| Id | Prediction | What counts against it |
|---|---|---|
| HL-1 (a month left out) | an orbit fitted to the published places and one month of Subaru places puts the other month within 3 of its own errors, both ways round | a gap above 3 |
| HL-2 (the plates) | the median offset of Gaia DR3 stars (G 18 to 21, moved to the date) is at most 0.05 arcsec an axis in each of the 21 exposures, from 10 stars or more | one exposure above, or too few stars |
| HL-3 (the step) | the plates do not explain the step of 0.1 arcsec between October and November against the trial orbit: the two months' plates agree within 0.05 | a difference of 0.05 or more |
