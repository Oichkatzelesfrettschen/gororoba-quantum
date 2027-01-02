# Seven later seasons show (2015 AB309) where an orbit of older data puts it, and it keeps Pluto's rhythm with Neptune

Record: [predictions](PREDICTIONS-ab309-ztf-seasons.md), committed before any image was fetched. Code: [ab309_ztf_seasons.py](ab309_ztf_seasons.py), [ab309_resonance.py](ab309_resonance.py). Tables: [ab309-ztf-seasons](ab309-ztf-seasons/).

An orbit fitted to data of 2009 to 2019 alone names a place for each season from 2019-20 to 2025-26. Public ZTF images show a body at that place in all seven. The largest of 832 control boxes reads 4.75.

| Season | Images used | Home S | Largest control | Assumed brightness gives | Flux over assumed | Off the orbit, arcsec east, north | Catalogued orbit off, arcsec |
|---|---|---|---|---|---|---|---|
| 2019-20 (from January) | 65 | 7.61 | 3.24 | 9.9 | 0.77 | -0.30, +0.21 | 101 |
| 2020-21 | 135 | 13.01 | 3.99 | 13.6 | 0.95 | -0.04, +0.25 | 154 |
| 2021-22 | 99 | 11.40 | 3.68 | 10.9 | 1.05 | +0.10, -0.22 | 214 |
| 2022-23 | 122 | 9.89 | 3.89 | 11.9 | 0.82 | +0.08, +0.50 | 285 |
| 2023-24 | 170 | 12.00 | 4.75 | 12.1 | 0.99 | +0.23, +0.63 | 358 |
| 2024-25 | 110 | 7.96 | 3.21 | 10.3 | 0.77 | +0.22, +0.84 | 454 |
| 2025-26 | 191 | 12.48 | 3.30 | 13.5 | 0.92 | +0.69, +0.89 | 543 |
| 2026-27 (to December) | 32 | 2.39 | 3.92 | 4.1 | - | not seen, none predicted | 624 |

## Predictions

| | Outcome |
|---|---|
| SZ-1, at least 6 of 7 seasons above every control | holds, 7 of 7 |
| SZ-2, flux 0.6 to 1.5 of the assumed | holds, 0.77 to 1.05 |
| SZ-3, each place within three errors of the orbit; one orbit within 0.5 arcsec of each season | the first part holds (largest 2.48 errors); the second fails by 0.04: 2021-22 lies 0.54 arcsec from the orbit through all seasons |
| SZ-4, an orbit without the last two seasons predicts them within three errors | holds: 0.33 arcsec and 1.92 errors, 0.41 arcsec and 2.14 errors |

## The season that fails

In 2021-22 the even images alone place the body 0.59 arcsec south of where the odd ones do. Over the seven seasons the two halves differ by 1.76 times the error that the filter's width gives ([halves](ab309-ztf-seasons/halves.tsv)). The place errors are therefore too small by about that factor. It was
read after the fit. The orbits below keep the stated errors, so their errors share the fault.

## The orbit

| | Semi-major axis, au | Error |
|---|---|---|
| JPL, read 2027-01-01 | 40.04 | 0.55 |
| 21 published places alone, this fit | 39.807 | 0.099 |
| all places and seasons | 39.6161 | 0.0010 |

The place for 2027-01-01 had an error of 2.8 arcsec before the seven seasons and has one of 0.14 after them. The catalogued orbit puts the body 669 arcsec away.

## Neptune

The angle 3 L - 2 L(Neptune) - perihelion tells whether a body goes round the Sun twice while Neptune goes round three times. Each orbit is carried for a million years with the Sun and the four giant planets ([text](ab309-ztf-seasons/resonance.txt)).

- **All places and seasons: locked.** The angle stays between 94 and 268 degrees, a swing of 87 to each side, for the orbit and for all six states one error away. The mean semi-major axis is 39.46 au.
- **Published places alone: undecided.** One of the six states one error away goes all the way round, and the orbit itself leaves an arc of 27 degrees.
- **Controls.** Pluto swings by 88 degrees to each side, against a published 80 to 86 ([arXiv:2204.04121](https://arxiv.org/abs/2204.04121)). Pluto moved outward by 1 au goes round. A second integrator, rebound, gives 86 for this body and 85 for Pluto; its run is not retained. At half the step the swing is 86.

JPL lists the body as a trans-Neptunian object without a resonance, and a web search of 2027-01-01 found no source that names one.

## What the count of places says

The Minor Planet Center lists 22 observations; two carry one place 67 seconds apart, so the fit takes 21. The Subaru archive holds 21 processed images of the 37 exposures that an index lists. The sum of 42 is an accident of both: one more clear image changes it. It has no tie to
the 42 assessors of the sedenions, which a multiplication table fixes. JPL's fit counts 32 observations over the same dates; the other ten are in neither list read here.

What limits an orbit is the span and not the count. The seven seasons add seven places and make the semi-major axis a hundred times sharper than the 21 published ones.

## Data that stand unread

An index of 17 instruments and the Palomar Transient Factory hold further images of the place ([source list](IMAGE-SOURCES.md)): 147 of Palomar from 2010 to 2016, and 35 Pan-STARRS exposures of 2014 and 2015 beside the stacked ones. The small telescopes and WISE in the index are too shallow for r 22.3. Brightness within a night was read after the
fact on the Subaru places: three of the four groups are constant (chi-square 0.3 for 1, 2.8 for 4, 0.8 for 5), and the fourth, which varies, lies under a star's light. The spans are under an hour, so no rotation follows.

## Changes on the way

- The first draft of the resonance run put the Sun at the center of mass of the Solar System. Pluto then swung by 71 degrees and this body by 32. The published value for Pluto showed the fault, and the run now refuses to report when Pluto is off.
- An image without a usable pixel in a tenth of its area is left out since the controls were first read. The largest control of each season stayed the same.
- The archive answers a question for a whole season in about 2 minutes and one for a small window in 44 s, so the list takes 8 wide questions in place of 128.

## Limits

- The seven seasons share a telescope, a camera and, within a season, reference images. They share none of their images with the earlier ZTF stacks.
- The orbit used before 2020 holds two places of the earlier ZTF orbit, which stand for the stacks of Pan-STARRS and ZTF.
- The catalogued place is outside the cutouts and was not read.
- A million years show the lock today and not its age. The masses of the inner planets are left out.
- Nothing has been sent to the Minor Planet Center.
