# Results: the CCD 4 body in the seasons beside the discovery, in Pan-STARRS1 from 2010 to 2014, and its orbit

Records: [the seasons of 2018-2019 and 2020-2021](PREDICTIONS-blind-s19-ccd4-seasons.md) and [Pan-STARRS1](PREDICTIONS-blind-s19-ccd4-ps1.md), each committed before any pixel of its test was fetched. Code: [blind_s19_ccd4_seasons.py](blind_s19_ccd4_seasons.py),
[blind_s19_ccd4_ps1_stack.py](blind_s19_ccd4_ps1_stack.py), [blind_s19_ccd4_resonance.py](blind_s19_ccd4_resonance.py), [ps1_star_calibration.py](ps1_star_calibration.py). In both tests the null cells and the injected bodies were committed with the home cell
withheld, and the cell was then opened once. The body itself: [one season of ZTF](blind-s19-ccd4-ztf-stack-results.md).

The body is real. Its track, extrapolated from 100 days, holds it in the ZTF seasons on either side; the orbit those three seasons give holds it in another telescope's images five to nine years earlier. It moves in Neptune's 3:2 resonance, as [the orbit of eight seasons](blind-s19-ccd4-astrometry-results.md) shows.

## Registered readings

| Test | Home cell | Largest null cell | Injected bodies recovered | Reading |
|---|---|---|---|---|
| ZTF 2018-2019 and 2020-2021, 548 images on 227 nights | 24.66 (19.93 before, 14.53 after) | 5.05 of 76 | 76 of 76 at r 22.0 and at 22.4 | confirmed |
| Pan-STARRS1, 43 exposures on 18 nights with weight on the track | 19.82 (13.25 and 14.80 by halves) | 5.58 of 46 | 46 of 46 at r 22.2 and at 22.7 | confirmed |

| Item | Prediction | Measured | Verdict |
|---|---|---|---|
| D-3 (brightness, seasons) | flux 1.10 to 1.83 | 1.108 +- 0.05 (1.14 times 1.108 / 24.655) | holds, at its lower edge |
| E-3 (brightness, Pan-STARRS1) | r 21.9 to 22.7, uncalibrated | 22.65 +- 0.11 | holds, at its faint edge |
| E-4 (color) | g - r 0.2 to 1.2 | 0.53 +- 0.21 | holds |

D-1, D-2, D-4, E-1 and E-2 hold as the first table shows. The image search listed 131 warps in all filters; 102 are in g, r, i or z, of 81 exposures, of which 56 give a map and 43 have weight on the track.

## After the openings (exploratory)

- **Orbit.** A fit to all three ZTF seasons gives S = 30.38, a = 39.392 +- 0.002 au, e = 0.108, i = 16.79 degrees and perihelion 35.14 au, barycentric ([three-season-fit.txt](blind-s19-ccd4/seasons/three-season-fit.txt)). The sampler that gave the retained orbits could draw the moved walker as its own donor, which breaks the balance of its moves; with that repaired, a second run gives a = 39.392 au again, with wider errors: the middle 68 percent of a by 12 percent and of the perihelion by 6 percent, and the long axis of the predicted places by 2 to 10 percent. In the one-season sample the middle 68 percent of a widens from 39.32 to 39.71 au to 39.31 to 39.78 au, and 4.05 percent of the orbits have a barycentric distance r outside 35.25 to 35.45 au, on both sides, with a up to 60.6 au at the 97.5 percent point; the registered sample has none there, and the three-season fit excludes them
  ([resampled.txt](blind-s19-ccd4/seasons/resampled.txt)). The registered tests used the retained orbits, which were fixed before either opening. The detections (S = 24.66 over a null maximum of 5.05, and 19.82 over 5.58) have margins the defect does not reach, while the brightness readings D-3 (1.108 over a limit of 1.10) and E-3 (22.65 under a limit of 22.7) lie closer to their limits than the choice of the sampled orbit moves them: the three-season fit reads 1.191 and 1.296 where the search reads 1.108. The errors are statistical, and the fit leaves the planets out,
  which move the place by at most 0.25 arcsec back to 2010. One orbit of that sample, with no free offset, reads S = 19.32 in Pan-STARRS1 ([planet_shift.txt](blind-s19-ccd4/identity/planet_shift.txt), [pan_starrs_on_orbits.txt](blind-s19-ccd4/identity/pan_starrs_on_orbits.txt)).
- **Resonance.** Beside the Sun and the four giant planets, all 60 orbits drawn from the sample keep the angle of Neptune's 3:2 resonance within an arc of 48 to 57 degrees for 10 million years. Pluto, the control that librates, keeps an arc of 168 degrees, and Quaoar, the
  control that does not, fills the circle. Ten orbits at half the time step give 50 to 54 degrees ([resonance.txt](blind-s19-ccd4/seasons/resonance.txt), [half step](blind-s19-ccd4/seasons/resonance-half.txt)). These orbits share one narrow sample. Of 200 orbits of the one-season sample with the repaired sampler, 125 stay in the resonance ([resonance-one-season.tsv](blind-s19-ccd4/seasons/resonance-one-season.tsv)), so the claim rests on the longer arc; [the orbit of eight seasons](blind-s19-ccd4-astrometry-results.md) carries it, with 200 of 200.
- **Brightness.** The stack assumes one round Gaussian a filter; the star images are wider, and the injected bodies have the same Gaussian and could not show it. Scaled exposure by exposure by what the filter reads for stars of the same cutouts, with the stack's own weights, Pan-STARRS1 gives g 22.74 +- 0.19,
  r 22.22 +- 0.13, i 21.79 +- 0.17 and z 21.80 +- 0.14, with g - r = 0.51 +- 0.23 ([star-calibration.tsv](blind-s19-ccd4/ps1/star-calibration.tsv), [by exposure](blind-s19-ccd4/ps1/star-calibration-exposures.tsv)). The errors carry the measured spread of S, 1.28, and the scatter of the star losses; leaving out one night at a time moves g - r by 0.26, the larger of the two and the error to use; i rests on 5 exposures with 11 stars, all of wide seeing. The three ZTF seasons read r 22.28 +- 0.06, 22.03 +- 0.11 and 22.23 +- 0.08, of which the
  injections of the two searches lose 0.07 and 0.13 mag, and g - r 0.80 +- 0.15, 0.52 +- 0.19 and 0.61 +- 0.19, whose weighted mean is 0.67 +- 0.10. The surveys agree. The brightest season is the one in which the body was found, as selection makes likely; the 0.2 mag between seasons is about two standard errors.

## Is it known

- **Catalogs.** None of 9,572 orbits beyond 20 au in the Minor Planet Center's file of 2026-12-26 is this body. The nearest on the sky on 2019-12-11 is 2019 BX15 at 0.93 degrees, 8.6 au farther out. An object with a short arc can be far from its nominal place in 2019, so each of the 4,475 objects beyond 20 au seen at one opposition is compared with the body on the night it was last seen: the nearest is 2024 XC48 at 8.9 degrees, and 2004 UF10, 2004 TW357 and 2000 YQ142, whose nominal
  semimajor axes are near the body's, stood 11.4, 12.1 and 13.7 degrees away ([short_arc_objects.txt](blind-s19-ccd4/identity/short_arc_objects.txt)). The same comparison without the limit of 20 au, over 216,797 objects of one opposition or a short arc, finds none within 3 degrees that moves like the body ([all_short_arcs.py](blind-s19-ccd4/identity/all_short_arcs.py)). An object whose recorded date is wrong would pass this check.
- **Unlinked detections.** The Center's file of isolated tracklets (8,926,373 lines, 2026-12-27) has 820,389 observations since 1996 in the sky the body crosses. One tracklet lies within 108 arcsec plus five standard errors of the track: V00524 of 2004-09-18, magnitude 18.5, which moves east at 2.9 arcsec an hour where the body moves west at 1.8. Five tracklets planted on the track, of 1997, 2006, 2014, 2022 and 2024, are all found ([isolated_tracklets.txt](blind-s19-ccd4/identity/isolated_tracklets.txt), [planted_tracklets.txt](blind-s19-ccd4/identity/planted_tracklets.txt); the scripts and the digests of both files stand beside them).
- **Limits.** Private survey lists are not public. Nothing here has been reported to the Minor Planet Center, and no designation is claimed.

## Other public images of the track

The image search of the CADC (Canada) lists images from December 2005 to January 2023: SDSS (5, December 2005), Pan-STARRS1 (131), NEWFIRM on the Kitt Peak 4 m (23, infrared, November 2013), WISE (228, too shallow), Tautenburg (4, January 2023) and ZTF. The archive of the Palomar Transient Factory, which that search leaves out, holds three R images on two nights, in January 2011 and February 2014, whose corners enclose the body ([palomar_images.txt](blind-s19-ccd4/identity/palomar_images.txt)). ZTF's own archive runs from 2018 to October 2025. The body is now measured
from 2010 to 2014 and [from 2018 to 2025](blind-s19-ccd4-astrometry-results.md); the other images are unread ([image_search.tsv](blind-s19-ccd4/identity/image_search.tsv), [palomar_images.txt](blind-s19-ccd4/identity/palomar_images.txt)).
