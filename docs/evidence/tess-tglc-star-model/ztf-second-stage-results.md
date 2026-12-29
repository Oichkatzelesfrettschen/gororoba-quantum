# The checks of the ZTF second stage, the size of a cutout and the reach of one season

The checks are those of [DESIGN-ztf-second-stage.md](DESIGN-ztf-second-stage.md). They read tracked tables alone;
[ztf_second_stage_checks.py](ztf_second_stage_checks.py) writes them to
[ztf-second-stage/checks.txt](ztf-second-stage/checks.txt) and `--check` compares. The rules of checks 2 and 3 were
in the design before they ran. Check 5's rule was committed with the script before its first count. These four stay
exploratory: no prediction record fixed them. Check 1 reads retained images under
[PREDICTIONS-ztf-second-stage-tail.md](PREDICTIONS-ztf-second-stage-tail.md).

| Check | Outcome |
|---|---|
| 1. Is a fitted tail refuted at p = 0.01? | Neither: 3 of 573 null cells above the exponential bar of 8.266 and 7 above the Gumbel bar of 8.184, against 5.7 expected |
| 2. Does standardizing make places exchangeable? | Not refuted: distances 0.075, 0.137 and 0.128 (offset) and 0.148 (reversed), against 0.243 to 0.250 |
| 3. Do 24 cells fix a place's bar? | Fails on both CCDs: the bars of the 25 blocks range over 12.7 and 11.4 percent of their median, against 10; the recovery floor holds (64 of 64 at r 21.4; at least 62 and 58 of 64 at r 21.8) |
| 4. Does the depth predictor hold on the third place? | Unread as registered: no tracked table holds the color of 2007 XV50 |
| 5. The admitted places under one rule | At 6.0: 70 forward and 77 reversed (CCD 3), 49 and 79 (CCD 4). At 6.5: 9 and 7, 4 and 12 |

## What each outcome carries

- **Check 1** leaves both fits standing and gives neither a bar. The jackknife errors are 1.7 and 2.9 cells, so a fit
  that is wrong by a factor of two in p could pass too. For independent cells the rule refutes a true fit at 2 cells or
  fewer, in about 8 percent of cases, and the exponential's 3 cells are the lowest count that passes. The highest covered cell reads 8.46,
  under the bars of 8.9 to 9.1 that the fits put at 0.05 / 142 and far under the body's 12.29. A rank bar over the 573
  cells is 8.25 at p = 0.01. One place carries all of this; the cells of a second one were not computed.
- **S depends on where the noise blocks fall.** The stack measures noise in blocks of 32 pixels counted from each crop's
  corner, so the same cell on a grid moved by 72 arcsec reads differently, by 0.15 (sd) over 71 cells and by 0.36 at
  most, on each of two moves. With the corners pinned the difference of fixed tracks is 0.000 (exploratory, script not
  retained). The margin of a target over its bar carries that error.
- **Check 2** has little power. The value 0.245 is for two samples with known moments; standardizing by fitted
  moments makes the true value smaller, so a distance of 0.148 is weaker support than it looks. Three places cannot
  show that a hundred are alike. Seven cells of the control field are dropped: their best tracks come within 3 arcsec
  of 2007 XV50 at the time of an image ([control-cells.tsv](ztf-second-stage/control-cells.tsv)). A first run dropped
  the brightest alone and read 0.120 twice. The rule was applied to this field alone; the lists of known bodies at the
  other two hold none that keeps to the field over the window but the bodies found there.
- **A pool must leave each cell out of its own scale.** A cell that enters its place's mean and sd is held down by
  them, and the target cell is not. For normal cells and a nominal 0.05 over 119 places, such a pool expects 0.45
  false passes at 24 cells a place and 0.11 at 80. Leaving the cell out should bring it to 0.05 or just below, since a
  null cell is then scaled by one cell fewer than the target. That is an argument; no script here computes it.
- **Check 3 closes the 5 by 5 cutout as registered, and its question changes.** The standard error of a bar at mean +
  5.75 sd, from the cells' own skew and kurtosis, is 3.2 to 3.3 percent of the bar at 24 cells and 1.7 to 1.8 at 80.
  A pool that leaves each cell out carries that error in its tail, so an unsteady bar costs depth and not validity.
  What it costs at 24 cells, and whether that buys a smaller cutout, is a question for a new record. The error at 24
  cells uses the skew and kurtosis of all 80, and the home cell leaves 23 cells in 24 of the 25 blocks.
- **Check 4** with an assumed g - r of 0.45 to 0.85 puts the body at r 21.07 to 20.94 from S 28.55, so V - r would
  be 0.30 to 0.43 at JPL's V of 21.37. That is a sensitivity and no test. A measured color decides it.
- **The predictor fails without a cap on a night.** The four stacks with injections test it apart from check 4:

| Stack | Images | Limit without cap | Limit with cap | 5 sigma from the injections at r 21.8 |
|---|---|---|---|---|
| CCD 3 body | 99 | 22.68 | 22.68 | 22.71 |
| CCD 4 body | 124 | 22.77 | 22.77 | 22.79 |
| (1629, 1859), 77.8 au | 264 | 23.86 | 22.80 | 22.76 |
| (1629, 1859), 85.6 au | 264 | 23.86 | 22.80 | 22.79 |

  At the last two 166 images share one night, whose spread of S was measured at 5.45 times its model. One night,
  both filters together, now weighs as six images at most, 166 / 5.45^2 = 5.6. The cap rests on that one night: the
  other two stacks have at most 7 and 6 images in a night, so nights of 8 to 165 images are untested. A law that
  saturates smoothly fits
  the same night, and on a night of moderate size it would read shallower than the cap.
- **Check 5 shows no excess of bodies, and a deficit it does not explain.** The forward lists hold 119 places and the
  reversed lists 156, 2.2 Poisson sigma apart; CCD 4 alone has 49 against 79, 2.7 sigma. The reversed list is then no
  clean count of the noise in the forward one. One hypothesis: residuals of the fixed sky, which drift the same way
  over the CCD, meet the two senses of the trial tracks differently. The anomaly changes no number above. The rule
  drops peaks within 5 px of a catalogued body from both. No list is cut short at 6.0: in every core and shell the
  lowest retained row is below it. The first place of CCD 3 (7.66) is the body the earlier stack confirmed, and the
  first of CCD 4 (6.63) is the place an earlier stack read as noise. Two more of CCD 4, at (731, 717) and (724, 709),
  lie 5.2 and 6.9 px from 2003 VS2, whose own peak scores 12.63: they are its sidelobes. The rule was fixed before
  the count and stays, so 46 places of CCD 4 are unread by ZTF and free of a named cause.
- **Of the 119 places, 36 have a trial distance of 60 au or less.** The other 83 need a far family; the stack's
  code has one of 45 to 130 au.

## Size of a cutout

[ztf_second_stage_depth.py](ztf_second_stage_depth.py) builds each place's reference path and orbit family with the
stack's own code. `box-ccd3.tsv` and `box-ccd4.tsv` in [ztf-second-stage](ztf-second-stage) hold the sky box of
each path and the family's largest displacement at 41 dates.

| CCD | Places | Displacement, least, median, most | One size, median | Size by date, median |
|---|---|---|---|---|
| 3 | 70 | 10.9, 78.5, 349.7 arcsec | 5.2 MB an image | 3.4 MB |
| 4 | 49 | 15.2, 74.5, 316.5 arcsec | 5.2 MB | 3.4 MB |

The sizes take the 9 by 9 grid, the 40 px that `frame_maps` reads around its map, and a tilt of 3.4 degrees between
the map and the detector (the quadrants of the tracked frame tables lie up to 3.32 degrees off north). A place at 41
to 60 au takes a family of 0.65 to 1.45 times its trial distance; the default end at 60 au had cut the displacement
of 10 of 27 such places by more than 10 arcsec. The size by date is a mean over 41 even dates, and a real season is
uneven.

**At the two stacked places a cutout of one size costs more than a quadrant.** The forward and reversed tracks part by
up to half a degree, so an image on both needs two cutouts and one quadrant. The table takes each image of the
tracked frame lists at its own date and each family's own displacement in both senses (stage `stacked`):

| Place | Cutouts, forward and reversed | Displacement, forward and reversed | One size | By date | Quadrants, retained |
|---|---|---|---|---|---|
| CCD 3 body, 36.3 au | 99 + 108 | 217, 225 arcsec | 1.72 GB | 0.96 GB | 140 images, 1.08 GB |
| CCD 4 body, 33 au | 124 + 115 | 148, 152 arcsec | 1.60 GB | 0.99 GB | 168 images, 1.33 GB |

By date a cutout saves 11 and 26 percent. Both bodies are nearer than most admitted places, whose families spread
less: the mean size by date over the 119 is 3.5 MB an image, against 4.6 and 4.1 MB here. The CCD 3 body reads 285
arcsec in `box-ccd3.tsv`: there the reference orbit
is at its own 36.3 au, here at the stack's 39 au, nearer the middle of the family. An earlier form of this table
priced both bodies at the median displacement and claimed 35 to 39 percent. At 10 of the 119 places one cutout of one
size is larger than a quadrant's 7.7 MB. Two limits: near T0 the two tracks meet and one cutout could serve both, which
the table does not count, and the far family ends at 130 au, which clips the displacement of a place beyond 90 au.

**The archive cuts difference images.** One request for 101.2 arcsec of an image the CCD 3 stack used returned 69,120
bytes, 101 by 101 pixels, and every pixel equals the retained quadrant's. The PSF file has the pinned sha256.

## Reach of one season

One frame-table query a place, for all 119, under
[PREDICTIONS-ztf-second-stage-depth.md](PREDICTIONS-ztf-second-stage-depth.md). The tables are
`depth-ccd3.tsv` and `depth-ccd4.tsv` in [ztf-second-stage](ztf-second-stage).

| | CCD 3 | CCD 4 | Both |
|---|---|---|---|
| Places in reach at r 21.8, bar 10.4, six images a night | 58 of 70 | 41 of 49 | 99 of 119 |
| The same at the bar of 10.2 | 59 | 42 | 101 |
| The first rule: bar 9.96, no cap | 63 | 45 | 108 |
| Trial distance of 60 au or less, in reach | | | 27 of 36 |
| Forward cutouts of the places in reach, sized by date | | | 64.8 GB |
| The same for the 27 | | | 18.2 GB |

- **D-1 holds.** Both control places return the images of their tracked tables: 52 r and 46 g, and 221 r and 43 g,
  none alone on either side.
- **D-2 holds:** 99 of 119 against 95, and 97 of the 117 whose answer was not known before. The design closes the line
  below 60, so it stays open.
- **The margin is no wider than the predictor's error.** The predictor lands within 0.05 mag of the injections on four
  stacks. Moved by that much, the count is 94 or 106 (exploratory). The line stays open either way; the forecast of 95
  would not.
- **The cap now carries weight it was not tested for.** 80 places have a night of more than six images, and 51 one of 8
  to 165, the range where the cap rests on no stack.
- In reach means that a body of r 21.8 on the track should pass the bar. It says nothing of a body being there.

## Open

- The images of the places in reach, which need the owner's approval under a byte bound.
- Check 4, which needs a measured color of 2007 XV50.
