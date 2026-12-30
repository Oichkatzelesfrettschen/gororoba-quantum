# Prediction for the places in sector 19 that a peak of sector 45 allows

Recorded 2026-12-30T18:33Z, before any peak or body is given to this method. A run on one test body with a planted error
gave the times; its true place had a chi-square of 0.003.

## Question

A peak of one sector fixes a direction and a motion, and its distance hardly. Projected at its trial distance the
forward peak (323, 169) of sector 45, score 7.43, falls on sector 19, but the same projection misses four known bodies
by 144 to 1,375 px, so the argument was withdrawn ([RESULT](sector-45/RESULT.md)). Which places in sector 19 do all
allowed orbits with its motion reach, does the search of sector 19 cover them, and does a peak there fit?

## Method

[one_sector_set.py](one_sector_set.py) takes 26,129 pairs of distance (15 to 200 au) and radial speed. For each it
solves the velocity that gives the measured motion in sector 45, carries the body to sector 19, and finds how the
place there moves with an error of the motion. Each place then has its own error at each pair, and the least
chi-square over the pairs, at 1.05 arcsec a day, says whether it is in the set: under 4. The orbits are those the
linker allows. With the motion of a sector 19 peak added, the same sum is the chi-square of the linker, and pairs
under 9 go to the linker itself.

- **Bodies.** 2003 VS2, Chaos, 2007 XV50 and 2003 UP292, by their peaks in sector 45. The true motions come from the
  orbit through the JPL places in both sectors.
- **Planted errors.** 38 test bodies of [sector-linking](sector-linking/RESULT.md) carried to sector 45, each with 22
  errors that the search of sector 19 made on planted bodies.
- **The lead** against all 51,200 peaks of the forward and reversed tables of CCDs 3 and 4 of sector 19, less those on
  a catalogued body.
- **Null.** The same for the 200 highest reversed peaks of sector 45. Those with at least half of the lead's share of
  orbits on the two CCDs count.

## Predictions

- **O-1.** The true place of 2003 UP292 is in its set. For the other three this follows from their links and tests the
  code alone.
- **O-2.** At least 90 percent of the planted true places are in the set.
- **O-3.** 2003 UP292 misses its own link by an error of more than 2.1 arcsec a day in one component of the motion in
  sector 45, where its score is the lower one (5.42 against 6.15).
- **O-4.** At least half of the lead's orbits lie on CCDs 3 and 4 of sector 19 together.
- **O-5.** The best forward peak that links to the lead is not unusual: more than 5 percent of the null peaks have one
  as high.

O-5 failing makes a follow-up target of that pair and no detection. O-4 failing means that sector 19 cannot speak
against the lead. If both hold and no peak above the usual height links, the lead is a body only if sector 19 missed
it, which at its score in sector 45 the depth of sector 19 has to be weighed against.
