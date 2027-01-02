# Predictions: (2015 AB309) in the ZTF seasons after its orbit was fitted

Written 2027-01-01T23:20:31Z, before any image of the plan is fetched. Known then: the list of images with dates, filters and depths, and the orbit's places. Code: [ab309_ztf_seasons.py](ab309_ztf_seasons.py).

## Claim

One orbit passes through 21 published places (2015 and 2016), 21 Subaru places (2016) and two places of the ZTF orbit (2011 and 2019). The two stand for the stacks of Pan-STARRS and ZTF, and both come from one orbit. Nothing
later than December 2019 enters. The claim is that the body follows this orbit for the seven years after that.

## Data

1,023 public ZTF images in g and r from January 2020 to December 2026 hold the place ([plan](ab309-ztf-seasons/plan.tsv)). No earlier read of this body used any of them. The orbit's error at the place, one sigma, and the distance of the catalogued orbit are in
[seasons.tsv](ab309-ztf-seasons/seasons.tsv): 0.34 to 2.62 arcsec east against 101 to 624 arcsec.

## Read

- Each difference image is filtered with its own point-spread file and added at the place of the orbit, season by season. Weight is the flux squared of r 22.27 or g 22.69 over the noise; S is the sum over its error.
- The home box reaches three errors of the orbit to each side, 2 arcsec at least. Its value is the largest S inside. The control boxes have its size, lie in the same images up to 48 arcsec away, and touch neither it nor each other.
- Controls are read first. The home boxes are opened once.
- A control box counts when nine tenths of it have half of the largest weight.

## Predictions

| | Prediction | Counts against it |
|---|---|---|
| SZ-1 | In at least 6 of the 7 seasons from 2019-20 to 2025-26 the home box stands above every control box | 4 or fewer |
| SZ-2 | In each season that passes the flux is 0.6 to 1.5 of the assumed one | outside in two or more |
| SZ-3 | The places of the passing seasons differ from the orbit by less than three of its errors, and one orbit through all places fits each season within 0.5 arcsec | a season more than 1 arcsec from that orbit |
| SZ-4 | An orbit fitted without the last two full seasons predicts them within three of its own errors | a miss of more than that |

The season 2026-27 has 32 images so far and the assumed brightness gives S 3.7. It is read and no outcome is predicted.

With no body at the place a season passes in one of its number of control boxes plus one. Six of seven by chance is below one in a million for 24 controls.

## What this does not test

The catalogued place lies outside these cutouts. The distance follows from the orbit and is no separate measurement. Images of one season share their reference image, so a flaw there is common to them; the body crosses it in hours.
