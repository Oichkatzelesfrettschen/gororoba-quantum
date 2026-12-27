# Result: a smaller box median raises injected scores by 4 to 8 percent and the reversed-pass null by 2 to 5 percent; the size rule takes 7 by 7 on three CCDs and proposes none, by its known-body condition

Records: [PREDICTION.md](PREDICTION.md) (twenty-five records with their times; records 1 to 11 and 13 to 16 were not committed before
their runs; record 12 with its amendments and records 17 and 18 are committed before their runs, record 19 before the 9 by 9 output of CCD 4 it reads, and record 20 before the sixteen-core run began, with an amendment pushed while it ran; record 21 is committed before the frames of its CCD were binned, and record 22 before the census and the forward passes it reads; the sections of records 23 to 25 give their times). Probes: [background_box_size.py](background_box_size.py) and, for records 8 to 16,
[fixed_track_reads.py](fixed_track_reads.py). Engine: the variants V4b5 to V4b21 of [blind_search_ccd.py](../blind_search_ccd.py), V4
with an N by N box median; V4 is the 15 by 15 case and the default background is unchanged. Sector 19, camera 1, and for records 21 and 22 camera 3 (their section names its card and engine). Evidence class:
measured, RTX 4090 workstation, engine at sha256 bfcf3c540f0f3a53 with the box half-width replaced at run time (see "The named
variants").

## Faint injections through the blind search, CCD 3 (record 5)

Retained: [tables/](tables/) holds, for every size, admit3's injection and threshold tables, the 50 largest snr peaks of each pass and
the largest reversed snr peak of each of the 64 cores; `background_box_size.py score tables --check` recomputes
[recovery.tsv](tables/recovery.tsv) and [known-body-changes.tsv](tables/known-body-changes.tsv). 256 injected tracks, 64 at each of
0.55, 0.65, 0.75 and 0.85 of 0.91 e/s, at 33, 45, 60 and 80 au.

| Box | Threshold R | Recovered of 256 | By factor 0.55, 0.65, 0.75, 0.85 | Gained, lost against 15 | Sign test p | Paired score change, percent |
|---|---|---|---|---|---|---|
| 15 | 7.167 | 159 | 17, 34, 51, 57 | | | |
| 11 | 7.189 | 169 | 20, 37, 52, 60 | 12, 2 | 0.013 | +3.96 +- 0.23 |
| 9 | 7.175 | 176 | 21, 39, 56, 60 | 18, 1 | 7.6e-05 | +6.10 +- 0.33 |
| 7 | 7.093 | 188 | 26, 43, 58, 61 | 29, 0 | 3.7e-09 | +8.20 +- 0.45 |
| 5 | 8.128 | 134 | 5, 26, 45, 58 | 4, 29 | 1.1e-05 | +7.84 +- 0.57 |

The control held: the 15 by 15 passes give R = 7.167 and the forward peaks 8.353 at (1988, 713) and 7.657 at (1433, 1998).

| Line | Predicted | Measured | Verdict |
|---|---|---|---|
| (a) recovered at 15 | 112 (95 to 130); 6, 19, 35, 51 by factor | 159; 17, 34, 51, 57 | fails: the forecast was too low |
| (b) R within -3 to +6 percent of 7.167 | at 9, 7 and 5 | +0.1, -1.0, +13.4 percent | holds at 9 and 7, fails at 5 |
| (c) paired score change | +3, +6.5, +9, +11 percent, each within 2.5 | +3.96, +6.10, +8.20, +7.84 | holds at 11, 9 and 7, fails at 5 |
| (d) recovered against 15 | +6 to +16, +14 to +32, +20 to +45, +10 to +50 | +10, +17, +29, -25 | holds at 11, 9 and 7, fails at 5 |
| (e) the find stays found | at every size | 8.353, 8.735, 9.197, 9.628, 9.793 | holds |
| (e) no new forward peak above R | at every size | three at 7 by 7 | fails at 7 |

## The null moves with the box (computed after the runs)

The record compares each size at its own threshold R, one reversed maximum. The retained peak tables show that the whole reversed
pass rises as the box shrinks, which the record did not foresee and a reviewer of this change found. These columns of
[recovery.tsv](tables/recovery.tsv) were defined after the data.

| Box | Median of the 64 per-core reversed maxima | 50th largest reversed peak | Recovered at 7.167 for every size | Recovered at 7.167 scaled by the median | scaled by the 50th peak | Recovered by admit3's shell thresholds |
|---|---|---|---|---|---|---|
| 15 | 6.087 | 6.093 | 159 | 159 | 159 | 187 |
| 11 | 6.194 (+1.8 percent) | 6.227 (+2.2) | 169 | 161 | 160 | 194 |
| 9 | 6.254 (+2.7) | 6.246 (+2.5) | 177 | 168 | 170 | 197 |
| 7 | 6.338 (+4.1) | 6.345 (+4.1) | 182 | 169 | 169 | 194 |
| 5 | 6.382 (+4.8) | 6.389 (+4.9) | 180 | 165 | 165 | 162 |

- **One numeric threshold for every size is not one false-alarm level.** The reversed pass rises by 2 to 5 percent while R, its single
  largest value, moves by -1.0 to +0.3 percent from 15 down to 7. A count at 7.167 for every size therefore grants a smaller box a
  larger false-alarm rate, and so does each size's own R at 11, 9 and 7.
- **At a threshold scaled with the null, the gain is about 10 of 256 at 9 and 7 pixels and 1 or 2 at 11.** Half of the paired
  score change at 7 by 7 (+8.2 percent) is the rise of the null (+4.1 percent). 9 and 7 tie (168 or 170 against 169), and 5 by 5 falls
  back (165).
- **By shell thresholds 9 by 9 leads, 197 against 194 at 7 by 7.** At 33 au, 7 by 7 recovers 48 against 52 at 15 by 15, since the
  reversed maximum of that shell rises from 6.047 to 6.784 ([thresholds-b7.tsv](tables/thresholds-b7.tsv), column recovered_shell of
  the injection tables). Each shell threshold is again one reversed maximum, so these counts move with the null as R does.
- The scaled threshold is a first-order control: it assumes that the null tail scales as its median or its 50th peak, and no fit of
  the tail is made. The two scales agree on the order of the sizes and on the gains within 3 tracks.

## The peaks a small box raises

- **5 by 5 loses at its own threshold only.** One reversed peak at (62, 345) sets R = 8.128; it is the reversed maximum of its core at 7
  by 7 as well (7.093, the R of that size) and of no size above ([reverse-core-maxima tables](tables/reverse-core-maxima-b5.tsv)).
- **Three new forward peaks at 7 by 7.** 7.588 at (105, 271), 94 au; 7.503 at (1844, 805), 64 au; 7.131 at (154, 137), 33 au, against
  R = 7.093. [new-peaks.tsv](tables/new-peaks.tsv) follows each place across the sizes (`background_box_size.py trace`; the full peak
  tables it reads are not retained here): they read 6.246, 5.693 and 5.966 at 15 by 15 and rise at every step down to 7; at 9 by 9 they
  read 7.030, 6.567 and 6.683 against R = 7.175, and at 5 by 5 none stands above R = 8.128. The table follows a place within 4 pixels,
  so its empty cell at 5 by 5 for (1844, 805) hides a forward peak of 7.308 at (1848, 806), 4.1 pixels away
  ([peaks-b5.tsv](tables/peaks-b5.tsv)); the same three places stand at radii of 3 to 6 pixels, where that cell fills and, from 5 pixels, the 15 by 15 cell of (105, 271)
  reads 6.279 (not retained here). `score --check`
  holds the table to the retained peaks: the same rows, and each cell equal to their trace or under the 50th forward peak of its size.
- **Catalog check (record 6).** JPL sb_ident returns 2018 PO175 at 32 arcsec from (1433, 1998) and 470443 (2007 XV50) at 34 arcsec from
  (1988, 713), so both controls hold, and no slow body at the three places: one body within 0.05 degree of (105, 271), 2022 SK18 at
  124 arcsec moving 37 arcsec per hour, and none at the other two. The answers are not retained here.
- **An empty catalog answer leaves the three peaks open.** 2018 PO175 is itself absent from a census of this field made on 2026-12-21
  (not retained here). A forced score in another sector, or a ground-based stack along each track, decides them; neither is run.
- **The passes do not decide them either.** Under exchangeable passes the three largest maxima of both passes together, the two
  bodies aside, all fall in the forward pass with probability near 1 in 8, and 7 by 7 is the one size of five where that happens, a
  choice made after the data.
- **hypothesis: two of the three are background structure in one corner of the CCD.** (105, 271), (154, 137) and the reversed peak at
  (62, 345) lie within 230 pixels of each other in the corner of low columns and rows. At 5 by 5 five of the nine largest peaks of
  both passes lie there, forward and reversed alike: (62, 345), (105, 271), (110, 237), (115, 137) and (110, 272); at 15 by 15 none of
  the nine does ([peaks-b5.tsv](tables/peaks-b5.tsv), [peaks-b15.tsv](tables/peaks-b15.tsv)). The reversed
  maximum of the core that holds (62, 345) and (105, 271) rises from 6.066 at 15 by 15 to 6.663, 6.727, 7.093 and 8.128, by 34 percent
  where the median core rises by 4.8 ([reverse-core-maxima tables](tables/reverse-core-maxima-b15.tsv)). (1844, 805) lies
  elsewhere on the CCD.
- **The corner is distinct in its pixel variance (measured, prediction first; record 7).** The median over a core's pixels of the
  pixel variance under 7 by 7 relative to 15 by 15 is 0.894 and 0.921 in the two corner cores, the two lowest of the 64 (CCD median
  0.941, largest 0.950), and 0.823 and 0.858 at 5 by 5 (median 0.882), again the two lowest. The prediction held: both cores among
  the four lowest at 7 by 7. Within a core the ratio spreads: its 10th percentile is 0.682 and 0.744 in the corner cores and 0.780 at
  the median core. The pixel variance is the squared 1.4826 MAD over bins of the residual itself, so a lower value is a lower
  measured scatter of that pixel. The ratios are not retained here.
- **How the variance enters snr (engine source).** snr is the robust score less the mean, over the spread, of the robust scores of
  24 fixed trial tracks pooled over 50 pixels either way (`empirical_null`). A fall of the variance common to that neighborhood
  cancels in snr. What moves snr is the variation of the fall inside the neighborhood and the fall of the null spread itself where
  a smaller box removes correlated background.
- **The gain of the three new peaks splits between the robust score and the null terms (search tables of the runs, not retained
  here).** The 15 by 15 values are those of the best track at a place up to 2 pixels away, not of the same track. From 15 by 15 to
  7 by 7 snr rises by 20, 21 and 32 percent at (154, 137), (105, 271) and (1844, 805), and the robust score by -1, +7 and +13
  percent (9.50 to 9.42, 11.08 to 11.85, 9.28 to 10.51); the ratio of robust to snr falls from 1.59 to 1.32, from 1.77 to 1.56
  and from 1.63 to 1.40. At the two bodies that ratio falls from 1.31 to 1.23 and from 1.39 to 1.24. The null terms carry most of
  the gain at two of the peaks and over half at the third, and at 15 by 15 the ratio at all three places exceeds that at both
  bodies.
- **The pooled null spread understates the spread of a peak's own track at one of the three places (record 8).** The null spread
  is measured on 24 tracks drawn over all trials. Over the 101 pixel box about the place, the spread of the peak's own track over
  the null spread reads 1.05, 1.00 and 1.15 at 15 by 15 and 1.07, 1.02 and 1.20 at 7 by 7 at (105, 271), (154, 137) and (1844, 805)
  ([own-track.tsv](tables/own-track.tsv), [fixed-track-summary.tsv](tables/fixed-track-summary.tsv)). The falsifier written here
  beforehand, equality within 10 percent at both sizes, is met at the two corner peaks and not at (1844, 805); the two bodies read
  1.03 and 1.07 at 15 by 15 and 1.03 and 1.06 at 7 by 7.
- **Not decided: whether the rise of the reversed pass over the CCD is a rise in the number of independent trials** (a whiter
  residual correlates neighboring places and tracks less). Computed after the runs from the 200 largest reversed peaks of each core
  (not retained here): from the 10th to the 100th peak the paired rise against 15 by 15 grows by the factor 1.10, 1.19, 1.26 and
  1.45 at 11, 9, 7 and 5 pixels (at 7 by 7 from 3.4 +- 0.3 to 4.3 +- 0.2 percent), where a Gaussian tail with more trials gives
  1.29 at every size and a rise common to all scores gives 1.00. The rise of the largest peak carries an error of a fifth of its
  value and separates neither.

## Fixed-track reads of the peaks at 7 by 7 (records 8 to 11 and 13 to 16)

Evidence class: measured, RTX 4070 Ti of the build host, engine [blind_search_ccd.py](../blind_search_ccd.py) at sha256
9e6a87c71c771200, CCD 3. Each read takes the place and the trial track of a 7 by 7 snr peak and stacks that one track under two
backgrounds; no read is a search, and none changes the three readings of "Which size". The card runs are not part of [fixed_track_reads.py](fixed_track_reads.py), which holds their
per-target tables to the summaries (`score --check`): [fixed-tracks.tsv](tables/fixed-tracks.tsv),
[ring-median.tsv](tables/ring-median.tsv), [ring-median-windows.tsv](tables/ring-median-windows.tsv),
[track-masks.tsv](tables/track-masks.tsv), [own-track.tsv](tables/own-track.tsv),
[residual-masks.tsv](tables/residual-masks.tsv), [trial-shells.tsv](tables/trial-shells.tsv),
[middle-median.tsv](tables/middle-median.tsv), [shell-null.tsv](tables/shell-null.tsv); summaries
[fixed-track-summary.tsv](tables/fixed-track-summary.tsv) and [ring-median-summary.tsv](tables/ring-median-summary.tsv). A number
marked "not retained" comes from run output kept outside this repository and cannot be recomputed from these tables.

- **Record 8: at the three new peaks the flux falls and the weight rises.** The output of this run is not retained; record 9
  repeats the new peaks, the bodies and (62, 345), and the values of the other two reversed peaks are not retained. Controls held:
  under V4b7 the recomputed snr and robust equal the peak table to four decimals at all eight targets, and the two bodies keep their flux (A7 / A15 = 0.968 and 0.929). Two of
  the three reversed peaks lie outside 0.90 to 1.05 (0.629 and 0.787; (62, 345) reads 0.942), so the statistic discriminates by the
  written line, and the prediction held: all three new peaks lie outside (0.732, 0.429, 0.704). Their weight sum rises 1.75, 1.38
  and 3.15 times from 15 by 15 to 7 by 7, against 1.09, 1.11 and 1.06 at the median place of the core for the same track; at the
  bodies 1.09 and 1.06 against 1.06 and 1.06. On the same track the three peaks read snr 5.90, 5.95 and 4.86 at 15 by 15. The
  own-track line failed: one of the three corner places exceeds the null spread by more than 10 percent at 7 by 7 (1.07, 1.02,
  1.16).
- **Record 9: the flux ratio is not adopted as a veto.** Controls held: all 639 targets have one matching trial under both
  backgrounds, robust equals that of the 7 by 7 search within 5.2e-5 (the search's robust values are not retained), and the five targets of record 8 reproduce. 254 of the 256 injections
  have a peak within 4 pixels. The band of the injections is 0.708 to 1.179 about a median of 0.888, three times as wide as the
  band record 8 assumed. Against the written lines: "band inside 0.80 to 1.10" failed; "at least half of the reversed peaks outside"
  failed, 43 of 192 (22 percent; forward 49 of 186); "at most one body outside" held, none of four (0.889, 1.067, 0.968, 0.929);
  "all three new peaks outside" failed, two of three, (105, 271) lying inside. The count-against line "under 30 percent of the
  reversed peaks outside" is met. 14 of the 22 reversed peaks of snr 6.5 or more pass the band. A target without a positive
  flux at both sizes has no ratio and counts as outside: the forward peak (1139, 1527), negative at both, and the reversed peak
  (1764, 1431), negative at 15 by 15.
- **Record 10: a box median with a central hole gains nothing at these places.** The first execution was invalid and is withdrawn:
  the ring median was torch.nanmedian, which returns the lower of the two middle values, and the rings hold 40, 24 and 56 pixels, so
  every pixel carried a positive offset and the null mean rose from 0.04 to 0.87 and 1.37, following the kernel width by core (its
  output is not retained). The second execution takes the mean of the two middle values. Its added controls held (mean residual on
  white noise within 0.0005 sigma, not retained; null mean at the targets 0.027 and 0.017 under the two holes of 7 by 7 and 0.011 under that of 9
  by 9, against 0.035), and V4b7 reproduces the robust of the search within 5e-5 (not retained). The control of bit equality without a hole held in
  the first execution and cannot hold in the second, whose median differs from the engine's wherever a box holds an even count
  (by up to 44.6 in the test cube, not retained); the backgrounds without a hole ran the engine's own box in both. The
  control on the retention under V4 failed (0.849 at the median, outside 0.94 to 1.08), so the three retention lines, written as
  absolute values, are not evaluable. The null spread line (the median over the cores, reverse mode) held with a 3 by 3 hole and
  failed with a 5 by 5 hole: +1.0 and +3.2 percent. The snr line, written for the median of the paired change, failed and its count-against line is met: against V4b7 the
  paired snr of the 32 injections changes by a median of -0.42 percent with a 3 by 3 hole and -3.28 percent with a 5 by 5 hole (9
  by 9 with a 5 by 5 hole: -4.40), each with its own null; the means are -0.39 +- 0.24, -3.32 +- 0.47 and -4.78 +- 0.61. No
  search of a hole variant is run.
- **Why the hole gains nothing (exact for a mean, `fixed_track_reads.py level`).** Subtracting from every pixel the mean of the
  box about it multiplies the matched-filter signal by 0.882 and its white noise by 0.927 at 7 by 7 for a Gaussian kernel of 5.8
  effective pixels; leaving the central 3 by 3 or 5 by 5 pixels out gives 0.970 and 1.019, or 0.997 and 1.048. The quotient is
  0.951, 0.952 and 0.951: for this kernel a hole moves the cost of the level estimate from the signal to the noise and leaves its
  size. The equality is a property of the kernel width and not an identity, since the subtraction is not a projection: at 28
  effective pixels the 5 by 5 hole keeps 0.862 against 0.843 for the whole box. Measured, after the data: the flux under the
  holes is 1.104 and 1.150 times that under V4b7 at the median pair (0.957 and 0.997 against 0.866 of the 15 by 15 flux; the mean
  gives 1.100 and 1.130), the weight sum falls by 10 and 14 percent and the robust score stays (11.04, 11.07, 11.06).
  The loss of flux under a small box is a bias of the flux estimate, 13 percent at 7 by 7 and 6 percent at 9 by 9 against 15 by 15
  in these 32 pairs (11 percent at 7 by 7 over all 254 injections), not a loss of score that a hole recovers. The mean predicts no
  change of snr from a hole. The measured loss is a rise of the null spread and not a loss of score or an effect of the places:
  all 32 injections peak at their injected pixel, the median robust score reads 11.04 without a hole and 11.07, 11.06 and 11.31
  with the three holes, and the null spread at the targets rises from 1.251 to 1.262, 1.295 and 1.331 as the median over the whole
  cores does (1.2535 to 1.2648, 1.2945 and 1.3291; +0.9, +3.3 and +6.0 percent). hypothesis: neighboring pixels share most of a
  ring, so its noise is common to the footprint of the filter; the per-pixel weights do not count that and the empirical null
  does.
- **Record 11: masked pixels along the tracks do not make the three peaks.** Controls held: the weight sums equal those of record 9
  at all 36 targets, and without shifts the masked-bin counts are those of the fixed place. A read made before this record, at the
  fixed place, found the middle-epoch pixel of (1844, 805) masked in all 189 bins, with 139 masked pixels in the 25 by 25 about it
  (not retained);
  along its track, which spans 60 pixels, the stacked pixel is masked in 10 bins and 1.6 percent of the weight comes from bins whose
  box holds a masked pixel. The prediction for that peak (at least half) failed and its count-against line is met: the peak is not
  an artifact of boxes at a mask edge. The predictions for (105, 271) and (154, 137) held, no bin of either track having a masked
  pixel in its box, and for the injections (median 0). The largest share of the 36 is 26 percent, at the reversed peak (62, 345).
- **Record 13: within reach of the filter, masks carry an eighth of the score at (1844, 805) and two thirds at the reversed
  maximum.** Record 11 read the 7 by 7 box of the stacked pixel and shares of the weight; the filter spans 11 by 11 pixels and
  the score scales as the root of the weight. Controls held: the weight sums and the 7 by 7 shares equal record 11's at all 36
  targets, and robust equals the search's within 4.7e-5. With a masked pixel or the cube border within 8 pixels as the test,
  (1844, 805) takes 12.6 percent of its score sum and 7.4 percent of its weight from such bins (47 of its 145 bins with weight).
  The prediction (5 to 40 percent) held, the count-against line (above 50 percent) is not met, and (105, 271) and (154, 137)
  read 0. Not predicted: the reversed peak (62, 345), which sets R at 7 by 7 and at 5 by 5, takes 65.7 percent of its score sum
  from such bins (73 of 114), and one injection reads 19 percent. With the non-finite pixels of the stage 3 residual as the mask
  (record 15) the three shares are the same to four decimals; the residual masks 874 pixels more than the cube in core (7, 3)
  and 44 more in core (0, 1).
- **The weight at (1844, 805) is 0.7 percent of its core's typical weight.** Its weight sum over the median of the core for the
  same track is 0.0073 at 7 by 7 and 0.0024 at 15 by 15: the track lies in the wing of a bright star. The smallest value among
  the 192 reversed peaks is 0.222 and among the injections 0.667, so neither control samples a place that faint in weight and
  neither calibrates the null there. (105, 271) reads 1.848 and (154, 137) 0.785 at 7 by 7.
- **Record 14: the lower middle value adds 0.03 to the snr of the reversed maximum at 7 by 7.** Controls held (robust under V4b7 within 4.7e-5 of
  the search's; no change at (105, 271), whose boxes are whole). With the mean of the two middle values in place of the lower
  one, robust at (62, 345) falls by 0.064 at 7 by 7, 0.107 at 5 by 5 and 0.003 at 15 by 15, as predicted, and its snr by 0.031
  (7.093 to 7.062) and 0.057 (8.128 to 8.071). The count-against line (under 0.03 at both sizes) is not met, at 7 by 7 by 0.001.
  The largest change of the nine targets is -0.164, at (212, 117) under 5 by 5. The offset at that place and track is real and small, 0.4
  and 0.7 percent of the two thresholds, and the peak stands without it. A search under the mean of the two middle values is
  not run, so the change of the threshold itself is not measured: another place or track can take the maximum, and each
  background has its own null.
- **Not changed here: the engine's box median takes the lower middle value.** `box_median_subtract` uses torch.nanmedian on boxes
  of odd side, so the offset arises only where a box holds an even count of unmasked pixels: 14 of 189 bins at (1844, 805), 12 of
  143 at (62, 345), 4 of 189 at (212, 117) and none at the other five places of record 8. The side medians of the temporal clean take the mean of the two middle
  values.

### Computed after the runs: the weight ratio

Nothing here is a test; the statistic and its cut were chosen after record 8 showed the weight sums of the new peaks rising, and
record 12 fixes both for a run on other data.

- omega is the ratio W7 / W15 at the place and track over the same ratio of the core's two typical weights, each the median
  over the core of the weight sum for the same track: a ratio of medians, not the median of the pixelwise ratio. Over the injections it runs from
  0.950 to 1.211 with median 1.002 and 97.5 percent point 1.048; the four bodies read 0.999, 1.021, 1.024 and 0.996, the three new
  peaks 1.244, 1.609 and 2.974.
- Above 1.048 lie 7 of 254 injections, 63 of 192 reversed peaks and 47 of 186 forward peaks; among peaks of snr 6.5 or more, 14 of
  22 reversed and 10 of 23 forward. The forward counts leave out the three new peaks, all above the cut and all of snr above 7.
  Of the 188 injections above R, 3 lie above the cut.
- With the peaks above 1.048 set aside, the largest forward peak away from the bodies is 7.048 at (718, 1393) and the largest
  reversed peak 7.093 at (62, 345), whose omega is 1.00: no forward peak then stands above the reversed maximum. The table lists
  the three largest peaks of a core, and in three cores of the reversed pass and three of the forward pass (forward and new
  peaks together, bodies left out) all three lie above the cut. Every unlisted peak lies under 6.784 (reversed) and 6.541
  (forward), the largest of the cores' smallest listed peaks, so both maxima hold over all peaks, given that each core's list
  holds its largest peaks, which the peak tables of the search give and this table cannot show.
- The cut is not the far shell under another name. Above 1.048 lie 47 of the 123 reversed peaks at 77.8 au or beyond and 16
  of the 69 nearer ones (38 and 23 percent), 29 of 111 and 18 of 75 forward peaks (26 and 24 percent), and 1 of 45 and 6 of
  209 injections. The reversed peaks above the cut lean to the far shell and the forward ones do not; the second amendment to
  record 12 reads the cut by shell on CCD 4.
- omega does not act through the robust score. The robust score at 7 by 7 over that at 15 by 15 has median 0.981 over the
  injections, 1.067 over the reversed and 1.069 over the forward peaks, and among the reversed peaks it is lower above the cut
  (1.022) than within it (1.088). Why peaks of large omega are frequent among the largest peaks of both passes is open.
- The recovered over the injected amplitude has median 0.813 at 15 by 15 and 0.732 at 7 by 7. 247 of the 254 injections peak
  exactly at the injected place, so a displaced peak is not the cause of the missing fifth at 15 by 15; which stage takes it
  (whole-pixel shifts, the side medians on a slow track, the trial grid) is not measured. By core column the median at 15 by 15
  reads 1.011, 0.821, 0.749, 0.849, 0.818, 0.770, 0.813 and 0.810: column 0 loses nothing. The median of rho rises from 0.826 in
  column 0 to 0.912 in column 7; hypothesis (first reader): it follows the effective area of the point-spread function.
- **The band of rho over the recovered injections.** Over the 188 injections above R the central 95 percent of rho runs from
  0.765 to 1.121. Outside it lie 57 of 192 reversed peaks (29.7 percent, so the count-against line of record 9 stays met), 65
  of 186 forward peaks, all three new peaks, no body and 26 of all 254 injections. The amendment of record 12 fixes this band for
  CCD 4.
- **The far shell holds 4 percent of the trial tracks and most of the largest peaks (record 15).** 652 of the 15,946 trial tracks
  of a core lie at 77.8 au or beyond, 4.1 percent; the prediction (under 15 percent) held. At those distances lie 123 of the 192
  listed reversed peaks and 111 of the 186 forward, 18 of the 22 reversed and 18 of the 23 forward of snr 6.5 or more, and 45
  of the 254 injections. The empirical null draws 24 trial tracks uniformly, so a draw holds none of that shell with probability
  0.37. hypothesis: a slow track stacks residual structure that is fixed on the detector, so its scores spread wider than a null
  of faster tracks measures. The own-track spread gives it no clear support: 1.07 times the null at the new peak at 94 au
  against 1.02 at the one at 33 au, with the largest values (1.16 to 1.21) at (62, 345), (212, 117) and (1844, 805), places
  beside masks or in a star wing. Record 16 reads the null by shell.
- **Record 16: the null spread rises with the distance shell.** Controls held: the search's own null of core (3, 3) reproduces
  ring-median-windows.tsv under both boxes, and the shells hold 7,018, 6,264, 2,012 and 652 trial tracks. With the engine's
  empirical_null given 24 evenly spaced tracks of one shell, the median spread over that of the search's own null reads 0.961 to
  0.966 in shell 1, 0.999 to 1.003 in shell 2, 1.058 to 1.072 in shell 3 and 1.124 to 1.178 in shell 4 over four cores at 7 by 7
  (at 15 by 15: 0.948 to 0.966, 0.999 to 1.004, 1.057 to 1.089 and 1.079 to 1.162), rising from shell to shell in every core.
  The prediction for shell 4 (at least 5 percent over in three of four cores) held in all four. The prediction for shell 1
  (within 3 percent) failed: it lies 3.4 to 3.9 percent under in all four. The count-against line (shell 4 within 3 percent of
  shell 1) is not met. The search's null is the null of its near tracks, which are 83 percent of the list, and it understates the
  spread of a track at 77.8 au or beyond by an eighth to a sixth. Inference, not measured: the snr of a far peak is overstated
  by that ratio in both passes, which accounts for the excess of far peaks among the largest. A forward peak and the reversed
  maximum of its own shell move together, and each new peak lies above the reversed maximum of its own shell
  ([thresholds-b7.tsv](tables/thresholds-b7.tsv): 6.784, 7.037 and 7.093 for shells 1, 4 and 3). The search's rule is one
  threshold over all shells, and there the ranking can change. Arithmetic on the rows above, which applies the ratios of four
  cores to thresholds set over 64 and leaves the null means out: the shell thresholds become 7.02 to 7.06, 6.75 to 6.78, 6.62
  to 6.71 and 5.97 to 6.26, so shell 1 would set the threshold; (105, 271), in shell 4 of core (0, 1) where the ratio is 1.124,
  would read 6.75 and fall under it; (1844, 805), in shell 3 of core (7, 3) where the ratio is 1.072, would read 7.00 and fall
  under it by 0.02 to 0.06, less than the spread of the ratio over the four cores moves it; (154, 137), in shell 1 of a core
  without a measured ratio, would read 7.38 to 7.42 and stay above. A search with a null by shell decides this and is not run.
  The engine is not changed here.
- **Peaks above the cut pair across the two passes.** A reversed peak lies within 6 pixels of 8 of the 50 forward peaks above the
  cut and of 6 of the 139 within it; a forward peak within 6 pixels of 10 of the 63 reversed peaks above the cut and of 3 of the
  129 within it (one-sided exact tests of the two pairs of proportions: 0.012 and 0.001, nominal values, since peaks that share a
  core or a blob are not independent). A place that peaks under both directions of time is consistent with structure on the
  detector and not with a mover. The nearest reversed peaks to the three new peaks lie 23.0, 85.6
  and 64.1 pixels away.

### Correction: the injection at (173, 473) of core (0, 1)

Record 9 reads each injection at its nearest 7 by 7 peak within 4 pixels. [fixed-tracks.tsv](tables/fixed-tracks.tsv) reads the
injection at (173, 473) at the peak (177, 473), 4.0 pixels off (snr 6.264, 103.6 au), where the peak (173, 472) lies 1.0 pixel off
(snr 6.037, 70.7 au): the list of targets took the larger of the two. The other 253 injections are read at their nearest peak
(measured: `fixed_track_stack.py targets` on the search output names the same 253 places). The table keeps the row as it was
read, and [fixed-track-nearest-injection.tsv](tables/fixed-track-nearest-injection.tsv) holds the read at the nearest peak
(build-host card, the same engine; the same read returns the retained sums of the ten other targets of that core unchanged).

- At the nearest peak the injection reads rho 0.728 and omega 1.084, where the retained row reads 1.095 and 1.211; the recovered
  over the injected amplitude at 7 by 7 is 0.637 where the retained row reads 8.530, a peak that the injection does not carry.
- With the row replaced, ten rows of [fixed-track-summary.tsv](tables/fixed-track-summary.tsv) move: the median of rho over the
  injections 0.888 to 0.887; the recovered amplitude at 7 by 7 0.732 to 0.730; the largest omega of an injection 1.211 to 1.191;
  the median robust gain 0.981 to 0.979; the injections outside the band of the recovered ones 26 to 27; the injections of the
  fourth shell 45 to 44, of them above the cut 1 to 0, and the nearer ones above the cut 6 of 209 to 7 of 210; and in core
  column 0 the recovered amplitude at 15 by 15 1.011 to 0.979 and the median of rho 0.826 to 0.814. Column 0 still loses the
  least by 0.13.
- The band 0.708 to 1.179, the band of the recovered injections 0.765 to 1.121, the 97.5 percent point 1.048 of omega and every
  line of records 9 to 15 and of record 12 on this table stay as they are (computed with the row replaced; a test holds the ten
  changes).

## A second CCD: the cut, two sizes and the threshold law (records 12, 18 and 19)

Evidence class: measured, RTX 4090 of the compute workstation, engine [blind_search_ccd.py](../blind_search_ccd.py) at sha256
9e6a87c71c771200, CCD 4 of sector 19, camera 1, which no fixed-track read had touched. The searches at 7 by 7 and at 9 by 9
(forward, reversed and faint grid7 passes on 64 cores, then admit3) exit 0, and so does the 15 by 15 search, which the next
section reads with record 17. Card control: 29 cores of the 7 by 7 search repeated on the RTX 4070 Ti of
the build host return 121,800 peak rows in which no field differs outside the two velocity columns, where a zero component prints
as 0 on one card and as a value under 2e-19 au/day on the other. Retained: [tables-ccd4/](tables-ccd4/) holds the per-target reads
([fixed-tracks.tsv](tables-ccd4/fixed-tracks.tsv)), the lines of record 12 ([record-12.tsv](tables-ccd4/record-12.tsv)), the peaks
that set F and each shell's F ([setting-peaks.tsv](tables-ccd4/setting-peaks.tsv)), the two-size rows
([two-size.tsv](tables-ccd4/two-size.tsv)), the catalog answers ([catalog-check.tsv](tables-ccd4/catalog-check.tsv)), the
injection, threshold, peak and core-maximum tables of 15 by 15, 9 by 9 and 7 by 7, [recovery.tsv](tables-ccd4/recovery.tsv),
[new-peaks.tsv](tables-ccd4/new-peaks.tsv) and [threshold-law.tsv](tables-ccd4/threshold-law.tsv);
tests hold the reads and the law to their recomputation. The search output is kept outside this repository.

- **The 7 by 7 search of CCD 4 is shallower than that of CCD 3 for two reasons.** R is 7.699, set by a reversed peak at (1946,
  1857) on a 103.6 au track, and 67 of the 256 faint injections exceed it (4, 9, 20 and 34 of 64 by factor), 127 by the shell
  thresholds; CCD 3 reads 188 at an R of 7.093. Computed after the run from the two injection tables: the same injected flux has a
  median peak score of 5.94, 6.66, 7.18 and 7.77 by factor on CCD 4 against 7.04, 7.86, 8.81 and 9.44 on CCD 3, a ratio of 0.81 to
  0.85, and 23 injections have no listed peak against 4. The lower score per unit flux and the threshold 0.61 higher both cut the
  count.
- **One forward peak stands above R away from the bodies, at chance level.** Above R stand 2003 VS2 (13.98), 2010 WD81 (11.58),
  Chaos (10.98) and a forward peak at (1629, 1859), 85.6 au, snr 7.752, which is 0.053 above R and which admit3 lists as a
  candidate. At 9 by 9 the same place reads 7.463, under that size's R of 7.694; under both two-size statistics of record 18 it
  lies below the reversed maximum (robust 9.19 at 15 by 15 and 10.04 at 7 by 7 against 9.703); the catalog names no body within 60
  arcsec. With one reversed pass a CCD without a source shows a forward maximum above the reversed maximum half the time, under a null that is symmetric in time, and the
  law of record 19 gives a forward maximum of 7.752 or more a probability of about 0.19 a CCD. The peak is reported as listed and
  is unconfirmed.
- **Record 12: neither the cut nor the band is adopted.** Controls held: each of the 2,379 targets has one matching trial under
  both backgrounds, robust under V4b7 equals the peak table within its tolerance, and the catalog returns each of the five bodies
  with a forward peak of snr 5 or more within 60 arcsec of its peak (25 to 45 arcsec); the three bodies recovered at 15 by 15
  (2003 VS2 at 12.625, 2010 WD81 at 11.150, Chaos at 10.188) keep their forward peaks at 7 by 7. 236 of the 256 injections have a peak within 4 pixels. Counts against, both from one body: (2018
  RW137), snr 6.198, has omega 1.073, above the cut of 1.048, and rho 1.168, outside 0.765 to 1.121; the other four bodies pass
  both. Held: injections above the cut, 7 of 236 (3.0 percent; at most 6 asked); the three largest reversed peaks of each core
  above the cut, 47 of 192 (24.5 percent; at least 20 asked); F after the cut within 0.3 of R after the cut; depth, 77 injections
  counted after the cut against 67 before; reversed peaks outside the band, 74 of 192 (38.5 percent; at least 20 asked); reversed
  peaks in the far shell, 129 of 192 (67.2 percent; at least 40 asked); by shell, F within the margin of R in 4 of 4 shells and 14
  of the 63 reversed peaks of shells 1 to 3 above the cut. Failed: effectiveness, since F after the cut (7.752) stays above R
  after the cut (7.544) by 0.208, under the 0.3 that counts against; and the recovered injections outside the band, 17 of 67 (25.4
  percent; at most 12 asked). On this CCD the cut removes the reversed maximum and keeps the forward one.
- **The peaks that set F, and a side peak of a body.** F is set by (1629, 1859); the shell values by (609, 1562) at 33 au (6.305),
  (731, 717) at 43.9 au (6.587) and (1155, 1134) at 70.7 au (6.723). The catalog (JPL sb_ident, geocentric, 2019-12-11 12:00 UT, V
  to 24, half-width 0.05 degree) names no body within 60 arcsec of any of the four. Computed after the run: (731, 717) lies 5
  pixels from the peak of 2003 VS2 at (730, 712) and 116 arcsec from the body's catalog position, on a track of another distance, so the second shell's F is a side
  peak of that body, outside both the 4-pixel rule and the 60 arcsec radius of the record. The lines are read as written.
- **Record 18: both two-size statistics held.** The control, the four rows of CCD 3, is held by a test. On CCD 4 the reversed
  maximum of robust at 7 by 7 is 10.286 with 46 of 236 injections above it; of the smaller of both sizes 9.703 with 71; of their
  geometric mean 9.727 with 80; no forward track of 1,020 stands above any of them, and 3 of the 8 body rows do. (a) held: 0.583
  lower (0.2 to 0.9 predicted). (b) held: 25 more (8 to 40) and 34 more (10 to 45). (c) held at zero: no forward track stands above any of the three statistics, and its ceiling of 2 was set from the counts of CCD 3, so the line carries little weight. No count
  against. The reversed maximum here is over the 1,115 reversed tracks read, which the 7 by 7 snr chose, and not over a search; a
  search statistic of two sizes needs its own null and run.
- **Record 19: the threshold as the median of the law of the largest core maximum.** The control held: the law command returns the
  five values fixed for CCD 3 (a test holds them) and, on CCD 4 at 7 by 7, T 7.447 with a scale of 0.259. At 9 by 9 on CCD 4, the
  one size read blind, every line held: R lies 1.20 standard deviations above the mean of the law (within 1.5 predicted), the
  scale is 0.228 (0.22 to 0.30), T is 7.294, 0.153 under the T at 7 by 7 (0.08 to 0.30), and 87 injections exceed T (68 to 102);
  nothing counts against the extreme-value reading. At 15 by 15, which is not blind on this CCD, R lies 0.36 standard deviations
  under the mean, the scale is 0.289 and 63 injections exceed T (55 to 88 predicted, and under the 87 of 9 by 9 as predicted); one
  line fails narrowly: T at 15 by 15 is 7.340, 0.107 under the T at 7 by 7, where 0.12 to 0.38 was predicted.

| CCD | box | scale | sd of the largest | T | R | R from the mean, in sd | recovered at R | recovered at T |
|---|---|---|---|---|---|---|---|---|
| 3 | 15 | 0.263 | 0.337 | 7.174 | 7.167 | -0.186 | 159 | 158 |
| 3 | 11 | 0.253 | 0.325 | 7.273 | 7.189 | -0.423 | 169 | 163 |
| 3 | 9 | 0.239 | 0.307 | 7.238 | 7.175 | -0.372 | 176 | 173 |
| 3 | 7 | 0.269 | 0.345 | 7.419 | 7.093 | -1.111 | 188 | 170 |
| 3 | 5 | 0.287 | 0.368 | 7.518 | 8.128 | 1.493 | 134 | 165 |
| 4 | 15 | 0.289 | 0.370 | 7.340 | 7.268 | -0.360 | 67 | 63 |
| 4 | 9 | 0.228 | 0.292 | 7.294 | 7.694 | 1.204 | 61 | 87 |
| 4 | 7 | 0.259 | 0.333 | 7.447 | 7.699 | 0.594 | 67 | 82 |

On CCD 3 the R at 7 by 7 is a low draw of its law and the R at 5 by 5 a high one, and at T the five sizes recover 158 to 173, with
9 by 9 first and 7 by 7 three behind; the lead of 7 by 7 at R (188 against 176) is inside the spread of one draw, which moves the
count by 13 to 21. On CCD 4 the same reversed place sets R at 9 by 9 and at 7 by 7, a high draw at both, while the R at 15 by 15
is a low one; at T the three sizes recover 63, 87 and 82 where they recover 67, 61 and 67 at R. T was
chosen after the data of CCD 3; the fit pools all cores, and the law is not sampled beyond the largest of 64, so a level beyond R
rests on extrapolation.

## Three sizes on the second CCD (record 17)

Evidence class as in the section above. `background_box_size.py score tables-ccd4 --check` recomputes
[recovery.tsv](tables-ccd4/recovery.tsv), and the trace of the three admit3 folders gives [new-peaks.tsv](tables-ccd4/new-peaks.tsv).
The control held: the reversed maximum at 15 by 15 is 7.2675, the 7.268 of record 2.

| Box | Threshold R | Recovered of 256 | By factor 0.55, 0.65, 0.75, 0.85 | Gained, lost against 15 | Sign test p | Paired score change, percent | By shell thresholds | At the 15 by 15 threshold scaled by the core median, by rank |
|---|---|---|---|---|---|---|---|---|
| 15 | 7.268 | 67 | 4, 8, 22, 33 | | | | 87 | 67, 67 |
| 9 | 7.694 | 61 | 3, 8, 19, 31 | 6, 12 | 0.24 | +5.59 +- 0.38 | 115 | 80, 80 |
| 7 | 7.699 | 67 | 4, 9, 20, 34 | 12, 12 | 1 | +7.65 +- 0.53 | 127 | 79, 80 |

- **Failed: (a) and (d).** 67 injections are recovered at 15 by 15 where 150 (115 to 185) was predicted from CCD 3; this CCD
  scores the same injected flux at 0.84 to 0.85 of CCD 3 at this size (medians by factor) and its threshold is higher at every size. Against 15 by 15 the smaller
  boxes recover 6 fewer at 9 by 9 (0 to +20 predicted) and the same number at 7 by 7 (+2 to +28).
- **Held: (b), (c), (e) and (f).** R rises by 5.87 percent at 9 by 9 and 5.94 at 7 by 7 (-1 to +6), the upper edge of the interval;
  the injected peak scores rise by 5.59 and 7.65 percent (6.1 and 8.2, each within 2.5 points); at the 15 by 15 threshold scaled by
  either null scale 9 by 9 recovers 13 more and 7 by 7 12 or 13 more (4 to 16); no forward peak stands above R at 9 by 9 at a new
  place, and one does at 7 by 7.
- **Three of the four lines that count against a smaller box are met on this CCD.** The best size recovers no more than 15 by 15
  where 16 more is asked; at 9 by 9 R rises by more than the injected scores (5.87 against 5.59 percent); and the forward peak
  at (1629, 1859), new above R at 7 by 7, is named by no catalog. The control is the line that is not met.
- **The same place across the sizes.** (1629, 1859) reads 6.628 at 15 by 15, 7.463 at 9 by 9 and 7.752 at 7 by 7, a rise of 17
  percent where the injections rise by 7.65 on average. A peak chosen for being the largest at one size falls at the others by
  selection alone, so the rise by itself carries no weight for or against a source.
- **Why R and T disagree here.** Each R is one draw: at 15 by 15 it lies 0.36 standard deviations under the mean of the law of
  record 19, at 9 by 9 1.20 above and at 7 by 7 0.59 above, the last two set by one reversed place. At the median threshold T
  the sizes recover 63, 87 and 82, a gain of 24 and 19 for the smaller boxes where R shows -6 and 0.

## Core-paired net gain and the size rule (record 20)

Evidence class: computed after the data of both CCDs, on the retained tables, by `background_box_size.py paired` and
`calibrate` (each with `--check`); the rule was chosen on these tables and is tested by none of them. A review by five readers
([review record](../../../archive/reviews/background-box-rule/reconciliation.md)) refuted the readings that rest on R or T alone,
and this statistic is what it left standing.

The net gain of a size is the mean over the cores of d: the mean over a core's faint injections of ln(score / score at 15) less
ln of the ratio of the core's largest reversed peaks. The error is the standard error over the cores.
[paired-core.tsv](tables/paired-core.tsv) and [its CCD 4 twin](tables-ccd4/paired-core.tsv):

| Box | CCD 3: net gain | t | over the next larger size | CCD 4: net gain | t | over the next larger size |
|---|---|---|---|---|---|---|
| 5 | +0.0350 +- 0.0081 | 4.30 | -0.0082 +- 0.0064 (7) | | | |
| 7 | +0.0422 +- 0.0074 | 5.71 | +0.0105 +- 0.0046 (9) | +0.0356 +- 0.0087 | 4.11 | +0.0150 +- 0.0047 (9) |
| 9 | +0.0314 +- 0.0064 | 4.93 | +0.0164 +- 0.0045 (11) | +0.0205 +- 0.0074 | 2.79 | |
| 11 | +0.0158 +- 0.0047 | 3.40 | | | | |

- **The gain is on both CCDs, against the largest reversed peak of each core.** 7 by 7 scores a faint injection 4.3 percent
  (CCD 3, 64 cores) and 3.6 percent (CCD 4, 63 cores: core 7,0 has no injection scored at both sizes) higher against the
  reversed maximum of its core than 15 by 15 does, at 5.7 and 4.1 errors. Weighting every injection alike in place of
  every core gives +0.0417 and +0.0331. The earlier reading that the gain sits on one CCD compared counts at R, which is
  one draw of the largest of 64. A core maximum is itself an extreme value of its core; the gain is typical across cores
  and says nothing of the largest of them.
- **7 by 7 leads 9 by 9 on both CCDs**, by 2.3 and 3.2 errors of the paired difference. On CCD 3 the lead is narrow: the
  bar of a tie is 2.0 errors, and a resampling of the cores takes 9 by 9 in a third of its draws. The reading that 9 by 9
  leads rested on T, a fitted tail.
- **Injections without a score do not carry the result.** A search lists the largest peaks of a
  core, so an injection that prints no score lies under its core's list, and the net gain drops it: 8 of 256 at 7 against
  15 on CCD 3 and 34 of 256 on CCD 4 (11 scored at 7 by 7 alone, 5 at 15 by 15 alone, 18 at neither).
  [paired-missing.tsv](tables/paired-missing.tsv) ([CCD 4](tables-ccd4/paired-missing.tsv)) puts them back: one scored at
  a single size takes the smallest score the other table prints, and one scored at neither counts as no gain. The gain of
  7 by 7 then reads +0.0419 at 5.8 errors on CCD 3 and +0.0318 at 4.0 errors on CCD 4, and its lead over 9 by 9 reads 2.3
  and 3.0 errors. Neither convention is a bound: a score that fails to print lies under the list of its core, which can end
  above the smallest printed score, so the filled value can favor the small box in either direction. The table
  therefore also gives the score that the injections seen at the larger size alone would need at the small box for the
  result to fail, and how far that lies from what scored injections do. On CCD 4 the five would have to score under
  2.80 at 7 by 7 for it to miss the pass level, a fall of 0.48 in the log for the least of them, where the largest fall
  among the 222 injections scored at both sizes is 0.15. The seven that 9 by 9 alone scores would have to fall under
  4.12 for the lead of 7 over 9 to become a tie, 0.13 against a largest observed fall of 0.07; on CCD 3 the one such
  injection would have to fall by 0.30 against 0.06. The scored injections are cut by the same lists and the unscored
  ones are the low ones, so the comparison is weakest where it is closest, at 0.13 against 0.07. Forced scores at the injected places would replace these
  comparisons with values; no table holds them.
- **The rule of record 20 takes 7 by 7 on both CCDs.** Its family is 7, 9 and 11 (the amendment to the record). Resampling the
  cores ([rule-calibration.tsv](tables/rule-calibration.tsv), [CCD 4](tables-ccd4/rule-calibration.tsv)) it takes 7 in 0.653 and
  0.886 of 2,000 draws, 9 in 0.327 and 0.076, and 11 in 0.021. With no gain anywhere it keeps 15 by 15 in 0.973 and 0.982; with
  7 by 7 raised by 0.02 it takes 7 in 0.677 and 0.525, and by 0.04 in 1.000 and 0.989. A second null, the measured gains
  of each core under a random sign, keeps 15 by 15 in 0.980 and 0.986.
- **The operating threshold stays open.** A search admits against the largest reversed peak, and the net gain compares sizes at
  the typical core maximum. 5 by 5 gains 3.5 percent there and recovers 25 fewer injections at its own R than 15 by 15, which no
  count of one draw separates from scatter. 5 by 5 is scored and stays outside the family of the rule: the review rules it out as
  a default on tail grounds (shell thresholds recover 162 of 256 against 187), and 7 by 7 gains more besides.
- **Known bodies: 7 by 7 fails the condition on CCD 3 by its letter, at a peak that is not a detection of the body.**
  [known-body-condition.tsv](tables/known-body-condition.tsv) ([CCD 4](tables-ccd4/known-body-condition.tsv)) reads the
  condition of the amendment from the forward peak lists: the largest forward peak within 4 pixels of each catalogued
  body. On CCD 4 the five bodies it reads (2003 VS2, 2010 WD81, Chaos, 2003 UP292 and 2018 RW137) keep their peaks at 9
  and at 7. On CCD 3 it reads three: 2007 XV50 and 1996 TQ66 keep their peaks at every size, and 523746 (2014 UT114),
  with a peak of 5.24 at 3.9 pixels at 15 by 15, has 5.20 at 11, 4.96 at 9 and none at 7 or 5. That body is 15.0 au
  from the spacecraft, nearer than the 30 au at which the search's distances begin; the peak stands at a trial
  distance of 86 au, and the admission table of the 15 by 15 search gives the body no peak within its 2 pixels. On its
  catalogued track the body's forced score rises from 17.5 at 15 by 15 to 19.6 at 7 by 7
  ([known-bodies.tsv](tables/known-bodies.tsv)). Whether the peak is a remnant of the body or stands there by chance
  the tables do not say. [known-body-chance.tsv](tables/known-body-chance.tsv)
  ([CCD 4](tables-ccd4/known-body-chance.tsv)) reads the same condition on a lattice of 4,096 places: a place is read
  in 3.6 percent on CCD 3 and 3.1 on CCD 4, so 0.7 chance reads are expected among the 20 catalogued bodies on the
  science pixels of CCD 3, and a place read keeps a peak at 7 by 7 in 62 and 69 percent, at 9 by 9 in 84 and 80, and
  at 11 by 11 in 95. A peak near the end of a core's list leaves it at 7 by 7 in a third of the cases with no body
  there. The seven other bodies read, at 28 to 57 au (2003 UP292 lies 2 au nearer than the first trial distance and
  the other six within the distances), keep their peaks at every size read, each with a larger value at 7 by 7 than
  at 15 by 15. By the letter of the amendment, at the radius its note fixed before this
  read, 7 by 7 does not meet the condition on CCD 3, and 9 and 11 do; the rule takes 7 by 7 on both CCDs and so
  proposes no size. The lattice was read after the letter's read and is exploratory: it changes no verdict of the
  rule. A condition on the forced score of a body in place of a listed peak would be another rule and is not adopted
  here.
- **Flux is not what the rule ranks.** A smaller box returns less of an injected amplitude (median 0.813 at 15 by 15 and 0.732 at
  7 by 7, [fixed-track-summary.tsv](tables/fixed-track-summary.tsv)), so photometry at a size under 15 needs its own calibration.

## Boxes of 13 to 21 pixels on sixteen cores (record 20)

Reversed and faint grid7 passes on the sixteen cores of the record's draw, at 13, 17, 19 and 21 pixels on CCD 3 and at 5,
11, 13 and 17 pixels on CCD 4, against the retained 15 by 15 tables on the same cores
([pilot-gain.tsv](tables/pilot/pilot-gain.tsv), [CCD 4](tables-ccd4/pilot/pilot-gain.tsv)). Rows of source "retained" are the
retained sizes read on those sixteen cores alone, so that every size stands on the same cores. Net gain over 15 by 15, with the
injections that print a positive score at both sizes (of 64):

| Box | CCD 3: net gain | t | injections | CCD 4: net gain | t | injections |
|---|---|---|---|---|---|---|
| 21 | -0.0165 +- 0.0080 | -2.06 | 61 | | | |
| 19 | -0.0172 +- 0.0063 | -2.73 | 61 | | | |
| 17 | -0.0134 +- 0.0044 | -3.04 | 61 | +0.0046 +- 0.0042 | +1.11 | 57 |
| 13 | +0.0111 +- 0.0047 | +2.39 | 62 | +0.0017 +- 0.0058 | +0.29 | 57 |
| 11 | +0.0193 +- 0.0093 (retained) | +2.08 | 62 | +0.0018 +- 0.0115 | +0.16 | 57 |
| 9 | +0.0376 +- 0.0147 (retained) | +2.55 | 62 | -0.0061 +- 0.0125 (retained) | -0.49 | 57 |
| 7 | +0.0645 +- 0.0177 (retained) | +3.65 | 62 | +0.0055 +- 0.0174 (retained) | +0.31 | 54 |
| 5 | +0.0591 +- 0.0185 (retained) | +3.19 | 61 | +0.0001 +- 0.0210 | +0.00 | 52 |

- **Controls held.** The passes ran on another card than the retained tables. Every core maximum and every printed injection
  score of the control passes equals the retained table: 15 by 15 on two cores and 7 by 7 on one core of CCD 3, 15 by 15 on one
  core of CCD 4 ([pilot-controls.tsv](tables/pilot/pilot-controls.tsv), [CCD 4](tables-ccd4/pilot/pilot-controls.tsv)).
- **(a) held:** 13 by 13 on CCD 3 gains +0.011, inside -0.015 to +0.035.
- **(b) held:** 17, 19 and 21 on CCD 3 each lie under +0.020, and their mean is -0.016. A box above 15 loses 1.3 to 1.7 percent
  at 2.1 to 3.0 errors.
- **(c) held:** on CCD 4, 11 by 11 reads +0.002, 13 by 13 +0.002 and 17 by 17 +0.005, each inside its interval.
- **(d) held:** 5 by 5 over the retained 7 by 7 on CCD 4 reads -0.003 +- 0.011, t of -0.27 against the line of +2.0.
- **The intervals of (a), (c) and (d) hold zero**, so a CCD with no gain at any size passes them, as CCD 4's sixteen cores
  did. The one line that a null would have failed half the time is the sign in (b).
- **Order of events, by source.** The history of the repository gives the commit of record 20 at 02:54:49Z and of the
  amendment at 03:20:28Z. The log of the run, kept as [sixteen-core-run.txt](sixteen-core-run.txt), gives its start at
  02:55:54Z, the end of the CCD 3 passes at 13 and 17 pixels at 03:08Z and 03:17Z, and the end of those at 19 and 21 and
  of every pass of CCD 4 between 03:25Z and 04:20Z. The hosting service logs the pushes at 02:54:52Z and 03:20:31Z; the
  repository does not hold that log. Commit times and the run log are the author's own records. That no table of 13 or
  17 was read before the amendment rests on the amendment's own statement. The rows of source "retained" were added to the gain table at
  03:59Z, after the CCD 3 rows were read and before the CCD 4 run ended; of the predictions only (d) reads one, and its
  line predates them.
- **The count-against line is not met:** no size of 17 to 21 gains 0.020. 13 by 13 stays outside the family of the rule: the
  amendment asks for +0.020 at t of 2 on either CCD, and it reads +0.011 and +0.002.
- **On CCD 3 the gain is positive under 15 pixels and negative above it,** and 15 by 15 is no special point of the curve.
  Of the adjacent steps on these sixteen cores, 7 to 9, 13 to 15 and 15 to 17 are resolved (4.0, 2.4 and 3.0 errors of the
  paired step); 9 to 11 and 11 to 13 are not (1.6 and 1.2), and 17, 19 and 21 do not differ from one another. The
  paired steps are recomputed from the pilot and retained tables; no table lists them. 5 by 5
  reads under 7 by 7.
- **On the sixteen cores of CCD 4 no size differs from 15 by 15,** the retained 7 by 7 included: +0.006 +- 0.017 there against
  +0.036 +- 0.009 over the 64 cores. On CCD 3 the same sixteen read +0.065 against +0.042. A draw of sixteen cores moves the
  gain by one to two of its errors in either direction, which is the bound record 20 gave: on CCD 4 the run detects 0.010 to
  0.052 by size. The pair that an injection leaves when it lacks a positive score at either size takes 2 or 3 injections of 64
  on CCD 3 and 7 to 12 on CCD 4, most at 5 by 5.
- **Where the spread comes from (computed after the run from the retained tables; no table holds these values):** over
  the 64 cores of CCD 3 the log ratio of the injection scores at 7 against 15 has mean +0.078 and standard deviation 0.037
  (+0.071 and 0.035 over the 63 cores of CCD 4), and the log ratio of the reversed maxima has mean +0.036 and standard
  deviation 0.057 (+0.036 and 0.063). The score of an injection rises by 7 to 8 percent on nearly every core; the largest
  reversed peak of a core, one value a core, rises by 3.6 percent on average and carries most of the scatter. Three
  quarters of the cores gain on each CCD.
- **The gain of a core follows its 15 by 15 maximum by construction.** The net gain holds the log of that maximum with a
  plus sign, so with maxima of equal spread at the two sizes (standard deviations of the logs 0.050 and 0.049 on CCD 3, 0.057
  and 0.051 on CCD 4) and correlation rho between them the gain correlates with it at sqrt((1 - rho) / 2): rho is 0.33 and 0.32, which gives 0.58, and the measured correlations are 0.58 and 0.57, while
  the injection term alone correlates at +0.02 and -0.04. A set of cores with high 15 by 15 maxima therefore reads a high
  gain. The sixteen cores have a mean log maximum 0.011 above the other 48 on CCD 3 and 0.019 below on CCD 4; at the
  measured slope of 0.69 that accounts for +0.007 of the +0.030 by which the sixteen exceed the rest on CCD 3 and for
  -0.013 of the -0.040 on CCD 4.

## A third CCD on another camera (records 21 and 22)

Sector 19, camera 3, CCD 2: 1,155 frames in 194 bins, declination 75.5 to 88.75 degrees, the celestial pole 212 rows off the
chip. Evidence class: measured, RTX 4070 Ti, engine at sha256 7309f6544d8c4ee6 with `--camera 3 --ccd 2`. Tables:
[tables-cam3-ccd2](tables-cam3-ccd2/paired-core.tsv), with the log of the run in
[run-log.txt](tables-cam3-ccd2/run-log.txt). No command of this study had read the CCD before record 21.

Controls of record 21:

- **Camera 1 is unchanged.** One core of CCD 4 at 15 by 15 gives the retained core maximum and the four retained injection
  scores to every printed digit ([pilot-controls.tsv](tables-cam3-ccd2/pilot-controls.tsv)), under the engine at the start of
  the run and again under the files the searches used, after the two repairs below.
- **The star model covers the CCD.** 225 of 225 tiles are whole on 194 bins and no bin of a tile lies under the rank cutoff
  ([star-model-tiles.tsv](tables-cam3-ccd2/star-model-tiles.tsv); the smallest margin is 2,030 times the cutoff). A restart
  of the run truncated the log that held these lines, so they come from a second run of the stage into a scratch folder;
  each of its tiles equals the tile of the first run in every value. The three smallest injection scores at 15 and at 7
  pixels were seen before those lines were complete; the gain was read after them.
- **The faint factors suit the camera, at the ceiling of the control.** 256 of 256 injections print a score at every size
  (249 on CCD 3 and 227 on CCD 4 at 15 by 15). The smallest scores are 4.75 at 15 by 15 and 5.88 at 7 by 7, so this CCD tests
  the gain away from the end of the peak lists and says nothing of injections near it.

| Box | net gain | error | t | over the next larger box | t |
|---|---|---|---|---|---|
| 7 | +0.0298 | 0.0080 | 3.72 | +0.0116 over 9 | 2.28 |
| 9 | +0.0182 | 0.0061 | 2.96 | +0.0078 over 11 | 2.16 |
| 11 | +0.0105 | 0.0044 | 2.35 | | |

Predictions of record 21 ([paired-core.tsv](tables-cam3-ccd2/paired-core.tsv),
[rule-calibration.tsv](tables-cam3-ccd2/rule-calibration.tsv), [paired-missing.tsv](tables-cam3-ccd2/paired-missing.tsv)):

- (a) held on both lines: the rule takes 7 by 7, and its gain of +0.0298 lies inside +0.015 to +0.065. Resampling the cores
  takes 7 in 0.617 of 2,000 draws, 9 in 0.194, 11 in 0.120, and keeps 15 by 15 in 0.070.
- (b) held: the gains at 7, 9 and 11 are positive and fall with the size, the order of CCDs 3 and 4.
- (c) held, and could not fail as run: no injection lacks a score at any size, so t_floor equals t.
- (d) held: the null by sign flips keeps 15 by 15 in 0.978 of its draws, and the null with no gain in 0.971.

At the CCD's own R, the largest reversed peak (6.825, 7.202, 7.160 and 7.203 at 15, 11, 9 and 7 pixels, all in core
(0, 5)), 240, 239, 240 and 244 of the 256 injections stand above it. The count lies near its ceiling and moves by four.

Record 22, the known bodies ([known-body-condition.tsv](tables-cam3-ccd2/known-body-condition.tsv),
[known-body-chance.tsv](tables-cam3-ccd2/known-body-chance.tsv), census in
[known-bodies.tsv](../blind-s19-cam3-ccd2/known-bodies.tsv)):

- The census asks 36 boxes and reads 291 rows; none is a body slower than 12 arcseconds an hour. (a) held. (b) held, and
  could not fail once the census was empty: no body is read, and the condition is not evaluable on this CCD.
- Both controls held: the threshold of the admission step equals the largest reversed core maximum at each size, and the
  lattice of 4,096 places reads 97 of them, 2.4 percent.
- (c) missed at 7 by 7: a place read keeps a peak at 11 by 11 in 0.938 (band: 0.90 or more), at 9 by 9 in 0.866 (0.75 to
  0.90) and at 7 by 7 in 0.753, 73 of 97, against a band of 0.55 to 0.75. The value lies inside the 0.45 to 0.85 outside
  of which the record counts it against the reading of the peak near 523746 (2014 UT114) as a peak-list effect.

What follows. The rule takes 7 by 7 on three CCDs of two cameras, and it proposes no size: the known-body condition holds on
CCD 4, is not evaluable on camera 3 CCD 2, and by its letter fails at 7 by 7 on CCD 3. 15 by 15 stays the search default,
and a change of it is the owner's decision.

The admission tables of the forward passes ([admission-b15.tsv](tables-cam3-ccd2/admission-b15.tsv) and the three beside
it) label every forward peak above R a new candidate, because the census names no body to compare with; the label is no
claim. One peak, at (213, 1966) at a trial distance of 77.8 au, stands above R at all four sizes (6.99, 7.35, 7.49 and 7.38
against 6.83, 7.20, 7.16 and 7.20). The four sizes share one set of frames, the reversed tail expects 0.2 to 0.6 peaks at
its level at each size, and on all three CCDs the largest peaks of the forward and of the reversed pass alike stand at the
far trial distances (computed after the run, exploratory). It is reported as the largest forward peak of the CCD and no more.

The run met two defects of the engine that camera 1 never reaches, each repaired with a test in this change: the admission
step on a census without a row, and the Gaia cone of a tile whose reach passes 89 degrees of declination (tile 215, at
declination 88.3). The searches ran with both repairs; cone boxes below that reach keep their bits.

## The injections without a score, on long lists (record 23)

Record: [PREDICTION.md](PREDICTION.md), record 23. The grid7 pass of the cores that hold an injection without a score
(9 on CCD 3, 25 on CCD 4) ran again at every size with lists of 2,000 peaks a core, on the local RTX 4070 Ti with
the engine of the branch; [forced_injection_scores.py](forced_injection_scores.py) table and paired write
`forced-injections.tsv`, `paired-forced.tsv` and `missing-forced.tsv` into [tables/](tables/) and
[tables-ccd4/](tables-ccd4/), and `paired --check` recomputes the last two. The core files stay outside the
repository; `forced-sources.tsv` names each one read by its sha256 and its rows, and `table --check` with the
core folders compares both tables with them. No new random input.

| | Prediction | CCD 3 | CCD 4 | Outcome |
|---|---|---|---|---|
| control | a retained score comes back to 0.00055 | 154 cells, largest difference 0.0005 | 225 cells, 0.0005 | holds |
| control | a fill ranks beyond 200 | 205 to 1,959 | 202 to 1,739 | holds |
| (a) | nine in ten cells without a score have a peak within 2 px in the long list | 12 of 26 | 45 of 75 | fails: 57 of 101 |
| (b) | gain of 7 by 7 over 15 by 15 with the gaps filled: +0.036 to +0.048 and +0.028 to +0.044, t of 2.30 or more | +0.0435, t 5.78 (retained +0.0422) | +0.0391, t 4.41 (retained +0.0356) | holds |
| (c) | the rule takes 7 by 7 on both | 7 by 7 | 7 by 7 | holds |
| (d) | four in five of the injections that 7 by 7 scores and 15 by 15 does not have a long-list score at 15 under their score at 7 | 2 of 4; 2 have no peak | 9 of 11; 2 have no peak | fails by its letter: 11 of 15 |

- **The verdict of the size rule does not come from the list cut.** With every long-list score in place the net
  gain of 7 by 7 moves by +0.001 and +0.004, the gain over 9 by 9 keeps its sign and its t (2.18 and 3.45 against a
  bar of 2.0), and the rule takes 7 by 7 on both CCDs.
- **A long list does not give a forced score.** Lists of 2,000 peaks a core hold 0.38 peaks within 2 px of a place
  drawn evenly, so a third of such places have one; 57 of 101 cells were filled. A fill is the larger of a chance
  peak and the injection's own, and bounds the score at the place from above; the fills read 3.2 to 4.8 where the
  lists end at 3.0 to 3.9.
- **Most cells without a score have no local peak of their own.** In 44 cells the long list holds no peak within
  2 px. One injection of CCD 3, at (173, 473) and 80 au, shows why a part of them is a matching miss: at 15, 11, 9
  and 5 px a peak of 6.3 to 6.4 lies 2.2 to 3.2 px from its place, among the first eight of its core, at the next
  trial distance, and at 7 by 7 a peak of 6.04 lies 1.0 px away. It is recovered at every size and matched at one,
  and the paired table counts it for 7 by 7 alone. The count of such cases is not made here.
- **Part (d) could hardly fail in its sense and failed in its letter.** Its fifteen injections are selected by a
  score at 7 by 7 above a list cut that the control then holds every fill under, so a fill at 15 by 15 lies under
  it by construction; the four that miss the letter have no peak at all (review record, first reader).

What follows. The gain of record 20 stands with the gaps filled. A forced score in the sense of the row that asked
for it is a read at the injected pixel and track, which `fixed_track_reads.py` makes and a peak list does not; the
44 cells and the match radius of 2 px against a merge radius of 3 px are its two open parts. The condition on the
forced scores of known bodies that the record states is untested until a CCD with unread bodies.

## The injections on their own tracks (record 24)

Record: [PREDICTION.md](PREDICTION.md), record 24, committed at 15:31:36Z; the runs started at 15:32Z and ended at
17:02Z. [forced_track_scores.py](forced_track_scores.py) run prepares each core of the grid7 pass as the search
does, at 15, 9 and 7 pixels, takes the search's empirical null, and reads the score at the injected pixel on the
injected track of every injection, with a second read on the same track at a pixel 96 px away. The record names 64
or 96 px; each 64 px offset of its list leaves the window of the core or lies within 40 px of another injection,
so every displaced read took 96 px along one axis. Tables, one set a CCD in [tables/](tables/),
[tables-ccd4/](tables-ccd4/) and [tables-cam3-ccd2/](tables-cam3-ccd2/): `forced-tracks.tsv`,
`forced-track-controls.tsv`, `forced-track-gain.tsv` and `forced-track-summary.tsv`, and three tables read after
the result and its review, `forced-track-terms.tsv`, `forced-track-excess.tsv` and `forced-track-slots.tsv`;
`gain --check` recomputes the last five. Evidence class: measured, RTX 4070 Ti, 10 s a core and size. No new
random input. The errors of the net and the linear gain are over the 64 core means.

| | Prediction | Camera 1 CCD 3 | Camera 1 CCD 4 | Camera 3 CCD 2 | Outcome |
|---|---|---|---|---|---|
| K1 | the driver returns the largest printed score of a core file to 0.00055 | 27 rows, 0.0000 | 75 rows, 0.0000 | 192 rows, 0.0001 | holds |
| K2 | displaced reads: mean snr within 0.20 of zero, spread 0.80 to 1.30 | +0.11 to +0.13; 1.05 to 1.09 | +0.05 to +0.08; 0.99 to 1.03 | +0.01 to +0.05; 1.05 to 1.08 | holds |
| (a) | net gain of 7 over 15 positive, t of 2.30 or more, +0.015 to +0.075 | +0.0392, t 4.75 | +0.0326, t 3.46 | +0.0265, t 3.25 | holds |
| (b) | gain of 7 over 9 positive on two CCDs or more, t of 2.0 or more on one | +0.0080, t 1.68 | +0.0109, t 2.22 | +0.0101, t 1.98 | holds |
| (c) | forced under retained in more than half the cells; median difference 0 to +0.8 | 231 of 249, 235 of 252, 234 of 252 at 15, 9, 7; +0.25 to +0.28 | 214 of 227, 216 of 233, 216 of 233; +0.21 to +0.26 | 224, 214, 216 of 256; +0.16 to +0.20 | holds |
| (d) | cells without a retained score: median forced under 4.5, and two or more at 5.5 or more | median 3.7 to 3.9; none of 15 | median 3.6 to 3.8; 1 of 75 | no such cell | fails on its second half: one cell |
| (e) | the linear gain has the sign of the net gain | +0.0451, t 4.94 | +0.0298, t 3.40 | +0.0418, t 3.40 | holds |

- **The gain of 7 and of 9 over 15 stands at the injected pixel and track.** The injection side of the statistic
  takes no peak list; its null term is still the largest reversed peak of each core, which a peak list gives. The
  net gain of 7 by 7 over 15 by 15 is +0.039, +0.033 and +0.027, where the peak lists gave +0.042, +0.036 and
  +0.030. 9 by 9 reads +0.031, +0.020 and +0.016 (t 4.44, 2.80 and 2.61). Every one of the 256 injections of a CCD
  has two reads; 250 to 256 pass the floor of 3.0 on the mean of the pair.
- **The smaller box lowers the signal and lowers the noise more** (`forced-track-terms.tsv`, read after the result
  at the first reader's finding). From 15 to 7 pixels the log of an injection's flux over its error falls by 0.080,
  0.089 and 0.118 and the log of its score before the null by 0.020, 0.032 and 0.035: the box subtracts part of the
  source. The flux over its error is the sum without the clip; the score before the null is the clipped sum, and
  it alone enters the snr. The log of the null scale at the pixel falls by 0.096, 0.102 and 0.112, so the snr
  rises by 0.075, 0.068 and 0.077 (the terms leave out the null mean, and the snr differs from their difference
  by under 0.002). The largest reversed peak of a core rises by 0.036, 0.036 and 0.051, and the difference is the net
  gain. The whole gain is a fall of the null scale that outruns the loss of signal and the rise of the reversed
  maxima.
- **A listed peak overstates the score at the source by a quarter of a unit, and by more at a smaller box.** The
  retained score is the larger in 84 to 93 percent of the cells that have one, by a median of 0.16 to 0.28: the
  maximum over neighboring tracks and pixels that a peak takes. The excess does not cancel from a gain between two
  sizes. The log ratio of the listed peaks of 7 and 15 pixels exceeds that of the forced reads by 0.0041, 0.0054 and
  0.0033 (t 2.7, 4.1 and 5.6 over the cores), which is the distance between the two gains above.
- **The excess has the size of a maximum over three to four dimensions** (`forced-track-excess.tsv`). Where a
  score field is smooth about a source of score m, its maximum over d fitted dimensions exceeds the score at the
  source by about d / (2 m) (derived by the first reader). The mean excess falls with the score as that form
  states: +0.43, +0.29, +0.25, +0.23 and +0.14 in five bands from 5.0 to 10.6 on CCD 3 at 15 by 15, and twice the
  product of mean excess and mean score is 2.6 to 4.4 over the bands of the three CCDs. At 7 by 7 the product is
  3.4 to 6.7: the noise of a smaller box decorrelates over a shorter distance, and a peak there is a maximum over
  more independent places. A band holds other injections at each size, so the bands describe and the comparison
  between sizes is the term above, which is taken on the injections with a listed peak at both sizes.
- **On forced reads the size rule takes 9 by 9 on two CCDs.** The rule of record 20 moves from the passing size of
  largest gain to a larger passing size where the smaller leads it by a t under 2.0. The gain of 7 over 9 is
  +0.0080, +0.0109 and +0.0101 with t 1.68, 2.22 and 1.98, so the rule applied to the forced gains takes 9 by 9 on
  CCD 3 and on camera 3 CCD 2 and 7 by 7 on CCD 4; on the peak lists the t of that step was 2.29 on CCD 3 and the
  rule took 7 by 7. Part (b) holds as written, and the step from 9 to 7 lies inside what the maximum of a listed
  peak adds. In the terms table the snr of an injection rises from 9 to 7 by 0.016, 0.014 and 0.016 (t 8 to 10)
  while the reversed maxima rise by 0.008, 0.003 and 0.006 with errors of 0.004 to 0.005: the null term carries the
  uncertainty of the step.
- **The injections without a score are faint, and the match radius hides few.** The cells without a retained
  score read a median of 3.6 to 3.9 on their own track; of 90 such cells on CCDs 3 and 4, one reads 5.5 or more
  ((1709, 1321) at 7 by 7 on CCD 4: 5.58) and four 5.0 or more. The injection at (173, 473) of CCD 3, which record
  23 took for a miss of the match, reads 5.24, 5.42 and 5.32 at 15, 9 and 7 pixels, against the peak of 6.3 to 6.4
  that lies 2 to 3 px from it at 15 and 9 pixels and the matched peak of 6.04 at 7: a listed peak there is a
  maximum over tracks near the source and not the source's own score. Part (d) expected more such cells and fails.
- **A fixed track reads on the scale of the null, with a positive mean that one slot carries**
  (`forced-track-slots.tsv`). The displaced reads have a spread of 0.99 to 1.09 and a mean of +0.01 to +0.13; the
  mean is positive on the three CCDs (the three sizes of a CCD share their pixels and are one draw) and two errors
  from zero on CCD 3. The reads fall on four slots of a core. The slot 96 px in column from the injection at
  (40, 128) of the core reads +0.26, +0.27 and +0.09 at 15 by 15 (errors 0.12 to 0.14), and the one slot displaced
  in row reads -0.05, -0.03 and -0.04. The cause is open: a fixed slot near a core edge, a mean of the zero-velocity
  track that the null's 24 faster tracks do not share, or chance. K2's band on the spread, 0.80 to 1.30, is 4.5
  errors under and 6.8 errors over one for 256 reads, so it cannot catch a scale error of a fifth; 256 reads fix a
  spread to 4 percent, too coarse to stand in for the reversed maxima in a gain of 3 percent.
- **Part (e) could hardly fail once (a) held.** The linear gain is the net gain times a positive factor to first
  order, so its sign is no second test (first reader).

What follows. The size effect of record 20 stands on forced reads on three CCDs for 7 and for 9 over 15, as a
mean over cores of a paired log ratio against each core's reversed maximum. Three things it does not establish.
The step from 9 to 7 is undecided on two CCDs. Each t counts the cores of one sector, which share its bins, so a
second sector is the test of the spread. The search admits a peak on the largest reversed peak of the whole
CCD, one draw of an extreme with a spread of 0.3: at that threshold `recovery.tsv` holds 159 and 188 of 256 on CCD
3 at 15 and 7 pixels, where R at 7 by 7 lies 1.1 of those spreads under the mean of its fitted law, and 67 and 67
on CCD 4, where R rose from 7.27 to 7.70; at the median T of the fitted law (`threshold-law.tsv`) the counts are
158 and 170, and 63 and 82. And the injections are synthetic and at zero velocity. A default needs recovery at a
threshold fixed before the read, which record 25 below reads by flux and distance, and forced scores at catalogued
bodies; the condition on known bodies is untouched
by this read, and the search default stays at 15 by 15. The table also holds the flux of each read in six segments
of the sector, which the fourth read of [orbit-split-contrast](../orbit-split-contrast/RESULT.md) takes up.

## Recovery by flux and distance at one false-alarm threshold (record 25)

Evidence class: a finite check on retained tables, with no new run. [completeness.py](completeness.py) fits the
Gumbel law of record 19 to the 64 reversed core maxima of a CCD and size and takes T, the median of the largest of
64 draws: one false peak above T is expected on half the CCDs, 0.69 a CCD. It counts the injections whose printed
peak exceeds T and those whose forced score on their own track does, by flux factor and distance, into
`completeness.tsv`, `completeness-limit.tsv`, `completeness-controls.tsv` and `completeness-places.tsv` of
[tables](tables),
[tables-ccd4](tables-ccd4) and [tables-cam3-ccd2](tables-cam3-ccd2); `--check` recomputes them. The record was
committed before the script was written; it names the counts in view at that time.

| At 15, 9 and 7 pixels | camera 1 CCD 3 | camera 1 CCD 4 | camera 3 CCD 2 |
|---|---|---|---|
| T | 7.174, 7.238, 7.419 | 7.340, 7.294, 7.447 | 7.049, 7.321, 7.348 |
| found by the list, of 256 | 158, 173, 170 | 63, 87, 82 | 231, 238, 240 |
| found by the forced read | 143, 158, 156 | 52, 72, 68 | 223, 233, 234 |
| flux limit, as a factor of 0.91 e/s | 0.644, 0.613, 0.621 | over 0.85, 0.787, 0.790 | under 0.55 at each |
| 9 against 15: gained, lost, sign test | 16, 1, p 0.0003 | 25, 1, p 8e-07 | 10, 3, p 0.09 |
| 7 against 15: gained, lost, sign test | 17, 5, p 0.017 | 24, 5, p 0.0006 | 12, 3, p 0.035 |

| | Statement | Measured | Outcome |
|---|---|---|---|
| C1 | T and the count at T reproduce `threshold-law.tsv` | six of six rows | holds |
| C2 | 16 injections a cell of the whole lattice, the same places at each size, a forced read for each | nine of nine sets | holds |
| (a) | the share does not fall from a factor to the next by more than 4 of 64 | it rises at every step of the nine sets | holds |
| (b) | limit at 15 pixels: 0.60 to 0.70 on CCD 3, over 0.80 on CCD 4, camera 3 CCD 2 between them | 0.644; over 0.85; under 0.55 | fails on its third clause |
| (c) | where 15 and 7 both cross, 7 lies 0.04 under to 0.01 over | CCD 3: 0.023 under; the others have no pair of crossings | holds on the one CCD it reads |
| (d) | at 15 pixels 80 au is found less than 33 au on two CCDs, by 0.05 to 0.30 | 80 au is found more on all three: +0.047, +0.109, +0.047 | fails, with the opposite sign |
| (e) | the forced count is 0.75 to 1.00 of the listed count | 0.83 to 0.98 in the nine sets | holds |
| (f) | 7 less 15 is larger over the two bright factors than over the two faint on two CCDs | +7 against +5 of 128; +16 against +3; +1 against +8 | holds on two of three |

- **At one false-alarm rate the smaller boxes find more of the same injections.** Against 15 by 15 the list finds
  15, 24 and 7 more at 9 by 9 and 12, 19 and 9 more at 7 by 7, and few injections go the other way. T itself
  rises with a smaller box on two CCDs, as the reversed maxima do, and the count rises through it. The reading at
  R of the section above (67 and 67 on CCD 4) differs because R is one draw: at 7 by 7 it lies 0.25 above T
  there. Over the three CCDs the list finds 452, 498 and 492 of 768.
- **The error of T is the larger part of the error of these counts.** T comes from a fit to 64 maxima; with the
  asymptotic errors of a Gumbel fit its standard error is 0.50 of the scale, 0.12 to 0.13. On CCD 3 at 7 by 7 the
  count falls from 188 at 7.093 to 170 at 7.419, 5.5 for each 0.1, so an error of T moves a count by about 7 and
  a difference of two sizes by about 10. The gains are 2.4 and 1.9 such errors on CCD 4, 1.5 and 1.2 on CCD 3 and
  under 1 on camera 3 CCD 2; their sum over the three, 46 and 40, is 2.7 and 2.3, with the slope of CCD 3 at 7 by 7 taken for every CCD and
  size. The sign tests take each T as
  given and do not carry this error.
- **The CCDs differ far more than the boxes do.** At 15 by 15 the search finds 72 percent of the faintest
  injections on camera 3 CCD 2, 27 percent on CCD 3 and 6 percent on CCD 4, at thresholds within 0.3 of one
  another: the flux limit spans more than a factor of 1.5 across three CCDs of one sector, where the box moves it
  by 5 percent. (b) placed camera 3 CCD 2 between the two CCDs of camera 1 and it lies beyond both. The
  difference is in the score before the null and not in the null: the median forced score of the 256 injections
  at 15 by 15 is 9.2, 7.4 and 6.0 on the three CCDs, at median null scales of 1.40, 1.38 and 1.42
  (`completeness-limit.tsv`). What sets the score a source of a given flux reaches on a CCD is unmeasured here:
  the background, the crowding of the field and the point-spread function each differ between the cameras.
- **The count by distance is also a count by place, and one lattice column carries the deficit at 33 au on CCD
  3.** (d) took the slow tracks of 80 au for the hardest, by their wider null, and fails: 80 au is found as often
  as 45 and 60 au. The count at 33 au is the smallest of the four distances in eight of the nine sets (36, 39, 44
  and 39 on CCD 3 at 15 by 15; 9, 19, 19 and 16 on CCD 4), in the forced reads as in the list, so the trial grid
  is not the cause. The lattice gives each distance eight columns of its own (`completeness-places.tsv`).
  Column 85, 40 pixels from the first science column, holds eight injections at 33 au and none at another
  distance, and their tracks leave the science columns before the sector ends: the flux of the last segment has no
  data in the forced reads of the eight on each CCD, and of no other injection. The driver's `injected_shifts`
  gives the track (computed after the read, at rows 129 and 1921 of each CCD): a source at 33 au moves 128 to 140
  pixels along the columns in the sector, 100 at 45 au and 55 at 80 au, and from column 85 it passes column 45 at
  bin 146 to 156 of 189 to 194. The 38 to 43 bins after that are 20 to 23 percent of the bins, which at equal
  weights costs a constant source 10 to 12 percent of its score (1 - sqrt(1 - f) for a lost share f); the weights
  of the lost bins are not tabled. The list and the forced read find
  none of the eight on CCD 3 or on CCD 4, and 6 and 5 on camera 3 CCD 2. Without that column 33 au is found at 36
  of 56 on CCD 3 (0.64, against 0.61 at 80 au), 9 of 56 on CCD 4 (0.16 against 0.25, 1.2 errors apart) and 51 of
  56 on camera 3 CCD 2 (0.91 against 0.94); (d) fails without it too. A track that leaves the CCD passes the
  coverage rule of the forced read with five segments of six. The lost bins are the measured part of the deficit
  at that column; the eight differ from their neighbors in flux factor and in place as well, and the lattice does
  not say how much of the rest is the edge of the CCD. The read cannot separate distance from place: a
  lattice with every distance at every place would, and a completeness by distance waits on it. A reviewer of
  the pushed result found the confound; the first text of this section read the deficit as an effect of the
  distance and offered the motion of a 33 au track within a bin as a hypothesis, which this table does not support.
- **A forced read finds 83 to 98 percent of what the list finds**, and its flux limit lies 0.02 to 0.03 higher in
  factor: the excess of a listed peak, a maximum about the source, is worth that much flux at the threshold.
- **The gain is where the curve has room.** On CCD 4, where 15 by 15 finds 47 percent of the brightest
  injections, 7 by 7 adds 16 over the two bright factors and 3 over the two faint; on camera 3 CCD 2, where the
  bright factors are found at 98 percent, it adds 8 over the faint ones.

Limits. One sector, one lattice of places in which distance, flux factor and column are not crossed (a column
holds one or two distances and two of the four factors), sources at zero velocity with a synthetic profile, and a
threshold from the law of 64 maxima of one reversed pass. The injections and the reversed pass share the images, and each size
is read at its own T.

## Which size

Six readings stand, and this change makes none the search default.

- **By the decision rule written beforehand: 7 by 7.** It recovers the most at its own threshold (188; no larger box lies within 8).
- **By the count-against lines written beside it: 9 by 9.** "A new forward peak above R at 7 or 5 that is not a catalogued body" is met
  three times at 7 by 7, and "R rising by more than the grid scores" at 5 by 5. 9 by 9 passes every line: +17 recovered where 16 is
  asked, R unchanged, no new peak. Its margins are thin: one injection over the line, and its two largest forward peaks away from the
  two finds read 7.058 and 7.030, 0.12 and 0.14 under R ([peaks-b9.tsv](tables/peaks-b9.tsv)). This reading was made after the data.
- **At a threshold scaled with the null: 9 and 7 tie, and 9 leads by shell thresholds.** This reading too was made after the data.
- **Both CCDs together, by the rule of record 17: 7 by 7 at R and 9 by 9 at T.** The recovered counts of CCD 3 and CCD 4 sum to
  226, 237 and 255 at 15, 9 and 7 pixels at each size's own R (159 + 67, 176 + 61, 188 + 67); 7 by 7 is the largest and 9 by 9
  lies 18 under it, outside the 11 that prefers a larger box. At T the sums are 221, 260 and 252 (158 + 63, 173 + 87, 170 + 82),
  and 9 by 9 is the largest. On CCD 4 alone the rule of record 5 names 15 by 15, which ties 7 by 7 at 67. T was chosen after the
  data of CCD 3; of the six values at T, the one at 9 by 9 on CCD 4 was predicted blind and the other five were computed after
  their data. A test holds both rows of sums and both readings of the rule to the retained tables.

- **By the core-paired net gain: 7 by 7 on three CCDs, and no proposal.** The rule of record 20 takes it on CCDs 3 and 4 after
  their data and on camera 3 CCD 2 as record 21 predicted, and on CCDs 3 and 4 again with the injections without a score
  filled from long lists (record 23). On forced reads at the injected tracks the gain of 7 by 7 is +0.039, +0.033 and
  +0.027 on the three CCDs (record 24). The condition of a CCD on another camera is met; the known-body
  condition, which fails at 7 by 7 on CCD 3 by its letter, is what withholds a proposal (the section on record 20).
- **By the share found at one false-alarm threshold (record 25): 9 by 9 on CCDs 3 and 4, and 7 by 7 on camera 3
  CCD 2 by two injections.** Over the three CCDs the list finds 452, 498 and 492 of 768 at 15, 9 and 7 pixels.
  The totals of CCDs 3 and 4 at T were in view before the record; the counts of camera 3 CCD 2 were not.

The statement that does not depend on the choice: against 15 by 15, boxes of 9 and 7 pixels recover about 10 more of the same 256
injected tracks at a threshold scaled by either null scale, 11 pixels recovers 1 or 2 more, and the sign tests of the first table
(0.013, 7.6e-05, 3.7e-09) hold at each size's own R only.

## The known slow bodies, CCDs 3 and 4 (records 1, 3 and 4)

[tables/known-bodies.tsv](tables/known-bodies.tsv): z of the forced score of the 18 usable bodies at each size, from
[known_body_scores.py](../known_body_scores.py) score with the box replaced at run time; z divides a body's score by the spread of the
same track at control places of the same images, so the null of each size is already in it. The score arrays are not retained here;
[known-body-changes.tsv](tables/known-body-changes.tsv) holds the means of the printed values.

| Box against 15 | 13 | 11 | 9 | 7 | 5 |
|---|---|---|---|---|---|
| mean change of z, 18 bodies | +0.13 | +0.31 | +0.53 | +0.83 | +1.04 |
| 8 bright bodies | +0.27 | +0.67 | +1.13 | +1.74 | +2.26 |
| 10 faint bodies | +0.02 | +0.02 | +0.04 | +0.11 | +0.06 |

- Record 1 failed: predicted undecided and within 0.25, measured +0.31 with a verdict of better (the verdict run, on 17 bodies at
  +0.28, is not retained here). A slow body stays on a few pixels for the whole sector, so background structure between 11 and 15
  pixels does not average along its track.
- Record 3 held on every line; 757460 (2003 UP292) falls by 0.15 from 11 to 9, the one bright body that falls, at the edge of line (d).
- Record 4: (a) and (c) held; (b) failed, since 5 by 5 lies above 7 by 7 on the bright mean. The assumed mechanism is refuted in its
  second half: the median of 25 pixels does not cost the score what a linear estimate of its flux loss gives. hypothesis: the residual
  background is correlated on 5 to 15 pixels and a small box whitens it; the spread of the null falls by 1.5 to 14.8 percent from 13 to
  5 pixels while the forced score rises by 1.4 to 11.4 percent (medians of the bright bodies; not retained here).
- The gain is uneven below the bright class: of the seven bodies with z between 2 and 6.2 at 15 by 15, three fall at 5 by 5 (by 0.98,
  1.16 and 0.75).
- The forced z rises with a smaller box while the reversed maxima of the search rise too. The two are different nulls: one track
  at control places against the largest of all trial tracks of a core. hypothesis: a whiter residual holds more independent
  trials, which raises the maximum of the search without raising the spread of one track. Not tested.

## Full search at 11 by 11 (record 2)

Held on every line; the tables of this run are not retained here. Thresholds 7.189 (CCD 3) and 7.487 (CCD 4) against 7.167 and 7.268;
the four finds stay found with forward peaks higher by 0.38, 0.13, 0.53 and 0.42; grid7 with the standard factors recovers 252 of 256
by the threshold at both sizes, with a mean paired change of the peak score of +0.462 +- 0.013; the two forward peaks above the CCD 3
threshold are the two of 15 by 15. On CCD 4 the threshold rises by 3.0 percent and the finds by 1.1 to 5.2 percent, so that CCD shows no
net gain at the threshold.

## The named variants

The runs above replaced the half-width argument of the box median, and for record 5 the grid7 factors, at run time on the engine at
sha256 bfcf3c540f0f3a53. Core (7, 2) of CCD 3 was computed again on the same card with the engine code of this change and the probe at an
earlier revision, whose `faint` is the one committed:

| Pass | Command | sha256 of core-7-2.tsv | Against the retained run |
|---|---|---|---|
| forward, 9 by 9 | search3 --variant V4b9 | 473121bfe18a84c4 | byte-identical |
| forward, 7 by 7 | search3 --variant V4b7 | f2c944c255b86bbc | byte-identical |
| faint grid7, 9 by 9 | background_box_size.py faint search3 --variant V4b9 | f3af6a59e757ddb1 | byte-identical |
| faint grid7, 7 by 7 | background_box_size.py faint search3 --variant V4b7 | c856e37cb65b4bcb | byte-identical |

- The engine file of that run has sha256 c2bcae274d9e26e8 and is not retained: the committed file differs from it in the line breaks of
  the module docstring alone, and the syntax trees of the two files without that docstring are equal.
- The 9 and 7 pixel tables differ from each other, and each faint table differs from the forward table of its size, so the comparison
  can fail. The search tables themselves are not retained here.
- One core of 64 was recomputed; sizes 5, 11 and 13 were not, and rest on the unit test of the half-width.

## Limits

- One sector, two cameras, three CCDs. The injection test covers 15, 11, 9, 7 and 5 pixels on CCD 3, 15, 9 and 7 on CCD 4
  and 15, 11, 9 and 7 on camera 3 CCD 2 over 64 cores, and 13, 17, 19 and 21 on CCD 3 and 5, 11, 13 and 17 on CCD 4 over sixteen.
- R is the single largest reversed peak of a CCD, so the recovered count at a size's own threshold moves with one value, and the two
  null scales are summaries of one reversed pass a size.
- The law of record 19 takes the 64 core maxima as independent draws of one Gumbel law. The cores differ in their stars and the
  largest reversed peaks stand at particular places, so T, the spread of R and the 13 to 21 injections it moves are values of that
  model; how far a law that differs by core moves them is not measured.
- The injections sit on the grid7 lattice; depth off the lattice is not measured.
- 13 by 13 and the sizes above 15 have a faint-injection search of sixteen cores and none of a whole CCD; so have 5 by 5
  and 11 by 11 on CCD 4.
- An injection under the peak list of its core has no score. The net gain drops it, and
  [paired-missing.tsv](tables/paired-missing.tsv) shows how far such injections would have to fall to change a result.
- The known-body condition reads peak lists, so a body near the end of a list can pass or fail by the list.
- The fixed-track reads cover CCD 3 and, for records 12 and 18, CCD 4; the box median with a hole covers the eight cores of column 3, at places the 7 by 7 search
  chose. The mask reads take masked pixels of the raw cube and of the residual, and say nothing of a pixel that is live and
  wrong.
- The readings of the weight ratio, of the band over the recovered injections and of the far shell were made after the data of
  CCD 3 and are tested on one CCD, by record 12 above; the reading of the paired peaks is a test on no data yet.
- Not run: a two-size statistic as a search with its own null; a
  search with an empirical null by distance shell; the rise by rank of the reversed peaks in another CCD; a fit of the null tail.
- The search default and the retained passes stay on 15 by 15.
