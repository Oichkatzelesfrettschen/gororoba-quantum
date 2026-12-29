# Results: a column band carries the offset excess after the orbit gap of sector 59

Scored against [PREDICTIONS-post-gap-carrier.md](PREDICTIONS-post-gap-carrier.md), committed with
[post_gap_patches.py](post_gap_patches.py) at d1c9dd1b8 (2026-12-29, 04:16 UTC) before the run. The run used that
commit on the compute workstation (04:18 to 04:20 UTC, 8 workers, peak 5.6 GB under a 16 GB cap) on the retained
sector 59 inputs of 2010 WD81, each matching its sha256 in [tno2-forced-inputs.tsv](tno2-forced-inputs.tsv). The
first window replays the retained `59/gls-gap` array with a relative difference of 0 in amplitudes and variances.
Table: [patches-59.npz](post-gap-carrier/patches-59.npz) (sha256 be25ab98b941...); statistics:
[sector-59.json](post-gap-carrier/sector-59.json).

Evidence class: measured on retained cutouts. The column profile below was written after the table was read and is
exploratory.

Amplitudes here use the unit-sum kernel of `gls-gap`. The prediction quotes the retained `gls` array, whose kernel
is unnormalized, so its amplitudes (-36.6e-6 in the first bin) and these (-26.08) differ by the kernel sum; the bin
S/N agrees (-35.3, -33.4, -27.7, -19.0 in bins 0 to 3).

## Verdicts

Bins count from the first bin after the 1.44 day orbit gap. S(q) sums, over bins 0 to 3, the median of q over the 84
offset tracks; S(A) = -81.73 in the standard window.

| Id | Claim | Measured | Verdict |
|---|---|---|---|
| PG-1 | the excess stays under a 0.5 day least lag | 0.81 of S(A); the core gains 4 background samples | holds |
| PG-1 | the excess stays with the later side alone | 0.73 | holds |
| PG-1 | the excess stays with the earlier side alone | 1.77, above the band of 0.7 to 1.4 | fails |
| PG-2 | the mirror and the later bins are quiet | 0.009 and -0.013 of S(A) | holds (a control of the run) |
| PG-3 | a smooth surface carries the common part | smooth share 1.63, above the band of 0.6 to 1.4; kernel leak 0.006; 0.013 in the later bins | fails: mixed |
| PG-4 | the patch is lower on the core than on the annulus | level share 0.55 | holds |
| PG-5 | the surface spans the square | frame share -0.007: the square's surface is concave and its amplitude positive | fails |
| PG-6 | the smooth part decays as the amplitude does | 0.276 days against 0.326 | not scored, since PG-3 does not hold |

Every window fits all the track and bin pairs that the standard window fits, so no power check returns "no test".

## What the table shows

- The excess is in the frames after the gap, as step 1 of the derivation says: it survives a least lag of 0.5 days
  and a background taken after the bin alone.
- The background still shapes its size. With frames from before the gap alone it is 1.77 of standard, and then the
  bins 20 to 29 read +40.56 where the standard window reads +1.04; with frames from after the bin alone, the four
  bins before the gap read -43.02 where the standard window reads -0.73. The frames that follow the gap by 1.5 to 5
  days still hold part of what the first frames hold, and the two-sided median removes that part.
- The frame is lower on the core than on the annulus: the medians over tracks of the frame's own pixels are -4.46 on
  the core and +0.56 on the annulus in bin 0, against -1.41 and -2.31 in bin 9.
- Step 2 of the derivation fails. A surface fitted to the annulus and continued over the core gives 1.63 of the
  amplitude, so the annulus is more convex than the core is deep, and the quadratic surface of the whole square
  carries none of it. The common part is neither a field-wide bowl nor a structure hidden inside the core.

## The carrier: a band of columns (exploratory)

The object moves along a CCD row, at 2.5 pixels a day toward lower columns (unit vector -1.000, 0.008), so the 84
offset tracks of a bin lie on one column line and their patches share their columns.
[columns-59.json](post-gap-carrier/columns-59.json) gives, per bin, the median of each column of the frame less its
background median over the rows the offset tracks span.

| Bin | Track column | Columns 73 to 84 of the square | Other columns |
|---|---|---|---|
| -10 | 75.55 | 0.4, 0.6, 0.4, 0.1, 0.3, 0.6, 0.4, 0.1, 0.3, 0.5, ... | 0.10 |
| -1 | 72.58 | 0.0, 0.3, 0.4, 0.0, 0.0, 0.3, 0.3, 0.0, 0.0, 0.4, ... | 0.11 |
| 0 | 68.85 | 24.6, 68.9, 71.1, 31.0, 32.5, 71.5, 72.4, 31.8, 31.9, 69.7, 67.6, 22.7 | -6.0 |
| 3 | 68.00 | 19.4, 48.7, 49.3, 23.2, 25.5, 51.0, 50.9, 24.1, 25.4, 49.6, ... | -4.7 |
| 9 | 66.04 | 5.6, 11.3, 10.3, 5.0, 6.9, 11.8, 10.8, 5.2, 6.7, 11.5, ... | -1.3 |
| 20 | 62.33 | 0.5, 1.2, 1.1, 0.6, 0.7, 1.2, 1.2, 0.6, 0.6, 1.1, ... | -0.04 |
| 30 | 58.89 | -0.1, 0.0, 0.0, -0.1, -0.1, 0.1, 0.0, 0.0, 0.0, 0.0, ... | 0.13 |

- Twelve columns (73 to 84 of the square, CCD columns 1016 to 1027 of camera 1 CCD 4) brighten after the gap to 23
  to 72 against -6 elsewhere, in pairs four columns apart, and fade with the excess: 72, 51, 11 and 1.2 at bins 0,
  3, 9 and 20. Before the gap the same columns stand 0.3 to 0.6 above the rest. The row medians of bin 0 have a
  spread of 3.4.
- The object crosses those columns before the gap and stands 4 columns below their edge at the gap, so each patch
  of bins 0 to 9 holds the band's wing on one side of its annulus.
- A patch that repeats the column medians down its rows has an amplitude of -87.4, -91.1, -28.5 and -23.5 in bins 0
  to 3 under equal pixel weights, 2.82 of S(A), and between -0.82 and +0.61 in the twelve profile bins outside 0 to
  9. The columns alone give more than the measured excess, with its sign and its decay.
- Prediction CW-1, recorded before the weighted profile runs: the fit's inverse-variance weights account for the
  factor of 2.82 and for the spread between the windows, since the band columns vary among the background frames
  after the gap and so carry less weight there. For each background side (both, earlier, later), W is the sum over
  bins 0 to 3 of the amplitude of the column medians under the column medians of the pixel variances of that side.
  Predicted: W / S(A) of the same window (`both-1.5`, `left-1.5`, `right-1.5`: -81.73, -144.3, -59.62) lies in 0.7
  to 1.4 for each side, |W| is largest for the earlier side and least for the later side, and the weighted
  amplitude stays within 2 of zero in each of the twelve profile bins outside 0 to 9. Counts against: a ratio outside
  0.7 to 1.4, another order, or a profile bin outside 0 to 9 beyond 2. The weight-free sums of core median less
  annulus median (-7.15, -7.25, -7.52, -7.06 over the four windows) were read first and prompt the prediction; the
  per-column variances are unread. The column variance is a median over rows and omits each track's stars, which
  bounds how close the ratio can come to 1.
- hypothesis: the band is the detector's strap columns under scattered light at the start of the orbit. The pattern
  (column-wise, pairs at a fixed spacing, bright only while the background is high) matches the description of
  straps in the TESS Instrument Handbook as cited by the TESSreduce paper (arXiv:2111.15006; neither page was
  opened here). The handbook's list of strap columns for CCD columns 1016 to 1027 tests it.

## Consequences

- The offset tracks share the forward track's columns, so a column band enters the forward track and the offset
  tracks together, and the offset median that every calibrated score subtracts removes its common part. The band
  still widens the offset scatter of sector 59, which the score divides by.
- The step in the derivation that failed assumed that the offset positions sample the field evenly. They sample one
  column line, and a field that varies by column and is flat along it gives all of them the same amplitude.
- A background from before the gap alone doubles the excess, and one from after the bin alone lowers it: a
  one-sided background is no remedy.
- hypothesis: a per-column median of the frame less its background, taken over rows away from the track and
  subtracted before the fit, removes the excess; so does a mask of the band columns. Either needs a prediction on a
  field that no run has read, where the screen is the distance of the track from such columns while the background
  is high.

## Limits

- One sector. The other fields with a common part after a gap (ED138 sectors 12 and 66, 2010 WD81 sector 73) are
  unread at the frame level.
- The column profile, the strap reading and both remedies came after the table was read.
- The forward track reads +1.2 and +0.9 in S/N in bins 2 and 3 where the offset median reads -27.7 and -19.0; the
  profile is a median over rows and does not resolve rows, so the band's variation along a column is unread.
- The verdict on PG-1 for the earlier side depends on the bins 12 to 40 still holding the band, which the profile
  shows (5.5 at bin 12, 1.2 at bin 20) and the table does not test by itself.

## Replay

    "$PYTHON" -B post_gap_patches.py --self-test
    "$PYTHON" -B post_gap_patches.py read post-gap-carrier/patches-59.npz --check post-gap-carrier/sector-59.json
    "$PYTHON" -B post_gap_patches.py measure OUT 59 DEST      (compute workstation, 8 workers, 148 s)
    "$PYTHON" -B post_gap_patches.py columns OUT 59 JSON      (compute workstation, 8 workers)
