# Prediction records: the box size of the stage 3 box median

The V4 background of [blind_search_ccd.py](../blind_search_ccd.py) subtracts, after the side medians and the column median, the median of a
15 by 15 pixel box about every pixel. These records ask whether a smaller box finds more slow bodies. Records 1 to 11 and 13 to 16 were
each written with their UTC time in a working record outside this repository before the run they name, and none of them was committed to
this repository before its run: their order in time rests on that record, not on the history of this file. They are reproduced with their
numbers unchanged. Record 12 and its three amendments are committed here before its run. Sector 19, camera 1.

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

### Amendment to record 12 (committed before its run, after the first review of the record)

The lines of record 12 stand as written and are read on the three largest peaks of each core, as on CCD 3. The amendment names what
the record left open and adds lines; nothing of CCD 4 at 7 by 7 has been read.

- Inputs in full: the forward pass, the reversed pass and the faint grid7 pass of CCD 4 under V4b7. A forward peak within 4 pixels
  (NEAR of [background_box_size.py](background_box_size.py)) of the place of a catalogued known body is that body's and is left out of
  the forward maximum.
- Reported before and after the cut: R, the largest reversed peak; F, the largest forward peak away from the bodies; the injections
  with snr above R. After the cut R and F are the largest peaks with omega at most 1.048, and an injection counts when its omega is at
  most 1.048 and its snr exceeds the R after the cut. The largest peak a core does not list lies under its smallest listed one; when
  that bound, over the cores, exceeds R or F after the cut, the value is reported as a lower bound.
- Added line, effectiveness: F after the cut is at most R after the cut (0.5). The line is evaluable only when F exceeds R before
  the cut and is recorded as not evaluable otherwise. Counts against the cut: F after the cut above R after the cut by more than 0.3.
- Added line, depth: the injections counted after the cut number at least 97 percent of those counted before it (0.6). Counts against
  the cut: under 95 percent. On CCD 3 the cut leaves R and removes 3 of 188.
- Second statistic, fixed here from CCD 3 after its data: rho outside 0.765 to 1.121, the central 95 percent of rho over the 188
  injections recovered on CCD 3. Predicted on CCD 4: no known body of snr 5 or more outside (0.7); at least 20 percent of the listed
  reversed peaks outside (0.6); at most 12 percent of the injections above R outside (0.6). Counts against it: a body outside; under
  15 percent of the reversed peaks outside.
- Shell line: at least 40 percent of the listed reversed peaks have a best track at 77.8 au or beyond (0.7), against 4.1 percent of
  the trial tracks (record 15). Counts against a shell excess that belongs to the search and not to CCD 3: under 15 percent.

## 13. Masks within reach of the filter and the box, in weight and in score (2026-12-26T13:32:17Z)

Reason: record 11 tested the 7 by 7 box of the stacked pixel alone. The matched filter spans 11 by 11 pixels, so a residual within
8 pixels of a masked pixel can carry a box whose count is short, and the robust score sums u, which scales as the root of w, so a
share of the weight understates a share of the score. Run: V4b7 and the 36 targets of record 11; per target along its track, the
share of the weight sum W and of the score sum U from bins with a masked pixel or the cube border within 8 pixels of the stacked
pixel, and the count of bins that carry weight.

- Controls that can fail: W and the share from the 7 by 7 box equal record 11's at all 36 targets; robust recomputed from U and W
  equals the 7 by 7 table within 1e-4.
- Predicted: at (1844, 805) the share of U lies between 5 and 40 percent (0.6); at (105, 271) and (154, 137) it is under 10 percent
  (0.8).
- Counts against "masks do not make the peak": a share of U above 50 percent at that peak.

## 14. The lower-middle box median at the reversed maximum (2026-12-26T13:35:03Z)

Derivation: torch.nanmedian returns the lower of the two middle values of an even count, a positive offset of the residual of about
sqrt(2 pi) sigma / (2 n): 0.026 sigma at 48 pixels and 0.052 sigma at 24. Record 13 shows the reversed peak that sets the threshold
beside masked pixels and the cube border, where boxes are short. Run: reverse mode of cores (0, 1) and (0, 0) and forward mode of
core (0, 1); V4, V4b7 and V4b5, each with the engine's box median and with the same box taking the mean of the two middle values;
every target of record 9 in those groups at its 7 by 7 place and track, each background with its own empirical null from the
retained null seed.

- Controls that can fail: with the engine's median, robust under V4b7 equals the 7 by 7 table within 1e-4; at (105, 271), whose
  boxes all hold 49 pixels, robust under V4b7 differs between the two medians by under 0.01.
- Predicted: at (62, 345) the mean of the two middle values lowers robust by 0.05 to 0.4 under V4b7 (0.6), by 0.1 to 0.8 under V4b5
  (0.6) and by under 0.1 under V4 (0.7).
- Counts against the offset mattering: a change of snr at (62, 345) under 0.03 in absolute value at 7 by 7 and at 5 by 5.
- What a positive result changes: the threshold at 7 by 7 falls to at most the larger of the corrected value and 7.037, the next
  reversed peak. The 5 by 5 value is read on the 7 by 7 track, so it bounds and does not replace the 5 by 5 threshold.

## 15. The trial share of the far shell, and the mask of the residual (2026-12-26T13:41:30Z)

Reason: 123 of the 192 listed reversed peaks have a best track at 77.8 au or beyond; the baseline that decides whether that is an
excess is the share of trial tracks at those distances, which no retained table held. And record 13 took the mask from the raw
cube, while the temporal clean can drop further pixels. Run: V4b7, reverse mode of core (0, 1) and forward mode of cores (7, 3) and
(0, 1): the trial tracks by distance, and the shares of record 13 at (62, 345), (1844, 805) and (105, 271) with the non-finite
pixels of the stage 3 residual as the mask.

- Control that can fail: with the raw mask the shares of U equal record 13's.
- Predicted: the distances from 77.8 au hold under 15 percent of the trial tracks of each core (0.7). The share of U at (1844, 805)
  with the residual's mask stays under 50 percent (0.7).
- Counts against the shell excess: those distances holding half or more of the trial tracks. Counts against record 11's sentence
  for (1844, 805): a share of U above 50 percent.
- As first written the second read took pixels of zero weight as the mask. That is not evaluable: the weight is that of the filter
  output, positive at a masked pixel with live neighbors and zero in every bin without support. The read was rerun with the
  residual's mask under the same prediction and count-against line.

### Second amendment to record 12 (committed before its run, after record 16 and the second review; 2026-12-26T14:11:55Z)

Nothing of CCD 4 at 7 by 7 has been read. Record 16 measures a null spread that differs by distance shell, so F against R over all
shells compares scores on different scales. The lines above stand and are read as written; these are added.

- By shell: R_s and F_s, the largest reversed peak and the largest forward peak away from the bodies whose best track lies in shell s
  (the edges of shell_edges in [blind_search_ccd.py](../blind_search_ccd.py)), before and after the cut, beside R and F. Added line:
  after the cut F_s is at most R_s plus 0.3 in at least three of the four shells (0.5). Counts against the cut: F_s above R_s plus
  0.3 after the cut in two or more shells.
- The cut against the shell: on CCD 3 it lies above 47 of the 123 listed reversed peaks at 77.8 au or beyond and 16 of the 69
  nearer ones, a count made after the data. Predicted on CCD 4: at least 10 percent of the listed reversed peaks of shells 1 to 3
  lie above the cut (0.6). Counts against a cut that acts apart from the shell: under 5 percent of them, which leaves the cut as
  the far shell under another name.
- The ratio rule: a target without positive flux at both box sizes has no rho and counts as outside the band. The probe applies the
  rule since the second review; on CCD 3 it moves one forward peak outside and changes no count of reversed peaks, bodies or
  injections.
- The definition of omega (added 2026-12-26T14:27:13Z, after the hosted review and before the run): omega is the statistic of
  [fixed_track_reads.py](fixed_track_reads.py), W7 / W15 at the place and track over the ratio of the core's two typical weights,
  each the median over the core of the weight sum for the same track. Record 12 words it as the median of the pixelwise ratio, a
  different quantity; the 7 of 254 injections and the cut of 1.048 were computed with the ratio of medians, and the run on CCD 4
  uses it.
- What the amendment leaves open: every snr still comes from the search's single null. A reading by shell compares peaks on one
  scale within a shell and does not correct the scale between shells.

### Third amendment to record 12 (committed before its run; 2026-12-26T14:37:22Z)

Nothing of CCD 4 at 7 by 7 has been read. On CCD 3 the lists of three peaks a core leave the readings by shell open: the largest
reversed peak of shell 2 (6.7725, [thresholds-b7.tsv](tables/thresholds-b7.tsv)) is in no list, and within the cut the largest listed
peak of shells 1 and 2 lies under the bound on the unlisted peaks in both passes (6.332 and 6.498 under 6.784 reversed, 6.042 and 6.373
under 6.541 forward; computed from [fixed-tracks.tsv](tables/fixed-tracks.tsv) after the second amendment). The by-shell line of the
second amendment would end "not evaluable" on CCD 4 for the same reason. This amendment widens the targets of the fixed-track read
and changes no line and no threshold.

- Targets: every snr peak of the forward and of the reversed core tables with snr of 5.5 or more; the peak of each injection as in
  record 9; and, for each catalogued known body, every forward peak within 4 pixels of its place, whatever its snr. On CCD 3 at 7 by 7
  the core tables hold 1,117 reversed and 1,004 forward peaks of 5.5 or more.
- Control that can fail: the core table of every core and pass lists a peak under 5.5, so that no peak of 5.5 or more is unread. On
  CCD 3 every table of 200 peaks reaches under 4.97.
- Reading: R, F, R_s and F_s, before and after the cut, are taken over all targets. A value of 5.5 or more is exact, and the bound on
  unlisted peaks of the first amendment falls away; a value that would lie under 5.5 is reported as "under 5.5" and a line that needs
  it as not evaluable. Every forward peak within 4 pixels of a known body's place is that body's and is left out of F and F_s.
- The lines that count peaks (record 12: the reversed peaks above the cut; the amendments: the reversed peaks outside the band, in
  the far shell, and of shells 1 to 3 above the cut) are read on the three largest peaks of each core and pass, as on CCD 3. The
  same counts over all targets are reported beside them without a line.
- What the wider read cannot fix: omega and rho of a peak under 5.5, and the snr scale between shells, which stays the search's own.

Readings fixed before the run (2026-12-26T14:58:16Z), where the records leave a choice open. Nothing of CCD 4 at 7 by 7 has been read.

- A known body with several forward peaks within 4 pixels is read at the largest of them. The lines on bodies count bodies; its
  further peaks are the body's, stay out of F and F_s, and carry no line.
- The known bodies are those of the admit table of the run. The census behind that table can lack a body (record 6: 2018 PO175
  on CCD 3), so before the fixed-track read every forward peak whose snr reaches the reversed maximum of the search gets the catalog
  check of record 6: JPL sb_ident, geocentric, 2019-12-11 12:00 UT, asteroids, V to 24, half-width 0.05 degree, at the sky place of
  the peak. A body it returns within 60 arcsec, moving slower than 12 arcsec per hour, is a known body at that peak. The check
  precedes every read of omega and rho. Control that can fail: for each body of the admit table with a forward peak of snr 5 or
  more, the check at that peak returns the body within 60 arcsec.
- An injection is read at its nearest snr peak within 4 pixels, the larger at equal distance (record 9).
- The search runs through the tracked commands: `background_box_size.py faint search3` with `--ccd 4 --variant V4b7` for the
  forward, reverse and grid7 passes, `admit3` on its output, then `fixed_track_stack.py` and `fixed_track_reads.py record12`.
  No new seed is drawn: the null of CCD 4 keeps the engine's retained seed.

Revised before the run (2026-12-26T15:06:28Z). Nothing of CCD 4 at 7 by 7 has been read, and its search has not started.

- The catalog check above reaches too few peaks: a body that the census lacks can set F after the cut, or an F_s, while it lies
  under the overall reversed maximum (on CCD 3 the reversed maximum of shell 2 is 6.7725 against 7.0925 overall). Its trigger is
  replaced. Every forward peak that sets F or an F_s, before or after the cut, gets the check, whether its line holds or fails with
  it. A peak the check gives to a body becomes that body's, the maxima are taken again, and the peaks that then set them are
  checked, until each peak that sets a maximum has been checked and belongs to no body. The check therefore follows the read of
  omega, on which the maxima after the cut depend; it reads no omega and no rho itself and is applied alike to every peak that
  sets a maximum. Its control stays as stated.
- A line on bodies is not evaluable when no known body has a forward peak of snr 5 or more.
- The three largest snr peaks of each core and pass are targets whatever their snr, so that the lines that count peaks are read on
  192 peaks a pass, as on CCD 3. A maximum under 5.5 is still reported as "under 5.5".
- A target whose place its stack does not cover, under either box, stops the reduction until the cause is read.

Fixed before the search of CCD 4 starts (2026-12-26T15:26:03Z).

- The lines on bodies are carried by the bodies to which the admit table of the run gives a forward peak (record 9; the admit
  table takes the largest listed forward peak within 2 pixels of the census place), each read at its largest forward peak within
  4 pixels, and by the bodies the catalog check names. A forward peak within 4 pixels of the census place of a body without an
  admit peak stays out of F and F_s and carries no line: a chance peak near the place of a body too faint to detect would
  otherwise decide a line on bodies. On CCD 3 the lines stay as read; there (2015 AB309), without an admit peak, has one forward
  peak within 4 pixels (snr 4.87, 3.8 pixels off).

## 16. The null spread by distance shell (2026-12-26T13:51:42Z)

Reason: record 15 shows the distances from 77.8 au holding 4.1 percent of the trial tracks and 64 percent of the listed reversed
peaks. hypothesis: a slow track stacks residual structure that is fixed on the detector, so its robust score spreads wider than a
null drawn uniformly over the trial tracks measures. Run: reverse mode, V4 and V4b7, cores (0, 1), (7, 3), (3, 3) and (5, 6), named
before any read; empirical_null of the engine, unchanged, given the 24 tracks at evenly spaced places of each shell's trial list (all
24 are taken, so its seeded draw has no effect and no new seed is used), and given the whole trial list with the retained null seed.
Read: the median over the core of the null spread, per shell, over that of the search's own null.

- Controls that can fail: the median of the search's own null reproduces ring-median-windows.tsv for core (3, 3) under both boxes
  within 1e-3; the four shells partition the 15,946 trial tracks with 652 in the fourth.
- Predicted: under V4b7 the fourth shell's spread exceeds the search's by at least 5 percent in at least three of the four cores
  (0.6); the first shell's lies within 3 percent of the search's in at least three of four (0.6); the ratio rises from shell 1 to
  shell 4 in at least three of four (0.7).
- Counts against the hypothesis: the fourth shell's spread within 3 percent of the first shell's in all four cores under V4b7. Then
  the excess of far peaks is not a wider null and needs another cause.
- What a held prediction changes: the snr of a far peak is overstated by that ratio in both passes; the comparison of forward peaks
  with a threshold is then fair only within a shell, and the engine needs a null by shell, a change for a record of its own.

## 17. Boxes of 15, 9 and 7 pixels on a second CCD (2026-12-26T17:27:30Z)

Reason: record 5 compared the sizes on CCD 3 alone, and record 2 found that 11 by 11 raises the threshold of CCD 4 by 3.0 percent
against 0.3 percent on CCD 3. Input: CCD 4 of sector 19, camera 1: search3 forward, reverse and faint grid7 on its 64 cores under V4,
V4b9 and V4b7 through [background_box_size.py](background_box_size.py) faint, then admit3 of each, the commands of record 5 under the
named variants. The 7 by 7 search is the one of record 12, and the lines of record 12 are read by record 12 alone. Baseline: 15 by 15
on the same CCD. State at this time: the 7 by 7 search is on its first core and none of its output has been read; the 9 by 9 and
15 by 15 searches have not started.

Control that can fail: the reversed maximum at 15 by 15 reproduces the 7.268 of record 2 to 0.001. A difference stops the comparison
until its cause is read.

- Predicted: (a) recovered at 15: 150 of 256 (115 to 185) (0.7). (b) R at 9 and at 7 within -1 to +6 percent of R at 15 (0.7).
  (c) Mean paired change of the grid peak score against 15: +6.1 percent at 9 and +8.2 at 7, each within 2.5 points (0.75).
  (d) Recovered against 15 at each size's own threshold: +9 at 9 (0 to +20) and +14 at 7 (+2 to +28), under the +17 and +29 of
  CCD 3, since the threshold of this CCD rises with a smaller box (0.6). (e) At the reference threshold scaled by either null scale
  of recovery.tsv, 9 and 7 each recover 4 to 16 more than 15 (0.6). (f) At 9 by 9 no forward peak above its R stands at a place
  without a forward peak above the 15 by 15 threshold within 4 pixels, known bodies and catalogued bodies aside (0.75); at 7 by 7 at
  least one does (0.6).
- Counts against a smaller box on this CCD, the lines of record 5: the control failing; the best size recovering under 16 more than
  15; R rising by more than the grid scores at a size; a new forward peak above R at 9 or 7 that no catalog names.
- Reading rule fixed here: the rule of record 5 for this CCD alone, and for the two CCDs together the size with the largest sum of
  recovered counts at its own thresholds, a larger box within 11 of it preferred (8 times the square root of 2). The search default
  stays at 15 by 15 whatever the reading; the choice of a default is made with both CCDs' counts in hand.
- Exploratory, with no line here: any fixed-track read between 9 and 15, the weight-ratio cut at 9 by 9 (its point 1.048 and its
  bands were fit at 7), and any reading by distance shell.
- What the run cannot show: the sizes on another camera or sector; both CCDs belong to camera 1 of sector 19.

## 18. Robust under both box sizes (2026-12-26T17:44:08Z)

Reason, exploratory and after the data of CCD 3: on the retained fixed-track table, [fixed_track_reads.py](fixed_track_reads.py)
twosize reads a reversed maximum of 9.733 for robust at 7 by 7 with 154 of 254 injections above it; for the smaller of robust at 15 by
15 and at 7 by 7 on the same track, 9.143 with 176; for their geometric mean, 9.289 with 180. The largest reversed values of one size
are not the largest of the other, while an injection keeps its value under both. The forward peaks above the reversed maximum, known
bodies aside, rise from 3 of 189 to 4 and 5. Input: the fixed-track table of CCD 4 from the reads of record 12 (its targets: every
7 by 7 snr peak of 5.5 or more and the three largest of each core and pass). Baseline: robust at 7 by 7 on the same table. State at
this time: the 7 by 7 search of CCD 4 is on its second row of cores; no target list, read or table of CCD 4 exists.

Control that can fail: twosize on the retained table of CCD 3 returns the four rows above (a test holds them).

- Predicted on CCD 4: (a) the reversed maximum of the smaller of both lies 0.2 to 0.9 under that of robust at 7 by 7 (0.65). (b) The
  injections above the reversed maximum number 8 to 40 more under the smaller of both, and 10 to 45 more under the geometric mean, than
  under robust at 7 by 7 (0.6 each). (c) The forward peaks above the reversed maximum, bodies aside, number at most 2 more under each
  two-size statistic than under robust at 7 by 7 (0.5).
- Counts against a two-size statistic: its count of injections is not above that of robust at 7 by 7; or more than 3 further forward
  peaks stand above its reversed maximum that no catalog names.
- What the read cannot show: a search. The targets are chosen by snr at 7 by 7; robust lacks the null of the track that snr divides
  by; the 15 by 15 value is read on the track of the 7 by 7 peak; and a reversed track with a large value under both sizes and an snr
  under 5.5 at 7 by 7 is absent from the table, which can only raise the true reversed maximum. A search statistic of two sizes needs
  its own null and its own run, a later record if this one holds.

## 19. The threshold as the median of an extreme-value law (2026-12-26T22:12:04Z)

Reason: computed after the runs of records 5 and 12, on tables already read. The largest reversed peak of each of the 64 cores at
7 by 7 has the same median on CCD 3 and on CCD 4 (6.338 and 6.379), while the largest of the 64 is 7.093 and 7.699. A Gumbel law
fits the 64 core maxima at every size read (Kolmogorov-Smirnov p 0.29 to 0.99; scale 0.24 to 0.29), and the largest of 64 draws of
such a law has a standard deviation of 0.31 to 0.37. R, the largest reversed peak and the threshold of records 2, 5 and 17, is
therefore one draw of a quantity whose spread moves the count of recovered faint injections by 15 to 20 of 256. On CCD 3 R lies 1.11
standard deviations under the mean of that law at 7 by 7 and 1.49 above it at 5 by 5. With T, the median of the law of the
largest, in place of R the injections recovered on CCD 3 read 158, 163, 173, 170 and 165 at 15, 11, 9, 7 and 5 pixels, against 159,
169, 177, 188 and 134 at R; on CCD 4 at 7 by 7 they read 82 against 67. That reading chose its statistic after the data.

Input: the searches of CCD 4 at 9 by 9 and at 15 by 15 of record 17. Their output has not been read; the 7 by 7 output has.
Method, fixed here: location and scale of a Gumbel law by maximum likelihood on the 64 largest reversed peaks of the cores (the
value column of reverse-core-maxima); L, the location of the largest of 64, is the location plus the scale times ln 64; T is L
minus the scale times ln ln 2; the mean of the largest is L plus 0.5772 times the scale and its standard deviation the scale times
pi over the square root of 6. An injection counts as recovered at T when its peak score exceeds T.

- Control that can fail: on the retained tables of CCD 3 the fit returns T of 7.174, 7.273, 7.238, 7.419 and 7.518 at 15, 11, 9, 7
  and 5 pixels to 0.002, and on CCD 4 at 7 by 7 a T of 7.447 with a scale of 0.259.
- Predicted on CCD 4 at 9 by 9 and at 15 by 15: (a) R lies within 1.5 standard deviations of the mean of the law of the largest at
  both sizes (0.75); (b) the scale lies in 0.22 to 0.30 at both (0.7); (c) T at 15 lies 0.12 to 0.38 under the T at 7 of 7.447, and
  T at 9 lies 0.08 to 0.30 under it (0.6 each; on CCD 3 the differences are 0.245 and 0.181); (d) recovered at T: 68 to 102 at 9
  and 55 to 88 at 15, with 9 above 15 (0.65).
- Counts against the extreme-value reading: an R further than 2.5 standard deviations from the mean of the law at either size, or
  a scale outside 0.18 to 0.35.
- Reading: the rule of record 17 for the sizes is read a second time with T in place of R and reported beside the reading at R.
  The lines of record 17 are read as written, at R.
- What the record cannot show: the law beyond the largest of 64, which no reversed pass samples; and that one law holds for
  every core, since the fit pools the corner cores of record 7 with the rest. The level of a forward peak follows from the law only
  as far as that extrapolation holds: at the median threshold a CCD without a source shows a forward peak above T half the time.

Amendment (2026-12-26T22:20:52Z, the time of the commit that added it), before the 9 by 9 or 15 by 15 output of CCD 4 is fetched. (1) The 15 by 15 size is not blind on CCD 4: the
control of record 17 names its largest reversed peak, 7.268, from an earlier search of that CCD, and record 12 read forced scores
at 15 by 15 there. Line (a) at 15 by 15 is therefore near certain, and 9 by 9 is the one size at which every line is a test. (2)
The spread of the largest of 64 moves the recovered count on the tables read by 13 to 21 of 256 for one standard deviation, where
the reason above says 15 to 20. (3) The Kolmogorov-Smirnov probabilities compare the 64 maxima with a law fitted to the same 64
values, so they overstate the fit; they show no gross departure and carry no more. (4) The counts at R in the reason above (159,
169, 177, 188, 134) are the recovery flags of admit3; the law table counts printed scores, which leaves a score within the
rounding window of R undecided, and reads 176 at 9 by 9 on CCD 3. (5) The fit of the reason above ran through a library routine;
the tracked command (law) reproduces its thresholds on CCD 3, and its control on CCD 4 at 7 by 7 (T 7.447, scale 0.259) runs on
the retained 7 by 7 tables before the other sizes arrive.

Correction (2026-12-26T22:46:41Z) to item (4) of the amendment: the 177 of the reason came from comparing printed scores with the printed R without
the rounding window. The recovery flags of admit3 read 176 at 9 by 9 on CCD 3 (recovery.tsv), as the law table does; the other four
counts agree under both readings. No line of the record depends on the count.

## 20. The size rule, and boxes of 13 to 21 pixels on sixteen cores (2026-12-27T02:51:35Z)

Reason: five readers attacked records 17 and 19 ([review record](../../../archive/reviews/background-box-rule/reconciliation.md)).
Three statements stand. R and T both rest on the tail of 64 core maxima, which a reversed pass samples once, so neither orders the
sizes at the operating threshold. The reading that 9 by 9 leads 7 by 7 rested on T alone. A third CCD of the same camera adds one
more draw of R and no new point-spread function or background. What the retained tables do carry is a difference inside each core.

Seen beforehand: every retained table of CCDs 3 and 4 at 15, 11, 9, 7 and 5 pixels, and paired-core.tsv and rule-calibration.tsv
of both, which the commands of this record write. The rule below was chosen on those tables and tests nothing on them; it is fixed
here for a CCD read afterwards.

Statistic. For a size b and a core, d is the mean over the core's faint grid7 injections of ln(score at b / score at 15) less
ln(M at b / M at 15), with M the largest reversed snr peak of the core. An injection counts where both sizes print a positive score.
The net gain g of the size is the mean of d over the cores and its error the standard error of that mean. Both terms of d read the
same pixels, so no law of the null enters. The core of a pixel is ((column - 45) // 256, (row - 1) // 256), the engine's label.

Rule, for a CCD with the faint grid7 pass and the reversed pass on 64 cores at 15 and at every size of the family (5, 7, 9, 11):

1. A size passes when g over its error is 2.30 or more (Student's one-sided 0.0125 at 62 degrees of freedom is 2.297: 0.05 over four
   sizes).
2. The rule takes the passing size of largest g, then moves to each larger passing size that it does not lead by 2.0 errors of the
   gain of the smaller over the larger, computed the same way. A larger box distorts the flux of a source less, so a tie goes to it.
3. With no passing size, 15 by 15 stays.
4. The rule proposes a size where every CCD read after this record takes the same one and one of them lies on another camera or in
   another sector. A change of the search default is a separate decision.

Calibration on the retained tables ([rule-calibration.tsv](tables/rule-calibration.tsv) and its CCD 4 twin; 2,000 resamplings of
the cores, seed from the draw below at index 0). With the gain of every pair of sizes set to 0 the rule keeps 15 by 15 in 0.963 of
the resamplings of CCD 3 (four sizes) and 0.982 of CCD 4 (two sizes). With 7 by 7 raised over every other size by 0.02 it takes 7
in 0.677 and 0.525; raised by 0.04, in 1.000 and 0.989. On the gains as measured it takes 7 in 0.651 and 0.886, 9 in 0.327 and
0.076, 11 in 0.021, and 5 in 0.0015.

What the rule leaves open: the operating threshold. g compares a size with 15 by 15 at the typical core maximum; a size that
fattens the tail beyond it passes. 5 by 5 passes line 1 on CCD 3 (g +0.035, t 4.3) while it recovers 25 fewer injections at its own
R than 15 by 15, and line 2 alone removes it. No gate on a count at R is added: an exploratory resampling of the cores with
exchanged labels, not retained, puts one standard deviation of such a count difference at 13 to 37 injections. The Gumbel scale and
the counts at R and by shell threshold are reported beside every reading of the rule.

Predicted for the next CCD read whole: the rule takes 7 by 7 (0.6); g at 7 by 7 lies in 0.015 to 0.065 (0.75). Counts against the
gain: g at 7 by 7 under 0.015, or a rule that keeps 15 by 15.

Sizes 13, 17, 19 and 21, and the sizes CCD 4 lacks, on sixteen cores. Inputs: the retained stage 2 cubes of CCDs 3 and 4 of sector
19, camera 1. Cores: values 1 to 64 of [draw-2026-12-27T023728Z.json](../../anu_qrng/draw-2026-12-27T023728Z.json) belong to the
cores in the order (0,0), (0,1), ..., (7,7), and the sixteen cores of smallest value are taken: (0,2), (0,3), (0,4), (0,5), (0,7),
(1,4), (1,6), (2,0), (3,4), (4,4), (4,5), (5,1), (5,7), (6,4), (6,5), (7,6). Passes: reverse and faint grid7 under V4b13, V4b17,
V4b19 and V4b21 on CCD 3, and under V4b5, V4b11, V4b13 and V4b17 on CCD 4. Reference: the retained 15 by 15 tables on the same
cores. The engine's size list gains 17, 19 and 21 for this run.

- Controls that can fail: V4 on cores (0,2) and (0,3) of CCD 3, V4b7 on (0,2) of CCD 3 and V4 on (0,2) of CCD 4. Every core maximum
  and every printed injection score equals the retained table (pilot-controls.tsv); the retained tables came from another card.
- What sixteen cores can see: at the per-core spread of the retained 11 by 11 gain (0.037) the error is 0.009, and a one-sided test
  at 0.05 detects a gain of 0.023 with power 0.8; at the spread of the 7 by 7 gain (0.059), 0.037. The lines below are bounds.
- Predicted: (a) CCD 3, 13 by 13: g in -0.015 to +0.035 (0.8). (b) CCD 3, 17, 19 and 21: each g under +0.020 (0.75 for all three),
  and their mean at or under 0 (0.6). (c) CCD 4, 11 by 11: g in -0.010 to +0.040 (0.75); 13 by 13: g in -0.015 to +0.035 (0.75);
  17 by 17: g under +0.020 (0.8). (d) CCD 4, 5 by 5 over the retained 7 by 7 on the sixteen cores: under 2 errors above 0 (0.8).
- Counts against a gain that only rises as the box shrinks to 7: a size of 17 to 21 with g at or above +0.020 and t at or above 2.
  The family of the rule then gains the sizes above 15, and a pass over 64 cores at that size follows.
- What the run cannot show: a threshold, the tail, the admission of a known body, or a choice of size. Sixteen cores are one draw.

### Amendment to record 20: the family, and the known bodies (2026-12-27T03:20:16Z)

Written before any table of the sixteen-core run other than the two CCD 3 control rows was read, and before any CCD is read
after record 20. Reason: the review record rules 5 by 5 out as a default on tail grounds (its largest reversed value rises
most, and shell thresholds recover 162 of 256 against 187 at 15 by 15), yet the rule of record 20 held it in its family and
left its removal to line 2. The last reviewer also found that the line on known bodies of records 12 and 17 had dropped out.

- The family is 7, 9 and 11. 5 by 5 is scored and reported beside them and is never taken. The pass level stays at 2.30
  errors (one-sided 0.0125 a size, so at most 0.0375 over three sizes).
- 13 by 13 enters the family, and a pass over 64 cores at that size follows, where the sixteen-core run gives it a net gain of
  +0.020 or more at t of 2 or more on either CCD: the line that record 20 writes for 17 to 21.
- Line 4 gains a condition. The rule proposes a size only where, on each CCD read for it, every known body with a forward
  peak of snr 5 or more at 15 by 15 has a forward peak within 4 pixels of its place at that size (the admit tables of the
  two forward passes). The condition reads real bodies at their catalog places and does not rest on the reversed tail. A
  CCD without such a body leaves it not evaluable there, and the result says so.
- Calibration with the family of three ([rule-calibration.tsv](tables/rule-calibration.tsv), same seed and draws): with no
  gain the rule keeps 15 by 15 in 0.973 of the resamplings of CCD 3 and 0.982 of CCD 4; on the gains as measured it takes 7
  in 0.653 and 0.886, 9 in 0.327 and 0.076, and 11 in 0.021. The lines with 7 raised by 0.02 and 0.04 are unchanged.
- The prediction for the next CCD read whole stands as written.

### Note on the amendment: the radius of the known-body condition (2026-12-27T04:45:45Z)

Written after the sixteen-core run was scored and before any read of the condition. The amendment names two reads that
differ: a forward peak within 4 pixels, and the admit tables, whose known-body column takes a peak within 2.0 pixels
(near_in of the engine). The condition stands as written, at 4 pixels, the radius record 9 gives an injection, and is read
from the forward peak files of the two passes; a body the admit column lists passes it. No size has been proposed, so no
read so far rests on either radius.

## Record 21: the rule on sector 19, camera 3, CCD 2 (2026-12-27T04:55:18Z)

Written while the frames of the CCD download and before any of them is binned. The rule of record 20, as amended, was
chosen on CCDs 3 and 4 of camera 1; this CCD is of another camera of the same sector and no command of this study has
read it. The places of Rice and Laughlin 2020 that fall on it are another question and are not read under this record.

Inputs and commands:

- The 1,155 calibrated full-frame images of sector 19, camera 3, CCD 2 from MAST; the chain of the engine with
  `--camera 3 --ccd 2`: bin, tiles, cones (Gaia DR3), gresidual, mosaic; then the reversed pass and the faint grid7
  pass at 15, 7, 9 and 11 pixels over the 64 cores (factors FAINT, the empirical null of the engine with the seed
  CCD 4 uses). `subset` with the grid7 lattice as places writes the injection scores and the reversed core maxima into
  `tables-cam3-ccd2`; `paired`, `calibrate` and `missing` read them.
- 5 by 5 and 13 by 13 are not run: they stand outside the family.

Controls that can fail, read before the gain:

- Camera 1 is unchanged by the camera option: the reversed and grid7 passes of one core of CCD 4 at 15 by 15 under the
  engine of this run give the retained core maximum and the four retained injection scores to every printed digit.
- The star model covers the CCD: 225 of 225 tiles whole, no frame under the rank cutoff.
- The faint factors suit this camera: at 15 by 15 at least 192 of the 256 injections print a score (three in four; 249
  on CCD 3 and 227 on CCD 4). Under that the read is reported as not evaluable and the rule is neither passed nor
  failed here; the factors are not changed after the fact.

Predictions, with the probability given beforehand:

- (a) from record 20, unchanged: the rule takes 7 by 7 (0.6), and the net gain at 7 by 7 lies in +0.015 to +0.065
  (0.75). Counts against the gain: a value under +0.015, or a rule that keeps 15 by 15.
- (b) the order: the gains at 7, 9 and 11 are positive and fall with the size (0.5). A camera with a wider
  point-spread function would favor a larger box, so 9 over 7 here is the outcome that a real dependence on the
  camera would give, and it counts against the gain being one number for the instrument.
- (c) with the injections that lack a score put back at the floor (`missing`), 7 by 7 still passes: t_floor of 2.30
  or more (0.55).
- (d) the null by sign flips keeps 15 by 15 in 0.95 or more of its draws (0.9); under that the calibration of the
  rule does not carry to this CCD.

What follows:

- The rule proposes a size only where it takes here the size it takes on CCDs 3 and 4, which is 7 by 7, and the
  known-body condition of the amendment holds on each CCD read. That condition needs forward passes at 15 by 15 and
  at the size and a census of the catalogued bodies of this CCD, and is read in a second step after the lines above.
- A rule that takes 9 or 11 here, or keeps 15, leaves 15 by 15 and is reported with the line that failed.
- A proposal changes nothing by itself: the search default is the owner's decision.

Stop lines: the star-model stages past twelve hours on the card, or a camera 1 control that differs. What the run
cannot show: the operating threshold. The largest reversed value of the CCD at each size is reported beside the gain.

## Record 22: the known bodies of sector 19, camera 3, CCD 2 (2026-12-27T05:25:27Z)

Written while the star model of the CCD is being solved (5 of its 225 tiles exist), before its mosaic and before any
search pass on it. Record 21 leaves the known-body condition to a second step; this is that step, with the control of
the condition that the read of CCDs 3 and 4 showed it needs.

Inputs and commands:

- The census: `known_bodies_ccd.py 2 blind-s19-cam3-ccd2 --ffi FRAMES` (JPL sb_ident over boxes that cover the CCD,
  V to 24, bodies slower than 12 arcsec an hour; JPL Horizons positions seen from the spacecraft at the middle of
  the sector), at most 60 requests. The pixel of a body comes through the WCS of the reference frame, the WCS the
  cones of the star model use.
- The forward pass at 15, 7, 9 and 11 pixels over the 64 cores, and `admit3` at each size on the forward, reversed
  and grid7 passes; `bodies` then writes `known-body-condition.tsv` and `known-body-chance.tsv` into
  `tables-cam3-ccd2`. The radius of 4 pixels and the level of 5 are those of the amendment's note.

Controls that can fail:

- `admit3` at each size prints as R the largest reversed core maximum that `subset` wrote for that size.
- The lattice of 4,096 places is read in 2 to 5 percent at 15 by 15 (3.6 and 3.1 percent on CCDs 3 and 4). A share
  outside that says the peak lists of this camera differ in kind, and the condition is then reported with its share
  and not compared with camera 1.

Predictions, with the probability given beforehand:

- (a) The CCD lies far from the ecliptic, where few distant bodies are catalogued: at most two slow bodies fall on
  its science pixels (0.8), and none brighter than V 22.5 (0.75).
- (b) No body is read, so the condition is not evaluable on this CCD (0.75). A body read here with none expected
  brighter than V 22.5 is more likely a chance read than a detection: with n bodies on the science pixels the
  expected chance reads are 0.03 to 0.04 n.
- (c) A place of the lattice that is read keeps a peak at 7 by 7 in 55 to 75 percent, at 9 by 9 in 75 to 90 and at
  11 by 11 in 90 or more (0.7 for the three together). Counts against the chance table as a property of the
  search: a share at 7 by 7 outside 45 to 85 percent.

What follows:

- A CCD with no body read neither supports nor blocks a size: the proposal of the rule then rests on the bodies of
  CCDs 3 and 4, where 7 by 7 fails the condition by its letter. This record changes neither that letter nor that
  verdict.
- A body read here that loses its peak at the size the rule takes is reported with its distance, its forced score
  if one is computed, and the chance share beside it.
- The places of Rice and Laughlin 2020 on this CCD stay unread under this record.

Census note, 2026-12-27T06:52:38Z, written while the census runs and before any of its rows is read. The chip spans right
ascension 5.8 to 160.2 degrees and declination 75.5 to 88.75 degrees, with the celestial pole about 212 rows off its
edge, so its outline in right ascension and declination does not wrap. The census covers that outline with 18 boxes
in right ascension by 2 in declination. The identification service documents its half-width "along RA" in degrees
without saying whether it is an arc on the sky; the offset it returns for a half-width of 4.5 is 18 minutes of right
ascension, a difference of the coordinate, so the boxes tile the outline as the census assumes and the coverage of
record 22 stands unchanged. The census epoch (BTJD 1828.6360) lies 3.8 minutes from the midpoint of this CCD's 194
bins (1828.6334), under a tenth of a pixel for a body slower than 12 arcseconds an hour.

## Record 23: the injections under the end of a core's list (2026-12-27T12:24:59Z)

Written before any long list is computed. Seen: [paired-missing.tsv](tables/paired-missing.tsv) of the three CCDs,
with its counts of injections that one size or neither scores, and the gains under its two conventions.

The cut. A search lists the 200 largest local peaks of a core, and an injection whose peak lies under the end of
that list has no score. The net gain of record 20 leaves such an injection out, which selects on the score, and
`missing` puts it back under a convention that the tables cannot check. At 15 by 15 that is 7 of 256 injections on
CCD 3 and 29 on CCD 4 of camera 1, and none on camera 3 CCD 2, where the paired table already holds all 256.

Run. `forced_injection_scores.py wanted` names the cores of CCDs 3 and 4 that hold an injection without a score at
one size or more. `long` searches the grid7 pass of those cores again at every size of the CCD's tables (15, 11, 9,
7 and 5 on CCD 3; 15, 9 and 7 on CCD 4) with lists of 2,000 peaks a core, into its own output folder. `table`
writes `forced-injections.tsv`, and `paired` writes `paired-forced.tsv` and `missing-forced.tsv`: the tables of
record 20 with each such injection at its long-list score. The search takes no new random input.

Controls that can fail:

- Every injection of a core read that the retained table scores has the same score in the long list, to the
  rounding of the tables (0.00055). A difference means the search of today is not the retained one, and nothing
  below is read.
- Every score that fills a gap ranks beyond 200 in its core's long list.

Predictions:

- (a) (0.8) Nine in ten or more of the cells without a retained score have a local peak within 2 pixels in the long
  list. The rest have none among 2,000 peaks, and stay under the conventions of `missing`.
- (b) (0.8) With the gaps filled, the net gain of 7 by 7 over 15 by 15 lies between +0.036 and +0.048 on CCD 3
  (retained +0.0422) and between +0.028 and +0.044 on CCD 4 (retained +0.0356), with t of 2.30 or more on both.
- (c) (0.85) The rule takes 7 by 7 on both CCDs. Another size on either counts against the rule's verdict as a
  property of the injections and for an artifact of the list cut.
- (d) (0.6) Of the injections that 7 by 7 scores and 15 by 15 does not (4 on CCD 3, 11 on CCD 4), four in five or
  more have a long-list score at 15 by 15 under their score at 7 by 7.

The known bodies. A condition on forced scores cannot be tested on these CCDs:
[known-bodies.tsv](tables/known-bodies.tsv) holds the forced score of the 18 in-grid bodies of CCDs 3 and 4 at six
sizes and was read under record 4, and camera 3 CCD 2 holds no catalogued body. The condition is stated here for
the next CCD that holds bodies, with its values on the retained table as a description: a size meets it where every
catalogued body with a forced score of 5 or more at 15 by 15 keeps nine tenths of that score. On the retained table
the bodies with 5 or more at 15 by 15 are seven (2003 VS2, 2014 UT114, Chaos, 2010 WD81, 2007 XV50, 2003 UP292 and
1996 TQ66), and their smallest ratio is that of 2003 UP292: 1.04 at 11, 1.01 at 9, 0.99 at 7 and 0.84 at 5. By that
description 11, 9 and 7 meet the condition and 5 does not. The letter of the amendment to record 20, which reads
listed peaks, stays the rule in force; replacing it is a decision outside this record.

## Record 24: forced scores of the injections on their own tracks (2026-12-27T15:31:17Z)

Written before any forced score is read. Seen: the result of record 23, and a debugging run of the driver on two
cores of camera 3 CCD 2 at 15 by 15 that printed its time (14 s a core), its coverage flags and its two control
differences (-0.00001 and 0.00000); its forced scores were written to a scratch file and not opened.

The gap. Record 23 filled the injections without a score from lists of 2,000 peaks a core and found that a long
list bounds a score from above and that part of the cells without a score are misses of the match radius. The net
gain of record 20 therefore still rests on peak lists: a peak is a maximum over neighboring tracks and pixels, and
an injection enters only where a list reaches it.

Run. `forced_track_scores.py run` prepares every core of the grid7 pass as the search does, at 15, 9 and 7 pixels
on CCDs 3 and 4 of camera 1 and on camera 3 CCD 2, takes the search's empirical null, and reads the score at the
injected pixel on the injected track of each of the 256 injections. Each is also read on the same track at a pixel
64 or 96 px away, where no source lies. `table` writes `forced-tracks.tsv` and `forced-track-controls.tsv`, and
`gain` writes `forced-track-gain.tsv` and `forced-track-summary.tsv`. The sizes 11 and 5 of CCD 3 and 11 of camera
3 CCD 2 are not run. No new random input.

Statistic, fixed here. The net gain of a core between two sizes is the mean over its injections of
ln(snr_a / snr_b) less ln(R_a / R_b), with snr the forced score and R the largest reversed peak of the core at each
size, over the injections whose two forced scores are positive and average 3.0 or more. The floor reads the two
sizes alike. The table also gives a linear gain, the mean of snr_a / R_a - snr_b / R_b over every injection, as a
second reading that needs no floor.

Controls that can fail:

- K1. Where a core file of the retained or the long-list grid7 pass exists on the card's host (64 cores of camera 3
  CCD 2, 9 of CCD 3, 25 of CCD 4), the driver's read of that file's largest snr row at its pixel and trial track
  returns the printed value to 0.00055. A difference means the driver is not the search, and nothing below is read.
- K2. The displaced reads of each CCD and size have a mean snr within 0.20 of zero and a spread between 0.80 and
  1.30. Outside that, the score of a fixed track is not on the scale of the null, and the gains are not read.

Predictions:

- (a) (0.75) The net gain of 7 by 7 over 15 by 15 is positive with t of 2.30 or more on each of the three CCDs,
  between +0.015 and +0.075 (peak lists: +0.042, +0.036 and +0.030). A gain within two errors of zero on a CCD
  counts against the size effect as a property of sources and for a property of the maximum a peak takes.
- (b) (0.6) The gain of 7 by 7 over 9 by 9 is positive on two CCDs or more, with t of 2.0 or more on one or more.
- (c) (0.65) Among the cells with a retained score, the forced score is the smaller in more than half at each
  size on each CCD, and the median of retained less forced lies between 0 and +0.8.
- (d) (0.6) Among the cells without a retained score at the sizes read on CCDs 3 and 4, the median forced score is
  under 4.5, and two or more read 5.5 or more: the misses of the match radius.
- (e) (0.8) The linear gain of 7 by 7 over 15 by 15 has the sign of the net gain on each CCD.

Timing. One core and size takes 14 s on the RTX 4070 Ti, so a CCD takes about 45 minutes and the three about 2.3
hours; the run stops at 3 hours. The size rule's verdict and the search default do not depend on this record: it
reads whether the gain of record 20 survives without a peak list.

Correction, 2026-12-27T18:30:57Z, after the read and its review: every displaced read took an offset of 96 px along one axis.
Each 64 px offset of the driver's list leaves the window of the core or lies within 40 px of another injection of
the lattice, so the "64 or 96 px" above describes the list and not the reads.

## Record 25: recovery by flux and distance at one false-alarm threshold (2026-12-27T19:13:27Z)

Asked by five readers of the review of record 24: the net gain is a log ratio by core against each core's own
reversed maximum, and no share of sources found at the threshold a search would use. This record reads that share
from the retained tables of three CCDs, with no new run. Script: `completeness.py` (written after this record).

Inputs, all retained: for each of `tables` (camera 1 CCD 3), `tables-ccd4` and `tables-cam3-ccd2` and each of
15, 9 and 7 pixels, `injections-grid7-b*.tsv` (the printed peak of each of 256 injections, 16 at each of four flux
factors 0.55 to 0.85 of 0.91 e/s and four distances 33 to 80 au, at zero velocity), `reverse-core-maxima-b*.tsv`
(64 largest reversed peaks) and `forced-tracks.tsv` (the forced score of each injection on its own track).

Statistic. T of a CCD and size is the median of the largest of 64 draws of the Gumbel law fitted to its reversed
core maxima, as record 19 defines it: under that law one false peak above T is expected on half the CCDs, 0.69 a
CCD. An injection is found by the list where its printed peak exceeds T by more than 0.00055, and by the forced
read where its forced score exceeds T. The table gives both counts for each factor and distance (16 injections),
each factor (64), each distance (64) and the CCD (256). The flux limit of a CCD and size is the factor at which
the listed share over the four distances crosses one half, by a line between the two factors about it; without a
crossing it is "under 0.55" or "over 0.85".

In view when this was written: on CCD 3 the listed counts by factor at R (17, 34, 51 and 57 of 64 at 15 pixels; R
lies 0.007 under T there), the totals at T at three sizes on CCDs 3 and 4 (158, 173, 170 and 63, 87, 82), and the
net gain by factor on three CCDs. Not in view: a count by distance, a count by factor on CCD 4 or on camera 3
CCD 2, a forced count at T, and T of camera 3 CCD 2.

Controls that can fail:

- C1. T and the listed total at T reproduce `threshold-law.tsv` of CCD 3 and of CCD 4 at each size it holds (T to
  0.001, the count exactly). A difference means the script is not record 19's law, and nothing below is read.
- C2. Each factor and distance holds 16 injections at each size on each CCD, and `forced-tracks.tsv` holds one
  injected read for each.

Predictions:

- (a) (0.85) The listed share over the four distances does not fall from one factor to the next by more than 4 of
  64 at any size on any CCD. A fall counts against the grid as a ladder of flux.
- (b) (0.7) At 15 pixels the flux limit is 0.60 to 0.70 on CCD 3, over 0.80 or without a crossing on CCD 4, and on
  camera 3 CCD 2 between the limits of those two.
- (c) (0.6) Where 15 and 7 pixels both have a crossing, the limit at 7 pixels lies between 0.04 under and 0.01
  over that at 15. A fall of more than 0.05 on two CCDs makes the size effect a gain in completeness; a rise of
  more than 0.02 on two counts against any gain.
- (d) (0.6) At 15 pixels the listed share over the four factors is lower at 80 au than at 33 au on two CCDs or
  more, by 0.05 to 0.30: a slow track dwells on its pixels and has the wider null.
- (e) (0.7) The forced count of a CCD and size is 0.75 to 1.00 of its listed count: a listed peak is a maximum
  about the source and exceeds the forced read by a median of 0.16 to 0.28.
- (f) (0.55) The listed share at 7 pixels less that at 15 is larger over the two bright factors than over the two
  faint ones on two CCDs or more. The net gain by factor, in view, points that way on two CCDs.

The counts are binomial on 16 to 64 injections of one sector and one lattice of places; a difference of two
shares of 64 has an error near 0.08. The injections have zero velocity and a synthetic profile. The search default
does not depend on this record.
