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
