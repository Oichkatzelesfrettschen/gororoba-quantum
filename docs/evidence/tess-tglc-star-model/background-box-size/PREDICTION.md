# Prediction records: the box size of the stage 3 box median

The V4 background of [blind_search_ccd.py](../blind_search_ccd.py) subtracts, after the side medians and the column median, the median of a
15 by 15 pixel box about every pixel. These records ask whether a smaller box finds more slow bodies. Records 1 to 11 were each written
with their UTC time in a working record outside this repository before the run they name, and none of them was committed to this repository
before its run: their order in time rests on that record, not on the history of this file. They are reproduced with their numbers
unchanged. Record 12 is committed here before its run. Sector 19, camera 1.

## 1. 11 by 11 on the known slow bodies (2026-12-25T15:09:04Z)

Run: [known_body_scores.py](../known_body_scores.py) score on CCD 3 and CCD 4 with the box at 11 by 11, judged against the retained 15 by
15 scores. Control first: the 15 by 15 box through the same run-time replacement returns two bodies' retained scores to 1e-6.

Estimate: for a point kernel of 8 effective pixels the flux kept falls from 0.964 to 0.934 while the background error it removes is worth
about +0.02 in log score, against +0.048 measured on trailed asteroids.

- Predicted: the judge's verdict is undecided; the mean change of z over the usable bodies lies within 0.25; the median log ratio of the
  forced scores of the bright bodies lies within 0.03.
- Counts against the estimate: a verdict of better or worse, or a bright-body median log ratio beyond 0.05.

## 2. Full search at 11 by 11 on CCDs 3 and 4 (2026-12-25T16:34:05Z)

Run: search3 forward, reverse and grid7 on the 64 cores of CCD 3, forward and reverse on CCD 4, then admit3. Retained at 15 by 15:
thresholds 7.167 (CCD 3) and 7.268 (CCD 4); four finds at 8.353, 12.625, 11.150 and 10.188; grid7 on CCD 3 recovers 252 of 256 by the
threshold.

- Predicted: thresholds within 0.30 of the 15 by 15 values; the four finds stay found, each forward peak higher by 0.0 to 0.8; grid7
  recovers 252 to 256, with a mean paired change of the injected peak score of +0.05 to +0.50; no new forward peak above a threshold.
- Counts against: a threshold higher by more than 0.30 without a matching rise of the finds, a lost find, or a mean paired change at or
  below zero.

## 3. 13 by 13 and 9 by 9 on the known slow bodies (2026-12-25T22:43:56Z)

Seen beforehand: records 1 and 2 (11 against 15: +0.31 in mean z, bright +0.67, faint +0.02).

- Predicted: (a) 13 against 15: mean change of z +0.08 to +0.22, bright +0.2 to +0.5. (b) 9 against 15: all +0.30 to +0.60, bright +0.7 to
  +1.3, faint -0.05 to +0.15. (c) The all-body mean orders 9 above 11 above 13 above 15. (d) No bright body falls from 11 to 9 by more
  than 0.15 in z.
- Counts against: (a) or (b) outside its range; 9 at or under 11; a bright body falling by more than 0.15.

## 4. 7 by 7 and 5 by 5 on the known slow bodies (2026-12-26T00:23:46Z)

Mechanism assumed: the gain comes from background structure under about 10 pixels; the median of n pixels adds 1.25 / sqrt(n) of a
pixel's noise, and a profile 1.9 pixels wide fills near half of a 5 by 5 box, where the median starts to carry source flux.

- Predicted: (a) 7 against 15: all +0.55 to +0.95, bright +1.2 to +2.0. (b) 5 below 7 on the bright mean. (c) At 7 at most two bright
  bodies fall against 9, none by more than 0.3.
- Counts against: 7 at or under +0.53; 5 above 7; three or more bright bodies falling, or one by more than 0.3.
- Limit stated beforehand: the forced z measures a body against the null of its own core, while the search threshold is the largest of
  all reversed peaks; the size is confirmed by a full search.

## 5. Faint injections through the blind search at five sizes (2026-12-26T03:34:55Z)

Run: search3 forward, reverse and grid7 on the 64 cores of CCD 3 at 15, 9, 7 and 5 pixels, and grid7 alone at 11 (its other passes
exist from record 2), with the grid7 factors 0.55, 0.65, 0.75 and 0.85 of 0.91 e/s in place of 1, 1.5, 2 and 3; the 256 places and
distances are the retained ones, 64 tracks a factor. The runs replaced the box half-width and the factors at run time, before the
variant names existed; [background_box_size.py](background_box_size.py) faint with a named variant is the same computation
([RESULT.md](RESULT.md), "The named variants").
Recovery is counted by admit3 against each size's own reversed-pass threshold R.

Control that can fail: the 15 by 15 passes reproduce R = 7.167 and the forward peaks 8.353 and 7.657 to 0.001.

- Predicted: (a) recovered at 15: 112 of 256 (95 to 130), by factor near 6, 19, 35 and 51 of 64. (b) R within -3 to +6 percent of 7.167
  at 9, 7 and 5. (c) Mean paired change of the grid peak score against 15: +3, +6.5, +9 and +11 percent at 11, 9, 7 and 5, each within
  2.5 points. (d) Recovered against 15: +6 to +16 at 11, +14 to +32 at 9, +20 to +45 at 7, +10 to +50 at 5. (e) The find at (1988, 713)
  stays found at every size, and no forward peak above R appears at a place absent at 15.
- Counts against a smaller box: the control failing; the best size recovering under 16 more than 15 (two binomial standard deviations);
  R rising by more than the grid scores at a size; a new forward peak above R at 7 or 5 that is not a catalogued body.
- Decision rule fixed here: the size with the largest recovered count, a larger box within 8 of it preferred.

## 6. Catalog check of the new peaks at 7 by 7 (2026-12-26T08:12Z)

Reason: the peak at (1433, 1998) is absent from the census of 2026-12-21 and carries a catalogued orbit since 2026-12-22, so a census
match is dated. Input: JPL sb_ident, geocentric, 2019-12-11 12:00 UT, asteroids, V to 24, half-width 0.05 degree, at the sky places of
five peak pixels.

- Controls that can fail: the query at (1433, 1998) returns 2018 PO175 within 60 arcsec, and the query at (1988, 713) returns 470443
  (2007 XV50) within 60 arcsec.
- Predicted: no body slower than 12 arcsec per hour within 60 arcsec of the three peaks new at 7 by 7 (probability 0.8 each).

## 7. Pixel variance of the CCD corner under a small box (2026-12-26T09:12:32Z)

Reason: the forward peaks (105, 271) and (154, 137) and the reversed peak (62, 345), which a 7 or 5 pixel box raises, lie in cores
(0, 1) and (0, 0). Claim under test: the pixel variance falls faster there than elsewhere when the box shrinks, which would raise snr
in both passes. Run: the forward cube of each of the 64 cores of CCD 3 without injection through stage3_background under V4, V4b7 and
V4b5; per core, the median over its pixels of variance(V4bN) / variance(V4). The run is not part of
[background_box_size.py](background_box_size.py), and its ratios are not retained.

- Control that can fail: the ratio is below 1 in every core, and a second V4 call returns the same variance map.
- Predicted if the claim holds: at 7 by 7 both cores are among the 4 lowest of 64, and (0, 1) is lowest or second lowest at 5 by 5.
  Stated beforehand: probability 0.4 that this holds, since the reversed maximum of core (0, 1) rises by 34 percent, more than a
  variance ratio is likely to explain; a residual with time structure along particular tracks is the rival.
- Counts against the claim: both cores inside the middle 80 percent of the 64 ratios at 7 by 7.

## 8. Where the gain of the new peaks at 7 by 7 comes from: flux, weight or null (2026-12-26T09:59:42Z)

Question: for a peak that a 7 by 7 box raises above the threshold, does the flux estimate along its track change, or do the weight sum
and the null normalization change while the flux stays, as for a real source? Run: prepare_core, GpuStack.stack and empirical_null of
the engine with the retained CCD 3 null seed, with no new seed and no search. For each target place and its 7 by 7 track, under V4 and
V4b7: the stacked sums F of f, W of w and U of u at the place; the flux A = F / W; robust = U / sqrt(kappa W); the null mean and null
spread at the place; snr = (robust - null mean) / null spread. Targets: the three forward peaks new at 7 by 7, (105, 271), (154, 137)
and (1844, 805); the forward peaks of two catalogued bodies, (1433, 1998) and (1988, 713); the largest reversed peak at 7 by 7 of cores
(0, 1), (0, 0) and (7, 3).

- Controls that can fail: under V4b7 the recomputed snr and robust at each target equal the retained peak table to 0.001; the two
  bodies keep their flux, A7 / A15 within 0.90 to 1.05.
- The statistic discriminates only if the reversed peaks differ from the bodies: predicted (0.5) that at least two of the three
  reversed peaks have A7 / A15 outside 0.90 to 1.05.
- Predicted for the three new forward peaks (0.55): at least two have A7 / A15 outside that band.
- Counts against the noise reading of a peak: its A7 / A15 inside the band while at least two reversed peaks lie outside it. If the
  reversed peaks lie inside the band too, the test decides nothing.
- Recorded without a line: W7 / W15 at each place against the median over the core for the same track.
- Added at 2026-12-26T10:00:52Z, before the run, from the peak tables: the ratio of robust to snr at the target places falls from 15
  by 15 to 7 by 7 while robust moves by -1 to +7 percent, so the gain is mostly a fall of the null spread. The null spread comes from
  24 tracks drawn over all trials; the spread of the target's own track over the 101 pixel box about the place tests it. Predicted
  (0.5): at 7 by 7 the own-track spread exceeds the null spread by more than 10 percent at two or more of the three places of the
  corner, (105, 271), (154, 137) and (62, 345). Counts against: within 10 percent at all three.

## 9. The flux ratio between two box sizes as a veto (2026-12-26T10:15:20Z)

Statistic: rho = A7 / A15 of record 8, at the 7 by 7 peak place and track. Run: all 64 cores of CCD 3 in three modes under V4 and
V4b7, with no new seed.

- Known-good: the 256 faint injections of the grid7 pass (factors 0.55 to 0.85 of 0.91 e/s), each at its nearest 7 by 7 grid7 snr
  peak within 4 pixels; an injection with no such peak is left out and counted.
- Known-bad: the three largest reversed snr peaks at 7 by 7 of each core (192).
- Regression: each known body with a forward peak at 7 by 7 in the admit table.
- Application: the three largest forward snr peaks at 7 by 7 of each core, the three new peaks among them.
- Fixed here: the band is the central 95 percent interval of rho over the injections, and a peak is vetoed when its rho lies outside
  the band.
- Controls that can fail: every target has exactly one matching trial; the three new peaks and the two bodies reproduce the rho of
  record 8 to 0.001.
- Predicted: the band lies inside 0.80 to 1.10 (0.6). At least half of the reversed peaks fall outside it (0.6). At most one known
  body with a peak snr of 5 or more falls outside it (0.8). All three new peaks fall outside it (0.9).
- Counts against the veto: a band wider than 0.60 to 1.30; under 30 percent of the reversed peaks outside it; more than two known
  bodies of snr 5 or more outside it. Any one of these and the ratio is not adopted as a veto.
- Recorded without a line: the weight ratio W7 / W15, the recovered over the injected amplitude at each size, and the share of
  forward and of reversed peaks inside the band by snr.

## 10. A box median that leaves out its central pixels (2026-12-26T10:31:41Z)

Derivation: a median of n pixels moves by the mean of small shifts of its members, so a box median of side b subtracts from every
pixel of a faint source about S / b^2, with S the source flux inside the box. The matched-filter amplitude then loses near
N_eff / b^2, with N_eff = (sum K)^2 / sum K^2 the effective pixel count of the kernel: with N_eff near 9, 4, 7, 11, 18 and 36
percent at 15, 11, 9, 7 and 5 pixels. A median over the box less its central (2g + 1)^2 pixels sees only the kernel wings. Leaving
the source footprint out of a sky estimate is standard practice (annular sky apertures, masked mesh backgrounds); its use in this
background is what is tested. Run: the eight cores of column 3, modes grid7 (faint factors) and reverse; V4, V4b9, V4b7, V4b7 with
g = 1 (3 by 3 out), V4b7 with g = 2 (5 by 5 out), V4b9 with g = 2; per injection at its 7 by 7 place and track the recovered over
the injected amplitude, robust, and snr with that background's own empirical null (retained seed); in reverse mode the median null
spread over the core.

- Controls that can fail: the replacement median without a hole returns the engine's V4b7 residual bit for bit; V4b7 without a hole
  reproduces the robust of the 7 by 7 table; the retention under V4 lies within 0.94 to 1.08 at the median.
- Predicted: median retention 0.78 to 0.86 under V4b7, 0.90 to 0.98 with g = 1, 0.96 to 1.04 with g = 2 (0.7). Median null spread in
  reverse mode within 3 percent of V4b7 for both holes (0.6). Paired median snr gain over V4b7 of +6 to +15 percent with g = 1 and
  +10 to +22 percent with g = 2 (0.5).
- Counts against: retention with g = 2 under 0.90; a null spread that rises by as much as the retention; a paired snr gain under +3
  percent with both holes.
- Limit known beforehand: the places and tracks are those the 7 by 7 search selected, which favors V4b7 without a hole, so a
  measured gain is a lower bound, and the reversed maximum of a hole variant needs its own search. A gain here earns that search on
  these eight cores, not a change of default.
- Second execution (2026-12-26T11:02Z, after the first was read and found invalid, see RESULT.md): the median of the ring taken as
  the mean of its two middle values; the same inputs, variants, predictions and count-against lines. Added controls that can fail:
  on a white-noise cube the mean residual under each ring lies within 0.003 sigma of zero; the median null mean under each hole lies
  within 0.15 of that of V4b7.

## 11. Masks along the tracks of the peaks (2026-12-26T13:04Z)

Reason: a read of the masked pixels at the fixed places of the peaks found the middle-epoch pixel of (1844, 805) masked in every
bin, and that read ignores the track. Run: V4b7; forward mode of cores (0, 1), (0, 0), (7, 3), (5, 7) and (7, 2), reverse mode and
grid7 (faint factors) of cores (0, 1), (0, 0) and (7, 3); every target of record 9 in those groups. Per target along its track: the
bins whose stacked pixel is masked in the cube; the mean count of unmasked pixels in the 7 by 7 box; the bins whose box holds an even
count; the share of the weight sum from bins whose box holds any masked pixel, and from bins whose box is at least half masked.

- Controls that can fail: the weight sum recomputed here equals that of record 9 under V4b7 within 1e-5; with all shifts zero the
  count of masked bins at the place equals the fixed-place read (189 at (1844, 805), 0 at (105, 271)).
- Predicted: at (1844, 805) at least half of the weight sum comes from bins whose box holds a masked pixel (0.8). At (105, 271) and
  (154, 137) under 5 percent does (0.8). Injections: a median share under 2 percent (0.7).
- Counts against: either corner peak above 20 percent (a bias of the box median at masked boxes is then open for it); (1844, 805)
  under 20 percent (the reading of that peak as a place at a mask edge fails).

## 12. The weight ratio as a cut, on a second CCD (committed before its run)

Reason: computed after record 9 ([RESULT.md](RESULT.md), "Computed after the runs: the weight ratio"), omega, the ratio W7 / W15 at
the place and track over the median of that ratio over the core, exceeds 1.048 at 7 of 254 injections, at no known body, at all
three new peaks and at 33 percent of the reversed peaks of CCD 3. That reading chose its statistic and its cut after the data. Input:
CCD 4 of sector 19, camera 1, which no fixed-track read has touched: a search at 7 by 7 (V4b7) with the faint grid7 injections and a
reversed pass, then the fixed-track read of record 9 under V4 and V4b7 with the retained CCD 4 null seed and no new seed. Baseline:
the forward and the reversed maximum of that search without any cut. The cut is fixed here at omega above 1.048.

- Controls that can fail: every target has exactly one matching trial; robust under V4b7 equals the 7 by 7 peak table to 0.001; the
  known bodies recovered at 15 by 15 on CCD 4 keep a forward peak at 7 by 7.
- Predicted: no known body with a peak snr of 5 or more lies above the cut (0.8). At most 6 percent of the injections lie above it
  (0.7). At least 20 percent of the three largest reversed peaks of each core lie above it (0.6). With the peaks above the cut set
  aside, the largest forward peak away from the known bodies is no higher than the largest reversed peak plus 0.3 (0.6).
- Counts against the cut: a known body of snr 5 or more above it; more than 10 percent of the injections above it; under 10 percent
  of the reversed peaks above it. Any one of these and the cut is not adopted.
- What the run cannot show: that a peak above the cut is noise. It measures what the cut costs in injections and bodies and what it
  removes from both passes.
