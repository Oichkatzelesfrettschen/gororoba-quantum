# Predictions: distance from a strap column as the condition of the after-gap offset bias

Recorded before the track columns of the four ED138 fields and the raw column profiles of sectors 19 and 73 are
read. The script is [strap_distance.py](strap_distance.py); the profile comes from
[post_gap_patches.py](post_gap_patches.py) `columns`.

## The reading under test

[post-gap-carrier-results.md](post-gap-carrier-results.md) traces the offset bias of 2010 WD81 in sector 59 to a
band of CCD columns beside the track that stands above the scattered light after the orbit gap, and identifies the
band with a strap group of Table A.3 of the TESS Instrument Handbook (science columns 973 to 982). The reading
has three parts, and each predicts something no record holds yet.

1. The band is a property of listed columns, so another listed group shows it where the scattered light is high,
   and columns that the table does not list show none.
2. The band enters a track's fit only through its 11-column patch, so a track far from every listed column has
   no bias, whatever the background.
3. The other after-gap common parts of the retained fields have the same cause, so each of them sits beside a
   listed column.

## What is known before this record

- Sector 59 in full: the patch tables, the column profile and its raw flux
  ([post-gap-carrier/columns-59.json](post-gap-carrier/columns-59.json)).
- The after-gap common part of every window of the seven fields ([bin-order-results.md](bin-order-results.md),
  `bin-order/spent.json`, `bin-order/heldout.json`): -12.71 (sector 59), -0.03 (sector 19), +0.19 (sector 73),
  0.00 (ED138 sector 39), -0.53 (ED138 sector 66), -0.98 and -1.02 (ED138 sector 12), -0.02 (ED138 sector 104).
- The track columns of 2010 WD81 in sectors 19, 59 and 73, computed from the ephemeris and the image WCS on
  2026-12-29 before this record: at the first bin after the largest gap the track stands at science column 384.5
  (sector 19; the nearest listed columns are 342 and 461), 967.85 (sector 59; 973) and 1498.4 (sector 73; 1524),
  and it moves toward lower columns at 0.32 columns per bin. Sector 73 therefore tests nothing about distance
  blind: its small common part and its 26 columns of distance are both read.
- Calibration of the raw statistic on sector 59, read before this record: the six listed columns stand 0.071 to
  0.077 of the level above the fitted line in the twelve profile bins with a level of 50 or more (median 0.074),
  and the columns clear of the straps scatter by 0.001 to 0.003 of the level about that line.
- The distance threshold comes from sector 59 too: the weighted column amplitude falls from -24.2 to -0.3 while
  the track moves from 5.2 to 7.6 columns below column 973 and the level falls from 1030 to 211. A patch spans
  five columns to either side of its rounded center and the band stands two columns beyond its first pair, so a
  center within 7 columns of a listed column, a track within 7.5, holds a part of the band.

Unread: the detector columns of the ED138 tracks in sectors 12, 39, 66 and 104 (their records give positions in
the square alone), and every column profile of sectors 19 and 73.

## Statistics

- A window is the ten kept bins after a gap, as `bin_order.py` defines it. Its distance d is the least distance,
  over its bins, from the track's science column to a column of the table. A window has a bias when its common
  part lies outside its control range and is 0.5 or more in magnitude; the 0.5 is set after the common parts
  were read, and it leaves sector 73's +0.19 (controls -0.46 to 0.15) without a bias.
- The raw share of a profile bin: the level is the median of the first 25 profile columns of the raw flux less
  its background median; a straight line is fitted to the profile columns farther than 4 from every listed
  column; the share is the median, over the scored columns, of the residual from that line over the level. Bins
  from the gap on with a level of 50 or more are scored, and the statistic of a sector is the median over them.
  The scored columns are the listed columns inside the profile, or, where the profile holds none, the six
  profile columns that carry the pairs in sector 59 (square columns 74, 75, 78, 79, 82, 83).
- A gap longer than 5 days leaves the bins after it no earlier background frame; the raw profile then takes the
  later frames alone, and the record names the side.

## Predictions

| Id | Statement | Holds | Fails | No test |
|---|---|---|---|---|
| SD-1a | Each ED138 window with a bias (sector 66, and the two of sector 12) has d of 7.5 or less | all three | any one beyond 7.5 | none of them is a window of the record |
| SD-1b | Each ED138 window without a bias (sectors 39 and 104) has d above 7.5 | both | either within 7.5 | none of them is a window of the record |
| SD-2 | In sector 73 the listed columns of the M1 group (science 1524 to 1533, square columns 76 to 85) stand above the line by 0.02 to 0.15 of the level | median share inside the band | outside it | no profile bin from the gap on has a level of 50 or more |
| SD-3 | In sector 19, whose profile columns (science 357 to 417) hold no listed column, the pattern columns stand within 0.01 of the level of the line | magnitude of the median share under 0.01 | 0.01 or more | no such bin has a level of 50 or more |

The band of SD-2 is wide because the handbook gives 4 percent for the temperature straps and 8 to 10 percent for
the current-return straps at 1 micron and no figure by layer, and Ridden-Harper et al. (arXiv:2111.15006) give 2
to 6 percent; sector 59 measures 0.074 for a group of layer M2. The limit of SD-3 is three times the largest
clear-column scatter of sector 59.

## What each outcome means

- SD-1a fails: an after-gap common part of 0.5 or more occurs with every listed column more than 7.5 columns
  away, so the strap reading does not account for the ED138 common parts and a second cause exists. SD-1a
  holding by chance: a column drawn at random lies within 7.5 of a listed column with probability near 0.24
  (116 listed columns in 20 groups, 486 of 2048 columns), and a track that moves 3 columns in a window somewhat
  more, so three independent windows agree by chance near one time in seventy; the two windows of sector 12
  share a track and are less than independent.
- SD-1b fails: a track beside a listed column shows no bias. That does not refute the reading by itself, since
  the band needs scattered light; the record then reports the window and the profile that would read its level.
- SD-2 fails low: a listed group does not show under a high background, so the table does not predict the band
  and the identification of the sector 59 columns with straps loses its support. SD-2 fails high: the columns
  respond more strongly than any published figure.
- SD-3 fails: a pattern of the same shape appears where no strap is listed, so the band of sector 59 may have
  another origin.
- Not a test here: whether the size of a bias follows the background level, and the remedies (a per-column
  median, a mask of the listed columns).

## Runs

```sh
python3 docs/evidence/tess-tglc-star-model/strap_distance.py --self-test
python3 docs/evidence/tess-tglc-star-model/strap_distance.py tracks TNO2 CONTROLS strap-distance/tracks.json
python3 docs/evidence/tess-tglc-star-model/strap_distance.py score strap-distance/tracks.json --out strap-distance/sd-1.json
python3 docs/evidence/tess-tglc-star-model/post_gap_patches.py columns TNO2 73 strap-distance/columns-73.json
python3 docs/evidence/tess-tglc-star-model/post_gap_patches.py columns TNO2 19 strap-distance/columns-19.json
python3 docs/evidence/tess-tglc-star-model/strap_distance.py raw strap-distance/columns-73.json --out strap-distance/sd-2.json
python3 docs/evidence/tess-tglc-star-model/strap_distance.py raw strap-distance/columns-19.json --out strap-distance/sd-3.json
```

`TNO2` and `CONTROLS` are the input directories of [tno2-forced-inputs.tsv](tno2-forced-inputs.tsv) and of the
ED138 controls. The inputs are tile headers, ephemerides and the retained bin tables for SD-1, and the tiles of
sectors 19 and 73 for SD-2 and SD-3.
