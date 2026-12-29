# How often the PO175 map rule passes a map without a source, and the sector 59 peak

The rules and predictions are in [PREDICTIONS-po175-map-null.md](PREDICTIONS-po175-map-null.md), committed before the runs.
[po175_map_null.py](po175_map_null.py) and [po175_filter_drop.py](po175_filter_drop.py) wrote the records in
[po175-map-null](blind-s19-ccd3/po175-map-null/). The rule passes a map whose highest point lies within 4 px of the center on both axes and
which at most 3 of 64 displaced control maps reach ([po175-sector-joint-results.md](po175-sector-joint-results.md)).

**Answers.** The registered rule passes a source-free map 4.0 percent of the time in sector 59 (95 percent interval 2.5 to 6.2) and 3.6 percent
in sector 73 (1.8 to 7.3). Sector 86 was run later on a new strip and gives 6.1 percent ([po175-sector86-null-results.md](po175-sector86-null-results.md)). The origin of the sector 59 peak stayed open here and is taken up in [po175-peak-controls-results.md](po175-peak-controls-results.md).
Scattered light, the orbit gap, a single time segment and a ridge along y are rejected. A star residual, structure from outside the
map, other static structure, a chance maximum and a moving object stay open.

## The pass rate

Maps that touch the target's pixels are left out. Centers lie 24 px apart, so that no two of these maps read a common raw pixel in one bin.
On the subset whose control maps are disjoint as well, the crop rule passes 1 of 19 in sector 59 and
1 of 17 in sector 73, too few to narrow the rate. For the rest the control maps do overlap, so a block bootstrap measures the dependence. It finds less spread than independent maps
would give in the crop rows and in 73-1-3, since neighbors compete in the same rank test. The interval then takes the plain count of maps, which is the wider choice.

| Strip | Filter | Maps | Passes | Rate, percent | 95 percent interval | 4/65 times the share off the edge |
|---|---|---:|---:|---:|---|---:|
| 59-1-4, target CCD | registered crop | 430 | 17 | 4.0 | 2.5 to 6.2 | 3.8 |
| 73-1-3, target CCD | registered crop | 194 | 7 | 3.6 | 1.8 to 7.3 | 3.9 |
| 59-1-4 | whole strip | 432 | 15 | 3.5 | 2.0 to 6.1 | 3.5 |
| 59-1-3, neighbor CCD | whole strip | 264 | 8 | 3.0 | 1.4 to 6.4 | 3.8 |
| 73-1-3 | whole strip | 949 | 20 | 2.1 | 1.4 to 3.2 | 3.4 |
| 73-1-4, neighbor CCD | whole strip | 1014 | 29 | 2.9 | 1.9 to 4.3 | 3.4 |

- If a map and its 64 controls are exchangeable, the map is among the highest four of 65 with chance 4/65. Times the share of maxima off the
  edge, that gives the last column. The registered filter agrees with it. In 73-1-3 the whole-strip rate lies below it.
- At 3.8 percent a sector (24 of 624 maps), one of three source-free sectors passes with a chance of 11 percent.
- The two filters pass different maps. Of the 17 and 15 maps they pass in 59-1-4, 2 are the same.
- By the rule of the record the crop rate is the rate of the registered rule in sector 73, since it lies outside the bootstrap interval
  of the strip rate there (1.6 to 2.6 percent).

| ID | Predicted | Measured | Verdict |
|---|---|---|---|
| N-1 | 0.015 to 0.07 | 0.035 | holds |
| N-2 | 0.02 to 0.07 | 0.021 | holds, at its edge |
| N-3 | bootstrap intervals of the two CCDs overlap | 0.017 to 0.057 and 0.010 to 0.056; 0.016 to 0.026 and 0.017 to 0.041 | holds |
| N-4 | 0.015 to 0.07 | 0.040 | holds |
| N-5 | 0.005 to 0.09 | 0.036 | holds |
| N-6 | 0.50 to 0.70 off the edge | 0.55 to 0.62 strip, 0.61 and 0.64 crop | holds |
| N-7 | 0.01 to 0.12 against the published maxima | 0.016 to 0.052 | holds |
| N-8 | 0.002 to 0.04 of sector 59 maps with a non-edge z of 4.48 or more | 0.0047 crop, 0.0023 strip; 0.0014 with the neighbor CCD | holds on the target CCD; fails on both CCDs pooled |
| N-9 | median difference of z between filters 0.1 to 0.8 | 0.44, 0.48 | holds |

## The sector 59 peak

The peak reads z 4.48 at 1.0, 4.0 px. No flag fires on it.

| Reading | At the peak | Limit from source-free maps | Planted control caught |
|---|---:|---:|---|
| correlation with the star image | -0.003 | 0.148 | no |
| correlation with its gradient | -0.017 | 0.139 | no |
| correlation with the frame level | 0.060 | 0.095 | yes |
| share in bins beside a gap | 0.15 | 0.50 | yes |
| least score with a sixth of the bins left out, over the whole | 0.72 | below 0.42 | yes |
| reversed track over forward | -0.15 | 0.76 | no |
| length of the ridge along x and y, px | 2.5, 3.25 | 6 | y yes, x no |
| a higher point just outside the map | none | | no |

| Cause | Verdict by the rule | Why |
|---|---|---|
| scattered light, gap bins, one segment | rejected | the flag stays quiet and its planted control is caught |
| static structure | rejected, on one flag of three | the ridge along y is quiet and its control is caught; the reversed track and the ridge along x are quiet, but their control is missed |
| star residual | undecided | both flags stay quiet, but neither planted control is caught |
| structure from outside the map | undecided | the same |
| chance maximum | rejected, by a hair | 2 of 430 source-free maps reach 4.48; the upper end of the chance in three sectors is 0.0496, and the rule rejects under 0.05 |
| moving object | undecided | it needs every other cause rejected |

- **The rejection of a chance maximum does not stand on its own.** It counts all 430 maps as independent, a figure taken from the passes of
  the rank rule. Neighboring maps share sky and controls. For the heights at 4.48, 4.0 and 3.5 in sector 59 the block bootstrap also finds no fewer than
  430 independent maps, with slabs of 120, 240 and 480 px (exploratory). The margin is still one map: 3 at 4.48 would move the
  cause to undecided, and the crop maps of both sectors together (5 of 624) give an upper end of 0.055. We read this cause as open: the peak is a rare maximum, about one map in 200.
- The rule rejects static structure when one of its three flags has a caught control. Only a ridge along y is tested in fact.
- Four cause plants are missed. `star`, `jitter` and `static` do not fire their own flags on the real strip, though they did on synthetic
  noise. The filter takes out the constant part of the planted stars, so `star` and `jitter` leave the same score, 0.52. The `outside` plant fires its flag, but the
  unplanted map fires it too.
- The `moving` plant fires the light flags, so a light flag that fires would not have proved scattered light. Here it is quiet.

| ID | Predicted | Measured | Verdict |
|---|---|---|---|
| strip value of z at the peak | 3.0 to 5.5 | 2.60 | fails |
| C-1 | no flag fires | none fires | holds |
| C-2 | chance maximum, share 0.017 or more | 0.0047, upper end 0.0168 | fails |
| C-3 | every planted control is caught, the moving source raises no flag | five missed: moving, outside, star, jitter, static | fails |
| rival: a star makes the peak | star or gradient fires | neither, with blind flags | undecided |

### The drop between two filters

With the filter of the whole strip the peak falls from 4.48 to 2.60. An addendum, committed before the run, took this as a test: a source should keep its z,
and a chance maximum should fall.

| Arm | Maps | Median z, crop filter | Median drop | 97.5th percentile of the drop |
|---|---:|---:|---:|---:|
| the peak | 1 | 4.48 | 1.88 | |
| source-free maxima of 3.5 or more | 40 | 3.74 | 2.32 | 3.93 |
| planted sources of 0.68 e/s | 32 of 38 | 5.30 | 2.67 | 4.81 |

D-1, a source drop within 0.5 of zero, fails. D-2, a noise drop of 0.7 to 2.0, fails. D-3, noise-like, fails: the verdict is
undecided. Planted sources lose half of their z as well, so the premise was wrong.
The 19 sources of one offset share one filtered strip. One of them planted alone reads the same there, 3.281 (exploratory). The whole-strip filter is about half as sensitive to a source on
this track, and the drop says nothing about what the peak is. The strip rates above are rates of a less sensitive statistic with
the same rank rule.

## What would decide it

- **Star residual and outside structure:** the same readings with planted controls on several source-free maps where no flag fires before the plant,
  and with plants strong enough to be caught on real noise. This needs its own record, since these readings are now open.
- **Chance maximum:** the crop filter on the neighbor CCD 59-1-3 adds 264 maps. With none at 4.48 or above, 2 of 694, the upper end
  falls from 0.0496 to 0.031; from 6 of 694 on it lies above 0.05.
- **A moving object:** a detection at the same offset in data of another epoch or telescope. Sector 73 reads z 0.54 there and is too shallow to exclude one.

## Limits

- Every row takes the same resampling draws, so the errors of the rows are not independent of each other.
- One track shape per sector is used, that of the body, at other places on two CCDs.
- The 30 temporal modes and the scale of each frame are shared by all maps of one filtered image, whatever their distance.
- The rate holds for the registered rule and these two sectors.

## Reproduce

The commands of the prediction record give every file. For the filter drop, with the same variables:

```sh
"$PYTHON" $S/po175_filter_drop.py noise --calib "$CALIB" --wide "$WIDE" --work "$WORK" --out "$OUT"
for offset in 0 1; do
  "$PYTHON" $S/po175_filter_drop.py plant --calib "$CALIB" --wide "$WIDE" --out "$OUT" --offset $offset
done
"$PYTHON" $S/po175_filter_drop.py judge --out "$OUT"
```
