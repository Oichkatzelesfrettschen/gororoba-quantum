# Results: the CCD 4 body in the seasons beside the discovery, in Pan-STARRS1 from 2010 to 2014, and its orbit

Records: [the seasons of 2018-2019 and 2020-2021](PREDICTIONS-blind-s19-ccd4-seasons.md) and [Pan-STARRS1](PREDICTIONS-blind-s19-ccd4-ps1.md), each committed before any pixel of its test was fetched. Code: [blind_s19_ccd4_seasons.py](blind_s19_ccd4_seasons.py),
[blind_s19_ccd4_ps1_stack.py](blind_s19_ccd4_ps1_stack.py), [blind_s19_ccd4_resonance.py](blind_s19_ccd4_resonance.py), [ps1_star_calibration.py](ps1_star_calibration.py). In both tests the null cells and the injected bodies were committed with the home cell
withheld, and the cell was then opened once. The body itself: [one season of ZTF](blind-s19-ccd4-ztf-stack-results.md).

The body is real. Its track, extrapolated from 100 days, holds it in the ZTF seasons on either side; the orbit those three seasons give holds it in another telescope's images five to nine years earlier. It moves in Neptune's 3:2 resonance.

## Registered readings

| Test | Home cell | Largest null cell | Injected bodies recovered | Reading |
|---|---|---|---|---|
| ZTF 2018-2019 and 2020-2021, 548 images on 227 nights | 24.66 (19.93 before, 14.53 after) | 5.05 of 76 | 76 of 76 at r 22.0 and at 22.4 | confirmed |
| Pan-STARRS1, 43 exposures on 18 nights with weight on the track | 19.82 (13.25 and 14.80 by halves) | 5.58 of 46 | 46 of 46 at r 22.2 and at 22.7 | confirmed |

| Item | Prediction | Measured | Verdict |
|---|---|---|---|
| D-3 (brightness, seasons) | flux 1.10 to 1.83 | 1.108 +- 0.04 | holds, at its lower edge |
| E-3 (brightness, Pan-STARRS1) | r 21.9 to 22.7, uncalibrated | 22.65 +- 0.09 | holds, at its faint edge |
| E-4 (color) | g - r 0.2 to 1.2 | 0.53 +- 0.17 | holds |

D-1, D-2, D-4, E-1 and E-2 hold as the first table shows. The image search listed 131 warps in all filters; 102 are in g, r, i or z, of 81 exposures, of which 56 give a map and 43 have weight on the track.

## After the openings (exploratory)

- **Orbit.** A fit to all three ZTF seasons gives S = 30.38, a = 39.392 +- 0.002 au, e = 0.108, i = 16.79 degrees and perihelion 35.14 au, barycentric ([three-season-fit.txt](blind-s19-ccd4/seasons/three-season-fit.txt)). The errors are statistical, and the fit leaves the planets out,
  which move the place by at most 0.25 arcsec back to 2010. One orbit of that sample, with no free offset, reads S = 19.32 in Pan-STARRS1.
- **Resonance.** Beside the Sun and the four giant planets, all 60 orbits drawn from the sample keep the angle of Neptune's 3:2 resonance within an arc of 60 to 69 degrees for 10 million years. Pluto, the control that librates, keeps an arc of 164 degrees, and Quaoar, the
  control that does not, fills the circle. Ten orbits at half the time step give 60 to 66 degrees ([resonance.txt](blind-s19-ccd4/seasons/resonance.txt), [half step](blind-s19-ccd4/seasons/resonance-half.txt)). The body is a plutino.
- **Brightness.** Stars of the same cutouts read 0.37 mag faint in r and 0.38 in g through the filter of the Pan-STARRS1 stack, whose assumed Gaussian is narrower than the star images ([star-calibration.tsv](blind-s19-ccd4/ps1/star-calibration.tsv)). The injected bodies have the same Gaussian and could not show it. Corrected, Pan-STARRS1 reads g 22.80, r 22.28,
  i 22.15, z 21.78, with g - r = 0.52 +- 0.19. ZTF reads r 22.28, 22.03 and 22.23 by season, or 22.2, 22.0 and 22.1 after the losses its injections show, and g - r = 0.57 +- 0.22. The surveys agree. The 0.2 mag between ZTF seasons is about two standard errors; the
  season in which the body was found is the brightest, as selection makes likely.

## Is it known

- **Catalogs.** None of 9,572 orbits beyond 20 au in the Minor Planet Center's file of 2026-12-26 is this body. The nearest on the sky on 2019-12-11 is 2019 BX15 at 0.93 degrees, 7.7 au farther out. The three lost objects of similar semimajor axis (2000 YQ142, 2004 TW357, 2004 UF10) stood 13.7, 12.1 and
  11.4 degrees from the body on the nights they were last seen.
- **Unlinked detections.** The Center's file of isolated tracklets (8,926,373 lines, 2026-12-27) holds one tracklet within 108 arcsec plus five standard errors of the track, and its motion is another's. Four tracklets planted on the track, of 2006, 2014, 2022 and 2024, are all found.
- **Limits.** Private survey lists are not public. Nothing here has been reported to the Minor Planet Center, and no designation is claimed.

## Other public images of the track

The image search of the CADC (Canada) lists images from December 2005 to January 2023: SDSS (5, December 2005), Pan-STARRS1 (131), NEWFIRM on the Kitt Peak 4 m (23, infrared, November 2013), WISE (228, too shallow), Tautenburg (4, January 2023) and ZTF. The archive of the Palomar Transient Factory, which that search leaves out, adds four R images on two nights between January 2011 and February 2014. ZTF's own archive runs from 2018 to October 2025. The body is now measured
from 2010 to 2014 and from 2018 to 2021; the other images are unread.
