# Checks 2 to 5 of the ZTF second stage, and the size of a cutout

The checks are those of [DESIGN-ztf-second-stage.md](DESIGN-ztf-second-stage.md). They read tracked tables alone;
[ztf_second_stage_checks.py](ztf_second_stage_checks.py) writes them to
[ztf-second-stage/checks.txt](ztf-second-stage/checks.txt) and `--check` compares. The rules of checks 2 and 3 were
in the design before they ran. Check 5's rule was committed with the script before its first count. All four stay
exploratory: no prediction record fixed them.

| Check | Outcome |
|---|---|
| 2. Does standardizing make places exchangeable? | Not refuted: distances 0.075, 0.120 and 0.120 (offset) and 0.148 (reversed), against 0.243 to 0.245 |
| 3. Do 24 cells fix a place's bar? | Fails on both CCDs: the bars of the 25 blocks range over 12.7 and 11.4 percent of their median, against 10; the recovery floor holds (64 of 64 at r 21.4; at least 62 and 58 of 64 at r 21.8) |
| 4. Does the depth predictor hold on the third place? | Unread as registered: no tracked table holds the color of 2007 XV50 |
| 5. The admitted places under one rule | At 6.0: 70 forward and 77 reversed (CCD 3), 49 and 79 (CCD 4). At 6.5: 9 and 7, 4 and 12 |

## What each outcome carries

- **Check 2** has little power. The value 0.245 is for two samples with known moments; standardizing by fitted
  moments makes the true value smaller, so a distance of 0.148 is weaker support than it looks. Three places cannot
  show that a hundred are alike.
- **Check 3 closes the 5 by 5 cutout, not the pooled bar.** A bar at mean + 5.75 sd has a standard error of sd
  times the root of 1 / n + 5.75^2 / (2 (n - 1)) for n independent normal cells: 2.7 to 3.0 percent of the bar at
  24 cells and 1.4 to 1.6 percent at 80. The observed ranges are about four of the 24-cell errors. By the same
  ratio 80 cells would range over 6 to 7 percent; that is an inference, since one grid gives one 9 by 9 block and
  neighboring cells share pixels.
- **Check 4** with an assumed g - r of 0.45 to 0.85 puts the body at r 21.07 to 20.94 from S 28.55, so V - r would
  be 0.30 to 0.43 at JPL's V of 21.37. A measured color decides it.
- **Check 5 shows no excess of bodies.** The forward lists hold 119 places and the reversed lists 156. The rule
  drops peaks within 5 px of a catalogued body from both. No list is cut short at 6.0: in every core and shell the
  lowest retained row is below it. The first place of CCD 3 (7.66) is the body the earlier stack confirmed.
- **Of the 119 places, 36 have a trial distance of 60 au or less,** the reach of the stack's default family; the
  other 83 need its far family of 45 to 130 au.

## Size of a cutout

[ztf_second_stage_depth.py](ztf_second_stage_depth.py) builds each place's reference path and orbit family with the
stack's own code. `box-ccd3.tsv` and `box-ccd4.tsv` in [ztf-second-stage](ztf-second-stage) hold the sky box of
each path and the family's largest displacement at 41 dates.

| CCD | Places | Displacement, least, median, most | One size, median | Size by date, median |
|---|---|---|---|---|
| 3 | 70 | 10.9, 75.6, 349.7 arcsec | 4.7 MB an image | 3.1 MB |
| 4 | 49 | 15.2, 70.6, 316.5 arcsec | 4.6 MB | 3.1 MB |

A compressed quadrant is 7.6 to 7.8 MB at the median. The family is near the reference at T0 and spreads away from
it, so a size by date saves a third over one size. The gain over quadrants is a factor of 2.5, not the 3 that the
design's lower bound gave. The stack's code reads one size and would need the option.

**The archive cuts difference images.** One request for 101.2 arcsec of an image the CCD 3 stack used returned 69,120
bytes, 101 by 101 pixels, and every pixel equals the retained quadrant's. The PSF file has the pinned sha256.

## Open

- The reach of one season at the 119 places, under
  [PREDICTIONS-ztf-second-stage-depth.md](PREDICTIONS-ztf-second-stage-depth.md). The archive's table service
  returned a proxy error to the first query of 2026-12-28, and no frame table has been read. Its prediction D-3
  (cutouts cost at least as much as quadrants) will fail if the image counts match: the sizes above were computed
  after it was committed.
- Check 1, which reads retained quadrants on a card.
