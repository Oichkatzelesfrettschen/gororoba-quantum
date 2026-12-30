# Results: the post-gap offset excess of sector 59 under four background windows

Scored against [PREDICTIONS-post-gap-carrier.md](PREDICTIONS-post-gap-carrier.md), committed with
[post_gap_patches.py](post_gap_patches.py) at d1c9dd1b8 (2026-12-29, 04:16 UTC) before the run. The run used that
commit on the compute workstation (04:18 to 04:20 UTC, 8 workers, peak 5.6 GB under a 16 GB cap) on the retained
sector 59 inputs of 2010 WD81, each matching its sha256 in [tno2-forced-inputs.tsv](tno2-forced-inputs.tsv). The
first window replays the retained `59/gls-gap` array with a relative difference of 0 in amplitudes and variances.
Table: [patches-59.npz](post-gap-carrier/patches-59.npz) (sha256
be25ab98b9410dd60eb8a313f17a4844cb1b06c159f952f61c71378f8fdef05e); statistics:
[sector-59.json](post-gap-carrier/sector-59.json). After the read, `verdicts()` changed to return "no test" where a
scored quantity is missing and to take the sample gain of PG-1 as the median of the paired gains (`core_gain`, 4.0)
where it took the difference of two medians (also 4.0), and the read gained its `reported` key; every verdict and
every earlier key of `sector-59.json` is unchanged. PG-5 tests the quadratic surface of the square and no
higher-order one.

Evidence classes: the verdict table is measured on retained cutouts against a prior prediction. Everything after it
was written after the table was read: its numbers are measured, and each reading of them is exploratory. The
column profile is exploratory as a whole. One prediction, CW-1, precedes the one run that tests it.

Amplitudes here use the unit-sum kernel of `gls-gap`. The prediction quotes the retained `gls` array, whose kernel
is unnormalized, so its amplitudes (-36.6e-6 in the first bin) and these (-26.08) differ by the kernel sum; the bin
S/N agrees (-35.3, -33.4, -27.7, -19.0 in bins 0 to 3).

## Verdicts

Bins count from the first bin after the 1.44 day orbit gap. S(q) sums, over bins 0 to 3, the median of q over the 84
offset tracks; S(A) = -81.73 in the standard window.

| Id | Claim | Measured | Verdict |
|---|---|---|---|
| PG-1 | the excess stays under a 0.5 day least lag | 0.81 of S(A); the core gains 4.0 background samples, the least that scores | holds |
| PG-1 | the excess stays with the later side alone | 0.73 | holds |
| PG-1 | the excess stays with the earlier side alone | 1.77, above the band of 0.7 to 1.4 | fails |
| PG-2 | the mirror and the later bins are quiet | 0.009 and -0.013 of S(A) | holds (a control of the run) |
| PG-3 | a smooth surface carries the common part | smooth share 1.63, above the band of 0.6 to 1.4; kernel leak 0.006; -0.013 in the later bins | fails: mixed |
| PG-4 | the patch is lower on the core than on the annulus | level share 0.55 | holds |
| PG-5 | the surface spans the square | frame share -0.007: the square's surface is concave and its amplitude positive | fails |
| PG-6 | the smooth part decays as the amplitude does | 0.276 days against 0.326 | not scored, since PG-3 does not hold |

Every window fits all the track and bin pairs that the standard window fits, so no power check returns "no test".

Two properties of the one-sided windows go beyond the prediction's text, which says they change the background
frames alone. They accept a pixel with 4 samples on their one side where the standard window asks 4 on each side, so
they fit 15866 and 15780 track and bin pairs against 14490 (finite amplitudes of `patches-59.npz`). And each window
takes its pixel variances from its own frames, so the fit's weights change with the window.

## What the table shows (numbers measured, readings exploratory)

- The excess is in the frames after the gap, as step 1 of the derivation says: it survives a least lag of 0.5 days
  and a background taken after the bin alone.
- The patch itself hardly changes with the window. The sum over bins 0 to 3 of the core median less the annulus
  median is -7.15, -7.25, -7.52 and -7.06 in the four windows, a range of 6 percent, while S(A) is -81.73, -66.25,
  -144.3 and -59.62, a range of 2.4 times (`reported.windows`). The window therefore changes the amplitude through
  the pixel weights and not through the background median, and the failure of PG-1 for the earlier side is a
  failure of its band, not of step 1.
- The frame is lower on the core than on the annulus: the medians over tracks of the frame's own pixels are -4.46 on
  the core and +0.56 on the annulus in bin 0, against -1.41 and -2.31 in bin 9.
- Step 2 of the derivation fails. It takes the residual field as stationary over the square, so that the mean of the
  amplitude over positions is the field mean times a zero weight sum, and it lets a surface over the whole square
  alone give a common part. The square's quadratic surface carries -0.007 of the excess. The surface fitted to each
  annulus gives 1.63 of it, more than the excess itself.
- Step 1 argues that the excess frames are at most 10 of 56 background samples, which a median passes over. That
  holds for a two-sided window alone: with the earlier side alone the bins 20 to 29 read +40.56 (their earlier
  frames include bins 0 to 9), and with the later side alone the four bins before the gap read -43.02.
- The square's surface is anisotropic: its curvature across columns is -0.0016 in bin 0 and along them +0.0002
  (`frames` of the table, fields `curve_xx` and `curve_yy`), which the summed curvature of `sector-59.json` hides.
- The forward track reads -40.0 and -43.2 in bins 0 and 1 and +2.0 and +1.4 in bins 2 and 3 (S/N -22.9, -24.2, +1.2,
  +0.9). The reverse track, which crosses the same columns in the other direction, reads -107.8, -172.2 and -121.8 in
  bins 0 to 2, -6.9 in bin 3 and +13.4 to +66.2 in bins 4 to 9 (`reported.forward`, `reported.reverse`).
- The scaled median absolute deviation of the 84 offset amplitudes is 15.7, 16.9, 15.5 and 9.5 in bins 0 to 3 and
  3.7 in bin 9 (`reported.offset_scatter`): the spread between tracks rises and decays with the common part.

## The carrier: a band of columns (exploratory)

The object moves along a CCD row, at 2.59 pixels a day toward lower columns over bins 0 to 9 (2.81 columns in 1.087
days; unit vector -1.000, 0.008), so the 84
offset tracks of a bin lie on one column line, 0.36 columns to either side of the forward track, and their patches
share their columns. The stationarity that step 2 assumes fails for that reason: the offset positions sample one
line, and a field that varies by column and is flat along it gives all of them the same amplitude.
[columns-59.json](post-gap-carrier/columns-59.json) (sha256
69a6c857a92b59138a7162c1413aba5bf965ec7430ea8274e5720803d7f1dd20) gives, per bin, the median of each column of the
frame less its background median over the rows the offset tracks span (`columns`, from column 40 of the square).
[column-share-59.json](post-gap-carrier/column-share-59.json) holds every derived number of this part
(`post_gap_patches.py share`).

| Bin | Track column | Columns 73 to 84 of the square | Median of columns 40 to 64 |
|---|---|---|---|
| -10 | 75.55 | 0.4, 0.6, 0.4, 0.1, 0.3, 0.6, 0.4, 0.1, 0.3, 0.5, 0.2, -0.1 | 0.10 |
| 0 | 68.85 | 24.6, 68.9, 71.1, 31.0, 32.5, 71.5, 72.4, 31.8, 31.9, 69.7, 67.6, 22.7 | -6.0 |
| 3 | 68.00 | 19.4, 48.7, 49.3, 23.2, 25.5, 51.0, 50.9, 24.1, 25.4, 49.6, ... | -4.7 |
| 9 | 66.04 | 5.6, 11.3, 10.3, 5.0, 6.9, 11.8, 10.8, 5.2, 6.7, 11.5, ... | -1.3 |
| 20 | 62.33 | 0.5, 1.2, 1.1, 0.6, 0.7, 1.2, 1.2, 0.6, 0.6, 1.1, ... | -0.04 |
| 30 | 58.89 | -0.1, 0.0, 0.0, -0.1, -0.1, 0.1, 0.0, 0.0, 0.0, 0.0, ... | 0.13 |

- Twelve columns brighten after the gap against -6 elsewhere: six of them, in three pairs four columns apart
  (columns 74 and 75, 78 and 79, 82 and 83 of the square), to between 67.6 and 72.4 in bin 0, and the six between
  and beside them to between 22.7 and 32.5. They fade with the excess: column 78 reads 71.5, 51.0, 11.8 and 1.2 at
  bins 0, 3, 9 and 20. At bin -10 columns 74, 75, 78, 79 and 82 read 0.41 to 0.64 against 0.10 for the median of
  columns 40 to 64.
- The level of the other columns moves with the band: the median of columns 40 to 64 is -6.0, -4.7 and -1.3 at bins
  0, 3 and 9. A level leaves the amplitude unchanged, so the profile acts through its rise toward the band.
- The object crosses those columns before the gap and stands 4 columns below their edge at the gap, so each patch
  of bins 0 to 9 holds the band's wing on one side of its annulus.
- The offset tracks split by the column their patch is centered on, and the amplitude steps with it. In bin 1 the
  52 tracks whose patch is centered on column 69 have a median of -28.70 and the 32 centered on column 68 have
  -14.05; in bin 5, 29 tracks on column 68 have -9.84 and 55 on column 67 have -5.21; in bin 8, 32 tracks on column
  67 have -4.62 and 52 on column 66 have -0.57 (`tracks_by_center_column`; the center is the rounded track column
  less 0.007584 times the offset). A patch reaches 5 columns, so the step falls where a band column leaves the
  patch.
- The reverse track enters the band from the other side: negative while the band lies in its wing (bins 0 to 2),
  positive once the band lies on its core (bins 4 to 9).
- A patch that repeats the column medians down its rows has an amplitude of -87.4, -91.1, -28.5 and -23.5 in bins 0
  to 3 under equal pixel weights, 2.82 of S(A), and between -0.82 and +0.61 in the twelve profile bins outside 0 to
  9 (`column_amplitude`).

### The band is in the raw flux, at 8 to 10 percent of the background level

`raw_columns` gives the same medians for the cutout flux before the star model, less its own background median.

| Bin | Level of columns 40 to 64 | Column 78 less the level | Share |
|---|---|---|---|
| -10 | 9.85 | 1.05 | 0.107 |
| 0 | 1030 | 80 | 0.078 |
| 3 | 735 | 63 | 0.086 |
| 9 | 174 | 17 | 0.098 |
| 15 | 51.1 | 5.3 | 0.104 |
| 30 | 3.97 | 0.05 | 0.013 |

- The whole field stands 1030 above its background at the first bin after the gap and decays to 174 by bin 9 and
  to 4 by bin 30: the background of the orbit's start. The pair columns stand a further 0.08 to 0.10 of that level
  above it in bins 0 to 15 (column 78: 0.078 to 0.104), and the columns between the pairs about half as much
  (`raw_flux`; the stored medians have three digits).
- The band is therefore in the detector's response to the background and not a product of the star model. The star
  model's per-frame background takes out the level, to the -6 of the residual frames, and leaves the columns.

### CW-1: the pixel weights account for the factor and for the windows

Recorded at e8944fafa (2026-12-29, 04:53 UTC) before the weighted profile ran at that commit. For each background
side (both, earlier, later), W is the sum over bins 0 to 3 of the amplitude of the column medians under the column
medians of the pixel variances of that side (`weighted_amplitude`). Predicted: W / S(A) of the same window in 0.7 to
1.4 for each side; |W| largest for the earlier side and least for the later side; the weighted amplitude within 2
of zero in each of the twelve profile bins outside 0 to 9. Two things read first prompt the prediction: the
weight-free sums above, and a reader's model in which variances raised 2, 5 and 10 times on the band columns gave
the three window sums. The per-column variances of the frames were unread.

| Side | W | S(A) of the window | W / S(A) | Equal weights / S(A) | Ratio clause |
|---|---|---|---|---|---|
| both | -72.88 | -81.73 | 0.89 | 2.82 | holds |
| earlier | -113.2 | -144.3 | 0.78 | 1.59 | holds |
| later | -61.52 | -59.62 | 1.03 | 3.89 | holds |

CW-1 as recorded fails: its ratio clause and its order clause hold, and its quiet-bin clause fails for the later
side.

- The order holds: 113.2, 72.9, 61.5 (`sides`, `order_clause`).
- The quiet-bin clause holds for the two-sided and the earlier side (largest 0.86 and 1.89) and fails for the later
  side, which reads -26.2, -34.4, -21.5, -15.2, -8.9 and -4.9 in bins -20, -10, -4, -3, -2 and -1. The clause was
  written without exempting what the table already showed: the later-side window reads -43.02 over the four bins
  before the gap, and the weighted profile gives -50.5 there. Before the gap the track stands on the band columns,
  and a background of later frames holds the bright frames among its samples.
- The column variances of bin 0 are 0.23 to 0.37 on the six pair columns and 0.08 to 0.21 on the six between and
  beside them, against 0.05 to 0.07 on the five columns to either side of the twelve (`column_variance`), so the
  fit gives a pair column an eighth to a third of the weight of a column outside the band.
- The column medians under the fit's weights therefore give 0.78 to 1.03 of the measured common part in all three
  windows, with its sign, its decay over ten bins and its dependence on the background side. The column variance is
  a median over rows and omits each track's stars.

### The band matches a strap triplet

The square's zero-based column c is the one-based FFI column 943 + c ([tno2_forced_recovery.py](tno2_forced_recovery.py),
`plan`), and the science columns start 44 columns in, so the bright pairs are science columns 973 and 974, 977 and
978, 981 and 982 of camera 1 CCD 4 ([tno2-forced-recovery.md](tno2-forced-recovery.md) names the camera).

- Documented: Table A.3 of the TESS Instrument Handbook (Vanderspek et al., version 0.1 of 6 December 2018, section
  A.4; sha256 of the PDF 29161feccd4c9fedefc5c0aeedc113062ee7c94006331a001115727fc78cf92f, read 2026-12-29) lists
  the strap columns "counted from 1 and measured within the imaging area", and among them 973, 874, 977, 978, 981 and
  982, of signals IA1, IA2 and IA3 on metal layer M2. The 874 sits between 973 and 977, and the neighboring
  triplets are 845 to 854 and 1067 to 1076; inference: it is a misprint of 974. The strap list of TESSreduce (`tessreduce/tess_straps.csv`)
  repeats the table with the same 874, and its `cat_mask.py` places a column at the list value less the cutout's
  FFI column plus 44, the same mapping.
- Documented: section 6.6.1 of the handbook says the straps reflect near-infrared light back into the silicon and
  so raise the effective quantum efficiency over their columns, by 4 percent for the temperature straps and by
  "closer to 8 - 10%" for the current-return straps at 1 micron, and that they are "plainly visible" in frames with
  scattered light. Ridden-Harper et al. (arXiv:2111.15006, HTML version 1, read 2026-12-29) describe the same
  response as multiplicative (section 3), find it "around 2%, peaking at ~6%" under extreme scattered light (section
  3.3), and mask four columns to either side of a strap (section 3.1).
- Measured here: column 78 of the square stands 0.078 to 0.104 of the raw background level above it in bins 0 to
  15, comparable to the handbook's 8 to 10 percent, which holds at 1 micron while the share here is over the whole
  bandpass, and above the 6 percent of the TESSreduce paper; the six columns between and beside the pairs stand
  about half as high.

The identification of the band with the IA strap triplet at science columns 973 to 982 rests on those three lines.
It stays exploratory in this record, since the profile was written after the table was read.

## Consequences (exploratory)

- The offset tracks share the forward track's columns only within 0.36 columns, and the forward track differs from
  the offset median by -13.9, -19.2, +19.7 and +15.3 in bins 0 to 3 (`forward_less_offset_median`) while the offset
  scatter is 9.5 to 16.9. The
  offset median removes part of the band from the forward track and leaves a residual of the size of the scatter.
- The smooth share of PG-3 cannot separate a smooth surface from a band of columns: a quadratic fitted to an annulus
  that holds a bright band on one side is convex and continues negative over the core. Its verdict of "mixed" is
  consistent with the band and does not test it. The kernel leak bounds a source on the track alone, and a compact
  source in the annulus enters the surface fit directly.
- A one-sided background is no remedy: the earlier side raises the excess to 1.77 and the later side moves it into
  the bins before the gap.
- hypothesis: a per-column median of the frame less its background, taken over rows away from the track and
  subtracted before the fit, removes the excess; so does a mask of the listed strap columns. Either needs a
  prediction on a field that no run has read, where the screen is the distance of the track from a strap triplet
  while the background is high. That distance follows from the ephemeris and the list, without photometry.

## Limits

- One sector. The other fields with a common part after a gap (ED138 sectors 12 and 66, 2010 WD81 sector 73) are
  unread at the frame level; the distance of each track from a listed strap triplet at its orbit starts is the
  cheapest test of the reading, from the ephemeris and the list alone.
- The retained plans of 2010 WD81 (digests in [tno2-forced-inputs.tsv](tno2-forced-inputs.tsv)) give the track's
  science columns: 350.5 to 423.3 in sector 19 (CCD 4), whose low end lies 8.5 columns from the strap at 342 and
  whose high end 37.7 from the one at 461, and 1476.8 to 1559.6 in sector 73 (CCD 3), which holds the M1 triplet
  1524 to 1533. After a gap the common part of sector 19 stays inside its controls and that of sector 73 reads +0.19
  against controls of -0.46 to 0.15 ([bin-order-results.md](bin-order-results.md)): sector 19 agrees with a track
  that holds no strap, and sector 73 shows a part 67 times smaller than sector 59's -12.71 on a track that crosses a
  triplet. The track column at each orbit start, which the comparison needs, is not computed here. hypothesis: the
  common part scales with the background level at the orbit start times the strap response, so sector 73 has a low
  background there or a weaker response on layer M1 (the handbook gives no separate share for that layer); a
  profile of sector 73 with the prediction committed first tests it, and a bright triplet under a high background
  with no common part refutes the strap reading. Read later ([strap-distance-results.md](strap-distance-results.md)):
  the crossing is of the whole path; at the bins after its gap the track of sector 73 stands 30 columns from the
  triplet, so distance alone predicts its small common part, and the level after that gap reaches 17, too low for
  the committed test of the triplet in the raw flux.
- Across the 84 offset tracks of bin 0 the amplitude and the logarithm of its variance correlate at -0.43 (a
  reader's figure, replayed from the table): tracks over brighter stars weight the annulus more. The column
  variance of CW-1 omits that term.
- The column profile, the strap reading and both remedies came after the table was read; CW-1 alone has a prior
  record, and one clause of it fails.
- The profile is a median over rows, so the band's variation along a column is unread.
- In bins 4 to 9 the patch of the forward position spans columns 61 to 72 and holds none of the twelve columns; the
  amplitude there comes from the rise of columns 70 to 72 toward the band. The level of the other columns and
  column 78 correlate at -0.99 over the 22 profile bins (`level_to_column_78_correlation`), so the residual profile
  cannot tell the bright pairs and their wing apart; the raw flux shows the level and the band as one response.
- The forward track less the offset median, over the offset scatter, is -0.9 and -1.1 in bins 0 and 1 and +0.9 to
  +3.0 in bins 2 to 9; the ten values sum to 10.8, or 3.4 after division by the square root of ten
  (`forward_less_offset_median` over `reported.offset_scatter`). The bins are correlated and the sum is no
  significance, but the band leaves a positive residual of that size in the forward track of sector 59. The share
  that reaches a calibrated score is unmeasured.
- The whole-square surface of PG-5 drops the pixels whose background samples have zero spread or too few samples
  (32 of 19600 in the scored bins), where the patch fit floors a zero spread.
- The verdicts compare values rounded to four digits; the sample gain of PG-1 sits on its threshold of 4.

## Replay

    "$PYTHON" -B post_gap_patches.py --self-test
    "$PYTHON" -B post_gap_patches.py read post-gap-carrier/patches-59.npz --check post-gap-carrier/sector-59.json
    "$PYTHON" -B post_gap_patches.py measure OUT 59 DEST      (compute workstation, 8 workers, 148 s)
    "$PYTHON" -B post_gap_patches.py columns OUT 59 JSON      (compute workstation, 8 workers, about 150 s)
    "$PYTHON" -B post_gap_patches.py share post-gap-carrier/patches-59.npz post-gap-carrier/columns-59.json \
        --check post-gap-carrier/column-share-59.json
