# Single Subaru exposures of 2016 show (2015 AB309) where the ZTF orbit puts it

[Prediction](PREDICTIONS-ab309-hsc-frames.md), code [ab309_hsc_frames.py](ab309_hsc_frames.py), tables [ab309-hsc-frames/](ab309-hsc-frames/),
text [report.txt](ab309-hsc-frames/report.txt).

All 21 exposures of 2016-10-06, 2016-10-07 and 2016-11-24 that hold the place of the best ZTF orbit show a star within 0.1 arcsec of it, and the place of the catalogued orbit, 12
arcsec away, is empty. One exposure of 100 s is enough. One orbit fits the published and the Subaru places, and an orbit fitted without either month predicts every exposure of that month to 0.09 arcsec.

| Set | Exposures | S at the ZTF orbit | Largest of the control boxes | S at the catalogued orbit |
|---|---|---|---|---|
| Y, 2016-10-06 | 2 | 17.6 | 8.2 | 2.1 |
| Y, 2016-10-07 | 5 | 53.1 | 17.7 | 1.2 |
| z, 2016-11-24, early | 6 | 84.3 | 5.9 | 1.7 |
| z, 2016-11-24, late | 8 | 18.4 | 11.5 | 0.9 |

| Id | Prediction | Measured | Verdict |
|---|---|---|---|
| HF-1 | at least 54 of 60 planted bodies above the largest control box, z early and z late | 58 and 59 | holds |
| HF-2 | the ZTF box above every control box in z early, z late and Y of 2016-10-07 | all three | holds |
| HF-3 | the catalogued orbit's box above the largest control box in no group | none of four | holds |
| HF-4 | the three places within 0.3 arcsec of each other and 1 arcsec of the orbit | largest pair 0.50 arcsec; 0.42 from the orbit at most | fails |
| HF-5 | at least 8 of 14 single z exposures at S 5 within 0.3 arcsec of their group | 9 against the home-box place of the group, one of them at 0.3; 8 against its median fitted place; 7 against the orbit | holds as written, which names the group's place |
| HF-6 | z 21.8 to 22.7 in both groups, equal within 0.3 | 22.06 and 22.71 | fails |
| HO-1 | published places at 0.25 arcsec rms an axis or less, Subaru places at 0.05 or less | 0.141 and 0.017 | holds |
| HO-2 | the orbit without a stack within 1 arcsec of the ZTF orbit in 2010 to 2013 and 0.5 in 2018 and 2019 | 4.1 and 1.1, at errors of the fit of 2.1 and 1.0 | fails on both bounds, within two errors |
| HO-3 | November places moved by 1 arcsec to any side raise chi-square by 50 | by 104 to 1433 | holds |
| HL-1 | the orbit without one month of Subaru places puts that month within 3 of its errors | medians 0.43 and 0.09 errors, 0.065 and 0.009 arcsec; the worst single exposure 1.06 errors, 0.086 arcsec | holds |
| HL-2 | the plates agree with Gaia DR3 within 0.05 arcsec an axis in all 21 exposures, from 10 stars or more | 0.021 at most, from 13 to 49 stars | holds |
| HL-3 | the plates of October and November agree within 0.05 arcsec | within 0.01 in the median | holds |

## Changes after the home boxes were opened

The numbers above come from a repaired program. The first run, as registered, stands in commits 2267fba91 (controls) and dcd499cb7 (home boxes). No verdict differs.

- **Masked pixels had weight.** A Fourier convolution leaves up to 1e-13 where the true weight is zero, and the program counted that as sky. The median weight fell, and thin edges of
  masked regions entered. The filter now runs along each axis in turn and leaves zero. Largest control box: z early 6.40 to 5.94, z late 11.72 to 11.52. Home box of z late: 22.2 to 18.4.
- **The box of the catalogued orbit stood off its center**, by 0.95 arcsec in Y and 0.47 in z, since one mean offset served all nights. It now follows that orbit: 1.66 to 1.24 in Y of 2016-10-07,
  1.48 to 1.70 in z early.
- **A single exposure had no floor on its weight**, which gave one masked exposure a magnitude of 20.70. It now has a quarter of the median weight of its own control boxes.
- **The errors in centers.tsv** took the noise of the variance plane alone. They now grow where a fit scatters by more: 0.004 to 0.024 arcsec became 0.005 to 0.027.
- The rest of the rewrite is for speed (plate map by polynomial, partial reads, one read for three jobs); every table kept its bytes across it.

**Why HF-4 and HF-6 fail** (read after the home boxes). In the late z group the body passes a bright star some 4 arcsec away in the images. The early exposures show that star, so the statistic takes
out the pixels about it, and with them 30 to 93 percent of the body's light; the largest S then stands on the edge of the hole, off the body, and reads too faint. A round star fitted to each exposure
with nothing taken out ([centers.tsv](ab309-hsc-frames/centers.tsv)) gives 0.096 arcsec as the largest distance of the 21 places from the orbit, and median z 21.88 early and 22.00 late.

## One orbit

[orbit-fits.tsv](ab309-hsc-frames/orbit-fits.tsv), residuals [orbit-residuals.tsv](ab309-hsc-frames/orbit-residuals.tsv). "Gap" is the largest distance from the best ZTF orbit, over the nights of the
Pan-STARRS exposures and over a grid of 30 days from 2018-08 to 2019-12; its error is along both axes together.

| Places fitted | Chi-square, terms | Gap in 2010 to 2013 | Gap in 2018 and 2019 |
|---|---|---|---|
| published alone | 15.0, 36 | 160 (error 76) | 124 (error 61) |
| published and Subaru | 25.8, 78 | 4.1 (error 2.1) | 1.1 (error 1.0) |
| published, Subaru and two places of the ZTF orbit | 33.5, 82 | 1.1 (error 0.8) | 0.3 (error 0.4) |

The second row uses no stacked image. The third was added after the second was read. Its two places are those of the ZTF orbit, which both stacks follow, at the middle night of each, at an assumed error of 0.3 arcsec; they
are not measured in a stack. It asks whether the published and Subaru places allow an orbit that close to the ZTF one, and they do. Chi-square lies well below the number of terms in
each row, so the errors assumed for the places, 0.2 and 0.05 arcsec, are too large; scaled to the scatter, the gap of 4.1 is 3.4 errors. The best ZTF orbit is a member of a finite set of trial orbits, not
a fit, and its own rms is 0.20 arcsec on the published places and 0.04 on the Subaru ones.

[left-out.tsv](ab309-hsc-frames/left-out.tsv) asks more of the orbit, since it predicts places that the fit has not seen: October alone puts November 0.009 arcsec from where it was found, and November alone puts
October 0.065 arcsec away, in the median; the worst single exposures miss by 0.058 and 0.086. The catalogued orbit misses the months by 11.8 and 12.4. The nights of the Pan-STARRS span begin on 2009-12-09; the planets'
tables first used began on 2010-01-01 and were extrapolated to it, which changed no distance by more than 0.02 arcsec. They now begin in 2009-11, and a date outside them is refused.

## Plates, clock and neighbors

- **Plates.** [plates.tsv](ab309-hsc-frames/plates.tsv): medians over Gaia stars of G 18 to 21 on the same CCD are -0.021 to -0.002 arcsec east and -0.001 to 0.018 north.
- **Clock.** The start and end times used are UTC: in the two headers read they equal the header's UT to 0.01 s, and the header's mean time, marked TAI, is 36 s later.
- **Neighbors.** The service SkyBoT of IMCCE, asked on 2027-01-01, lists within 300 arcsec at the three dates this body on its own catalogued orbit, 15 arcsec off, and one other: 2011 GC104 in November, 97 arcsec or
  more away and ten times as fast. Its answers were read and not retained.

## Limits

- **Positions.** The errors in centers.tsv are for one axis and the fit alone: 0.005 to 0.027 arcsec. Exposures of one night share reference stars. Against the ZTF orbit the medians of the three nights are 0.077, 0.078
  and 0.032 arcsec, with October and November 0.1 arcsec apart; the fitted orbit takes that step up, so it belongs to the trial orbit.
- **Brightness.** A round Gaussian misses light in the wings: the home boxes read 0.2 mag fainter than the fits in Y of 2016-10-07 and the early z group.
- The highest control boxes, seen in the images, hold what the mask misses: in Y of 2016-10-07 faint sources that the two shallower exposures of the night before do not show, in the late z group the wings of bright
  stars. They raise the bar and were left in.
- The control boxes of a group share its exposures and their masks, so they are fewer than 824 independent trials.
- The box of the catalogued orbit asks about one track in a wide ellipse. That it is empty rules out that track alone.
- Nothing was sent to the Minor Planet Center.
- The images are from the HSC Legacy Archive, which serves registered users for science and teaching; the tables here hold measured values, sizes and digests, and no pixels.

This work is based in part on data from the Hyper Suprime-Cam Legacy Archive (HSCLA), which is operated by the Subaru Telescope. The original data
in HSCLA was collected at the Subaru Telescope and retrieved from the HSC data archive system, which is operated by the Subaru Telescope and Astronomy
Data Center at National Astronomical Observatory of Japan.
