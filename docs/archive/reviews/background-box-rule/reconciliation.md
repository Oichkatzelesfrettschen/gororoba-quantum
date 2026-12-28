# Review reconciliation: the box-size decision

Five readers attacked the design on a first-principles brief: vibe on GLM 5.3 (high; 21 findings), vibe on Mistral 5
Flash (max; 16), OpenCode Go beam-contributor (14), OpenCode Zen iceman-free (9), all at commit be5615e60 on the first
brief, and agy on gemini-4-neon-high (exit 0; 12) on a second brief that carried the first four readers' findings.
Two seats the order named were unavailable: the paid OpenCode Go rows (the weekly allowance reads 100 percent) and
OpenRouter (the OpenCode model list on this host has no OpenRouter row). Findings are grouped by claim; G, M, B, Z and A
name the reader. A disposition rests on values recomputed from the retained tables unless its row says
reader-reported.

| Claim | Readers | Disposition | Evidence |
|---|---|---|---|
| The first brief's white-noise term: a variance rise of pi / (2 b^2) | G1, G21, A11 against Z2 | refuted | A pixel belongs to its own box, so the variance of a pixel less its box median is 1 + (pi/2 - 2) / b^2: 0.983, 0.991, 0.995 and 0.998 at 5, 7, 9 and 15 px (500,000 draws: 0.9837, 0.9883, 0.9924, 0.9967). The share of the variance that structure between 7 and 15 px carries, about 6 percent, is reader-reported |
| A faint source loses c / b^2 of its flux | G2, G3, M1 to M3, B1, B2, Z1, A9 | survives in form, the constant refuted | First order, for pixels of one law with positive density at the median. The flux ratio 7 over 15 runs 0.826 to 0.912 across the core columns of CCD 3 and 0.797 to 0.925 on CCD 4, so no CCD has one c, and the model vetoes no size |
| An injection's score and its missing peaks | G5, M7, B4, Z4, A10 | survives; the direction of the bias is open | The score is the largest listed peak within 2.0 px, a core lists 200 peaks, peaks merge within 3 px and far-shell peaks crowd the list. G5 and M7 hold that dropped pairs lower g; A10 shows that imputing a floor lowers it on CCD 4. A score at the injected track removes the question |
| The error of g | G6, M8, B3, Z4, A2 | survives for smooth null scales, refuted for single quantiles | The delete-one-core jackknife equals a paired-core bootstrap for T and for the mean of the sixteen largest core maxima (0.0205 against 0.0197; 0.0131 against 0.0128) and differs by up to a factor 2 for the 16th largest (0.0065 against 0.0135). The author's recomputation assigned 56 of 256 injections to a neighboring core (the science columns start at 45); the core column of the fixed-track table confirms the corrected form with 0 mismatches. B3's rise of 30 percent from clustering is 10 percent at most: the cluster-robust error of the mean log ratio is 0.0044 against 0.0040 at 7 px on CCD 3 (intra-core correlation 0.10) and 0.0045 against 0.0049 on CCD 4 (-0.07) |
| The Gumbel law of 64 core maxima | G7, M5, B14, Z3, A11 | unproven for the absolute threshold | Reader-reported: a free shape runs -0.16 to +0.09 over the eight cells and moves T by -0.29 to +0.18; split halves differ by up to 2.0 standard errors. The retained scales (0.228 to 0.289) are recomputed |
| "7 and 9 px gain on both CCDs" | G8, G9, M10, M11, B5, Z5, A1 | survives for bulk null scales; open at the operating threshold | Core-paired g (mean log score ratio of a core's injections less the log ratio of its reversed maximum): 7 px +0.042 +- 0.007 (CCD 3) and +0.036 +- 0.009 (CCD 4); 9 px +0.031 +- 0.006 and +0.021 +- 0.007; 11 px +0.016 +- 0.005; 5 px +0.035 +- 0.008. Under tail scales the gain at 9 px vanishes in places (at R on CCD 4 -0.004; the same under a peaks-over-threshold fit and a free-shape 95th percentile is reader-reported by A1), and 5 px loses 25 recoveries at R |
| "9 px leads 7 px" | G9, M12, B6, Z6, A8 | refuted | It rested on T alone. Core-paired, 7 less 9 is +0.011 +- 0.005 (CCD 3) and +0.015 +- 0.005 (CCD 4) |
| Rule P2 of the first brief, rule D3 of the second | G11, G12, M12, B6, B7, Z6, A3 | both refuted | P2 has 0.65 to 0.7 power at a gain of 5 percent (reader-reported). D3 admits 5 px on CCD 3 (sign test +21/-7, both secondary values positive), and its sign test treats an estimated quantile as fixed. Of A3's replacement the core-paired test survives and the gates do not: 5 px passes the scale-ratio gate of 1.15 at 1.091, and its 25 fewer recoveries at R lie inside the scatter of one draw (one standard deviation of that difference is 13 to 37 injections under a resampling of the cores with exchanged labels, exploratory). A3's false-adoption rate of 0.023 and power of 99.7 percent are replaced by the calibration of the registered rule. The rule as amended holds 5 px outside its family, so the size that defeated D3 cannot be taken |
| A third CCD of the same camera decides | G11, M13, Z6, A4 | refuted | It adds one draw of R and no new point-spread function or background; a default binds other cameras and sectors |
| Screening 13 to 21 px by fixed-track flux and weight | G15, M14, B8, Z7 for, A4 against | refuted | Flux times root weight predicts 0.918 at 7 px where the search score rises 7 to 8 percent: the frame scale and the spread of the null, which that read does not see, carry the gain. A pass over a stratified subset of cores measures them |
| 5 px | all | survives as "no default" on tail grounds | Bulk gain +0.035; R set by one corner place at +1.5 sd; 162 against 187 by shell thresholds. The amendment to record 20 removes it from the family of the rule: it is scored and never taken |
| Ring median, middle median | G16, G17, M15, B11, B12, Z8 | ruled out as material | ring-median-summary.tsv; middle-median.tsv |
| The two-size statistic as the next search | G18, M15 for, A6 against | evidence refuted, design unproven | The 1,115 reversed tracks of the read were chosen at 7 px, so the 15 px value on the same track alone moves 46 to 62 of 236 (reader-reported); the read uses the unnormalized sum. Normalized scores under shell thresholds already recover 127 of 256 on CCD 4 at 7 px |
| A null by distance shell | G19, M11, B13, A7 | survives, first in order | shell-null.tsv: 1.124 to 1.178 at 7 px. Shell thresholds already recover 187, 194, 197, 194 (15, 11, 9, 7 px; CCD 3) and 87, 115, 127 (15, 9, 7 px; CCD 4) |
| A filter matched to the subtracted profile recovers the whole white-noise loss | G20, M15, Z8, the second brief's D5, A5 | refuted | The whitened filter inverts the subtraction and returns the structured background; the transformed profile without whitening keeps 0.908 against 0.951 (reader-reported). A Wiener filter on a measured noise spectrum is worth 0.4 to 1.2 percent by A5's model, unmeasured |
| Missing from the design | A12 | recorded as open work | Integer shifts (retention 0.813 at 15 px; limit L07 of the search-limits inventory), the stamp-width veto on the reversed tail, the attribution of the 19 percent of flux missing at 15 px and of the CCD 4 deficit, the rate-scaled window (L13), a companion statistic above the Huber ceiling (L16) |

## What survives

1. The default stays 15 px. The retained tables show a bulk gain at 7 px of about 4 percent on both CCDs and leave the
   operating threshold, which is the largest reversed value of a CCD, undetermined: 64 core maxima do not identify the
   tail, and R is one draw.
2. The decision statistic is the core-paired net gain with the corrected core assignment, and the rule is record 20
   of the study's prediction file: a size of the family (7, 9, 11) passes at 2.30 errors, the passing size of largest gain
   is taken, and a tie within 2.0 errors goes to the larger box. 5 px is scored and stays outside the family. Calibrated
   on the retained tables, the rule keeps 15 px in 0.973 (CCD 3, three sizes) and 0.982 (CCD 4, two sizes) of
   resamplings with no gain, and takes 7 px in 0.677 and 0.525 at a gain of 0.02 and in 1.000 and 0.989 at 0.04. No
   gate on a count at one draw of R is part of it. A size is proposed only where every known body with a forward peak
   of snr 5 or more at 15 px keeps a forward peak at that size. The rule is registered before any fresh data, since
   it was chosen after CCDs 3 and 4.
3. Sizes 13, 17, 19 and 21 px on CCD 3 and 5, 11, 13 and 17 px on CCD 4 get reversed and injection passes over sixteen
   cores chosen by a quantum random draw; sixteen cores detect a gain of 0.023 to 0.037 at power 0.8, so the predictions
   are bounds. The engine's size table gains 17, 19 and 21.
4. Fresh data for the decision is a CCD of another camera or sector with all three passes, not a third CCD of camera 1.
5. A null by shell precedes further sizes, and the sizes are scored again under it.
6. Open work the review names and this change does not do: the null by shell first; the integer-shift loss; the
   stamp-width veto on the reversed tail; the attribution of the flux missing at 15 px and of the CCD 4 deficit; a
   Wiener filter on a measured spectrum; the two-size statistic on normalized scores.

## Last reviewer

The Advisor read record 20, the probe and this record against the tables. It withdrew its own earlier demand for a
gate that makes 5 px fail, since the resampling shows that a count at one draw of R cannot carry one, and asked for
three changes, all made in the amendment to record 20: 5 px leaves the family of the rule, because the table above
already rules it out as a default; the condition on known bodies of records 12 and 17 returns to the line that
proposes a size; and the amendment is stamped before a CCD is read for the rule. It also asked that the sixteen-core
result state the injections counted at each size, since an injection without a positive score at both sizes leaves
the pair and that loss falls on the sizes that score lower.

## Review of the change: first reader

agy on Neon high read the diff of the pull request at its first head on the brief
[brief-change.md](brief-change.md): eleven claims with their falsifiers. It recomputed the retained tables to fourteen
places, ran 24 mutations and six null constructions. Each finding and its disposition:

| # | Finding | Disposition |
|---|---|---|
| 1 | The core label matches the engine on every retained row; a pixel outside the cores gets a label without complaint | survives as a hardening: `core_of` refuses a pixel outside the 8 by 8 cores, with a test |
| 2 | The statistic and its error recompute; the spread between cores shows no spatial correlation (Moran's I within 0.08 of zero, block errors 0.7 to 1.1 of the reported ones); CCD 4 reads 63 cores, and weighting by injection lowers its gain | survives: the result names the 63 cores and gives the injection-weighted gains (+0.0417, +0.0331) from the new table |
| 3 | Dropping injections without a score at either size selects on the score: 34 of 256 on CCD 4 at 7 against 15, and bounds built by the reader bring the CCD 4 gain and the lead of 7 over 9 under their bars | survives in substance. `missing` writes paired-missing.tsv: the gains with those injections put back under stated conventions, and the score the injections seen at the larger size alone would need for the result to fail (2.80 against a smallest listed score of 4.72 for the CCD 4 pass; 4.12 for its lead over 9). The reader's "moderate" bounds rest on scores it chose (3.5), which no table supports or excludes; forced scores at the injected places would decide, and no table holds them |
| 4a | The amendment asks for a forward peak within 4 pixels and cites admit tables that match within 2; the result says record 12 found the condition met, and record 12 read three bodies | survives: a dated note to the record keeps 4 pixels and names the read; the result says the condition is open on both CCDs |
| 4b | The rule can move from 7 past 9 to 11 where 7 leads 9 and 9 leads 11 | refuted for gains that add. With g(7,11) = g(7,9) + g(9,11) on the same cores the error of the sum is at most the sum of the errors, so two leads of 2.0 errors give a lead of 2.0 or more; the reader's example takes an error of 0.012 for a sum whose parts have 0.004 each. The retained gains add only nearly, since each pair keeps the injections both of its sizes score (251, 252 and 251 on CCD 3): there the direct gain of 7 over 11 is +0.0270 +- 0.0067 against +0.0269 for the sum, with a largest difference of 0.009 on one core |
| 4c | The comment cites 62 degrees of freedom; a test name speaks of a family of four | survives: comment and test read 63 and 62; the test is named for the level |
| 5 | The calibration holds under five other nulls of the reader's (largest false-take share 0.032) and the seed is used once | survives: a sign-flip null joins the retained calibration as its last row (0.980 and 0.986 kept); the earlier rows keep their bytes |
| 6 | The order of the amendment and the run rests on unsigned local commits | survives, narrowed: the hosting service logs the pushes (record 20 at 02:54:52Z, the amendment at 03:20:31Z). The result states which passes had ended by then and what rests on the amendment's own statement |
| 7 | `pilot --check` passes with a failed control; a retained row could read a core that one run size lacks; `subset` drops a core one pass lacks | survives: the command exits nonzero on a failed or absent control, `pilot` refuses run sizes with different cores, `subset` refuses passes with different cores; tests for each |
| 8 | The four predictions are scored as written | survives; the result gives t of (d). The reader adds that the intervals of (a), (c) and (d) hold zero, and the result says so |
| 9 | Result text: the lead of 7 over 9 overstated on CCD 3, "in the bulk of the null", "falls with every step", 64 cores for CCD 4, four stale lines | survives: each sentence rewritten against its table |
| 10 | Mutations of the near-in radius, of the statistic filter on the reversed pass and of two edges of the rule pass the tests | survives: the fixture puts the peak at the radius exactly with a larger one a little beyond and a robust row in the reversed pass; edge cases of the rule at a lead of 2.0 errors and at equal gains |
| 11 | The calibration loop runs 0.5 s serially against the 100 ms rule; the retained replays carry no audit marker | survives for the loop: the resamplings are drawn first and the worlds map through the pool, with the same bytes. The marker is a boundary: the file's retained replays predate this change without it, and the file's time is given under the last reviewer |

Beyond the claims the reader derived that white noise on a flat background predicts a loss at every smaller box (-0.048
at 7 by 7 for a median, by simulation) with the optimum at the largest box, the opposite of the measurement; a background
with a correlated part (a share of 0.15 of the variance at a length of 2.5 pixels) fits the nine sizes of CCD 3 to
0.004 and puts the optimum at 7. That is the reader's fit of two parameters to nine values and is carried as a
hypothesis, with its test a direct measurement of the autocovariance of the residual frames. It also showed that the
correlation of 0.58 between the gain of a core and its 15 by 15 maximum is sqrt((1 - rho) / 2) for maxima of equal
spread; the result now states it, with the share of the sixteen-core swing it accounts for (a quarter to a third, less
than the reader's reading that it drives the swing).

## Review of the change: second reader

The tier's paid seat had spent its weekly allowance, so the free seat read: an OpenCode Zen free reader (Iceman) on the
resolved head, with nine claims and four further lenses (derivation, mathematics, weakest prediction, what is
missing). It recomputed the new table, the calibration bytes and the identity, and killed ten of ten mutations of the
new code with the tests.

| # | Finding | Disposition |
|---|---|---|
| 1 | The conventions of the missing-injection table recompute; the result names the favor to the small box in one direction only | survives: the result says neither convention is a bound and why |
| 2 | "Does not carry the result" is defensible and would be tighter against the distribution of the scored injections | survives: two columns give the fall the tip asks of the least-moved injection and the largest fall any scored injection shows (0.48 against 0.15 for the CCD 4 pass; 0.13 against 0.07 for its lead over 9), with a test |
| 3 | The sign-flip world uses the measured gains, keeps the pairs of a core together, and the earlier rows keep their bytes | survives; no change |
| 4 | The transitivity argument is right for sums; the retained gains add only nearly | survives: the disposition of 4b above now gives the direct pair |
| 5 | The control and core-set checks fail closed | survives; no change |
| 6 | The identity is right; the equal-spread premise holds to 2 percent on CCD 3 and 10 percent on CCD 4 | survives: the result gives the four spreads |
| 7 | The order of events states run and push times as facts without a source in the repository | survives: the paragraph names the source of each time, and the run log is retained beside the result as a text file |
| 8 | The paired steps of the sixteen cores stand in prose only | survives: labeled as recomputed, with no table |
| 9 | Ten named mutations of the new code fail the tests | survives; no change |

Its further lenses: the derivation agrees with the first reader's (a correlated background of a few pixels is needed for
a gain at 7 that turns to a loss above 15, and the two-parameter fit is not identified); the net gain estimates a
change of depth at a fixed false-alarm rate only where the null scales with the core maximum and keeps its tail shape,
which the result leaves open; the weakest lines are the intervals that hold zero. Record 21 carries the sharper lines
it asks of the next CCD: the order of the sizes, the pass with missing injections put back, and the sign-flip null.

## Commits after the second reader

The second reader read the head that resolves the first reader's findings. Later commits had no local reader before the
last reviewer and are the part the hosted reader is pointed at: the camera option of the engine with the folder and
known-body paths that follow it, `subset` with a places table and `rule_sizes`, the two ratio columns of the
missing-injection table, the `bodies` command with its tables of the condition and of the lattice of control places,
records 21 and 22 and the retained run log. The hosted round of the sibling change on
the forced reads found its checks of retained tables in the ordinary test lane; the same holds here, so the 21 tests
of this file that read the retained tables now carry the `audit` marker and run on demand, and 56 tests stay in the
ordinary lane on their own fixtures.

The run on camera 3 CCD 2 added four more commits no local reader saw: the admission step on a census without a row
(a test fails before the repair), the Gaia cone box that stays finite up to the pole (boxes below a reach of 89 degrees
keep their bits; three tests), a seedless spread in place of a literal seed that the seed ledger did not hold, and the
retained tables and result section of records 21 and 22 with three tests under the `audit` marker.

## Last reviewer of the change

The Advisor read the whole session at the head after the second reader's fixes. Nine items, each with its disposition:

| # | Item | Disposition |
|---|---|---|
| 1 | The driver of the camera 3 run (outside the repository) accepts a star-model tile only at CCD 4's frame count, so on another count no tile reads whole and the loop spins under the card lock | fixed before the stage began: the count comes from the binned cube, and a batch that leaves no tile whole counts as a failure |
| 2 | The one hosted round should read the head that holds the camera 3 tables | accepted: the pull request stays a draft until record 21 is scored |
| 3 | Stale text: the count of records, "bound" beside "neither convention is a bound", the pull-request body, the index row, this section | fixed |
| 4 | The commits after the second reader had no local reader | stated above and in the pull-request body |
| 5 | Main moved since the last merge | merged before the push; the seed check reruns on the merged tree |
| 6 | Camera literals outside the engine file; the control read by its exit status alone | the package and the modules the star-model stages call take the camera from the frames or as an argument, and `compare` refuses another camera; the control table reads one core, 1 of 1 maxima and 4 of 4 scores equal |
| 7 | The comparison of a tipping score with the scored injections is cut by the same lists | stated in the result, with where it is weakest |
| 8 | Four items the readers called missing lack a home | the known-body condition is read on both CCDs in this change, and fails at 7 by 7 on CCD 3 by its letter (the result gives what the tables say of that peak, and that they cannot tell a remnant of the body from chance); forced scores at the injected places, a tail guard inside the rule and the autocovariance of the residual frames go to the work ledger |
| 9 | The positive control of the Rice and Laughlin reads cannot reach a verdict on its square | another pull request: the control reruns on a larger square cut from frames already held |

The audit-marker boundary of the first reader's finding 11 stands with a corrected number: the test file takes 5 s of
wall time and 8 s of CPU with the pool's workers, and its longest test under 1 s; its retained replays keep the
practice the file had before this change.

## Hosted round

The hosted reader read the head with the camera 3 tables and raised two findings; both hold.

| # | Finding | Disposition |
|---|---|---|
| 1 | A pilot control compared only the injections its table lists, so a control with an injection missing, or with none, passed | `pilot` now counts the injections the retained table places in the control's cores (with any the control alone lists) and those the control prints with the retained score, and `failed_controls` refuses a control that reads no injection; a test fails before on a control that omits one and on one that lists none, and holds a moved and an added injection as failures. The two control tables of camera 1 are unchanged under `pilot --check`, and `pilot` on the outputs of the camera 3 control gives its retained table |
| 2 | `missing` ran its independent pairs of sizes one after another, 0.4 s on CCD 3 | the scan of a pair is the worker `missing_pair`, mapped in order through the repository's pool; a test holds the pooled rows to the serial ones, and the three retained tables are unchanged under `missing --check` (measured: 0.41 s serial, 0.19 s pooled, seven pairs) |

## Last reviewer on the camera 3 read

The Advisor read the run and its tables before the result was written. Twelve items:

| # | Item | Disposition |
|---|---|---|
| 1 | Record 22 (c) misses at 7 by 7 (73 of 97 is 0.753 against a band to 0.75) | scored as a miss in the result, with the band it stays inside |
| 2 | Three lines could not fail as run: t_floor with no missing injection, the unread condition on an empty census, the control of scored injections at its ceiling | each named so in the result |
| 3 | The camera 1 control ran before the two repairs of the engine | rerun under the files the searches used: one maximum and four scores equal; the retained table is that rerun |
| 4 | The verdict is "takes 7, proposes none" | title, the last bullet of "Which size", the header and the first limit now say so |
| 5 | Report the read at the CCD's own R | 240, 239, 240 and 244 of 256 injections above R at 15, 11, 9 and 7 |
| 6 | "New candidate" in the admission tables comes from the empty census | the result says the label is no claim, gives the chance expectation of the largest forward peak and the exploratory check that the largest forward and reversed peaks share the far trial distances |
| 7 | The places of Rice and Laughlin on this CCD are not read under record 21 | kept out of the result |
| 8 | New tests on retained tables take the `audit` marker; the seed check reruns | done; the literal seed of an earlier commit is replaced |
| 9 | Before the hosted round: this paragraph, the engine repairs in the pull-request text, paths in the run log, the tier and the hosted reader's allowance | done |
| 10 | The run worktree holds the two repaired files as edits | both equal the branch head by digest; the 36 box responses equal the 36 entries of the retained joined response |
| 11 | The work rows of the sibling change and of this run are stale | updated outside this repository |
| 12 | The choice of the default is the owner's and does not block this change | the change leaves the default at 15 by 15 |
