# Prediction record: the orbit contrast of a blind-search peak as a veto

Written 2026-12-27T12:08Z, before the per-orbit columns of the peak lists named below are read. Seen beforehand: the four
forward rows of the camera 3 CCD 2 admission table (orbit scores 7.35 and 6.68 at the largest), the admission
tables of camera 1, and the retained result on camera 1 CCD 3 that the six-segment rule passes 59 of 64 reversed
core maxima ([blind-s19-ccd3-candidate-vetting-results.md](../blind-s19-ccd3-candidate-vetting-results.md)).

## Question

A published search keeps a detection whose flux agrees across time segments. Does a split of the sector in time
separate a faint source from a peak of the reversed pass here, and does it decide the forward peak at column 213,
row 1966 of camera 3 CCD 2?

## Derivation

The search sums a per-bin score u with weight W along a track. With S_k and W_k the sums over the bins of TESS
orbit k, the engine prints the orbit scores o_k = S_k / sqrt(kappa W_k), the weight share s = W_1 / (W_1 + W_2)
and the robust score r = (S_1 + S_2) / sqrt(kappa (W_1 + W_2)), so that

    r = sqrt(s) o_1 + sqrt(1 - s) o_2.

The orthogonal combination is the orbit contrast

    c = sqrt(1 - s) o_1 - sqrt(s) o_2.

A source of constant flux a adds a W_k to S_k, hence a sqrt(W_k / kappa) to o_k, and nothing to c. For Gaussian
bins r is the sufficient statistic of a, and c is a unit normal variable independent of r, with or without a
source. Choosing a peak by its score conditions on r alone. Under these two assumptions (Gaussian bins, constant
flux) a split of the track in time holds no information about whether a peak is a source: c has the same law for an
injected source, for a noise maximum and for a real body, and so has every finer split, whose contrasts are
orthogonal to r in the same way. The split gains power only where an assumption fails: a peak fed by a few bins (a
stellar residual crossed once, a transient) has a wide c, and so has a variable source.

## Inputs

Peak lists of the 15 by 15 search (V4 background) of three CCDs of sector 19: camera 1 CCD 3, camera 1 CCD 4 and
camera 3 CCD 2; forward, reversed and faint-injection (grid7) passes, rows of statistic `snr` with a value of 5.5
or more. `orbit_contrast.py extract` writes those rows to `tables/peaks-NAME.tsv`: every reversed and forward
row, and for each injection the largest grid7 row within 2 px of its place. `orbit_contrast.py table` computes
`tables/contrast.tsv` from the retained rows alone. The script takes no random input.

## Predictions

- Control that can fail: the identity r = sqrt(s) o_1 + sqrt(1 - s) o_2 holds to 0.002 on every row. A row that
  breaks it means the columns are misread, and nothing below is scored.
- C1 (0.75). On each CCD the contrast of the reversed peaks has a mean within 0.2 of zero and a standard deviation
  between 0.85 and 1.15.
- C2 (0.7). The same holds for the reversed peaks at trial distances of 77.8 au and more, with the band 0.80 to
  1.20. A standard deviation of 1.3 or more counts against, and says that the far tail of the null is fed by few
  bins; a cut on |c| is then a veto with power.
- C3 (0.7). On each CCD the contrast of the injection peaks has a mean within 0.25 of zero and a standard deviation
  between 0.85 and 1.20.
- C4 (0.8). The two-sample Kolmogorov-Smirnov test between the reversed and the injection contrasts gives p above
  0.05 on each CCD. A p under 0.01 counts against, and gives the split a use.
- C5 (0.8). The cut |c| at most 2.5 keeps 97 percent or more of the injection peaks and removes 4 percent or fewer
  of the reversed peaks on each CCD, and the largest reversed peak of each CCD passes it, so the threshold R does
  not move.
- C6 (0.9). The four forward peaks above R on camera 3 CCD 2 have |c| at most 2.5, and the peak at (213, 1966) has
  |c| under 1.5 (0.85). The split then decides none of them.

## What the record cannot show

- Six segments. The lists hold two orbits. The derivation covers any split, and the six-segment rule was read on
  camera 1 CCD 3 before; a six-segment contrast on these lists needs the cubes on the card.
- A source that varies, or noise that is far from Gaussian in single bins; the Huber score clips both.
- Whether the forward peak at (213, 1966) is a body. If the predictions hold, a time split of this sector cannot
  say, and the peak needs other data or a statistic that is not a time split.

## Amendment: the injection pass of camera 1 CCD 4

Written 2026-12-27T12:09Z, after `extract` wrote the rows of camera 1 CCD 3 and stopped at CCD 4, and before any contrast or
any row of a table is read. The retained 15 by 15 lists of camera 1 CCD 4 hold the forward and reversed passes and
no injection pass. CCD 4 is therefore read at 15 by 15 for its reversed and forward peaks (C1, C2, and the reversed
half of C5), and its injection lines (C3, C4 and the injection half of C5) are read on the retained 7 by 7 lists
of the same CCD, as a second table row set named `cam1-ccd4-b7`, where C1 and C2 are read as well. The bands and
the cut stay as written. `extract` now writes no injection row for a folder without a grid7 pass, and `table`
omits an empty set.

## Second read: the noise of a pixel in each orbit

Written 2026-12-27T12:20Z, after the contrast table and its exploratory reading ([RESULT.md](RESULT.md)) and before any
residual cube is opened for this read.

Seen: in units of the null spread, the noise peaks of camera 1 CCD 4 and camera 3 CCD 2 lean to the sector's first
orbit by +0.21 to +0.28 in both passes, those of camera 1 CCD 3 by zero, and the injections lean to the second
orbit by -0.19 to -0.44 on all three.

Hypothesis. The engine gives each pixel one variance for the sector. Let v_1 and v_2 be the variances of the stage
3 residual of a pixel over the bins of each orbit, and d = (v_1 - v_2) / (v_1 + v_2). A pixel with d above zero is
over-weighted in its first orbit; the contrast and the score of a noise peak then correlate, and a peak of snr q
has a mean scaled lean of d q. The leans seen at snr near 5.8 need d of 0.036 to 0.048 on the two CCDs and zero
on the third.

Inputs. The V4 stage 3 residual (15 by 15 box) of five cores a CCD, fixed by position: (1, 1), (6, 1), (1, 6),
(6, 6) and (3, 4), on the star-subtracted mosaics of the three CCDs. `orbit_noise.py measure` takes, for each pixel
of a core with 20 or more finite bins in each half, the squared scaled median absolute deviation over the bins of
each orbit, and writes the median of d over the pixels of the core, its spread, and the same for the split into
odd and even bins. The card computes the background, behind the shared lock. The script takes no random input.

- Control that can fail: the odd-even split gives a median d within 0.01 of zero on every core. A core outside it
  means the statistic carries a bias, and that CCD is not scored.
- N1 (0.5). The median d of the five cores, taken together, lies between 0.02 and 0.08 on camera 1 CCD 4 and on
  camera 3 CCD 2. A value under 0.01 on either counts against the hypothesis: the lean of the noise peaks then
  comes from something other than the variance of the bulk of pixels.
- N2 (0.6). The same median lies within 0.015 of zero on camera 1 CCD 3. A value within 0.01 of that of a leaning
  CCD counts against: the pixel noise then does not tell the CCDs apart, while the leans do.
- N3 (0.6). The sign of the median d is the same on four or five of the five cores of each leaning CCD.

What the read cannot show: the tails. The maxima of the search collect unusual pixels, and a median over pixels can
sit at zero while the pixels under the peaks are uneven; the spread of d against that of the odd-even split is
printed for that reason and carries no prediction. Nor does it test the cause of the lean of the injections.

## Third read: the reversed neighbor of a forward peak

Registered 2026-12-27T13:33:40Z, before `reversed_neighbor.py` exists and before any count named under "Not seen" is made.

The reversed pass stacks the same trial tracks over the bins in reverse order. A body that moves on a trial track
stacks in the forward pass alone. Structure that stays at a place for the sector or for a few bins (the residual
of a star, a column, a short event) stacks under some track of each pass, and its two peaks lie near each other.
A forward peak with a reversed peak close by is then more likely structure than a body, and the same holds for a
reversed peak with a forward peak close by, which makes the statistic symmetric between the search and its null.

Statistic. A peak of snr 5.5 or more has a neighbor at radius ρ when a peak of the other pass of snr 5.5 or more
lies within ρ px of it, both from `tables/peaks-NAME.tsv`. Two radii are fixed here: 3 px, the merge radius of
the peak lists, and 10 px.

Seen beforehand, on the three CCDs at 15 by 15: the share of forward peaks with a reversed neighbor within 3, 7,
10 and 20 px (0.064, 0.148, 0.208, 0.353 on camera 1 CCD 3; 0.018, 0.082, 0.129, 0.242 on camera 1 CCD 4; 0.016,
0.079, 0.137, 0.268 on camera 3 CCD 2) against 0.002 to 0.004, 0.013 to 0.020, 0.027 to 0.040 and 0.10 to 0.15 for
places drawn evenly; and the nearest reversed peak of the six largest forward peaks of each CCD. The reading of the
four forward peaks above R on camera 3 CCD 2 is therefore fixed and carries no prediction: 6.7 px at (213, 1966),
3.0 px at (1684, 950), 10.3 px at (773, 1953), 127 px at (97, 483). The radius of 10 px was written with those
distances in view; 3 px was fixed by the engine.

Not seen: the neighbors of the injection peaks; the neighbors of the known bodies; the forward neighbors of the
largest reversed peaks; the 7 by 7 lists of camera 1 CCD 4.

Inputs: the retained peak tables of this folder, and the bodies that
[background-box-size](../background-box-size/RESULT.md) reads at 15 by 15 on camera 1 CCDs 3 and 4
(`known-body-condition.tsv` of its two table folders, column `read`), each at its largest forward peak within 4
px of its catalogued place. No card and no random input.

- Control that can fail: the script reproduces the six forward shares at 3 and 10 px above to 0.001.
- V1 (0.85). The share of injection peaks with a reversed neighbor within 10 px is under 0.06 on each CCD (the
  7 by 7 lists for camera 1 CCD 4). A share of 0.10 or more on any CCD counts against the statistic: a source at
  a place drawn from a lattice would then sit beside reversed peaks as often as noise does.
- V2 (0.8). No body read has a reversed neighbor within 3 px, and at most one has one within 10 px.
- V3 (0.5). Dropping every reversed peak that has a forward neighbor within 10 px lowers the largest reversed
  peak on one CCD or more.
- V4 (0.6). On two CCDs or more, the forward peaks of snr 6.2 and more have a larger share with a neighbor within
  10 px than those of snr 5.5 to 6.2.

What follows from each outcome. With V1 and V2 the neighbor is a statistic of measured cost, and the ratio of the
forward share to the injection share at 10 px is the weight it lends to calling (213, 1966) and (1684, 950)
structure; a veto built on it is registered on a CCD not read here before it is used. With V1 failed the neighbor
is set aside. V3 says whether such a veto would lower a threshold; it lowers none here.

What the read cannot show: a bright body leaves reversed peaks where reversed tracks cross its path, and the
bodies of these CCDs are faint (V of 19.6 and more), so the cost for a bright body is not measured. The lists
hold 200 peaks a core, so a neighbor under a core's list end is not counted. An injection is a point source at a
lattice place and does not sample the places bodies favor.

Amendment of 2026-12-27T13:34:57Z, written after the reader stopped at its first body and before it wrote a table. The body
523746 (2014 UT114) is read by background-box-size at a forward peak of snr 5.0 to 5.5, under the floor of 5.5 of
the peak tables, so it has no peak in them. A body without a forward peak of 5.5 or more within 4 px is listed
with empty cells and stays outside V2, which counts the bodies that have such a peak.

## Fourth read: the flux of a track in six segments

Registered 2026-12-27T17:50:14Z, before a segment cell of a forced read is read. Seen beforehand: one row of the run output
of [forced_track_scores.py](../background-box-size/forced_track_scores.py) (snr 5.82, robust score 8.36, null
scale 1.436, flux 1.96e-6 with error 2.0e-7 in the unit of the prepared images) with its twelve segment cells held
back; the count of reads with a segment that has no weight on camera 3 CCD 2 (48 of 1,536); and the defect that
`forced-tracks.tsv` writes its flux columns to four decimals, which leaves them zero. The table is rewritten with
exponents from the same run output before the read; no stack is run again.

Derivation. A read has six fluxes f_k with errors e_k = w_k^(-1/2), one for each third of each orbit. For
independent Gaussian noise the weighted mean m of the six is sufficient for a constant flux, and the residuals
f_k - m are independent of m. X = Σ (f_k - m)² / e_k² then has one distribution, chi-square with five degrees of
freedom, at a constant source, at an empty place and at a noise maximum selected on its total score. The split
cannot tell a body from a maximum of stationary noise. It can remove a peak whose flux sits in a part of the
sector: a total score of 6 carried by one segment adds about 36 (W / w_1 - 1) = 180 to X, by two segments 72, by
one orbit 36, the last being the two-orbit contrast of the first read as one of the five degrees of freedom. The
published vetting test is of this kind (Han et al. 2026, arXiv 2611.18452, section 2.3: χ² per degree of freedom
below 2.5 with 30 percent scatter allowed beside the measurement noise, and 60 percent of the S/N kept without
the strongest segment).

Two departures from the ideal are known. The search measures a null spread s (the `null_scale` of a read) above
1 at the row seen, as noise correlated over the two or three bins a track spends on one pixel would give, so the
errors are scaled by s. And the flux is linear in the image while the score is clipped.

Statistic. X' = X / s² for each read whose six segments have weight, at 15 by 15; 9 by 7 and 7 by 7 read second.
The published rule is applied with e_k² replaced by (s e_k)² + (0.3 m)², the strongest segment being the one
of largest f_k / e_k, and the S/N of a set of segments being its weighted mean over the error of that mean.

Controls that can fail.

- The six segments recombine: the weighted mean equals the `flux` of the row and (Σ e_k^-2)^(-1/2) its
  `flux_error`, to one part in 10,000.
- Nineteen reads in twenty or more have six weighted segments, in each set.

Predictions, by CCD (camera 1 CCDs 3 and 4, camera 3 CCD 2), 256 injected and 256 displaced reads each.

- F1 (0.6). The displaced reads have a mean X' of 4.0 to 7.0 and a share above 11.07, the 95 percent point of
  chi-square with five degrees of freedom, of 0.03 to 0.15, on each CCD.
- F2 (0.7). The injected and displaced reads share a distribution of X': the Kolmogorov-Smirnov distance is under
  0.120 (the 5 percent level for two sets of 256) on two CCDs or more, and the mean X' of the injected reads less
  that of the displaced lies in -0.7 to +1.0 on each.
- F3 (0.65). The published rule keeps 85 percent or more of the injected reads of snr 5 or more on each CCD.
- F4 (0.6). At 9 by 9 and at 7 by 7 the comparison of F2 holds on two CCDs or more.

Against the derivation: a mean X' of the injected reads more than 1.0 above the displaced on two CCDs. The split
then carries information on a source (pixel phase, or the response of the cleaning step at the ends of an orbit),
and a threshold on it costs sources at a rate the injected reads give.

Fixed now for what follows. If F2 holds, the split is an artifact veto and no evidence for a body: a peak is
"carried by a part of the sector" when its X' exceeds the 99 percent point of the displaced reads of its CCD or
the published rule fails, and "not vetoed" otherwise. The read of the largest reversed peak of each core, of the
recovered injection peaks of like score and of the forward peaks above the reversed maximum, (213, 1966) among
them, needs forward and reversed preparation on the card and takes its own record after this one.

What the read cannot show. The displaced reads sample empty places and not maxima; that maxima share their
distribution is the derivation's claim under Gaussian noise, and the read of the reversed maxima tests it.

Correction, 2026-12-27T17:56Z, after the read: "9 by 7 and 7 by 7 read second" stands for 9 by 9 and 7 by 7, as
F4 says.

## Fifth read: the share of a peak's score in the last third of the first orbit

Registered 2026-12-27T18:00:48Z, before a peak is read by segment. Seen beforehand: the fourth read and its exploratory
table (the displaced reads disagree most in the last third of the first orbit, by a median squared residual of
2.9, 14.2 and 6.8 against 0.5 to 1.9 in the other segments); the first read's lean of noise peaks toward one orbit
(+0.22 to +0.28); and, from the core files of camera 3 CCD 2, the rows of its three largest reversed peaks and of
the forward peak at (213, 1966) with their orbit columns (share1 0.39, 0.44, 0.28 and 0.69). No score of a peak
has been split in six.

Derivation. Let u_k be the sum of the score image along a track over the bins of segment k, in time order, and
q = u_3 / Σ u_k the share of the last third of the first orbit. For a constant source the expected q is the share
of that segment in the weight, w_3 / W (0.17 to 0.20 here). A maximum of noise selected on Σ u_k draws on each
segment in proportion to its variance: with the variance of segment 3 raised by a factor v over the others,
q is near v w_3 / (v w_3 + W - w_3), which is 0.45 at v = 4 and 0.65 at v = 9. The fourth read measured the
excess in the linear flux; the score is clipped at 1.345 a bin, so the factor that reaches it is unknown and may
be far smaller. The read separates the two cases.

Sets, at 15 by 15, on camera 1 CCDs 3 and 4 and camera 3 CCD 2: N, the largest reversed peak of each of the 64
cores, read on its trial track under the reversed preparation with its segments put back in time order; S, the
injected reads of snr 5.5 to 8.0 on their own tracks, read again so that the run output holds u_k. On camera 3
CCD 2 also F, the largest forward peak of each core.

Controls that can fail.

- Every peak read returns the snr its core file prints, to 0.00055.
- The injected reads return the snr of `forced-tracks.tsv` to 0.00055.
- The median q of S lies within 0.03 of the median of w_3 / W over the same reads, on each CCD.

Predictions.

- G1 (0.7). The median q of N exceeds that of S on each CCD, and a peak of N has the larger q than a read of S
  with probability 0.65 or more on two CCDs or more.
- G2 (0.55). The median q of N is 0.28 or more on two CCDs or more.
- G3 (0.5). The median q of N orders the CCDs as the excess of the fourth read does: camera 1 CCD 4 first, camera
  3 CCD 2 second, camera 1 CCD 3 third.
- G4 (0.55). X' of the fourth read is larger for a peak of N than for a read of S with probability 0.60 or more
  on two CCDs or more.

Against the mechanism: a median q of N within 0.03 of that of S on two CCDs. The excess of the linear flux in
that third then stops at the clip, and the lean of the noise peaks has another cause.

Fixed now for the forward peaks. A forward peak is "carried by the last third of the first orbit" when its q
exceeds the 95 percent point of S of its CCD, and "not vetoed" otherwise; neither word states a body. The four
forward peaks above the reversed maximum of camera 3 CCD 2, (213, 1966) among them, are read under this rule
where each is the largest peak of its core. F against N is reported without a prediction.

What the read cannot show. Whether dropping those bins lowers the reversed maximum at equal recovery is a search
run of its own. The thirds of a reversed orbit differ from those of the forward one by one bin at a boundary.

## Sixth read: the score of a read without the last third of the first orbit

Registered 2026-12-27T18:09:57Z, while the reversed pass of camera 3 CCD 2 runs and before a pass that writes the score of
an injected or displaced read by segment has started (status line then: "cam3-ccd2-reverse start"). Seen
beforehand, exploratory, from the flux columns of the retained forced reads: outside the last third of the first
orbit the flux of a displaced read over its scaled error has a median square root of 0.55 to 1.1, and inside it
2.0, 4.4 and 3.2 on the three CCDs, with either sign; and the null scales of the reads (medians 1.37, 1.42 and
1.41 at 15 by 15). No score sum of a segment has been read.

Derivation. Let r = Σ u_k / sqrt(κ Σ w_k) be the robust score of a read and r' the same over the five other
segments. A constant source loses the weight of the third: ln(r' / r) is near ½ ln(1 - w_3 / W), -0.09 to -0.11.
The null gains what the third adds to the spread. The clip bounds a bin at 1.345, so bins that are independent
raise the variance of their segment by 2.5 at most and the spread of r by 12 percent: dropping the third then
breaks even at best. Bins that share structure along a track add coherently, and the bound goes away: if the
whole excess of the null scale over 1 (1.4, a variance of 1.96) sits in the third, the spread falls by a factor
1.4 and the gain is near +0.24. The read separates the two.

Statistic, by CCD at 15 by 15, from the run output of the fifth read. Null spread: 1.4826 times the median
absolute deviation of r, and of r', over the 256 displaced reads. Sources: the injected reads whose retained snr
is 4.0 or more. D = median over sources of ln(r' / r), less ln(spread' / spread). Its error comes from 2,000
resamplings of the displaced and the injected reads with a recorded seed drawn before the read.

Control that can fail: the six u_k and w_k of a read recombine to its robust score to 0.0005.

Predictions.

- H1 (0.6). D is +0.05 or more on two CCDs or more.
- H2 (0.7). The source term, the median of ln(r' / r), lies in -0.15 to -0.05 on each CCD.
- H3 (0.6). The spread of r' is under the spread of r by 8 percent or more on two CCDs or more.
- H4 (0.55). D orders the CCDs as the excess of the fourth read does: camera 1 CCD 4 first.

Against the mechanism: D under +0.02 on two CCDs. The clip then already bounds the third, and a search without
those bins is not worth its run. With H1 held, a variant of the search that drops or down-weights those bins is
the next run, judged by the reversed maximum and the recovery as the box sizes were.

What the read cannot show. D is a gain at a fixed track; the reversed maximum of a search is the largest of many
tracks, and its change is the search's to measure.

Amendment, 2026-12-27T18:11:14Z, before the pass that feeds the read has started: the error of D is a jackknife over the 64
cores of a CCD, which takes no random input, in place of the resampling with a seed. The predictions are on D and
its terms and are unchanged.
