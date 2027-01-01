# How deep the ZTF stacks are on their targets' own sky

The stacks of 97 TESS places, 93 of them readable, found no source, with a depth measured by bodies planted beside nine of the targets. This
reading plants fresh bodies on the targets' sky and beside it at 14 places, the nine and the five with the widest nulls.
The two skies are equally deep. At all 14 places 92 to 100 percent of the bodies of r 21.4 pass on the target's sky. The
record is [PREDICTIONS-ztf-second-stage-sky.md](../PREDICTIONS-ztf-second-stage-sky.md) and the numbers are in
[sky.txt](sky.txt).

| | Prediction | Result | |
|---|---|---|---|
| Control | S within 0.3 of the whole stack in the median, shares within 0.05 | -0.004; 0.0006 over all sets | stands |
| Z-1 | at 3 or more of the five wide places half recovery is fainter than the metadata say | 5 of 5, by 0.06 to 0.16 mag and at ccd3-027 by over 0.26 | holds |
| Z-2 | there 0.9 or more of the bodies of r 21.4 pass a common bar of 10.4, and at 3 or more places fewer pass their own | 1.00 at each; 0.97 to 1.00 pass their own | fails |
| Z-3 | shares on the targets' sky within 0.05 of those in the null cells, at most two places over 0.15 apart at r 21.8 | 0.650 against 0.631; one place | holds |
| Z-4 | neither null cell above the bar is a steady source | one night; fixed sky | holds |

## Depth by place

| Place | Bar in S | Half recovery by metadata | in the null cells | on the target's sky |
|---|---:|---:|---:|---:|
| ccd3-028 | 9.00 | 21.98 | 21.74 | 21.74 |
| ccd4-040 | 8.61 | 22.08 | 22.08 | 22.13 |
| ccd4-045 | 9.18 | 22.08 | 21.84 | 21.97 |
| ccd3-067 | 8.11 | 22.27 | 22.05 | 22.09 |
| ccd3-005 | 10.44 | 22.03 | over 22.2 | over 22.2 |
| ccd4-044 | 12.17 | 21.89 | 21.94 | 21.98 |
| ccd3-039 | 10.66 | 22.09 | 21.87 | 21.80 |
| ccd3-030 | 13.40 | 21.91 | over 22.2 | over 22.2 |
| ccd3-047 | 10.55 | 22.32 | over 22.2 | over 22.2 |
| ccd3-002, wide | 17.63 | 21.57 | 21.64 | 21.65 |
| ccd3-004, wide | 17.64 | 21.55 | 21.63 | 21.63 |
| ccd3-027, wide | 13.84 | 21.94 | over 22.2 | over 22.2 |
| ccd4-025, wide | 14.78 | 21.54 | 21.60 | 21.60 |
| ccd4-039, wide | 17.81 | 21.43 | 21.59 | 21.59 |

- **The control reads the shares over all 27 sets together,** as its code did before this reading. One set alone, ccd3-030 at
  r 22.2, is 0.078 apart, 5 of 64 bodies, and would fail a limit on each set. Without that place the targets pass 0.022
  more often than the null cells, and with it 0.020. The control plants in null cells, so it does not check the
  reading at a target by itself.
- **A wide null costs these places some depth and does not blind them.** The five hold many images, so their bodies
  score high too. At r 21.4 nearly all pass even the bar of 17.8; at r 21.8 no more than 0.23 do at four of the five.
- **The metadata err in both directions.** They count a night as six images at most, which is too few where a night holds
  many, and they know no star. No number from them stands for one place.
- **The targets pass a little more often,** 0.650 against 0.631, which is two errors of 0.009 over the 14 places and far
  inside the 0.05 asked for. One place, ccd4-045, gives two fifths of the difference. The likely reason is that the null cells lie further out, where fewer images reach; that is not tested.

## The two null cells above the bar

- **ccd3-017, S 12.46, is one night.** 51 images of 2019-10-31 give 8.56 of it. That night has the second most images of
  the place, and half of them a seeing over 3.2 arcsec where the place has 2.2. The same sky reads +2.3 on the three
  other nights that hold it. The count of images and their seeing are from the image list of the cutout store, which is not
  kept here. JPL lists no body nearer than 188 arcsec at V under 24 (asked on 2027-01-01 UTC). What stood
  there is not named. Without that night S is 4.14, under every bar.
- **ccd3-001, S 7.86, is fixed sky.** The place its strongest night reads gives +4.3 over 15 other nights, which a moving
  body cannot do and a residual of a star can. That night gives only 0.93 of the 7.86, so every night was then read the same way,
  after the fact: each gives up the flux that the other nights show at its place. S falls to 5.93, and the null cells
  of the place have 6.20 with a spread of 0.29. A night counts as another when the track is over 6 arcsec away by then; 3, 12
  and 24 give the same. The same step leaves ccd3-017 at 8.84, since its one night stays.

These sums take the weight of each pixel, where the stack takes that of a block of pixels. So S reads 12.46 and 7.86 here
and 12.39 and 7.79 in the stack.

Neither is a source on a track, so neither speaks against the null result. Both show that null cells hold more than
noise, which the bar takes in, since it is set from their scatter.

## What the null result says now

None of the 93 readable targets passes. Four more stay closed and say nothing: ccd3-037, ccd3-041, ccd4-009 and ccd4-031
have too few covered null cells. At the 14 places read here a steady body of r 21.4 with g - r of 0.65 would have been
found with a chance of 0.92 or more. At r 21.8 the chance runs from 0 to 1 by place. The other 79 readable places have no
measured depth.

## Limits

- The bodies move on orbits of each target's own set. One on another orbit is not looked for.
- The first reading failed its control and its numbers were seen before this one
  ([why](../PREDICTIONS-ztf-second-stage-sky.md#amendment), [table](sky-bodies.tsv)). The bodies read here are fresh, and the places are
  the same.
- No model of the noise of crowded nights was made, since none of the results needs one.

## Commands

    "$PYTHON" ztf_second_stage_sky.py nights BINNED3 BINNED4 STORE WORK [PLACE...]
    "$PYTHON" ztf_second_stage_sky.py bodies BINNED3 BINNED4 STORE WORK [PLACE...]      15 to 20 minutes a place on one core
    "$PYTHON" ztf_second_stage_sky.py gather WORK
    "$PYTHON" ztf_second_stage_sky.py cells BINNED3 BINNED4 STORE
    "$PYTHON" ztf_second_stage_sky.py report --check
