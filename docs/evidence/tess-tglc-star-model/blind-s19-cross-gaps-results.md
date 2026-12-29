# The sector 20 read at the gaps of its real orbit family: results

[Predictions](PREDICTIONS-blind-s19-cross-gaps.md), [tables](blind-s19-cam3-ccd2/family-gaps/),
[summary](blind-s19-cam3-ccd2/family-gaps/summary.txt), `blind_s19_cross_gaps.py report OUT --check`.

A body between the 84 orbits of the family scores as one on them, so the flux limit of the sector 20 read needs no correction for
the gaps. It needs one for its sample. The read finds 31 of 48 orbits at 0.50 e/s, under the three in four that its rule
asks for, and 39 of 48 at 0.60 e/s. The limit moves from 0.50 to 0.60 e/s. All five predictions hold.

| Flux, e/s | Score between over score on the nearest member, median (5 to 95 percent) | Found of 48: between, on members |
|---:|---|---:|
| 0.26 | 0.994 (0.935 to 1.069) | 9, 6 |
| 0.40 | 0.991 (0.944 to 1.092) | 23, 23 |
| 0.50 | 0.992 (0.946 to 1.101) | 31, 32 |
| 0.60 | 0.998 (0.946 to 1.123) | 39, 40 |
| 0.70 | 1.002 (0.942 to 1.114) | 45, 44 |
| 0.80 | 0.999 (0.950 to 1.107) | 45, 45 |

| Members removed within | Median score left, 48 bodies | From the tracks alone | Formula at that gap | Found of 48 |
|---:|---:|---:|---:|---:|
| none | 1 | 1 | 1 | 41 |
| 0.25 px | 0.999 | 1.000 | 0.970 | 41 |
| 0.50 px | 0.997 | 0.998 | 0.904 | 41 |
| 0.75 px | 0.998 | 0.994 | 0.800 | 41 |
| 1.00 px | 0.996 | 0.988 | 0.676 | 40 |

| Id | Verdict |
|---|---|
| GL-1, median ratio of a pair between 0.97 and 1.03 at 0.26, 0.40 and 0.50 e/s | holds, 0.991 to 0.994 |
| GL-2, the two arms differ by at most 10 of 144 | holds, 63 and 61 |
| GL-3, at least 0.95 of the score left with every member within 1 px removed | holds, 0.996 |
| GL-4, response of 3,000 orbits: median 0.99 to 1.01, 5th percentile at least 0.94 | holds, 1.001 and 0.953 |
| GL-5, at least 36 of 48 at 0.70 e/s, recorded after the first four were read | holds, 45 |

By the decision rule the gaps need no correction: the summed scores of the pairs at 0.50 e/s have a ratio of 1.001.

## Why the formula overstates the loss

The formula exp(-d^2 / 2.56) takes one distance d for the whole track. The gap of the family's rule is the distance in the worst
bin. Most bins lie closer, a steady offset is taken up by the 3 x 3 pixels about each midpoint, and another of the 83 shift
sequences often fits better than that of the nearest member. The tracks alone, without a pixel, predict the loss of the
thinned families to within 1 percent. The worst of the 3,000 orbits keeps 0.904 of its nearest member's response.

## Limits

- The 48 orbits share 16 places and one cutout. At 0.50 e/s the three places at (16, 16), (-16, 16) and (-16, -16) recover none, and
  eight recover all three, so the place decides more than the orbit, and the 48 weigh as fewer.
- The 0.60 e/s is the least injected flux at which 36 of 48 are found. The steps are 0.1 e/s wide.
- The exclusion holds for the places injected, 16 px from the family's own. The read of the own place stays as it was, not seen at
  p 0.24, and the controls there decide no flux.
- The sector 19 cutout gives the peak 0.26 e/s, where the read finds 9 of 48. The read says nothing about a body that faint.
- The orbits are drawn evenly in the family's unit cube, which is no population of real bodies.
