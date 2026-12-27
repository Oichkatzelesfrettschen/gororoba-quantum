# Result: the orbit contrast separates sets of peaks and decides no single peak

Sector 19, 15 by 15 search (V4 background), camera 1 CCD 3, camera 1 CCD 4 and camera 3 CCD 2; for the injections
of camera 1 CCD 4 the 7 by 7 lists, by the amendment. Record and amendment: [PREDICTION.md](PREDICTION.md). Rows of
snr 5.5 or more: [tables/](tables/), `peaks-NAME.tsv`; statistics: [contrast.tsv](tables/contrast.tsv), which
`orbit_contrast.py table tables --check` recomputes. No card and no random input.

Correction of 2026-12-27T12:18Z. The first form of this result read the failed bands as a contrast far from a unit
normal variable. The record had the wrong unit: the robust score of the engine is not a unit normal variable under its
null, and the engine divides it by the spread of its reversed null to print the snr. The ratio of robust score to
snr of a row, 1.28 to 1.41 at the median of a set, is that spread, and it is the unit of the contrast as well. The
ratio equals the spread where the mean of the null is zero. The medians of the null mean in the retained null
tables of the 15 by 15 search are -0.02 to +0.07, which puts the ratio within 1 percent of the spread at these
scores; a null mean of 0.3 at snr 5.5 would put it 4 percent above. The scored outcomes below stand as registered;
the scaled columns and the reading after them use the corrected unit.

## Registered outcomes

| | Prediction | Measured | Outcome |
|---|---|---|---|
| control | r equals its orbit parts to 0.002 on every row | every row of the four tables | holds |
| C1 | reversed peaks: mean within 0.2, sd 0.85 to 1.15 | mean +0.02, -0.32, -0.34; sd 1.45, 1.52, 1.56 | fails on every CCD |
| C2 | reversed peaks at 77.8 au and more: sd 0.80 to 1.20; 1.3 or more counts against | sd 1.46, 1.57, 1.73 | counts against on every CCD |
| C3 | injection peaks: mean within 0.25, sd 0.85 to 1.20 | mean -0.25, -0.24, -0.63; sd 1.18, 1.24, 1.23 | holds on CCD 3; fails on the other two |
| C4 | reversed against injections, Kolmogorov-Smirnov p above 0.05; under 0.01 counts against | p 0.016, 0.46, 0.009 | fails on CCD 3, holds on CCD 4, counts against on camera 3 |
| C5 | the cut at 2.5 keeps 97 percent of injections and removes 4 percent or fewer reversed peaks; the largest reversed peak passes | keeps 95.7, 95.5, 91.7 percent; removes 7.1, 10.5, 11.6 percent; the largest passes on each CCD | fails in its two shares; R does not move |
| C6 | the four forward peaks above R on camera 3 CCD 2 have a contrast within 2.5, and (213, 1966) within 1.5 | -1.47, +2.28, -0.15, +0.67 | holds |

The order of the CCDs in a cell is camera 1 CCD 3, camera 1 CCD 4 (15 by 15 for the reversed peaks, 7 by 7 for the
injections), camera 3 CCD 2. On the 7 by 7 lists of CCD 4 the reversed peaks give mean -0.31 and sd 1.46 (1.50 at
77.8 au and more).

Three limits of the record:

- **The unit.** C1, C2 and the shares of C5 fail by the unit alone. In the corrected unit the reversed peaks have a
  standard deviation of 1.06, 1.07 and 1.11 (1.07, 1.11 and 1.24 at 77.8 au and more), the cut at 2.5 removes 1.5,
  1.6 and 3.9 percent of them and keeps 99.1, 98.5 and 99.6 percent of the injection peaks.
- **The sign.** The reversed pass runs the bins backwards, so its first orbit is the second orbit of the sector.
  C4 compares the two sets without that flip. The reading below uses e, the excess of the sector's first orbit:
  e = c on the forward and injection passes and e = -c on the reversed pass.
- **C6 could not fail.** The admission table of camera 3 CCD 2, seen before the record, holds the robust score, both
  orbit scores and the orbit scores needed of each of the four peaks, and the weight share follows from the needed
  score (half the robust score times the root of the share). The four contrasts were fixed at -1.47, +2.28, -0.15
  and +0.67 before the record was written, so C6 is withdrawn as a prediction.

## What the lists show (exploratory, read after the table)

Scaled e, in units of the null spread of each row:

| CCD | reversed peaks: mean, sd | forward peaks: mean, sd | injection peaks: mean, sd |
|---|---|---|---|
| camera 1 CCD 3 | -0.01, 1.06 | -0.01, 1.07 | -0.19, 0.86 |
| camera 1 CCD 4 | +0.22, 1.07 | +0.21, 1.12 | (7 by 7) -0.19, 0.97 |
| camera 3 CCD 2 | +0.25, 1.11 | +0.28, 1.02 | -0.44, 0.86 |

- **The spread is near one and the unit normal law is not derived.** A reversed or forward peak has a contrast of
  standard deviation 1.02 to 1.12, and an injection peak 0.86 to 0.97. Three effects the record left out move it.
  The Huber clip of the engine narrows the contrast of a source as its score grows: on camera 3 CCD 2 the
  injection peaks give 1.19 at snr 5.5 to 7 (16 peaks), 0.89 at 7 to 9, 0.82 at 9 to 12 and 0.60 at 12 and more.
  A track with unequal orbit weights spreads wider: between shares of 0.45 and 0.55 the noise peaks give 0.94 to
  1.07, and the excess correlates with the share at -0.12 to -0.35. A maximum over tracks of unequal null spread
  favors the wide ones. The values near one are a balance of these, measured and not predicted.
- **The registered comparison of C4 measured the sign flip.** With the reversed pass in the sector's own orbits
  (columns `ks_d_sector_frame`, `ks_p_sector_frame` of the table), forward and reversed peaks agree on every
  CCD, p 0.90, 0.42 and 0.68 (0.09 on the 7 by 7 lists of CCD 4), and the injection peaks differ from the reversed
  ones on every CCD, p 0.018, 1e-5 and 2e-15.
- **Noise peaks lean to the first orbit on two CCDs.** The reversed and the forward peaks agree in the sector's own
  orbits: +0.22 and +0.21 on camera 1 CCD 4, +0.25 and +0.28 on camera 3 CCD 2, and zero on camera 1 CCD 3. Two
  passes with opposite time order giving one sign point at the data of the first orbit and away from a population
  of sources. These are means in the unit of the null scale. As a fraction of the score, the median e / r of the
  forward peaks is +0.039 and +0.044 on those two CCDs and +0.003 on camera 1 CCD 3, from the peak tables: the
  size of the lean of the injections below, with the other sign (a later reader, recomputed here).
- **Sources lean to the second orbit, and the engine's own scaling accounts for it.** Injections of constant flux
  read -0.19, -0.19 and -0.44. On camera 3 CCD 2 the unscaled ratio e / r is -0.043 to -0.054 at each of the four
  injected distances and -0.031 to -0.062 at each of the four fluxes. The record's derivation gave a constant
  source no contrast; it left out that `score_images` divides the score of each bin by the spread s_t of that
  frame. A constant source of amplitude a then adds a W_k / s_k to orbit k, and at equal weights
  e / r = (s_2 - s_1) / (s_2 + s_1) = -d / (1 + sqrt(1 - d^2)), with d the variance asymmetry of the second read
  below. That gives -0.022, -0.041 and -0.039 before the clip; the medians of the injection peaks are
  -0.022 +- 0.009, -0.023 +- 0.012 (7 by 7 lists, with d measured at 15 by 15, so that row tests no prediction)
  and -0.048 +- 0.006, each error that of a median from the robust spread of its peaks. The Huber clip shrinks the
  term: a clipped unit-normal bin shifted by mu has the mean 0.821 mu - 0.072 mu^3, and at the amplitude of the
  median injection peak (mu of 0.85 and 1.08 a bin over 194 bins) the exact ratio is -0.020 on camera 1 CCD 3 and
  -0.032 on camera 3 CCD 2. The flux is nearly even on the one CCD where it is measured: the 105 injected copies
  of the second read of [rice-laughlin-2020](../rice-laughlin-2020/RESULT.md), on six squares of camera 3 CCD 2,
  have a median first-orbit over second-orbit flux of 0.982 before any scaling, which adds -0.009. On that CCD the
  linear terms give a ratio of orbit scores of 0.924 times 0.982 = 0.908, and the measured e / r of -0.048 is a
  ratio of 0.908; with the clip the two terms sum to -0.041, one error from the measurement. The flux ratio on
  camera 1 is not measured, so its row compares the scaling term alone. The sign and the size agree on the two
  CCDs that test it; the agreement to three digits on one of them is in part chance. The clipped model also
  predicts a lean that shrinks as the score grows. By thirds of the score the medians are -0.065 +- 0.016,
  -0.054 +- 0.011 and -0.028 +- 0.009 on camera 3 CCD 2, a fall of 0.037 +- 0.019 where the clip gives 0.006, and
  +0.008 +- 0.021, -0.041 +- 0.016 and -0.025 +- 0.012 on camera 1 CCD 3, where no fall shows (computed after the
  fact). The first orbit is not short of flux by a
  tenth; it is the noisier orbit, and the engine weighs it down.
- **Injection peaks are narrower than noise peaks**, 0.86 to 0.97 against 1.02 to 1.12.
- **A one-sided cut has some power and is not registered.** Scaled e above 1.5 holds 8 to 14 percent of the noise
  peaks and 1.6 to 3.5 percent of the injection peaks. The largest reversed peak of each CCD stays under it (0.21,
  -1.35 and 1.28), so R does not move on any of the three; the cut removes the second reversed peak of camera 3 CCD
  2 (1.82). The cut was chosen on these lists and tests nothing on them.

## Second read: the noise of a pixel in each orbit

Record: [PREDICTION.md](PREDICTION.md), second read. Tables: `tables/noise-NAME.tsv`, five cores a CCD, from
`orbit_noise.py measure` on the star-subtracted mosaics, which lie outside the repository. d is the share by which
the variance of a pixel's stage 3 residual in the first orbit exceeds that in the second, (v_1 - v_2) / (v_1 + v_2).

| CCD | Median d of each core | Median of the five | Odd-even control, largest | Lean of the noise peaks |
|---|---|---|---|---|
| camera 1 CCD 3 | +0.063, +0.046, +0.023, +0.044, +0.038 | +0.044 | 0.004 | -0.01 |
| camera 1 CCD 4 | +0.049, +0.084, +0.068, +0.082, +0.114 | +0.082 | 0.014 | +0.22 |
| camera 3 CCD 2 | +0.071, +0.078, +0.060, +0.113, +0.096 | +0.078 | 0.003 | +0.25 to +0.28 |

| | Prediction | Measured | Outcome |
|---|---|---|---|
| control | odd-even median d within 0.01 on every core | one core of camera 1 CCD 4 at +0.014 | holds on two CCDs; camera 1 CCD 4 is not scored |
| N1 | median d of 0.02 to 0.08 on the two leaning CCDs | camera 3 CCD 2 +0.078; camera 1 CCD 4 +0.082, unscored | holds on the CCD scored |
| N2 | median d within 0.015 of zero on camera 1 CCD 3 | +0.044 | fails |
| N3 | one sign on four or five cores of each leaning CCD | five of five on camera 3 CCD 2; five of five on camera 1 CCD 4, unscored | holds on the CCD scored |

- **The first orbit is the noisier one on every CCD read**, by 9 percent in variance on camera 1 CCD 3 and 17 to
  18 percent on the other two, on each of the fifteen cores.
- **The control varies by CCD and not by core.** The five cores of a CCD share their bins, and their odd-even
  values share one sign on each CCD (negative on camera 1 CCD 3, positive on the other two). The bound of 0.01
  was set for a core; one frame-wide difference between odd and even bins moves all five together.
- **The hypothesis as written fails, and the engine shows why.** It gives a noise peak of snr q a lean of d q: 0.26
  on camera 1 CCD 3, where the lean is zero, and 0.45 to 0.47 on the other two, where it is 0.22 to 0.28. The
  engine divides each bin by the spread of its frame, so a noise level common to a frame cancels from the noise
  of the score and leaves the lean of a source derived above. The lean of the noise peaks on two CCDs has no
  mechanism yet; a variance asymmetry that differs from pixel to pixel survives the frame scaling, and its test is
  the same measurement on the scaled scores in place of the residual.
- **A per-orbit variance is set aside by arithmetic.** The engine already weighs a source by 1 / s_k in each
  orbit; the optimal weight is 1 / s_k^2, and the difference is a factor of about 1 + d^2 / 8 in score: 0.02 to
  0.08 percent at the d measured, against a net gain of 3 to 4 percent from the box size. A variance per pixel and
  orbit fares worse: the spread of d over the pixels of a core is 0.21 to 0.24, of which 0.18 to 0.19 is the
  sampling scatter of 95 bins (the odd-even spread) and 0.10 to 0.15 the pixels' own, so such a weight would carry
  more scatter than the mismatch it corrects.

## Third read: the reversed neighbor of a forward peak

Record and amendment: [PREDICTION.md](PREDICTION.md), third read. Tables: [neighbor.tsv](tables/neighbor.tsv),
[neighbor-bodies.tsv](tables/neighbor-bodies.tsv), [neighbor-threshold.tsv](tables/neighbor-threshold.tsv), which
`reversed_neighbor.py table tables --check` recomputes. No card and no random input.

Share of peaks of snr 5.5 and more with a peak of the other pass within 10 px (within 3 px in parentheses):

| CCD | Forward peaks | Forward, snr 6.2 and more | Injection peaks | Places drawn evenly |
|---|---|---|---|---|
| camera 1 CCD 3 | 0.208 (0.064) | 0.385 (0.179) | 0.026 (0.004) | 0.040 (0.004) |
| camera 1 CCD 4 | 0.129 (0.018) | 0.125 (0.042) | | 0.037 (0.003) |
| camera 1 CCD 4, 7 by 7 lists | 0.215 (0.037) | 0.304 (0.087) | 0.060 (0.005) | 0.080 (0.008) |
| camera 3 CCD 2 | 0.137 (0.016) | 0.179 (0.036) | 0.024 (0.000) | 0.027 (0.002) |

| | Prediction | Measured | Outcome |
|---|---|---|---|
| control | the six forward shares seen beforehand, to 0.001 | 0.064, 0.208; 0.018, 0.129; 0.016, 0.137 | holds |
| V1 | injection peaks with a neighbor within 10 px: under 0.06 on each CCD | 0.026, 0.060 (12 of 201), 0.024 | holds, by one peak on the 7 by 7 lists |
| V2 | no body read has a neighbor within 3 px, at most one within 10 px | six bodies, nearest reversed peak at 29 to 88 px | holds on the six the amendment counts; the record's sentence stands as written |
| V3 | dropping reversed peaks with a forward neighbor within 10 px lowers the largest on one CCD or more | 7.167, 7.268 and 6.825 stay | fails at 15 by 15; the 7 by 7 lists of CCD 4 go from 7.699 to 7.231 |
| V4 | forward peaks of snr 6.2 and more have the larger share on two CCDs or more | 0.385 against 0.191; 0.125 against 0.129; 0.179 against 0.133 | holds on two of three |

- **Forward and reversed peaks share places.** A forward peak has a reversed peak within 10 px 3.5 to 5 times as
  often as a place drawn evenly, and within 3 px 5 to 17 times as often. The reversed peaks show the same excess
  toward forward peaks. Part of the noise peaks of both passes is structure that stays at a place.
- **Sources do not.** The injection peaks sit beside reversed peaks at the rate of places drawn evenly or under it,
  and the six known bodies with a peak in the tables have their nearest reversed peak 29 to 88 px away. Two bodies
  (523746 and 2018 RW137) have no peak of 5.5 in the 15 by 15 tables and are outside the count.
- **The excess belongs to the place and not to the density of the lists.**
  [neighbor-controls.tsv](tables/neighbor-controls.tsv), added after the read on a reviewer's question, moves the
  reversed peaks of a table by 40 px in each of eight directions: the share of forward peaks with one within
  10 px is then 0.047, 0.036, 0.078 and 0.027 (means of the eight; all between 0.014 and 0.102) against 0.208,
  0.129, 0.215 and 0.137 in place. Beside the reversed peaks of another camera's CCD at the same detector pixels
  the four shares at 15 by 15 are 0.029 and 0.022 (camera 1 CCDs 3 and 4 against camera 3 CCD 2, even rate 0.027)
  and 0.041 and 0.060 (camera 3 CCD 2 against camera 1 CCDs 3 and 4, even rates 0.040 and 0.037); the last is 22
  peaks where 14 are expected. Both baselines keep the clustering of the lists by core; a shift has no wrap, so
  the reversed peaks moved off the detector, about 2 percent, drop out. Seven of the eight agree with the rate of
  places drawn evenly, and the largest lies under half of the smallest share in place. The injection peaks read
  0.026, 0.060 and 0.024, the rate of these baselines: an injection sits on a lattice that takes no account of
  what stays at a place, as a body does. The null law of the nearest distance between two clustered lists with a
  merge radius is not derived; the shifts stand in for it.
- **A shift along the columns keeps 1.4 to 2.1 times the share of a shift along the rows.** A reader of the
  review read the eight shifts by direction. At 10 px the two shifts of 40 columns keep 0.083, 0.052, 0.101 and 0.038 (the means
  of the pair, in the order of the tables) and the two shifts of 40 rows keep 0.039, 0.034, 0.071 and 0.023, the
  column pair above the row pair in all four tables. The structure the lists share is longer along the columns
  than 40 px or repeats along them. hypothesis: a trial track runs for tens of pixels, so a residual at a place
  enters every track that crosses it and its peaks spread along the direction of the tracks. The row shifts are
  the cleaner baseline, and against them the share in place is 3.0 to 5.9 times the baseline where the mean of the
  eight gives 2.8 to 5.1.
- **For a single peak the two shares differ by a factor of about 6.** On camera 3 CCD 2 a forward peak has a
  neighbor within 10 px with a share of 0.137 and an injection peak with 0.024. The forward peaks at (213, 1966)
  and (1684, 950) have reversed peaks at 6.7 and 3.0 px. The factor is a ratio of two measured shares and no
  calibrated odds: most forward peaks are noise, the radius of 10 px was written with those two distances in
  view, and the two shares were measured on the other peaks. The peaks at (773, 1953) and (97, 483) have none
  within 10 px.
- **It is a flag for a candidate and no gain in depth.** The largest reversed peak of each CCD has no forward
  neighbor at 15 by 15, so a symmetric veto leaves every threshold where it is. Its cost is the area within 10 px
  of a peak of the other pass, 2.4 to 6 percent of sources, for 13 to 21 percent of the forward peaks.

## Fourth read: the flux of a track in six segments

Record: [PREDICTION.md](PREDICTION.md), fourth read, committed at 17:50:19Z; the table was read at 17:52Z.
[segment_split.py](segment_split.py) table writes [tables/segment-split.tsv](tables/segment-split.tsv) from the
forced reads of [background-box-size](../background-box-size/RESULT.md), whose table was first rewritten with
exponents from the same run output (its flux columns had been rounded to zero). Evidence class: measured, from
retained reads; no stack ran. The record's "9 by 7" is a slip for 9 by 9.

| | Prediction | Camera 1 CCD 3 | Camera 1 CCD 4 | Camera 3 CCD 2 | Outcome |
|---|---|---|---|---|---|
| control | the six segments recombine to one part in 10,000 | 1.2e-4 | 4.9e-5 | 5.0e-5 | fails by its letter on one read |
| control | 19 reads in 20 have six weighted segments | 248 of 256 | 248 of 256 | 248 of 256 | holds |
| F1 | displaced reads: mean X' 4.0 to 7.0; share above 11.07 of 0.03 to 0.15 | 24.4; 0.52 | 321; 0.76 | 216; 0.60 | fails |
| F2 | injected against displaced: distance under 0.120 on two CCDs or more, and mean difference -0.7 to +1.0 on each | 0.052; +250 | 0.081; -73 | 0.056; -0.55 | the distance holds on three, the mean fails on two: fails |
| F3 | the published rule keeps 85 percent of the injected reads of snr 5 or more | 188 of 232 | 81 of 185 | 187 of 246 | fails |
| F4 | the comparison of F2 at 9 by 9 and 7 by 7 | 0.073, 0.065 | 0.065, 0.093 | 0.065, 0.056 | the distances hold on six, the means fail: fails |

The control fails on a read with a segment flux of 398 errors, which loses weight in its seventh digit; from the
run output at full precision the largest gap is 1e-13 on the three CCDs.

- **A source and an empty place show no difference in the split.** The nine comparisons give distances of 0.052 to
  0.093 (p 0.23 to 0.88), where 250 reads a side resolve a distance of 0.12 and a smaller difference, or one in
  the tail alone, stays open; the medians agree: 11.2 against 11.4, 32.5 against 28.7, 13.6 against 13.9 at 15 by
  15. The split about the weighted mean is no evidence for a body, as derived. The mean of X' is carried by a tail (99 percent
  points of 200 to 5,000), so the second clause of F2 was a poor choice of statistic and fails; the consequence the
  record tied to F2 does not follow by its letter.
- **The six fluxes disagree far beyond their errors.** The displaced reads have a median X' of 11.4, 28.7 and
  13.9 where chi-square with five degrees of freedom has 4.35: the variance between segments is 2.6, 6.6 and 3.2
  times what the errors state after the null scale. The Gaussian form of the derivation fails, and F1 with it.
- **X' is a statement on the flux of a track and none on the score of the search** (first reader). The flux and
  error of a segment are those of the matched filter. The search then divides each frame by the spread of that
  frame and clips each bin before it sums a track, and the null scale that X' borrows is measured on those clipped
  scores. An excess of the flux in some bins therefore need not reach the score, and no reading of the search's
  threshold follows from X'. The fifth and sixth reads take the score sums by segment.
- **The published rule costs sources on these fluxes.** With the errors of this pipeline it keeps 81, 44 and 76
  percent of the injected reads of snr 5 or more at 15 by 15, and 88, 58 and 83 percent at 7 by 7. This is a
  statement on the fluxes and errors read here and no statement on the published search, whose errors are its own.
  Exploratory: with the errors widened until the displaced median is 4.35 (by 1.62, 2.57 and 1.79) the rule keeps
  91, 71 and 83 percent.

Read after the table, exploratory, and without a prediction:

- **One third of one orbit carries the disagreement.** The median squared residual of the displaced reads, by
  segment at 15 by 15, is 0.59, 0.72, 2.94, 1.32, 0.49, 0.69 on camera 1 CCD 3; 1.08, 1.51, 14.19, 1.85, 1.78,
  1.53 on camera 1 CCD 4; and 0.66, 0.98, 6.80, 1.02, 0.80, 1.04 on camera 3 CCD 2. The last third of the first
  orbit leads on the three CCDs and at the three sizes. It holds the largest term of X' on 124, 179 and 168 of the
  248 displaced reads, where one segment in six gives 41, and without it the five other segments have a median X'
  of 1.44, 1.52 and 1.15 times the median of chi-square with four degrees of freedom (1.31, 1.25 and 1.05 at
  7 by 7; two columns added to the table after the review). The three CCDs lie on two cameras, so the cause runs on
  the clock of the sector and not on a detector. The second read found the first orbit the noisier one; this places
  the excess in one third of it. It is on three CCDs where the lean of the noise peaks is on two, so the excess of
  the flux alone does not give that lean (a later reader).
- **The smaller box lowers the disagreement at the same pixel and track.** The median of ln X'(7) - ln X'(15) is
  -0.24, -0.38 and -0.28 over the displaced reads and -0.22, -0.34 and -0.28 over the injected. What the smaller
  box removes varies over days and is there with and without a source.

What follows. An agreement test of six segments at nominal errors is set aside on these fluxes. Two tests take a
record of their own, the fifth and sixth reads of [PREDICTION.md](PREDICTION.md): whether the largest reversed
peaks draw their score from the last third of the first orbit more than injected sources do, and what the score
of a source and the spread of the null become without that third.

## The spread of a frame in time (exploratory)

No record precedes this read. Four readers of the review asked which bins carry the excess of the fourth read.
[frame_spread.py](frame_spread.py) run prepares a core as the search does and writes, for each bin, the spread s_t
of the frame by which the search divides the bin before the clip, the share of the frame the clip bounds, and the
spread of the clipped score; its lines for five cores are in [tables/frame-spread.jsonl](tables/frame-spread.jsonl),
and `table --check` recomputes [tables/frame-spread.tsv](tables/frame-spread.tsv) and
[tables/frame-spread-cores.tsv](tables/frame-spread-cores.tsv). Evidence class: measured, RTX 4070 Ti, five cores
of three CCDs (camera 3 CCD 2 cores 3,4 and 0,7; camera 1 CCD 4 core 3,4; camera 1 CCD 3 cores 0,4 and 5,4). Five
cores are a sample and no census of a CCD. The numbers were first read from a probe outside the repository; the
lines retained here are the output of `run`, which agrees with the probe to the last digit of every spread.

- **The excess is a ramp over the last day of the first orbit.** The median spread of a frame is 0.94 to 1.03 in
  the first, second and fifth segments, 1.02 to 1.15 in the fourth and 1.06 to 1.25 in the sixth. Over the last 9
  to 13 bins of the first orbit, from TJD 1826.5 to 1827.97, it rises to 5.1, 7.7, 8.2, 10.4 and 24.3 times the
  median of its core. The summary of sector 19 at the archive states "an increase in the background levels at the
  end of each orbit due to the Earth" and a smaller effect of the Moon at the start of the second orbit (HEASARC,
  sector 19 summary, read 2026-12-27); the first orbit of the sector is orbit 45, 2019-11-28 to 2019-12-10. The
  first bins of the second orbit read 1.4 to 2.3 medians and fall over a day, with nine bins above 1.5 on core 0,4
  of camera 1 CCD 3. A core has 9 to 18 bins above 1.5 medians, 9 to 13 of them in the third segment.
- **One rule of the background gives every bin without weight, and it does not know the orbits.** The background
  of a bin is the median of the bins 1.5 to 3.0 days from it, and a bin holds weight where four of them lie on
  each side (`clean_cube` with the search's settings). That rule gives the 15 first and 16 last bins of the
  sector, and on camera 1, whose gap between the orbits is 1.6 days, bins 80 to 86 and 104 to 110 beside the gap:
  every bin without weight in the five cores. The end of the second orbit is therefore outside the search (its
  last held bins read 1.08 to 1.24 medians), and the end of the first is inside it, with a background drawn from
  bins 1.5 to 3 days earlier and from the first bins of the second orbit. The window holds no sample of a ramp
  that grows tenfold in a day. hypothesis: what the column and box medians leave of that ramp is the rise of s_t.
- **The spread of the clipped score cannot show the ramp, and the clipped share does.** After the division by s_t
  and the clip, the spread of the score over a frame is near sqrt(kappa) = 0.843 for any frame near normal, and
  the table reads 0.845 to 0.859; the third segment is the highest of the six in every core (0.848 to 0.859
  against 0.845 to 0.849). The share of a frame beyond the clip is not pinned: it is 0.186 to 0.191 over the
  first two segments, where a normal frame gives 0.179, and 0.201 to 0.248 over the last nine bins of the first
  orbit (largest bin 0.213 to 0.258). One scale for the frame is too small for a part of it there. Whether the
  largest reversed peaks draw their score from those bins is the question of the fifth read.
- **A source loses its signal in those bins, and the present weights are not the best ones.** The score sums
  psi(z / s_t) sqrt(W) with one weight a bin, so a source adds 1 / s_t where the noise adds one. In the third
  segment the mean of 1 / s_t is 0.50 to 0.75 against 0.77 to 1.06 elsewhere, which is the lean of the injections
  to the second orbit by another route. For a source of constant flux in white noise of spread s_t, weights of
  1 / s_t (the inverse variance) raise the snr over the present score by 1.4 to 3.7 percent in the five cores;
  the present weights without the bins over 1.5 medians raise it by 0.3 to 1.9 percent; and the present weights
  without the whole third segment lower it by 0.9 to 5.6 percent. The first number is the size of the net gain of
  the smaller box. It is arithmetic on s_t and no measurement of a search. This arithmetic was in view before the
  sixth read was scored, and its third number has the sign opposite to H1 of that record; the record stands as
  registered. A search with inverse-variance weights takes an engine variant and a record of its own.
- **The clipped score of a pixel is correlated in time.** The lag product sum(a b) / sum(a a) of the score at a
  pixel, without centering, between bins 1, 2, 4 and 8 apart is 0.21 to 0.40, 0.18 to 0.30, 0.13 to 0.20 and 0.04
  to 0.11. A bin is an eighth of a day, so what the star model and the background leave at a pixel lasts about a
  day. For a track that stays k bins on a pixel the profile gives a null scale of
  sqrt(1 + 2 sum (1 - j / k) rho_j): 1.12, 1.37 and 1.53 at k of 2, 5 and 8 for the profile of camera 3 CCD 2
  core 3,4 with the lags between the measured ones interpolated (derived by the later reader, recomputed). The
  measured null scale of 1.4 is in reach of a dwell of five bins. hypothesis: this correlation is the cause of
  three retained facts, each untested against it: the null scale of 1.4 where independent bins give 1, the wider
  null of the far shell, whose tracks are the slowest, and the fall of the null scale by a tenth under the smaller
  box. A null scale read by the dwell of a track is the test.

## Fifth read: the share of a peak's score in the last third of the first orbit

Evidence class: measured, RTX 4070 Ti. The record is the section "Fifth read" of [PREDICTION.md](PREDICTION.md),
committed in af8df52d6 before the passes that read a peak by segment began. `forced_track_scores.py maxima`
read the largest reversed peak of each core of three CCDs and the largest forward peak of each core of camera 3
CCD 2 on its trial track, and `run` read the injections again; `segments` wrote `forced-segments.tsv` in the
three table folders of [background-box-size](../background-box-size), and `segment_split.py share` wrote
[tables/segment-share.tsv](tables/segment-share.tsv) and
[tables/segment-share-peaks.tsv](tables/segment-share-peaks.tsv), which `--check` recomputes. In view before the
scoring and after the record: the frame-spread section below, with the spread of a frame by bin on five cores.

| CCD | Set | Reads | Median q | 10 and 90 percent points | Median weight share | P(q larger than a read of S) | P(X' larger) |
|---|---|---|---|---|---|---|---|
| camera 1 CCD 3 | N, reversed maxima | 64 | 0.260 | 0.153, 0.414 | 0.192 | 0.88 | 0.79 |
| camera 1 CCD 3 | S, injected reads | 128 | 0.121 | 0.055, 0.218 | 0.173 | | |
| camera 1 CCD 4 | N | 64 | 0.246 | 0.133, 0.338 | 0.184 | 0.85 | 0.77 |
| camera 1 CCD 4 | S | 134 | 0.128 | 0.035, 0.213 | 0.174 | | |
| camera 3 CCD 2 | N | 64 | 0.260 | 0.172, 0.505 | 0.197 | 0.92 | 0.77 |
| camera 3 CCD 2 | S | 63 | 0.128 | 0.008, 0.213 | 0.209 | | |
| camera 3 CCD 2 | F, forward maxima | 64 | 0.303 | 0.173, 0.502 | 0.213 | 0.92 | 0.81 |

| | Statement | Measured | Outcome |
|---|---|---|---|
| control | every peak read returns the snr its core file prints, to 0.00055 | largest gap 0.0001 | holds |
| control | the injected reads return the snr of `forced-tracks.tsv`, to 0.00055 | largest gap under 0.00005 | holds |
| control | the median q of S lies within 0.03 of the median weight share of the same reads | under it by 0.052, 0.046 and 0.081 | fails on each CCD |
| G1 | the median q of N exceeds that of S on each CCD, and a peak of N has the larger q with probability 0.65 or more on two | 0.260 against 0.121, 0.246 against 0.128, 0.260 against 0.128; 0.88, 0.85, 0.92 | holds |
| G2 | the median q of N is 0.28 or more on two CCDs | 0.260, 0.246, 0.260 | fails |
| G3 | the median q of N orders the CCDs as the excess of the fourth read: CCD 4, camera 3 CCD 2, CCD 3 | CCD 4 has the smallest | fails |
| G4 | X' is larger for a peak of N than for a read of S with probability 0.60 or more on two | 0.79, 0.77, 0.77 | holds |
| against | a median q of N within 0.03 of that of S on two CCDs | apart by 0.139, 0.118 and 0.132 | not met |

- **The control fails because its derivation left out a factor the score carries.** The record took the expected
  share of a constant source for the share of the segment in the weight. The score of a bin is divided by the
  spread of its frame before the clip, so a source's expected share is the sum of W / s_t over the segment against
  that sum over the sector. With the mean inverse spread of each segment from
  [tables/frame-spread.tsv](tables/frame-spread.tsv) this gives 0.12 and 0.14 on two cores of CCD 3, 0.10 on one
  of CCD 4 and 0.14 and 0.15 on two of camera 3 CCD 2, against the measured medians of 0.121, 0.128 and 0.128
  (computed after the read, from five cores). The search already takes 26 to 39 percent of that segment's weight
  from a source: the median q of S is 0.70, 0.74 and 0.61 of its median weight share. G1 and G4 compare two measured sets and do not rest on the control; the distance between N and S
  has two parts, and the control's failure is the first of them.
- **A noise maximum draws 1.3 to 1.4 times its weight share from that third; a source draws 0.6 to 0.75 of
  its own.** The median q of N over its median weight share is 1.35, 1.34 and 1.32. In the model of the record
  that is a variance of the clipped score 1.4 to 1.5 times that of the other segments, where the linear flux of
  the fourth read showed 3 to 14. The division by the frame spread and the clip remove most of the ramp, and what
  remains is alike on the three CCDs, which is why G2 and G3 fail: the order of the CCDs in the linear flux does
  not reach the score.
- **The share separates the sets.** A reversed maximum has the larger q than an injected read of like score with
  probability 0.85 to 0.92, and the median of N lies above the 90 percent point of S on each CCD. The agreement of
  the linear flux across segments, X', separates them with probability 0.77 to 0.79. A cut on q at a point of S
  fixed beforehand is a veto to register against a held-out pass; none is applied here.
- **By the registered rule the four forward peaks above the reversed maximum of camera 3 CCD 2 are carried by that
  third**: q of 0.304 at (213, 1966), 0.339 at (1684, 950), 0.291 at (773, 1953) and 0.243 at (97, 483), against
  0.228, the 95 percent point of S. The word states no body and no artifact, and the rule holds each peak
  against sources whose tracks have about 0.21 of their weight in that third. The four tracks have 0.212, 0.274,
  0.333 and 0.189 of theirs there (a column added to the table after the read), so q over a peak's own weight
  share is 1.43, 1.24, 0.87 and 1.29, where the medians of the sets give 1.32 for N, 1.42 for F and 0.61 for S.
  Three of the four draw on that third as a noise maximum does; the peak at (773, 1953) draws less than its
  weight there, and the word "carried" fits it by the letter alone. The peak at (213, 1966) has a linear flux of
  1.45e-4 in that segment against 1.4e-6 to 4.9e-6 in four others and -2.1e-5 in the fourth, an X' of 20,229
  where the medians are 17, 80 and 191 for S, N and F. The peak at (97, 483) exceeds the bound by 0.015, and its
  six fluxes agree (X' 7.4, under the 95 percent point of 11.07 and under the median of S).
- **Forward against reversed maxima, with no prediction**: on camera 3 CCD 2 the median q is 0.303 for F and
  0.260 for N.

Limits. One box size, three CCDs of one sector, the largest peak of each core alone. The thirds of a reversed
orbit differ from the forward ones by one bin at a boundary. The 95 percent point of S on camera 3 CCD 2 rests on
63 reads.

## Sixth read: the score of a read without the last third of the first orbit

Evidence class: a finite check on `forced-segments.tsv`. The record is the section "Sixth read" of
[PREDICTION.md](PREDICTION.md), committed in 1b279184d while the first pass ran and before a pass that writes the
score of an injected or displaced read by segment had started; 0c3ac81e7 changed the error to a jackknife over
cores before that pass. `segment_split.py drop` wrote [tables/segment-drop.tsv](tables/segment-drop.tsv). In
view before the scoring and after the record: the arithmetic of the frame-spread section, by which dropping the
third lowers the score of a source by 1 to 6 percent at independent bins.

| CCD | Displaced reads | Sources | Spread of r | Without the third | Source term | D | Jackknife error |
|---|---|---|---|---|---|---|---|
| camera 1 CCD 3 | 256 | 251 | 1.717 | 1.639 (-4.6 percent) | -0.050 | -0.003 | 0.078 |
| camera 1 CCD 4 | 256 | 231 | 1.354 | 1.324 (-2.2 percent) | -0.041 | -0.019 | 0.094 |
| camera 3 CCD 2 | 256 | 256 | 1.478 | 1.215 (-17.8 percent) | -0.056 | +0.141 | 0.090 |

| | Statement | Measured | Outcome |
|---|---|---|---|
| control | the six score sums and weights of a read recombine to its robust score, to 0.0005 | largest gap 0.0001 | holds |
| sources | every injected read of retained snr 4.0 or more | 251, 231 and 256; none loses its whole score without the third | as registered |
| H1 | D is +0.05 or more on two CCDs | -0.003, -0.019, +0.141 | fails |
| H2 | the source term lies in -0.15 to -0.05 on each CCD | -0.0497, -0.0411, -0.0557 | fails on the two CCDs of camera 1, on CCD 3 by 0.0003 |
| H3 | the spread without the third is under the spread by 8 percent or more on two CCDs | 4.6, 2.2 and 17.8 percent | fails |
| H4 | D orders the CCDs as the excess of the fourth read, CCD 4 first | CCD 4 is last | fails |
| against | D under +0.02 on two CCDs | -0.003 and -0.019 | met |

- **The four predictions fail and the condition against the mechanism is met.** By the words of the record the
  clip already bounds that third on camera 1, and a search without those bins is not run on this evidence.
- **The source loses half of what the record derived**, 4 to 6 percent where the weight share gives 9 to 11:
  the score had already taken that weight from the segment, the same factor the failed control of the fifth read
  shows.
- **The read is too coarse for the effect it was set to see.** The registered error of D is 0.08 to 0.09, against
  a predicted +0.05. A jackknife that leaves one core out is not a consistent error of a median or of a median
  absolute deviation, so a second error was read after the result
  ([tables/segment-drop-groups.tsv](tables/segment-drop-groups.tsv), exploratory): D on the eight groups of eight
  cores that share a first index has a mean of +0.018, -0.013 and +0.103 with an error of the mean of 0.049, 0.059
  and 0.123. By either error D is within one error of zero on camera 1 and the upper case of the derivation,
  +0.24, is excluded there by 2.8 errors or more. On camera 3 CCD 2 the two errors disagree (0.090 and 0.123) and
  D is 1.6 or 0.8 errors above zero: the spread of the displaced reads falls by 18 percent there, the groups
  scatter from -0.40 to +0.65, and the read does not say whether that CCD differs. The spread pools reads of
  cores whose null scales differ.
- **The two reads agree on camera 1 and disagree on camera 3 CCD 2.** A variance of 1.4 to 1.5 in a segment of
  0.17 to 0.20 of the weight raises the variance of a sum by 7 to 10 percent, a spread of 3 to 5 percent, which
  is the fall measured on camera 1 (2.2 and 4.6 percent). On camera 3 CCD 2 the same arithmetic gives 4 percent
  and the sixth read measures 18, with the error above. The difference is open: the fifth read is on the largest
  peak of a core and the sixth on reads at empty places.

## The forward peak at (213, 1966)

Five statistics now bear on it. Four were read on sets chosen after the peak was known: the orbit contrast below,
about 2 to 1 for a source; the reversed neighbor above, a share ratio of about 6 toward structure; the stamp
width, 1 to 4 to 1 for a null by the bin; and the fit of the point-spread function, poorer than at any of 256
recovered injections ([stamp-width](../stamp-width/RESULT.md)). The fifth has a rule registered before the read:
its share of 0.304 in the last third of the first orbit exceeds that of 95 percent of the injected reads of like
score and is 1.43 times the share of that third in the weight of its own track, and the linear flux of that third
is 30 to 100 times that of four other segments. Four of the five lean to structure and the orbit contrast leans
the other way, by about 2 to 1. The two time splits do not conflict: the first orbit as a whole holds less of the
score than of the weight, and its last third holds more. No statistic here is independent of the images of sector
19.


Its scaled e is -1.05: the first orbit is short of its share, on the side where the injections of that CCD lie
(mean -0.44, sd 0.86) and away from the forward noise peaks (mean +0.28, sd 1.02). The two normal densities at
-1.05 stand at about 2 to 1 for the injection side, from sets chosen after the fact and with the peak inside the
forward set. Its weight share of 0.69 is far from one half; among peaks of share above 0.55 the injections (34,
mean -0.17, sd 1.25) and the forward peaks of share 0.62 to 0.76 (43, mean +0.39, sd 0.81) give about the same 2
to 1. The peak at (1684, 950) reads +1.51, on the noise side at about 1 to 5. Neither ratio decides a peak:
the time split of this sector leaves (213, 1966) open, and the peak needs other data or a statistic that is not a
time split.

## Limits

- Two orbits, peaks of snr 5.5 and more, and lists of 200 peaks a core; the contrast of the bulk of tracks is not
  in the lists.
- The injection peaks are the largest listed peak within 2 px of each place, and 2 to 55 of 256 injections have
  none at 5.5 (two on camera 3 CCD 2, 24 on camera 1 CCD 3, 55 on the 7 by 7 lists of CCD 4).
- Every statement under "What the lists show" was read after the table and names its own test.
