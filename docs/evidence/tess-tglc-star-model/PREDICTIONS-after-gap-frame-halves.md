# Predictions: halves of the frames of each bin after the gap of sector 59

Written before [the script](after_gap_frame_halves.py) reads any tile. Sector 59, camera 1, CCD 4, the 84 offset tracks
of [the strap or scatter study](strap-or-scatter-results.md). The question: the offset tracks scatter several times their
formal error in the ten bins after the gap. Is the scatter reproduced by other frames of the same bin, and if so, does
it follow the background level?

## Where the split sits

`tess.field_reader.read_field` averages the accepted cadences (quality 0) of three hours into a bin before anything else
reads them. The star model is fitted per bin frame, and `tess.gls_photometry.gls_matched_patch` takes the background and
the pixel variance of a bin from the bin frames 1.5 to 5 days away. The split therefore sits at the cadences: a cube of
half bins per half, each with its own star fit, background and variance. No cadence enters both halves of a split.

- **interleaved:** even and odd cadences by their rank among the accepted cadences of the bin.
- **time:** the first and the second half of them.

Both halves keep the bin times, the path, the pixel mask and the ePSF grid of the full cube. A bin of one cadence leaves
both halves. Limit: the two halves of a background bin see the same three hours, so content of the background bins that
is fixed within a bin is common to both halves and counts as shared. "Shared" means reproduced by disjoint cadences:
image structure and star model residuals, not photon or read noise.

## Statistics

For each bin, the amplitude less its median over the offset tracks, per half (A, B), with s = 1.4826 MAD over the tracks:

- S = (s(A+B)^2 - s(A-B)^2) / 4, N = s(A-B)^2 / 2, structure share S / (S + N). One track cannot lead these; the
  classical cov(A, B) form is reported beside them, with a flag where one track holds 0.2 or more of the sum of squares.
  A share can be negative.
- N is the noise of a half. A full bin holds N / 2, so S / (S + N / 2) is reported too. The verdict is on S / (S + N).
- Excess over formal: S less the median formal variance of a half, and S over it.
- Errors: leave out one block of 12 adjacent tracks at a time (7 blocks).
- Level: per half and track, P = a + b B(t) over bins 0 to 9 and 20 to 49 after the gap, B the median raw flux of the
  square in the bin. The level share is b b' B^2 / (b b' B^2 + a a') in shared variances across the halves over bins
  0 to 9. "follows the level" at 0.8 or more, "constant" at 0.2 or less, "both terms" between, "neither" when more than
  half of the shared pattern is left over.
- The path drifts 0.33 columns a bin, about 13 columns over these bins, so a track is not a fixed set of pixels. The
  level fit is read on the path, and on a "parked" reading that moves each bin's path by whole pixels onto the columns of
  the first bin after the gap. A pattern tied to pixels is testable by the fit on the parked reading.
- The amplitude is a difference from the background bins, so a constant star residual already cancels, and a part that
  follows the level leaves a term -b B(background) in a.
- Column move: the shared pattern on the path against the path moved by -25, -15, -5, -2, 2, 5, 15 and 25 columns, each
  half against the other, over bins 0 to 9. The mean at the moves of 15 and 25 columns, where the 11 column patches share
  no pixel, reads "row pattern" at 0.5 or more, "tied to pixels" at 0.2 or less, "both" between. On synthetic cubes that
  mean is -0.07 with a spread of 0.12 for a pattern of pixels and 1.00 for a pattern of rows (8 cubes).

## Squares and verdict

The read square (beside a strap group) and the far field far1. Per split: "structure" for a share of 0.8 or more in at
least 8 of bins 0 to 9 on both squares, "noise" for 0.2 or less in at least 8 on both, "both" otherwise. The overall
verdict is that of the two splits when they agree, else "both".

- **structure:** the formal error is not the lack; the scaled errors of the earlier study lower the weight of a pattern
  that is in the image and subtract nothing. A model of the pattern could remove it, and a scaled score stays to be read
  against the offset tracks, since the pattern repeats from bin to bin.
- **noise:** the formal error is too small, and scaling each bin's error by the offset tracks is the right weight.
- **both:** scaling covers the noise part; the shared part remains for a subtraction.

## Known before

From the retained tables and profiles; no tile is read for these.

- Scatter over formal error, bins 0 to 9: read square 19.5 to 5.7, far1 13.8 to 3.8; 0.98 to 1.04 outside the ten bins.
- Read square, bin 0: scatter 15.7 e/s against a formal 0.70; bin 9: 3.7 against 0.63. far1: 10.3 against 0.66, and 2.9
  against 0.68. Bins 20 to 45: scatter 0.6 to 1.0 against a formal 0.8 to 1.06.
- Raw level: about 1,000 e/s in bin 0, about 200 in bin 9, 22 in bin 20.
- Ranks of bins one apart correlate at 0.42 to 0.58 in bins 20 to 49, eight apart at -0.02 to 0.04.
- Estimate, not measured: photon noise of 1,000 e/s over about 10,000 s is 0.3 e/s a pixel, of order 1 e/s in a patch
  amplitude; at the levels of bins 20 to 49 it is 0.2 or less.

## What the synthetic cubes show of the rule

The self-test plants each cause at cadence level on the 84 offsets. These runs are exploratory and fix no threshold.

- A shared pattern times the level: pooled share 0.96 to 0.99 over 12 cubes.
- Independent noise: pooled share 0.00 with a spread of 0.07 over 12 cubes. Per bin it scatters widely: 8 or more of
  10 bins read 0.2 or less in 8 of 12 cubes on each split, so "noise" is a weak verdict to reach, and the pooled share
  with its error is read beside it.
- Noise in the background bins alone, halved: pooled share 0.0 with a spread of 0.14 to 0.19 over 36 cubes, since the
  ten bins share most of their background. The same noise against one background of full bins reads 0.99.

The 84 tracks lie 0.98 rows apart under 11 row patches, so they hold far fewer independent readings.

## Predictions

| Id | Prediction | What counts against it |
|---|---|---|
| FH-1 | "structure" on both splits: the share is 0.8 or more in at least 8 of bins 0 to 9 on both squares, and the pooled share is 0.9 or more | a split that reads "both" or "noise", or a pooled share under 0.9 on a square |
| FH-2 | S over the formal variance of a half is 30 or more in bins 0, 1 and 2 on both squares and splits | any of these bins under 30 |
| FH-3 | the pooled share of bins 20 to 49 lies between 0.2 and 0.8 on both squares and splits: a shared pattern persists at low background | 0.2 or less (the correlation of neighbor bins is not reproduced structure), or 0.8 or more |
| FH-4 | the pooled shares of bins 0 to 9 differ by 0.1 or less between the splits on each square | a larger difference: content that changes inside three hours |
| FH-5 | on the parked reading the pattern "follows the level" on both squares and splits, and its residual share is at most that on the path | another verdict, or a larger residual share when parked |
| FH-6 | the column move reads "tied to pixels" on both squares and splits | "row pattern" or "both" |
| FH-7 | field 2: a Gaia row of G 11 or brighter lies within 5 rows of offsets -19 to -11 along the columns of the window | the brightest row there is fainter than G 11 |

## What each outcome excludes

Three causes can give a shared pattern: a star residual, a multiplicative response error of pixels (strap or detector),
and the shape of the background inside a patch.

| Level | Column move | Excludes | Cannot part |
|---|---|---|---|
| follows the level | tied to pixels | a star residual fixed in flux; a background shape wider than the patch | a response error against a star model error that grows with the level, or against a background shape at pixel scale |
| follows the level | row pattern | a pixel response error and a star residual | a background shape along rows against a response of whole rows |
| constant | tied to pixels | a response error and a background shape | a star residual against any other fixed pixel error |
| constant | row pattern | all three as stated | a readout pattern against another fixed row term |

A "noise" verdict excludes all three. A level outcome alone never parts a response error from a background shape, since
both scale with the level.

## Field 2

`stars` lists the five brightest rows of the model catalog of its Gaia cone at offsets -24 to -6 rows, within 5 columns
of the columns of bins 0 to 9, with magnitude, offset from the path and rows outside the nine tracks that score +274 to
+694. It reads no statistic of the field.

## Run

```sh
cd docs/evidence/tess-tglc-star-model
"$PYTHON" -B after_gap_frame_halves.py --self-test
"$PYTHON" -B after_gap_frame_halves.py measure READ halves-read.npz
"$PYTHON" -B after_gap_frame_halves.py measure FAR1 halves-far1.npz
"$PYTHON" -B after_gap_frame_halves.py verdict halves-read.npz halves-far1.npz --out verdict.json
"$PYTHON" -B after_gap_frame_halves.py stars FIELD2 --out stars-field2.json
```

`READ` is the folder of the read square (`tno2_forced_recovery.py` layout), `FAR1` and `FIELD2` those of
[strap-or-scatter/inputs.tsv](strap-or-scatter/inputs.tsv) and
[post-gap-fresh-fields/inputs.tsv](post-gap-fresh-fields/inputs.tsv).

## Addition after a synthetic field, 2026-12-30T19:13Z, before any tile is read

Exploratory, one cube. A made-up field with static Gaussian stars, a uniform background that decays after the gap, white
noise, no pixel response error and no background shape went through `measure` and `verdict`, star model included. On
both splits it read "both" in the window (pooled share 0.35 and 0.32, error 0.11), a pooled share of 0.00 in bins 20 to
49, "tied to pixels", and "follows the level" on the path and parked readings (level share 0.88 to 0.96).

So the star model fit alone can leave a shared pattern that follows the level, and "follows the level" holds for a star
model residual that grows with the level as well as for a response error or a background shape. It excludes none of the
three causes of the results page. It excludes only a term that does not change with the level, and the temporal median of
`gls_matched_patch` already removes a static pattern before the fit. The first row of the table above reads in that sense:
its "star residual fixed in flux" is such a term. The column move and the difference between the two squares are what is
left to part the causes, and a star model residual against a response error stays open on both. FH-1 to FH-7 and the
thresholds stand as written.

## Addition: do the pixel weights make the scatter, 2026-12-30T21:51Z, before any equal-weight amplitude is read

Written after the results page and its first review. The review showed on made-up patches that a pattern of columns or a
smooth background, which moves every track of a row alike at equal pixel weights, becomes scatter between tracks through
the pixel variance that `gls_patch_amplitude` weights by. `strap_or_scatter.bin_fit` returns the amplitude at equal
weights beside the GLS one, and `measure` dropped it.

**Inputs.** `weights FOLDER NPZ` of the script, path reading, bins 0 to 9, the 84 offsets, both splits, on the far field
far1 (`~/scratch/m732/in/strap-or-scatter/far1`) and on field 2 (`~/scratch/m732/in/fresh-fields/f02`). The read square
is not on this host, so no halves of it enter. The scans `strap-or-scatter/scan-01.npz` to `scan-03.npz` (scan-01 is the
read square) hold both amplitudes of full bins at move 0; their equal-weight column has not been read.

**Statistic.** Per field, split and bin, S of the equal-weight amplitudes over S of the GLS amplitudes, the same tracks,
S as above; the pooled share S / (S + N) of the equal-weight halves; and the correlation of the two shared patterns,
each half of one against the other half of the other.

**Thresholds, per field and split.**

- "the weights make the scatter": the ratio is 0.25 or less in 8 or more of the ten bins.
- "the weights do not": the ratio is 0.5 or more in 8 or more bins, the equal-weight pooled share is 0.8 or more, and the
  correlation of the patterns is 0.5 or more.
- "undecided" otherwise, which includes a ratio between the two bounds and a large equal-weight S of another pattern.
  A field reads a verdict when both splits do, and the test when both fields do.

A ratio above 1 counts for "do not": equal weights also stop down-weighting pixels of star residuals, so it says that the
weights lower the pattern. A small ratio on far1, which lies on no strap, points to a smooth background through the
weights and not to a strap.

**Prediction.** "the weights do not" on both fields and splits. In the full-bin scans, the equal over GLS squared scatter
is 0.5 or more in at least 8 of bins 0 to 9 of each of the three fields. **Against it:** a field or split that reads
"make" or "undecided", or a scan with 3 or more bins under 0.5. The scans do not enter the verdict.

**Known before.** The GLS halves of far1 (the results page); the rerun must reproduce their path amplitudes to 1e-6 of
their spread. No halves of field 2 exist. The retained scatter over formal error of the fields.

**Calibration, exploratory, synthetic cubes only.** A column pattern under pixel noise with star-like blobs reads a pooled
ratio of 0.001 and "make" on both splits; a fixed pattern of pixels reads 4.3 and 4.4 and "do not". Both are in the
self-test.

## Notes added after the weight test ran, 2026-12-30T23:07Z

- The addition above calls `scan-01.npz` the read square. It is field 1; the read square lies 160 rows above it
  ([strap or scatter predictions](PREDICTIONS-strap-or-scatter.md)) and has no equal-weight amplitude on this host. The
  three scans are fields 1 to 3, and the registered scan prediction stands for them.
- "Known before" gives the raw level as about 1,000 e/s in bin 0 and 22 in bin 20. Those are levels above the temporal
  background, as the column profiles of the strap study read them. The retained halves hold the whole median flux, 1,268
  and 244 e/s on the read square. The two differ in their zero point.
- The run section above points `FIELD2` at the inputs of the fresh fields, which hold field 1. The tiles of field 2 are
  those under `field-02` of [strap-or-scatter/inputs.tsv](strap-or-scatter/inputs.tsv), listed again in
  [after-gap-frame-halves/inputs.tsv](after-gap-frame-halves/inputs.tsv).
- The calibration above plants no smooth background. Plants made after the run read "the weights make the scatter" at
  16, 20 and 24 pixels, "undecided" at 6 and 12 and "the weights do not" at 3, so the verdict excludes a broad
  background alone.
