# Predictions: a strap band or scattered light behind the after-gap offset bias of sector 59, and a remedy

Written before [strap_or_scatter.py](strap_or_scatter.py) reads any pixel, and amended before it as well: the first
version (commit f8064c8d3) placed the far field at 936 columns, took the mean of SS-4 after the median over the tracks,
and named no second far field. The record of the runs is
`strap-or-scatter-results.md`.

## Question

Two squares of TESS sector 59, camera 1, CCD 4 hold a negative offset bias in the ten bins after the orbit gap
([post-gap-fresh-fields-results.md](post-gap-fresh-fields-results.md)). Both keep the same detector columns, so two
readings predict them alike:

- **Band.** The listed strap columns 973 to 982 answer the high background of the orbit's start more strongly than
  their neighbors. The bias exists where a patch holds part of that band.
- **Scatter.** The background after the gap covers this part of the CCD, and its shape inside a patch, or a variance
  that the fit understates there, gives the bias at any column.

## The test inside one square

Field 1 of [PREDICTIONS-post-gap-fresh-fields.md](PREDICTIONS-post-gap-fresh-fields.md) spans science columns 900 to
1038, and its track lies at 967.85 at the first bin after the gap. Moving the path by a whole number of columns inside
that square changes the column alone: the rows, the frames, the background samples and the subpixel phase stay. The
scan takes 126 positions, 60 columns down to 65 columns up, and fits the 84 offset tracks in the ten bins after the gap
and in the ten bins from 20 to 29 after it.

At equal pixel weights the amplitude of a bin is a sum of patch values with weights that add to zero (the fit has a free
level). Let c(x) be a pattern of columns and q(x) the sum of the weights over the rows of a patch column. The amplitude
at position u is the sum over x of q(x - u) c(x), and a whole-column move leaves q as it is. The sum over all u is then
the sum of q times the sum of c, which is zero when the pattern lies inside the scan. A smooth surface that crosses the
scan has no such cancellation. This is an identity of the fit at equal weights; the retained fit weights pixels by their
variance, which differs on the band, so it holds there only in part.

## Known before

- Field 1 has an offset median of -17.02, of which the ten bins hold 0.986. Its reverse track scores positive where it
  rides onto columns 971.5 to 973. No raw flux and no column profile of field 1 has been read.
- The read square, 160 rows above: raw level 1030 at the first bin after the gap; the strap columns stand 0.073 to 0.077
  of the level above a line through their neighbors; tracks whose patch center reaches column 67 of the square carry the
  bias, and tracks one column lower carry an eighth of it.
- Nothing is known of a track between columns 900 and 960 or above 985 in either square.

## Statistics

- **Window score W(u).** For each offset track, the inverse-variance S/N of its ten bins; W is the median over the 84
  tracks. W(0) is the score at the path itself.
- **Far positions.** Those whose patch centers stay 15 columns or more from every listed strap column in all ten bins:
  below column 958 and above column 999. A patch reaches 5 columns, and the band of the read square 2 more.
- **Equal-weight amplitude E(u).** For each track, the summed equal-weight amplitude of the ten bins. SS-4 takes the
  mean over the scan of each track over that track's largest magnitude, and then the median over the tracks.

From the ephemeris and the plate solution alone, the tracks of field 1 run along the rows: the 84 offset tracks meet
the same columns to 0.4 (964.6 to 968.3 in the ten bins), so each far position is far for each track.

## Predictions

| Id | Field | Prediction (the band reading) | What counts against it |
|---|---|---|---|
| SS-1 | 1 | `strap_distance.py raw` on the column profile: the listed columns stand 0.02 to 0.15 of the level above the line, at a level of 50 or more | a share outside that range; both readings allow the share, so SS-1 alone separates nothing |
| SS-2 | 1 | the median of W over the far positions, over W(0), is 0.2 or less in magnitude on each side | "scatter" when both sides hold 0.5 or more; "mixed" between |
| SS-3 | 1 | the largest W lies where the patch centers meet columns 973 to 982, and is at least the magnitude of W(0) | a largest W elsewhere, or a smaller one |
| SS-4 | 1 | the mean of E over the scan is 0.1 or less of its largest magnitude, as the median over the tracks | a larger mean: a part of the bias crosses the whole scan |
| SS-5 | far | the first far field below whose raw level at the first bin after the gap is 300 or more has an offset median under 3 in magnitude | a magnitude of 3 or more; with all three under a level of 300 there is no test |

The far fields are the read path moved by whole pixels, in this order: (160, -20), (-176, -20) and (160, -300) columns
and rows. Their first bins after the gap lie at science columns 1128, 792 and 1128, 52, 53 and 52 columns from the
nearest listed one. They are the nearest squares to field 1 that lie 50 columns from every listed column and overlap
neither the read pixels nor the 13 listed fields that stay unread. The level is read before the offset median, and a
field under the level is recorded and left.

What SS-1 to SS-5 leave open: they part a cause fixed to the columns of this group from one that covers the area, which
includes an understated variance of the bins after the gap. A column feature other than a strap (a bleed column, a
charge trap) at the same columns would read as a band too, since both squares hold one strap group. Only another strap
group, in the listed fields, tests the strap itself.

## Remedy

Three remedies are scored on one unread field: the first of fields 2 to 14, in the order of the earlier list, that passes
the screen of 3 without a remedy.

- **drop**: leave out the ten bins after the gap.
- **columns**: take the median of each column of each frame from that column, over all 140 rows, before the fit.
- **mask**: leave out the listed strap columns.

A source of 0.91 e/s, the flux the search measured for 2010 WD81, is planted along each of the 84 offset tracks in turn,
in the star-subtracted frames before the remedy.

| Id | Prediction for "columns" | What counts against it |
|---|---|---|
| RM-1 | the offset median falls under 3 in magnitude and to a quarter or less of its value | either clause |
| RM-2 | the source adds 0.9 or more of the S/N it adds without a remedy, and 0.9 or more of the flux | either clause |

"drop" and "mask" are reported beside it. The run stops at the first field that passes and after five
fields at the latest. Each field read also gives a screen of the earlier list, and its row goes into the results. If none
of the five passes, RM-1 and RM-2 have no test, the signal each remedy costs is reported from the first of them, and the
question of the bias stays open. The planted source meets the remedy and the fit; it does not meet the star model, which every variant shares.

## Order

1. Scan and remedies on the read square, as a control on known data, with no verdict.
2. SS-1 to SS-4 on field 1, whose tiles are on the workstation.
3. SS-5: place, fetch and fit the far fields in order until one has the level.
4. RM-1 and RM-2: place, fetch and fit fields 2, 3, ... until one passes.

A change to a statistic after step 1 is recorded here as a dated addition before step 2.

## Addition after the control, 2026-12-29T21:28Z

Step 1 is done; no pixel of field 1's profile, of a far field or of a listed field is read. On the read square:

- The control bins 20 to 29 leave the square at the lowest positions (moves of -55 and below), since the path drifts to
  lower columns. They enter no verdict, so the script asks a score of the window bins alone.
- Without a remedy the offset median is -13.11 and the scatter of the 84 offset tracks 13.42. "columns" gives -0.92 and
  9.06, "drop" 0.80 and 2.93, "mask" -11.26 and 12.25. The source keeps 1.02, 0.96 and 0.98 of its S/N.

So the median of a column removes the net bias and leaves most of the scatter, which RM-1 does not see. One prediction
is added for the unread field:

| Id | Prediction for "drop" | What counts against it |
|---|---|---|
| RM-3 | the offset median falls under 3 in magnitude, the offset scatter is half or less of the one under "columns", and the source keeps 0.9 or more of its S/N | any clause |

## Addition for another strap group, 2026-12-29T21:42Z, before fields 1 and 2 are read

Each listed field puts its track 5.15 columns below another listed M2 group; field 2 lies below columns 845 to 854. Its
screen therefore asks the question that SS-1 to SS-5 leave open.

| Id | Field | Prediction (straps) | What counts against it |
|---|---|---|---|
| SS-6 | 2 | the offset median is -3 or lower, and the same scan inside its square reads "band" by SS-2 with its largest W on columns 845 to 854 (SS-3), if the raw level at the first bin after the gap is 300 or more | any clause; under a level of 300 there is no test. A field without the bias there leaves a feature of columns 973 to 982 alone |

## Addition after fields 1 and 2, 2026-12-29T22:59Z

Fields 1 and 2 and the first far field are read. SS-1 to SS-5 hold and SS-6 fails: the offset median of field 2 is
+2.50. No pixel of field 3 is read; its tiles are being fetched. The scans of fields 1 and 2, laid over each other by
the distance to the first column of their strap groups, correlate at 0.976 over columns -4 to 15 with a slope of 0.95,
and at 0.68 at most with the groups 20 columns or more apart. The rule below was chosen on that pair, so field 3 is its
test. Field 3 lies below columns 1195 to 1204.

| Id | Field | Prediction | What counts against it |
|---|---|---|---|
| SS-7 | 3 | `match` of the scans of fields 1 and 3: a correlation of 0.9 or more, above every value with the groups 20 columns or more apart, and a slope of 0.7 to 1.3, if the raw level at the first bin after the gap is 300 or more | any clause; under a level of 300 there is no test |

SS-7 says that a strap group carries one profile of the bias. It leaves the sign at the path open, which SS-6 got wrong.

## Addition after fields 1 to 3, 2026-12-29T23:48Z

Fields 1, 2 and 3 and the first far field are read, SS-7 and RM-1 to RM-3 hold on field 3, and the first reader of the
change found what the statistics above had missed: in the ten bins after the gap the scatter of the 84 offset tracks is
4 to 85 times the formal error in every square, the far field among them, and 0.98 to 1.04 times it in the other bins.
The strap columns give the offsets their common sign, and an error understated over the area gives them their scatter.

That names a remedy without a window set by hand. **scaled**: each bin's error is multiplied by the scatter of the
offset tracks over their formal error in that bin, 1 at the least; a track above the path takes the ratios of the tracks
below it, and the reverse. On the four squares read so far the source stands 6.2 to 8.7 offset scatters out with it,
3.2 to 6.7 under "drop" and 0.4 to 3.2 without a remedy. Those figures chose the rule, so an unread field tests it.
Field 4 is the next of the list and no byte of it has been fetched.

| Id | Field | Prediction | What counts against it |
|---|---|---|---|
| RM-4 | 4 | under "scaled" the offset median is under 3 in magnitude, and the S/N of the planted source over the offset scatter is at least that under "drop" and at least twice that without a remedy | any clause |
| SS-8 | 4 | the scatter over the formal error is 3 or more in each of the ten bins, and its median over the other bins is 0.9 to 1.1 | either clause |

RM-1 to RM-3 keep field 3 as their test. The screen of field 4 is reported.

## Run

```sh
cd docs/evidence/tess-tglc-star-model
"$PYTHON" -B strap_or_scatter.py --self-test
"$PYTHON" -B strap_or_scatter.py scan FOLDER scan-01.npz
"$PYTHON" -B strap_or_scatter.py verdict scan-01.npz --out strap-or-scatter/scan-01.json
"$PYTHON" -B strap_or_scatter.py place TNO2 FAR 1; ... fetch FAR; ... cone FAR; ... remedies FAR remedies-far.npz
"$PYTHON" -B strap_or_scatter.py far remedies-far.npz columns-far.json --out strap-or-scatter/far.json
"$PYTHON" -B strap_or_scatter.py score remedies-KK.npz --out strap-or-scatter/remedies-KK.json
```

`FOLDER` holds `59/` and `cones/`. `match` takes the column profile of the second field, and `tracks` scores SS-8. The column profiles come from `post_gap_patches.py columns FOLDER 59 JSON`. Each
field takes four tiles of 1.5 GB; the ceiling is three far fields, five listed fields and two hours on 8 workers.
