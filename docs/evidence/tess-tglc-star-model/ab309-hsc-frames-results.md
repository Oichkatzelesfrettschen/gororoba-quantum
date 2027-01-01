# Single Subaru exposures of 2016 show (2015 AB309) where the ZTF orbit puts it

[Prediction](PREDICTIONS-ab309-hsc-frames.md), code [ab309_hsc_frames.py](ab309_hsc_frames.py), tables [ab309-hsc-frames/](ab309-hsc-frames/),
text [report.txt](ab309-hsc-frames/report.txt).

The lost body stands within 0.1 arcsec of the best ZTF orbit in all 21 exposures of 2016-10-06, 2016-10-07 and 2016-11-24 that hold its place, and the place of the catalogued
orbit, 12 arcsec away, is empty. Stacks of other surveys had to add 19 and more exposures to see it; here one exposure of 100 s is enough.

| Set | Exposures | S at the ZTF orbit | Largest of the control boxes | S at the catalogued orbit |
|---|---|---|---|---|
| Y, 2016-10-06 | 2 | 17.6 | 8.2 | 2.1 |
| Y, 2016-10-07 | 5 | 53.1 | 17.7 | 1.7 |
| z, 2016-11-24, early | 6 | 84.3 | 6.4 | 1.5 |
| z, 2016-11-24, late | 8 | 22.2 | 11.7 | 0.8 |

| Id | Prediction | Measured | Verdict |
|---|---|---|---|
| HF-1 | at least 54 of 60 planted bodies above the largest control box, z early and z late | 58 and 59 | holds |
| HF-2 | the ZTF box above every control box in z early, z late and Y of 2016-10-07 | all three | holds |
| HF-3 | the catalogued orbit's box above the largest control box in no group | none of four | holds |
| HF-4 | the three places within 0.3 arcsec of each other and 1 arcsec of the orbit | largest pair 0.36 arcsec; 0.32 from the orbit at most | fails |
| HF-5 | at least 8 of 14 single z exposures at S 5 within 0.3 arcsec of their group | 9 | holds |
| HF-6 | z 21.8 to 22.7 in both groups, equal within 0.3 | 22.06 and 22.52 | fails |

**Why HF-4 and HF-6 fail** (read after the home boxes). In the late z group the body passes 4 arcsec from a bright star. The early exposures show that star, so the
statistic takes out the pixels about it, and with them 30 to 93 percent of the body's light. A round star fitted to each exposure with nothing taken out
([centers.tsv](ab309-hsc-frames/centers.tsv)) gives 0.096 arcsec as the largest distance of the 21 places from the orbit, and median z 21.88 early and 22.00 late.

## What it means

- **The identification.** ZTF of 2018 and 2019, Pan-STARRS of 2010 to 2013 and Subaru of 2016 show one body on one orbit. The Subaru places need no stack and no family of orbits.
- **Positions.** Fitted errors are 0.004 to 0.024 arcsec from noise alone. The exposures of one night share their reference stars, so the medians by night, 0.08 and 0.04
  arcsec from the orbit, show the error that is left.
- **Motion.** Between the two z groups the body moves 18 arcsec along the predicted line, and its earlier place is empty in the later group.

## Limits

- The highest control boxes, seen in the images, hold what the mask misses: in Y of 2016-10-07 faint sources that the two shallower exposures of the night before do not show, in
  the late z group the wings of bright stars. They raise the bar and were left in.
- The control boxes of a group share its exposures and their masks, so they are fewer than 824 independent trials.
- Three of 24 listed exposures put the place in a gap between CCDs or off the field.
- No orbit was fitted to the new places, and nothing was sent to the Minor Planet Center.
- The images are from the HSC Legacy Archive, which serves registered users for science and teaching; the tables here hold measured values, sizes and digests, and no pixels.

This work is based in part on data from the Hyper Suprime-Cam Legacy Archive (HSCLA), which is operated by the Subaru Telescope. The original data
in HSCLA was collected at the Subaru Telescope and retrieved from the HSC data archive system, which is operated by the Subaru Telescope and Astronomy
Data Center at National Astronomical Observatory of Japan.
