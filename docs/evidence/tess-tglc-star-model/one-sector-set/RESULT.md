# Where one peak of sector 45 can lie in sector 19

A peak of one sector fixes a direction and a motion. This work finds every place in sector 19 that the allowed orbits
of such a peak reach, tests it on four known bodies, and applies it to the forward peak (323, 169) of sector 45, score
7.43. That peak has no body on record. Sector 19 holds no peak of unusual height among its places. The record is
[PREDICTIONS-one-sector-set.md](../PREDICTIONS-one-sector-set.md) and the numbers are in [reading.txt](reading.txt).

| | Prediction | Result | |
|---|---|---|---|
| O-1 | the true place of 2003 UP292 is in its set | chi-square 0.13, under 4; the other three 0.04 to 0.55 | holds |
| O-2 | at least 0.90 of planted true places are in the set | 836 of 836 | holds |
| O-3 | 2003 UP292 misses its link by its motion in sector 45 | by its motion in sector 19: north off by 2.80 arcsec a day | fails |
| O-4 | at least half of the lead's orbits lie on CCDs 3 and 4 | 0.96 | holds |
| O-5 | the best forward link of the lead is not unusual | 5.35, as high for 0.093 of 117 null peaks | holds |

A first computation kept orbits that the linker forbids and gave 0.79 for O-4 and 0.089 of 123 for O-5. An outside
reader found it, and every table was made again.

## The peak at (323, 169)

- **Its orbits run from 63.2 to 85.7 au,** and 0.96 of those with the measured motion reach CCD 4 of sector 19. With
  the errors of the motion the allowed places cover 0.6 percent of that CCD.
- **The best peak there has a score of 5.35.** Bodies planted in both sectors pass that in sector 19 in 0.37 of cases
  at the faintest brightness and in 0.69, 0.76 and 0.94 at the three others ([numbers](../faint-motion/reading.txt)).
  A score of 7.4 in sector 45 comes from the faintest in 0.06 of cases and from each of the others in 0.23 to 0.26. So
  sector 19 speaks against the peak and does not settle it. This takes the body to be as bright in both sectors, does
  not weigh that faint bodies outnumber bright ones, and does not ask whether its peak would link.
- **A bright star may give a part of it.** The path passes a star of G 8.89. The bins within 3, 5 and 8 pixels of it
  hold 2.1 to 2.3 standard deviations more signal than a body of steady brightness would leave there, and without the
  last the score before the null is taken off falls from 9.47 to 7.42, where 8.46 is expected
  ([table](../peak-trace/stars.tsv)). The three radii share their bins and were chosen after the fact.
- **It stays a lead, a weaker one.** One sector gives no second look, and chance expects 0.16 to 0.36 peaks as high
  ([sector 45](../sector-45/RESULT.md)).

## Why 2003 UP292 does not link to itself

The linker keeps one motion of each peak and gives it a scatter of 1.05 arcsec a day a component. In sector 19 the
score of 2003 UP292 hardly changes with the north motion: 6.15 at the listed one, 5.83 at the true one, 2.8 arcsec a
day away. The signal lies along the whole path and no bin stands out ([trace](../peak-trace/19.json)). The search took
the higher end of flat ground, and the linker, which does not know how flat it is, refused the pair.

Bodies planted in the real images say how common that is. The first ones stood on the centers of pixels without a
motion of their own ([record](../PREDICTIONS-faint-motion.md)); the second ones lie between pixels and move at orbital
speed ([record](../PREDICTIONS-moving-bodies.md)).

| | Prediction | Result | |
|---|---|---|---|
| F-1 | at score 5.5 to 6.5 the error has a root mean square of 1.05 or more | 0.89 at rest | fails |
| F-2 | at least 0.05 of them are off by 2.8 or more | 0.009 at rest | fails |
| F-3 | bodies at 28 au err no more than 1.5 times the others | 0.79 against 0.81 | holds |
| F-4 | the error falls with the score | 0.62 and 0.57 at 7.5 and more | holds |
| M-1 | under 0.05 are off by 2.8 or more | 0.033 of 244 moving bodies | holds |
| M-2 | at least 0.05 of planted pairs lose as much score as 2003 UP292 | 6.44 lost, as much for 0.21 to 0.22 | holds |
| M-3 | at most 0.01 of them lose as much as the linked pair | 17.32 lost, as much for 0.009 to 0.016 | open |

- **As a loss of score the miss is an ordinary one,** by M-2. One planted pair in five loses as much as 2003 UP292.
  The loss is what the two squared scores together drop from their peaks to the best orbit through both places, and
  that orbit lies at 27.5 au here, against 27.9 at JPL.
- **The linker would refuse 0.16 of the planted pairs,** and 0.07 miss as far as the 7.59 of 2003 UP292. This is
  exploratory: it was added after the record, and it models the linker by the errors of motion alone, which gives 7.59
  for 2003 UP292 too. Most refusals come from the errors of sector 45, 0.10 alone against 0.03 for those of sector 19,
  where 2003 UP292 has its large one.
- **That a linker on the surfaces would keep more bodies is an inference.** It is not built, and how many chance pairs
  it would let in is not measured.
- **An error of 2.8 arcsec a day is rare in sector 19,** 0.007 at score 5.5 to 6.5, and less so in sector 45, 0.065,
  where the root mean square is 1.30 and above the scatter of the linker. The 0.033 of M-1 joins the two.
- **The start of the trials at 30 au and faintness alone do not explain it,** by F-1 to F-3.
- **The linked pair (827, 446) and (714, 978) is not struck by the same test.** One planted body of 143 has its peak
  beyond the surface, so the share is a range about the 0.01 of the rule. To read that body would not settle it, since
  137 and 143 bodies crossed do not resolve a share of 0.01. [The ZTF stack](../ztf-linked-pair/RESULT.md) is the
  stronger evidence against the pair.

An earlier comparison is withdrawn. [It](../PREDICTIONS-score-surface.md) read planted bodies at their true motions
and the real pairs at their best orbits, which favors U-2, and its surfaces ended at 6 arcsec a day. U-1 holds. U-2 is
replaced by M-2. U-3, at 0.0014 to 0.0124 against 0.01, is undecided on that reading and replaced by M-3.

## Limits

- The set is found on 29,029 pairs of distance and radial speed from 13.5 to 1,000 au, where the record had 26,129
  from 15 to 200 au. The place moves with the error of the motion by a linear step, which a reader checked on 1,145
  orbits near the edge of the set: the chi-square is off by 0.0005 at most and the place by 0.14 arcsec. The cover is
  read every 16 pixels.
- A planted pair joins two bodies that lie elsewhere on the CCDs. It has the orbits of the real pair, moved to its own
  true motions, and not orbits through its own places.
