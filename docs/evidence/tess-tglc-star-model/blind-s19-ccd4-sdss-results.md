# Results: the CCD 4 body in 2005, its orbit from every image, and whether it can be human-made

**Who had read the pixels.** Another study in this repository read the same SDSS frames at 13:18 Pacific on 27 December, half an hour before this record was committed; this study learned of it afterwards. It measured one fixed spot from ZTF alone, whose error in 2005 is 3.8 arcsec, and found 3.90 in r, 3.97 in i and 2.57 in g. That spot lies 0.7 arcsec from the place used here. The place, the statistic and the bar here were set without that reading, so the test is blind for this study and not for the repository. The two readings use the same pixels and count once.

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
- *Noise at the edge.* The spread of S along the frame's edge is 0.97 in r and 1.03 in g, as inside the frame. Planted bodies clipped after planting are found as often, 96 percent. With the fixed source masked, r and g give 8.07 ([checks.txt](blind-s19-ccd4/sdss/checks.txt)).
- *A third band.* i alone reads 7.72 against 4.95 in 52 null places. Its spread is 1.77, so that is some 4.4 after scaling. This band had been read by the other study first.
- *Limit.* The body lies 3 pixels from the frame's edge in r and 5 in g. By rank alone chance is 1 in 52. One field on one night is read.

## One orbit from all images

| Item | Measured | Verdict |
|---|---|---|
| O-1 (a from 39.379 to 39.405 au) | 39.3871 | holds |
| O-2 (error 0.0005 to 0.0035) | 0.0011 | holds |
| O-3 (S rises by at most 1.5) | 42.46 to 42.91 | holds |
| O-4 (halves agree) | 39.3876 and 39.3866, each +- 0.0016 | holds |

Review found the registered error too small, O-3 too loose and the halves of O-4 blind to errors that a whole season shares. S squared rises by 38 with the best orbit, almost all of it from SDSS, whose place lies off the earlier orbit. A [revised fit](blind-s19-ccd4/joint-orbit/revised-fit.txt), made after the registered one and exploratory, gives each survey its own flux and leaves room for place errors of 0.10 arcsec: a drift across each ZTF season, as refraction would cause, and a shift for each survey.

| Images | a (au) |
|---|---|
| all | **39.3872 +- 0.0015** |
| without SDSS | 39.3877 +- 0.0016 |
| without Pan-STARRS1 | 39.3895 +- 0.0020 |
| ZTF alone | 39.3891 +- 0.0022 |
| ZTF red, ZTF green | 39.3902 +- 0.0023, 39.3836 +- 0.0042 |
| first halves of the ZTF seasons, second halves | 39.3848 +- 0.0020, 39.3868 +- 0.0018 |

The eccentricity is 0.10770 +- 0.00002. No place error differs from zero by more than 1.3 of its errors. In units of r = 22.5 the flux is 1.36 +- 0.03 in ZTF, 1.12 +- 0.13 in SDSS and 0.98 +- 0.06 in Pan-STARRS1. The last is 5 errors low; its filter is a plain Gaussian and its z and i images rest on assumed colors. That gap is open and does not move the orbit.

## Can it be a satellite or another human-made object?

Each line would have to fail for the answer to be yes ([human-made.txt](blind-s19-ccd4/nights/human-made.txt)).

- **Distance.** With the distance from Earth held and all else free, the eight ZTF seasons fit at 34.42 au (chi-square 6.4 on 11). At 34.41 and 34.43 it is above 55, at 34.0 it is 91,000, and at every distance tried from 0.02 to 20 au it is above 10^8. The Earth pulls as its own body in that fit, and each distance has 37 starts.
- **Motion.** The body moves 24 to 102 arcsec a day. A satellite of the Earth that slow would circle 15 to 40 times beyond the reach of the Earth's gravity. A low satellite crosses 6,775 arcsec in one 30 s exposure, a geostationary one trails 451, one as far as TESS trails 33.
- **Near the Earth's path.** The body stood 121 to 159 degrees from the Sun as seen from the Earth and moved on by 16 degrees in seven years. A craft at a Lagrange point beyond the Earth stays near 180 degrees and circles the sky each year.
- **Brightness.** At that distance it takes an object 62 km across even if it reflects all light, and about 220 km at an albedo of 0.08. A white object 30 m across would have magnitude 39.
- **Known craft.** The five craft leaving the solar system stand 14 to 157 degrees away and at other distances: Pioneer 10, the nearest on the sky, at 121 to 139 au.
- **Trails.** A satellite can spoil one image. It cannot return to one orbit about the Sun in 1,374 images from four telescopes over 20 years, and images with outliers are clipped.

What stays open is identity: whether the body has a designation that the searches missed.

## The extra scatter

Nights of three or more images scatter by 1.20 times their variance. On 19 of those 160 nights the body strays by more than 2 errors, where the null cells' own rate gives 7; with fewer images it is 13 of 411 (Fisher p 0.0002, a split chosen after the look) ([scatter-tails.txt](blind-s19-ccd4/nights/scatter-tails.txt)).

A shared reference image does not explain it. On the same nights the null cells pass 2 errors in 4.4 percent of cases, as they should, and the excess is the same where the body moves off its own pixels within the night (1.23) and where it does not (1.18). What is left belongs to the body or to its place: a flux that varies by some 22 percent from night to night would do it. That is a hint and no measurement, and the test is a light curve from a larger telescope.

Nothing has been sent to the Minor Planet Center.
