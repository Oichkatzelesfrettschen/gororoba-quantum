# Predictions: the after-gap offset bias on fields of sector 59 that no run has read

Written before any pixel of the fields below is fetched. The record of the run is
`post-gap-fresh-fields-results.md`; the script is [post_gap_fresh_fields.py](post_gap_fresh_fields.py).

## Question

In TESS sector 59 the 84 offset tracks of 2010 WD81 share a negative score, and the ten time bins after the orbit
gap hold all of it ([bin-order-results.md](bin-order-results.md)). One field of seven shows such a bias, so the
share of a bias has had one field to stand on. [post-gap-carrier-results.md](post-gap-carrier-results.md) traces
the bias of that field to a band of bright columns beside the track, read as a listed strap group.
[strap-distance-results.md](strap-distance-results.md) then fails to find that reading in the ED138 fields. Two
things are untested: whether a second field has an offset bias at all, and whether the bins after the gap hold it.

## Fields

A field is the sky path of 2010 WD81 in sector 59 (camera 1, CCD 4) moved by a whole number of detector columns
and rows. It holds no body, and the offset bias needs none: the statistic is that of the 84 offset tracks.

| Order | Columns | Rows | Strap group below which the track lies after the gap |
|---|---|---|---|
| 1 | 0 | -160 | 973 (the group of the read square) |
| 2 | -128 | -320 | 845 |
| 3 | +222 | -160 | 1195 |
| 4 | -256 | -160 | 717 |
| 5 | +350 | -320 | 1323 |
| 6 | -384 | -320 | 589 |
| 7 | +478 | -160 | 1451 |
| 8 | -512 | -160 | 461 |
| 9 | +606 | -320 | 1579 |
| 10 | -640 | -320 | 333 |
| 11 | +734 | -160 | 1707 |
| 12 | -768 | -160 | 205 |
| 13 | +862 | -320 | 1835 |
| 14 | 0 | -480 | 973 |

- **The choice follows the strap reading, and narrows the test.** In each field the track lies 5.15 columns below
  the first column of a listed M2 group at the first bin after the gap, as it does in the read square. Fields
  chosen by that distance say nothing about a track far from every listed column, and all 14 share one sector, one
  CCD and one orbit gap with the read square, so they share its scattered light. A share measured here is a second
  field of that sector, with other pixels and other stars.
- **The pixels are unread.** The 140 pixel squares do not overlap one another or the read square (corner 943, 1362
  in one-based FFI coordinates), and all lie below FFI row 1492, where the strip of this CCD that the cross-sector
  search read begins. The targets that the slow-track forecast reserves (2026 XZ5, 2025 LK15) lie in other
  sectors.
- **The placement reads headers alone.** `place` moves the ephemeris through the WCS of the read square, fetches
  a 12 pixel probe cutout at the path midpoint, reads its header, and corrects the move until the track lies within
  0.2 pixel of its place at the first bin after the gap (time 2923.99496 of the retained table). It writes the
  realized column and its distance from the nearest listed column to `placement.json`.

## What was known before

- 2010 WD81, sector 59, retained tables: the median score of the 84 offset tracks is -12.71 under the `gls`
  settings and -13.11 under the `gls-gap` settings; without the ten bins after the gap it is 0.79 and 0.76, a
  share of 1.06 in both. The six other retained fields have medians of -1.37 to 0.59.
- The script of this commit runs the `gls-gap` settings. A replay of the read square with it on the compute
  workstation took 155 s and wrote the retained `gls-gap` array of sector 59 byte for byte (sha256 3f39de92...).
- After the gap the raw background of the read square stands at 1030 and falls to 211 within nine bins. The
  background of the fields below is unread.
- The strap-distance predictions failed on the ED138 fields (SD-1a, SD-1b), and their raw-flux clauses found no
  bin at the level they ask.

## Statistics

- **Screen.** The median of the `snr` column over the 84 offset tracks of a field's track table (`gls.tsv`). A
  field passes when its magnitude is 3 or more. The screen reads no bin.
- **Share.** From the bin table of a field that passes (`gls.npz`), with the shares of `bin_order.shares_of`:
  the offset median M is the median over the offset tracks of the summed shares, and W is the same median
  without the ten bins after each gap longer than 0.5 day. The share is 1 - W / M.

## Predictions

- **FF-1.** Field 1 passes the screen, and its offset median is negative. The strap reading predicts it: the band
  follows its columns, and field 1 holds the same columns 160 rows away.
- **FF-2.** On the first field in the order above that passes the screen, the share lies in 0.8 to 1.2.
- **Stop.** The run goes through the fields in order and ends at the first that passes the screen. The bin table
  of a field is opened only after its track table passes. If none of the 14 passes, FF-2 has no test and the
  record says so.
- **Sign.** The screen passes on the magnitude. A positive median of 3 or more ends the run like a negative one
  and FF-2 is scored on it; the reading predicts no such sign, and the record says which sign passed.
- **A field that cannot be placed** (its square leaves the science pixels, holds read pixels, or its track misses
  its place after four rounds) is recorded with its reason and skipped; the run goes on with the next field.

## What each outcome means

- FF-1 holds: a second field of the sector has the bias where the reading puts it. FF-1 fails: 160 rows away the
  same columns carry no bias of that size, which the reading as stated does not predict. A lower background after
  the gap, a strap response that changes along the column, or other stars under the offset tracks could each
  account for it, and the background level of field 1 is then the first thing to read.
- FF-2 holds: the bins after the gap hold the bias in a second field, and a fit that drops or models those bins
  is the remedy to test. FF-2 fails under 0.8: part of that field's bias lies in other bins. FF-2 fails over 1.2:
  the bins after the gap hold more than the net bias and the other bins offset part of it. In both the share of
  1.06 in the read square does not carry over.
- A field after the first passes the screen while field 1 does not: the bias depends on more than the columns.

## Run

```sh
cd docs/evidence/tess-tglc-star-model
"$PYTHON" -B post_gap_fresh_fields.py --self-test
"$PYTHON" -B post_gap_fresh_fields.py place TNO2 OUT K     # headers alone
"$PYTHON" -B post_gap_fresh_fields.py fetch OUT K
"$PYTHON" -B post_gap_fresh_fields.py cone OUT K
GOROROBA_WORKERS=8 "$PYTHON" -B post_gap_fresh_fields.py gls OUT K
"$PYTHON" -B post_gap_fresh_fields.py screen OUT/fKK/59/gls.tsv --out post-gap-fresh-fields/screen-KK.json
"$PYTHON" -B post_gap_fresh_fields.py share OUT/fKK/59/gls.npz --out post-gap-fresh-fields/share-KK.json
```

One field takes four TESScut tiles of about 1.5 GB each, one Gaia cone and about 155 s of fitting on 8 workers.
The ceiling is the 14 fields: 85 GB of tiles and under three hours.
