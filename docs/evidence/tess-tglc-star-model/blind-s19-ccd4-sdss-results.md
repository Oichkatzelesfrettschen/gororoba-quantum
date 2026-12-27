# Results: the CCD 4 body in 2005, its orbit from every image, and whether it can be human-made

Records: [SDSS](PREDICTIONS-blind-s19-ccd4-sdss.md) and [all-image orbit](PREDICTIONS-blind-s19-ccd4-joint-orbit.md), each committed before its reading.

The body stands in SDSS images of 6 December 2005 where the later orbit puts it. One orbit fits 1,374 images over 20 years. Nothing human-made fits its distance, motion or brightness.

## SDSS, read once

| Item | Measured | Verdict |
|---|---|---|
| D-1 (S of 5 or more, above 51 null places) | 8.73 against 3.81 | holds |
| D-2 (6 to 15) | 8.73 | holds |
| D-3 (each band above 2.5) | r 6.48, g 5.87 | holds |

**Checks after the opening.**
- *A fixed source.* The deep Pan-STARRS1 stacks show none of the body's brightness. In r alone a source of 0.36 of its flux lies 1.5 arcsec from the peak; 8 percent of other places have one as bright. With it taken off, r reads 5.96, g 5.91 and both 8.23 ([fixed-source.txt](blind-s19-ccd4/sdss/fixed-source.txt)).
- *Each band against its own null.* r alone reaches 2.52 at most in 50 null places, g alone 4.47 in 52.
- *Place.* The free peak lies 0.40 arcsec west and 0.50 south of the prediction, whose error is 0.33 by 0.14; its own error is 0.14. The orbit with it has chi-square 13.6 on 18, against 7.9 on 16 without: a rise of 5.7 for two numbers, chance 6 percent.
- *Limit.* The body lies 3 pixels from the frame's edge in r and 5 in g. By rank alone chance is 1 in 52. One field on one night is read.

## One orbit from all images

| Item | Measured | Verdict |
|---|---|---|
| O-1 (a from 39.379 to 39.405 au) | 39.3871 | holds |
| O-2 (error 0.0005 to 0.0035) | 0.0011 | holds |
| O-3 (S rises by at most 1.5) | 42.46 to 42.91 | holds |
| O-4 (halves agree) | 39.3876 and 39.3866, each +- 0.0016 | holds |

ZTF alone gives 39.3888 +- 0.0015 au. The eccentricity is 0.10769 +- 0.00002. The errors leave out the images' own astrometry and are lower bounds. In units of r = 22.5 the flux is 1.36 +- 0.03 in ZTF, 1.12 +- 0.13 in SDSS and 0.98 +- 0.06 in Pan-STARRS1, whose z and i images rest on assumed colors; that last difference is open. Output: [fit.txt](blind-s19-ccd4/joint-orbit/fit.txt).

## Can it be a satellite or another human-made object?

Each line would have to fail for the answer to be yes ([human-made.txt](blind-s19-ccd4/nights/human-made.txt)).

- **Distance.** With the distance from Earth held and all else free, the eight ZTF seasons fit at 34.42 au (chi-square 6.4 on 11). At 34.41 it is 56, at 34.0 it is 91,000, and at every distance tried inside 20 au it is above 10^8.
- **Motion.** The body moves 24 to 102 arcsec a day. A satellite of the Earth that slow would circle 15 to 40 times beyond the reach of the Earth's gravity. A low satellite crosses 6,775 arcsec in one 30 s exposure, a geostationary one trails 451, one as far as TESS trails 33.
- **Brightness.** At that distance it takes an object 62 km across even if it reflects all light, and about 220 km at an albedo of 0.08. A white object 30 m across would have magnitude 39.
- **Known craft.** The five craft leaving the solar system stand 14 to 157 degrees away and at other distances: Pioneer 10, the nearest on the sky, at 121 to 139 au.
- **Trails.** A satellite can spoil one image. It cannot return to one orbit about the Sun in 1,374 images from four telescopes over 20 years, and images with outliers are clipped.

What stays open is identity: whether the body has a designation that the searches missed.

## The extra scatter

Nights of three or more images scatter by 1.20 times their variance, chance 4 percent before the choice of that split is counted; no group alone passes 5 percent, and the scatter does not grow with the expected S ([excess-scatter.txt](blind-s19-ccd4/nights/excess-scatter.txt)). A shared reference image is no explanation, since the null cells that set each night's spread share it too. Chance explains it; a flux that varies by 22 percent would as well.

Nothing has been sent to the Minor Planet Center.
