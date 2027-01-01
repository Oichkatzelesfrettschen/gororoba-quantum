# The ZTF second stage: its checks, the size of a cutout, the reach of one season and the 97 places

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

- **Check 1** leaves both fits standing and gives neither a bar. It is a weak check, for five reasons.
  - For independent cells the rule refutes a tail twice as heavy as the fit in about a third of cases, and a true fit in
    8 percent, nearly all of them from below. Its error grows with the hits it counts and with their clustering, so 2
    hits in one block would pass and 2 apart would not.
  - The 573 cells include the 80 offset cells that both fits were made on, as the design counts them. The 493 others
    hold 2 and 6 cells above the bars and are too few for a reading.
  - The verdict rests on the 81 reversed cells in the fits, which run lower than the offset cells. Fits on the 80 offset
    cells alone set bars of 8.48 and 8.34, and with 0 and 1 cells above them the rule refutes both: they are too high, the
    safe side for a bar.
  - The counts are soft. S moves by 0.15 with the noise blocks, 2 of the exponential's 3 hits lie within 0.04 of its bar
    and 2 cells within 0.02 under it, so the count could be 1 to 5.
  - One place carries all of this; the cells of a second one were not computed.

  By rank the 573 cells support this much: none reaches 8.47. That is under the bars of 8.9 to 9.1 that the fits put at
  0.05 / 142 and far under the body's 12.29. A rank bar over the 573 cells is 8.25 at p = 0.01.
- **The null level changes over the sky of one place** (exploratory, in [tail.txt](ztf-second-stage/tail.txt)). The ten
  tiles of 11 arcmin have means from 7.11 to 7.65. Between tiles the means of 3 by 3 blocks vary 5.1 times as much as
  within them (9 and 58 degrees of freedom, p below 0.001 if blocks were independent). So a place's nulls have to come
  from the sky next to it, as the 9 by 9 grid's do.
- **The high cells at thin coverage sit in tiles that read high** (exploratory). The registered cut of 0.5 was fixed
  before any score, and on the scale of the first grid it matters: with cells down to 0.3 the Gumbel fit is refuted, 21 of
  737 above its bar where 7.4 are expected. Scaled by the other cells of its own tile, 3 and 6 cells pass the two bars
  at every cut, of 573 as of all 809. Inside tiles S does not rise as coverage falls: its slope on coverage is 0.33 with an
  error of 0.20 above the cut, and 0.39 with 0.11 over all cells, for cells taken as independent. So the excess is one of
  whole tiles, above all the one at (-1, -1), which is also among the thinnest. Its sky and the search's weight floor, a
  quarter of the weight at the center of each grid, are not told apart; four tiles have centers covered below half.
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
the table does not count, and the far family ends at 130 au. Carried on to 1.45 times the trial distance it gains one
orbit at two of the 37 places beyond 90 au and at most 3.2 arcsec, since the near end sets the displacement (counted
once; no tracked table holds it).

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

- **D-1 holds.** Both control places return the images of their tracked tables that hold the path at the place's own
  trial distance: 52 r and 46 g, and 221 r and 43 g, none alone on either side.
- **D-2 holds:** 99 of 119 against 95, and 97 of the 117 whose answer was not known before. The design closes the line
  below 60, so it stays open.
- **The margin over 95 is no wider than the predictor's error, and the line stays open far beyond it.** The predictor lands
  within 0.05 mag of the injections on four stacks, of which two share their images and set the cap. Moved by 0.05 mag
  the count is 93 or 106 (exploratory).
- **The cap on a night does not carry the count** (exploratory). It rests on one night of 166 images, while the fullest
  night holds 8 to 165 images at 51 places, 166 or 168 at 3, and 202 or 203 at 7. With every night of more than six
  images left out altogether, 93 of the 119 places are still in reach.
- In reach means that a body of r 21.8 on the track should pass the bar by the metadata. It says nothing of a body being
  there. The injections below refute this depth as a statement on one place; it stays the rule that chose the places.

What the images would cost, for the forward tracks alone. New places leave out the first of each CCD, which were stacked
before. [reach.txt](ztf-second-stage/reach.txt) holds these figures and the counts above; `ztf_second_stage_depth.py reach
--check` replays them from the depth tables and the images that hold each path (`held-ccd3.tsv.gz`, `held-ccd4.tsv.gz`).

| Places in reach | Images | Cutouts sized by date | Cutouts of one size | Whole quadrants, each once |
|---|---|---|---|---|
| All 99 | 17,805 | 64.8 GB | 102.4 GB | 15,577, 120 GB |
| The 97 new | 17,443 | 63.5 GB | 100.0 GB | 15,240, 117 GB |
| The 26 new at 60 au or less | 4,470 | 17.7 GB | 33.9 GB | 4,391, 34 GB |

A stack of cutouts sized by date reads as one of whole quadrants does. With each map of the CCD 3 body held to such a
cutout, on the retained images, its 80 null cells move by 0.15 (sd) and at most 0.36, the error of the noise blocks, and
the body reads 12.48 against 12.29 (prediction C-1, [tail-dated.tsv](ztf-second-stage/tail-dated.tsv)). One body tests
this, and a cutout's file size rests on one probe of 101 pixels.

Quadrants count 7.7 MB each, and few serve two places. The reversed tracks would about double each figure. They are not
needed for a rank bar pooled over the places, whose offset cells number 80 each. Of the 26, two on CCD 3 at (1559, 86) and
(1552, 85) lie 7 TESS pixels apart, so their grids share sky and one may be a sidelobe of the other. The two sidelobes of
2003 VS2 are out of reach and in none of these rows.

## The 97 places stacked

Under [PREDICTIONS-ztf-second-stage-places.md](PREDICTIONS-ztf-second-stage-places.md), with the null cells and the
injected bodies committed before a target cell was computed. The cutouts are 17,440 images of the forward tracks;
their mask audit finds no missed band at any place. Four places have fewer than 60 covered null cells and stay closed (ccd3-037, ccd3-041,
ccd4-009, ccd4-031), so 93 targets are read. The archive lacks three of the 17,443 images listed, one each at ccd4-028,
ccd4-038 and ccd4-040, and the last of these takes injections. [places.txt](ztf-second-stage/places.txt) holds the reading and
`ztf_second_stage_read.py report --check` replays it.

**No target passes.** The highest lies 3.40 sd over the mean of its place's null cells, where the bar is 6.58. Its share
of the pool is 6.3e-3 against 5.2e-4. The flag tells the places little apart: the 46 without a star or galaxy near reach
3.30 and the 47 with one 3.40; one of the 47, ccd4-020, has a galaxy and no star near, and lies at -0.59. Before the targets opened, the scores had no slope on coverage (0.5 standard errors), and 79
of the 740 cells beside a target lay over the bar at 0.1, 0.5 standard errors from the share of the others.

| Prediction | Outcome |
|---|---|
| S-1, bar of 4.5 to 7.5 sd | Holds: 6.58, from 7,319 null cells |
| S-2, at most 5 places unlike the others | Holds: none; the most cells of a place over the bar at 0.01 is 3, where 7 refuse it |
| S-3, depth as the metadata give it at 7 of 9 places | **Fails: 5 of 9 agree** (ccd3-005, ccd3-047, ccd3-067, ccd4-040, ccd4-044) |
| S-4, no target passes | Holds: 0 of 93 |
| S-5, 3 to 17 targets over the bar at 0.1 | Holds: 12, where noise gives 9.3 |

- **The depth from metadata is withdrawn as a statement on one place.** The magnitude at which half of the injected bodies pass is brighter than
  the metadata say by 0.25, 0.27 and 0.29 mag at ccd3-028, ccd4-045 and ccd3-039, and fainter by more than 0.29 at
  ccd3-030. Two of the five that agree do so by the registered rule for a half beyond r 22.2, the faintest tried: ccd3-047,
  and ccd3-005, where 97 percent pass at 22.2 and the metadata put the half at 22.03. What the injections give at the nine places stands: from 94 to 100 percent of the bodies of r 21.4 pass,
  from 41 to 100 percent of those of r 21.8, and from none to 97 percent of those of r 22.2. The other 84 readable places
  and the 4 closed ones have no measured depth. Note of 2027-01-01: five more places have one now, and all 14 have it on
  the target's own sky ([depth on the sky](ztf-second-stage/SKY.md)): from 92 to 100 percent pass at r 21.4.
- **What the null result excludes** is a body on the TESS track and inside the stacked orbit family, at the nine places,
  with the share its magnitude has above: nearly all at r 21.4, and at some places none at 22.2. Its limits:
  - The injected bodies are steady and have g - r of 0.65. A redder one loses depth in the g images.
  - They lie in the null cells about a target and on one draw of 64 tracks. The sky of the target itself was not tried,
    and a star near it can mask more there. Note of 2027-01-01: [tried since](ztf-second-stage/SKY.md), it is as deep.
  - Nothing brighter than r 21.4 was injected. The stack drops pixels beyond 4 sigma in one image, so it loses the core
    of a body that single images show.
  - It says nothing of a place that is closed or out of reach, and a TESS peak that is noise gives the same reading.
- **Crowded nights widen the null and do not make a place shallow** (exploratory; from `places-nulls.tsv.gz`,
  `places-bodies.tsv` and `fullest_night` of the depth tables, script not retained). The bar in S runs from 7.29 to 17.81
  with a median of 8.60, since the null cells of some places scatter more. At the 28 readable places with more than 20
  images in one night the median sd is 0.70 and the largest 1.56; at the 65 others 0.30 and 0.57. All five places over 1.0
  have 49 to 202 images in a night. Yet of the nine places with injections, three of the four crowded ones (ccd3-005, ccd3-030
  and ccd3-047, 52 to 56 images) pass 72 to 97 percent of the bodies of r 22.2, and the five quiet ones 0 to 38. The fourth, ccd4-044
  with 144, passes none and agrees with its metadata. The quiet places lie between 0.29 mag brighter than the
  metadata say and 0.04 fainter. Whether a crowded night gives less depth than its count of images promises is not
  measured, and none of the five widest places took injections. Note of 2027-01-01: they have since, and lie 0.06 to over
  0.26 mag deeper than the metadata say.
- **Two null cells lie above the bar** (exploratory, from `places-nulls.tsv.gz`): 8.13 at ccd3-017, S 12.39 at (-288, -288) arcsec and coverage 0.64, and
  7.11 at ccd3-001, S 7.79. A third, at 6.58, is the bar. Their cause is not known; a star's residual or a real body off the track could do it.
  Note of 2027-01-01: the first is one night of 51 images and the second fixed sky ([cells](ztf-second-stage/SKY.md#the-two-null-cells-above-the-bar)).
  They raise the bar and cannot make a target pass. Without the four highest cells the bar would lie at 4.8, still
  above every target.
- **The second stage gains no candidate here.** Lowering the TESS threshold to 6.0 admitted 119 places, 99 of them in
  reach. One of the two stacked before is the body of CCD 3 that TESS had already found above its own bar.

## Open

- The cause of the two null cells above the bar.
- A noise model for nights with many images, and injections at the places with the widest nulls and on the sky of the targets.
- The 20 places out of reach and the 4 closed ones, which this stage leaves unread.
- Check 4, which needs a measured color of 2007 XV50.
