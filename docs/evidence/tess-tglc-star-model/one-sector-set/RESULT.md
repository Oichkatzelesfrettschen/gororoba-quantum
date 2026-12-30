# Where one peak of sector 45 can lie in sector 19

A peak of one sector fixes a direction and a motion. This work finds every place in sector 19 that the allowed orbits
of such a peak reach, tests it on four known bodies, and applies it to the forward peak (323, 169) of sector 45, score
7.43. That peak has no body on record. Sector 19 holds no peak of unusual height among its places. The record is
[PREDICTIONS-one-sector-set.md](../PREDICTIONS-one-sector-set.md) and the numbers are in [reading.txt](reading.txt).

| | Prediction | Result | |
|---|---|---|---|
| O-1 | the true place of 2003 UP292 is in its set | chi-square 0.10, under 4; the other three 0.04 to 0.54 | holds |
| O-2 | at least 0.90 of planted true places are in the set | 836 of 836 | holds |
| O-3 | 2003 UP292 misses its link by its motion in sector 45 | by its motion in sector 19: north off by 2.80 arcsec a day | fails |
| O-4 | at least half of the lead's orbits lie on CCDs 3 and 4 | 0.79 | holds |
| O-5 | the best forward link of the lead is not unusual | 5.35, as high for 0.089 of 123 null peaks | holds |

## The peak at (323, 169)

- **Its orbits run from 64.9 to 83.4 au,** and 0.79 of them reach CCD 4 of sector 19. The errors of the motion widen
  the places to 1.2 percent of that CCD.
- **The best peak there has a score of 5.35.** Of the bodies planted in both sectors at the same brightness, those
  that score 7.0 to 7.8 in sector 45 pass 5.35 in sector 19 in 0.73 of cases ([numbers](../faint-motion/reading.txt)).
  So sector 19 speaks against the peak and does not settle it: a body stays unseen there in about 0.43 of cases, off
  the CCD or under the noise.
- **Light of a star does not explain it.** The path passes a star of G 8.89. The score without the 16 bins within 3
  pixels of it is 9.33 before the null is taken off, and 9.46 is what the same path would keep by its weight. The two
  orbits of the sector give 6.91 and 6.49 apart ([star](../peak-trace/stars.tsv), [trace](../peak-trace/45.json)).
- **It stays a lead.** One sector gives no second look, and chance expects 0.16 to 0.36 peaks as high ([sector
  45](../sector-45/RESULT.md)).

## Why 2003 UP292 does not link to itself

The linker gives every motion a scatter of 1.05 arcsec a day a component. Three causes were tested with bodies planted
in the real images ([record](../PREDICTIONS-faint-motion.md), [numbers](../faint-motion/reading.txt)).

- **Faintness is not the cause.** At score 5.5 to 6.5 the root mean square of the error is 0.89 arcsec a day over 219
  bodies, and 0.9 percent are off by 2.8 or more. F-1 and F-2 fail, and the scatter of the linker stands.
- **The start of the trials at 30 au is not the cause.** Bodies at 28 au have 0.79, the others 0.81. F-3 holds, and so
  does F-4: the error falls to 0.62 at score 7.5 to 9.
- **No bin or star stands out at its place.** The [trace](../peak-trace/19.json) shows signal along the whole path.
  The score there hardly changes with the north motion: 6.15 at the listed one, 5.83 at the true one.

So the score is flat there, and noise picks one end of the flat part. The linker keeps that one motion and drops the
rest. [A second record](../PREDICTIONS-score-surface.md) asks what a pair loses of its two squared scores at the best
orbit through both places, and compares that with 219 planted bodies of score 5.5 to 6.5 at their true motions.

| | Prediction | Result | |
|---|---|---|---|
| U-1 | the median loss of two planted bodies is under 8 | 5.81 | holds |
| U-2 | at least 0.05 of them lose as much as 2003 UP292 | 6.44 lost at 27.5 au, JPL 27.9; as much for 0.42 | holds |
| U-3 | at most 0.01 of them lose as much as the linked pair | 17.32 lost; as much for 0.0124 | fails |

- **2003 UP292 is an ordinary faint body for the two surfaces.** The orbit they like best lies 0.4 au from the true
  distance, so the miss belongs to the linker and not to the body or its sky.
- **The linked pair (827, 446) and (714, 978) is weakened by them and not struck.** The rule set 0.01 before the run.
  One planted body of sector 45, of 91, loses 38 by itself and makes nearly all of the share. [The ZTF
  stack](../ztf-linked-pair/RESULT.md) is what speaks against the pair.
- **A linker that reads both surfaces is the way to keep bodies like this one.** It is not built, and whether it lets
  in more chance links is not measured.
