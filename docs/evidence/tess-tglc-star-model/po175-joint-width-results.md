# The blur width of eight known bodies: results

These results score [PREDICTIONS-po175-joint-width.md](PREDICTIONS-po175-joint-width.md) and [PREDICTIONS-po175-body-width.md](PREDICTIONS-po175-body-width.md), which share one read of sectors 59 and 86.

**The verdict of both is "undecided".** The eight real bodies read 0.03 px wider than planted stars of the same height (95 percent interval -0.06 to 0.11 px). The limit at which the joint score of height and width loses its gain over the map rule is 0.075 px, inside that interval: 0.085 px on the empty maps, less 0.01 px for the motion within a bin that the planted stars of those maps leave out.

| Stack | Bodies | Height | Width, px | Planted width, px | Excess, px (95 percent) | Call |
|---|---:|---:|---:|---:|---|---|
| all | 8 | 19.3 | 0.99 | 0.96 | 0.03 (-0.06 to 0.11) | undecided |
| without 2003 VS2 | 7 | 14.2 | 1.00 | 0.98 | 0.02 (-0.09 to 0.09) | undecided |
| sector 59 alone | 3 | 14.5 | 0.96 | 0.94 | 0.02 (-0.07 to 0.13) | undecided |
| sector 86 alone, the earlier record | 5 | 13.5 | 1.06 | 1.02 | 0.04 (-0.08 to 0.12) | undecided |

The last two rows share no reading, and the second holds seven of the eight of the first. The raw calls and those under the height rule are the same in every row, and the stack without 2003 VS2 contradicts nothing. So the veto, and the height rule and brighter planted stars added after the exploratory run, changed no call. The limit on the orbit error, added at the same time, kept 2011 UH413 and 2015 AB309 out before the read; what they would have done is unknown.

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

- The false passes below compare the rules at equal recovery on the 5,208 empty maps of sector 86, with every planted star wider by the excess and by 0.01 px for motion ([after.json](blind-s19-ccd3/po175-joint-width/after.json)). The map rule passes 224 and the height alone 314.

| Excess taken | Joint score, eight bodies | over the height alone (95 percent, outermost of three block shapes) | Joint score, five bodies | over the height alone (the same) |
|---|---:|---:|---:|---:|
| low end | 89 | 0.23 to 0.35 | 79 | 0.20 to 0.31 |
| as read | 178 | 0.48 to 0.63 | 187 | 0.51 to 0.66 |
| high end | 293 | 0.84 to 1.01 | 309 | 0.89 to 1.07 |

- At the excess read the joint score passes fewer maps than the height alone. At the high end the count is still lower, 293 or 309 against 314, but two of three block shapes or all of them let the ratio reach 1, so a gain is not shown. The map rule is better than both there.
- Equal recovery sets the cutoff again for each width. With the cutoff of the old maps the joint score recovers 58 percent at the excess read and 53 at the high end, where the map rule recovers 62. The counts also keep the height of a widened star, and a wider source is lower.
- An added width above 0.11 px is outside the interval. On planted stars of sectors 19 and 45 a blur of 0.8 px adds 0.18 to 0.21 px ([exploratory.json](blind-s19-ccd3/po175-joint-width/exploratory.json)), so a blur of that size in every body is disfavored. A blur of 0.5 px adds about 0.08 px and stays possible.
- The bodies are brighter than the sources the joint score is meant for, and 2003 VS2 holds 71 percent of the weight of the stack. Without it the excess is the same within its error.

## The bodies alone

Descriptive. Height is signal over the noise of the control stars beside the body. The fourth column divides it by the median of the 36 planted stars of the listed light. The fifth is the light, in units of the listed one, at which the median planted star gives the signal of the body ([after.json](blind-s19-ccd3/po175-joint-width/after.json)); the filter clips bright bins, so signal grows more slowly than light. Planted light ends at 2.8 in sector 59 and at 2.0 in sector 86. In sector 59 the planted stars of 2007 XV50 and 2003 UP292 stand on other rows than the bodies.

| Body | Sector | Height | Height over listed | Light over listed | Excess, px (95 percent) |
|---|---:|---:|---:|---:|---|
| 84922 (2003 VS2) | 59 | 13.0 | 0.89 | 1.0 | 0.02 (-0.05 to 0.15) |
| 470443 (2007 XV50) | 59 | 7.6 | 1.90 | 1.6 | -0.07 (-0.18 to 0.02) |
| 757460 (2003 UP292) | 59 | 3.8 | 1.20 | 1.4 | -0.10 (-0.64 to 0.09) |
| 590218 (2011 UD63) | 86 | 9.5 | 1.18 | 1.4 | 0.07 (-0.10 to 0.18) |
| (2023 XA13) | 86 | 7.0 | 1.75 | 2.0 or more | -0.07 (-0.20 to 0.11) |
| 470443 (2007 XV50) | 86 | 4.4 | 1.64 | 2.0 or more | -0.05 (-0.34 to 0.19) |
| 15820 (1994 TB) | 86 | 3.9 | 1.38 | 1.9 | 0.00 (-0.15 to 0.19) |
| 523620 (2007 RH283) | 86 | 3.3 | 1.45 | 1.0 | 0.26 (-0.09 to 0.52) |

- Every body gives a finite peak inside the reach, each interval holds zero, and no planted place is lost. Three bodies stand below 4, the least height at which a stack counts as a reading; they enter through the stack.
- On sector 86, planted stars on other rows make such bodies read wider, by 0.02 to 0.16 px. 2007 XV50 and 2003 UP292 read narrower, so the shift does not explain them. Their intervals hold zero.
- All eight readings give at least the listed light, with a median of 1.5 times. The exploratory stack of sectors 19 and 45 is 1.36 times as high as listed.
- *Hypothesis:* the cause is common. The scale from magnitude to light was fitted on main-belt asteroids of sector 19, camera 1, CCD 3, with one color term. These eight readings are from CCD 4 of other sectors, whose scale may differ. The exploratory fields do not settle it: single bodies stood 1.2 to 1.8 times as high as listed on CCD 4 of sector 19 and 0.8 to 1.6 times on CCD 3 of sector 45, where 2011 UH413 was not found. Distant bodies can also be redder, and brighter near opposition, than their listed magnitudes assume. A color alone does not do it, since 2003 VS2 reads as listed here and 1.2 and 1.4 times as high as listed in sectors 19 and 45. Known asteroids of these sectors on CCD 4 would test the scale; colors and phase curves of the bodies would test the rest. No rule fixed this reading beforehand.
- The verdict leans on this little: bodies are compared with planted stars of like height, from half the listed light to 2.8 times in sector 59 and 2.0 in sector 86.

## The largest risk

The planted stars of sector 59 take their size from sector 86. After the verdict, 20 stars in the boxes opened around 2003 VS2 give a core of 0.789 px with an error of 0.011, where the planted stars had 0.784 ([stars-59.json](blind-s19-ccd3/po175-joint-width/stars-59.json)). That is far under the 0.04 px at which a body is to be named, and it covers the body that holds most of the weight. The share of light in the core is 0.793, where the planted stars had 0.823. On rows read before, planted stars of 2003 VS2 with the measured core and share read 0.007 px wider (error 0.001 were the 36 overlapping places independent) and 0.32 lower than those used at the same light ([wing.json](blind-s19-ccd3/po175-joint-width/wing.json), after the verdict). On the rows of the body a star gains 0.009 px for each unit of height, so at equal height the difference is about 0.01 px, where the excess of this body is 0.02. The interval of the verdict makes no allowance for this difference, which could explain part of the excess. The fit holds the size of the wing fixed. The boxes of 2007 XV50 and 2003 UP292 hold no star that the fit accepts, so their star size stays unchecked. The light of 2011 UH413 and 2015 AB309, which the limit on the orbit error leaves out, may also cross a box; the prediction states this.

## The one read

- The read runs on 2027-01-01 from 05:10 to 05:30 UTC on a clean checkout of merge commit 3ecb7f346: the low and the high band of sector 86, then sector 59 (an extract of the log is [read-log.txt](blind-s19-ccd3/po175-joint-width/read-log.txt), with the digests of the sums). No run is broken off or repeated.
- The sums were copied off the host and compared by digest before either judgment ran.
- Both `check` commands recompute the verdicts from the retained sums, and that of po175_width_after.py its record. stars-59.json and wing.json come from pixels that are not retained here, so no check recomputes them. Script of the readings after the verdict: [po175_width_after.py](po175_width_after.py). Records: [po175-joint-width](blind-s19-ccd3/po175-joint-width/) and [po175-body-width](blind-s19-ccd3/po175-body-width/).
- In sector 59, 1,487 of the 1,967 places of a later test of the joint score stay unread.

## What would decide it

*Inference.* By weight the stack of eight counts as 1.9 equal bodies, since 2003 VS2 holds 71 percent. Brighter planted stars alone do not narrow the interval: in rehearsal.json its half stays at 0.08 px from the listed light to 2.8 times it. If the excess is 0.03 px and the scatter between places stays, three to four times this effective number gives an even chance of "stands", and about ten times gives nine chances in ten. The first is six to eight equal bodies as bright as 2003 VS2. A smaller scatter of the width itself would serve as well.

The interval is that of a fixed excess: the width read, less the 2.5 and 97.5 percent points of the planted widths of like height. It rests on 36 places a body, reused and partly overlapping. Leaving out each place of 2003 VS2 in turn gives an error of 0.014 px for either end; the upper end lies 0.035 px above the limit. Brighter planted stars are wider, by 0.007 px for each unit of height, and with that taken out the excess stays 0.03 px (-0.06 to 0.11). A real blur would also widen the scatter, which a fixed excess leaves out.
