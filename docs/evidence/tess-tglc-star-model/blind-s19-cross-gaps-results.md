# The sector 20 read at the gaps of its real orbit family: results

[Predictions](PREDICTIONS-blind-s19-cross-gaps.md) in three records, [tables](blind-s19-cam3-ccd2/family-gaps/),
[summary](blind-s19-cam3-ccd2/family-gaps/summary.txt), `blind_s19_cross_gaps.py report OUT --check`.

A body between the 84 orbits of the family scores as one on them, in the median and in the sum over the bodies. That includes the 34
loosest of 3,000 orbits, 0.51 to 1.05 px from any member, two of them beyond 0.9 px. A single orbit can lose up to a tenth and
another gain as much. The flux limit of the sector 20 read therefore needs no correction for the gaps.

It needs one for its sample. The read finds 31 of 48 orbits at 0.50 e/s, 39 at 0.60 and 45 at 0.70, and the rule asks for three
in four. The rule as recorded here before the last three fluxes returns 0.60 e/s. At that flux the margin is smaller than the
spread among the 16 places, so this result rests the exclusion on 0.70 e/s, a stricter choice made after the counts were known:
45 of 48, and all three orbits at 15 of the 16 places. The earlier record said 0.50. All seven predictions hold.

A gain is the score of a body less the score of its place without one.

| Flux, e/s | Orbits | Gap, px: median, largest | Summed gain between over on members | Found: between, on members | Share of places, standard error |
|---:|---|---|---:|---:|---:|
| 0.26 | 48 | 0.22, 0.42 | 0.990 | 9, 6 | 0.19, 0.08 |
| 0.40 | 48 | 0.22, 0.42 | 1.001 | 23, 23 | 0.48, 0.12 |
| 0.50 | 48 | 0.22, 0.42 | 1.001 | 31, 32 | 0.65, 0.10 |
| 0.60 | 48 | 0.22, 0.42 | 1.006 | 39, 40 | 0.81, 0.09 |
| 0.70 | 48 | 0.22, 0.42 | 1.006 | 45, 44 | 0.94, 0.06 |
| 0.80 | 48 | 0.22, 0.42 | 1.010 | 45, 45 | 0.94, 0.06 |
| 0.50 | the 34 of 3,000 at least 0.5 px from every member | 0.62, 1.05 | 1.033 | 24, 25 | 0.69, 0.11 |

A stand-in from sector 19 with the members near each body removed, 0.50 e/s, 48 bodies:

| Removed within | A member and its nine pixel steps removed: summed gain left | From the tracks alone | Formula at that gap | Found |
|---:|---:|---:|---:|---:|
| none | 1 | 1 | 1 | 43 |
| 0.25 px | 1.000 | 1.000 | 0.972 | 43 |
| 0.50 px | 0.999 | 0.997 | 0.905 | 43 |
| 0.75 px | 0.986 | 0.990 | 0.803 | 43 |
| 1.00 px | 0.934 | 0.961 | 0.675 | 39 |

| Id | Verdict |
|---|---|
| GL-1, median ratio of the scores of a pair between 0.97 and 1.03 at 0.26, 0.40 and 0.50 e/s | holds, 0.991 to 0.994 |
| GL-2, the two arms differ by at most 10 of 144 | holds, 63 and 61 |
| GL-3, at least 0.95 of the score left with every member within 1 px removed | holds, 0.996 |
| GL-4, response of 3,000 orbits: median 0.99 to 1.01, 5th percentile at least 0.94 | holds, 1.001 and 0.953 |
| GL-5, at least 36 of 48 at 0.70 e/s | holds, 45 |
| GL-6, summed gain of the 34 loosest orbits at least 0.93 of that on members | holds, 1.033 |
| GL-7, summed gain at least 0.90 with each member and its pixel steps within 1 px removed | holds, 0.934 |

GL-2 is weak alone: both arms share place, noise and threshold, and 138 of the 144 pairs agree because the place passes or fails
both. The gains carry the statement. GL-5 could hardly fail either, since 23 and
31 at 0.40 and 0.50 e/s were known. In a harsher family, with no member or pixel step of one within 1 px, the loss is 7
percent, where the formula gives 32.

GL-5 was recorded after GL-1 to GL-4 were read, and GL-6 and GL-7 after a reviewer found GL-3 weak: a member removed there can
leave a near copy one pixel aside, and a ratio of scores hides a loss under the score of the empty place.

## Why the formula overstates the loss

The formula exp(-d^2 / 2.56) takes the distance d of the worst bin for the whole track and a member that is followed exactly. The
medians from the tracks alone:

| Step | 3,000 orbits | The 34 loosest |
|---|---:|---:|
| Formula at the gap | 0.977 | 0.862 |
| All bins in place of the worst | 0.988 | 0.929 |
| The whole pixels of the nearest member's path, over what they keep of a body on that member | 0.991 | 1.020 |
| With the nine pixel steps and the other shift sequences | 1.001 | 1.020 |

The prediction's 1.014 for the 34 is the ratio of the sums, not the median.

The read stacks whole pixels, so a body on a member already keeps only 0.888 of a perfect match (0.896 for the members nearest the
34). A body between members is often as close to that stepped path as the member is, and the flux limit from injections on
members has this loss in it. The pixel steps and the other sequences add one percent over all orbits and none for the 34.

## Limits

- The place at (16, 16) recovers none of its three orbits at any flux up to 0.80 e/s, so nothing is excluded there.
- The 48 orbits share 16 places of one cutout, and the place decides more than the orbit: at 0.50 e/s eight places recover all
  three orbits and three recover none. The rule was written for 12 of 16 on members' tracks, and its use on 48 drawn orbits was
  chosen after the count at 0.50 e/s was known.
- The losses lie on one side. At 0.60 e/s the rows above the family's place recover 13 of 21 and those below 20 of 21. The upper
  rows are the contaminated ones of the [cutout results](blind-s19-cam3-ccd2-cross-sector-results.md).
- The exclusion holds for the places injected, 16 px from the family's own. The read of the own place stays as it was, not seen at
  p 0.24, and the controls there decide no flux.
- The sector 19 cutout gives the peak 0.26 e/s, where the read finds 9 of 48. The read says nothing about a body that faint.
- The orbits are drawn evenly in the family's unit cube, which is no population of real bodies. The bodies are Gaussians of the
  search's own width. The masked cutout and the time-reversed pass were not read between members.
