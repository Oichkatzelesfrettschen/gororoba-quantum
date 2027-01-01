# The blur width of eight known bodies: results

These results score [PREDICTIONS-po175-joint-width.md](PREDICTIONS-po175-joint-width.md) and [PREDICTIONS-po175-body-width.md](PREDICTIONS-po175-body-width.md), which share one read of sectors 59 and 86.

**The verdict of both is "undecided".** The eight real bodies read 0.03 px wider than planted stars of the same height (95 percent interval -0.06 to 0.11 px). The limit at which the joint score of height and width loses its gain over the map rule is 0.075 px, inside that interval.

| Stack | Bodies | Height | Width, px | Planted width, px | Excess, px (95 percent) | Call |
|---|---:|---:|---:|---:|---|---|
| all | 8 | 19.3 | 0.99 | 0.96 | 0.03 (-0.06 to 0.11) | undecided |
| without 2003 VS2 | 7 | 14.2 | 1.00 | 0.98 | 0.02 (-0.09 to 0.09) | undecided |
| sector 59 alone | 3 | 14.5 | 0.96 | 0.94 | 0.02 (-0.07 to 0.13) | undecided |
| sector 86 alone, the earlier record | 5 | 13.5 | 1.06 | 1.02 | 0.04 (-0.08 to 0.12) | undecided |

The last two rows share no reading, and the second holds seven of the eight of the first. The raw calls and those under the height rule are the same in every row, and the stack without 2003 VS2 contradicts nothing. The rules added after the exploratory run therefore changed nothing.

## The predictions

| ID | Quantity | Predicted | Read | |
|---|---|---|---|---|
| J-1 | height of the stack of eight | 12.9 to 34 | 19.3 | holds |
| J-2 | excess of the stack of eight, px | -0.09 to 0.08 | 0.03 | holds |
| J-3 | excess without 2003 VS2, px | -0.14 to 0.11 | 0.02 | holds |
| J-4 | height of 2003 VS2 alone | 11.1 to 32 | 13.0 | holds |
| J-5 | excess of 2003 VS2 alone, px | -0.09 to 0.07 | 0.02 | holds |
| J-6 | verdict | undecided, 3 in 5; stands, 2 in 5 | undecided | the likelier one |
| B-1 | height of the stack of five | 4.8 to 13.6 | 13.5 | holds, near the upper end |
| B-2 | excess of the stack of five, px | -0.18 to 0.12 | 0.04 | holds |
| B-3 | verdict of the five | undecided, 4 in 5; stands, 1 in 5 | undecided | the likelier one |
| B-4 | height of 2011 UD63 alone | 4.0 to 11.3 | 9.5 | holds |
| B-5 | excess of 2011 UD63 alone, px | -0.25 to 0.19 | 0.07 | holds |

These do not count as eleven tests. J-1, J-2 and J-3 share most of their light with one another, and the B rows are part of the J rows.

## What it says about the joint score

- At the excess read, the joint score would pass 178 of the 5,208 empty maps of sector 86, the map rule 224 and the height alone 314. At the ends of the interval it would pass 89 and 293 ([verdict.json](blind-s19-ccd3/po175-joint-width/verdict.json)). These counts widen every planted star by the excess and by 0.01 px for motion, and keep its height; a wider source is also lower. So the gain over the height alone holds across the interval, and the gain over the map rule does not.
- An added width above 0.11 px is outside the interval. On planted stars of sectors 19 and 45 a blur of 0.8 px adds 0.18 to 0.21 px ([exploratory.json](blind-s19-ccd3/po175-joint-width/exploratory.json)), so a blur of that size in every body is disfavored. A blur of 0.5 px adds about 0.08 px and stays possible.
- The bodies are brighter than the sources the joint score is meant for, and 2003 VS2 holds 71 percent of the weight. Without it the excess is the same within its error.

## The bodies alone

Descriptive. The fourth column divides the height by the median of planted stars of the listed light; the last is the excess.

| Body | Sector | Height | Over the listed light | Excess, px (95 percent) |
|---|---:|---:|---:|---|
| 84922 (2003 VS2) | 59 | 13.0 | 0.89 | 0.02 (-0.05 to 0.15) |
| 470443 (2007 XV50) | 59 | 7.6 | 1.90 | -0.07 (-0.18 to 0.02) |
| 757460 (2003 UP292) | 59 | 3.8 | 1.20 | -0.10 (-0.64 to 0.09) |
| 590218 (2011 UD63) | 86 | 9.5 | 1.18 | 0.07 (-0.10 to 0.18) |
| (2023 XA13) | 86 | 7.0 | 1.75 | -0.07 (-0.20 to 0.11) |
| 470443 (2007 XV50) | 86 | 4.4 | 1.64 | -0.05 (-0.34 to 0.19) |
| 15820 (1994 TB) | 86 | 3.9 | 1.38 | 0.00 (-0.15 to 0.19) |
| 523620 (2007 RH283) | 86 | 3.3 | 1.45 | 0.26 (-0.09 to 0.52) |

- Every body gives a reading, each interval holds zero, and no planted place is lost.
- The planted stars of 2007 XV50 and 2003 UP292 in sector 59 stand on other rows. On sector 86 that shift makes such bodies read wider, by 0.02 to 0.16 px. Here they read narrower, so the shift does not explain them. Their intervals hold zero.
- Seven of the eight readings are higher than the listed light gives, and the stack of sector 86 is 1.49 times as high. 2003 VS2, the brightest, is the exception, and the stack of eight comes to 1.09.
- 2007 XV50 stands near planted stars of twice its light in both sectors. *Hypothesis:* its listed magnitude is too faint, or its color makes it brighter in the TESS band than the one color term assumed here. A neighbor would have to stand beside it in both sectors. Magnitudes of this body in two bands would decide between the first two. No rule fixed this reading beforehand.

## The largest risk

The planted stars of sector 59 take their size from sector 86. After the verdict, 20 stars in the boxes opened around 2003 VS2 give a core of 0.789 px with an error of 0.011, where the planted stars had 0.784 ([stars-59.json](blind-s19-ccd3/po175-joint-width/stars-59.json)). That is far under the 0.04 px at which a body is to be named, and it covers the body that holds most of the weight. The share of light in the core is 0.793, where the planted stars had 0.823. On rows read before, planted stars with the measured core and share read 0.007 px wider than those used (error 0.001, [wing.json](blind-s19-ccd3/po175-joint-width/wing.json), after the verdict), so this difference accounts for about a fifth of the excess. The boxes of 2007 XV50 and 2003 UP292 hold no star that the fit accepts, so their star size stays unchecked.

## The one read

- The read runs on 2027-01-01 from 05:10 to 05:30 UTC on a clean checkout of merge commit 3ecb7f346: the low and the high band of sector 86, then sector 59. No run is broken off or repeated.
- The sums were copied off the host and compared by digest before either judgment ran.
- Both `check` commands recompute the verdicts from the retained sums. Records: [po175-joint-width](blind-s19-ccd3/po175-joint-width/) and [po175-body-width](blind-s19-ccd3/po175-body-width/).
- In sector 59, 1,487 of the 1,967 places of a later test of the joint score stay unread.

## What would decide it

*Inference.* An excess near 0.03 px ends as "stands" only when the interval shrinks to about 0.045 px on the upper side, about half of what it is. Brighter bodies alone do not do that: in rehearsal.json the half interval of a stack of eight stays at 0.08 px from the listed light to 2.8 times it. At the same scatter between places it takes three to four times as many independent readings. The other way is a smaller scatter of the width itself.
