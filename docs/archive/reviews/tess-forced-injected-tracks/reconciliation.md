# Review of the forced reads of injected sources and the segment reads of the sector 19 search

The change reads the score of each injected source on its own track at three background box sizes, splits a
track's flux and score over six segments of the sector, and measures the spread of each frame in time. Eight
readers read commit db3b19685: one to break the change, seven for derivation, analyzers, what is missing and the
value of the planned steps. A later reader read commit 8e61fca89, with their findings resolved. The text written
on that reader's findings and on the last reviewer's went to the last reviewer alone. This file gives each
reader's findings and what became of them. The briefs are beside it: [brief.md](brief.md),
[brief-lens.md](brief-lens.md) and [brief-later.md](brief-later.md). Every number a reader reported was recomputed
from the retained tables before it entered a result; a number that was not recomputed is marked so.

## First reader: agy on the forced reads and the fourth read

The reader attacked ten claims and added four items beyond them. It ended on "fix first".

| # | Claim attacked | Reader's verdict | Disposition |
|---|---|---|---|
| 1 | The driver reads the score at the injected pixel on the injected track | unproven: no test of `injected_shifts` or `frame_of`, and control K1 uses the search's own tracks | fixed: tests of the shifts against a stub engine and of the frame's slice and origin. A check of the built track against the engine's injected track at run time is not added; the flux of a forced read against the injected flux agrees to the 13 percent of its scatter, which is a coarse control |
| 2 | The statistic of record 24 is fixed before the read | survives: the t over cores is linear in the core means | stated in the result |
| 3 | Record 24 precedes its read | survives | none |
| 4 | The outcomes are scored as the record's words require | survives, with the ranges of part (c) to be given at each size | fixed: the table row of (c) carries the counts at three sizes |
| 5 | The gain has no peak list in it, the excess cancels, the rule does not rest on the peak list | refuted: the reversed maxima of the null term are peak-list maxima; the excess of a listed peak over the forced read differs between sizes; on forced reads the rule takes 9 by 9 on two CCDs | accepted: the three sentences are withdrawn. `gain` writes the terms of the snr, the excess by score band and the slot means; the result states that the smaller box lowers the flux over its error by 8 to 12 percent and the null scale by 10 to 11 percent, that the excess differs by +0.003 to +0.005 in the logarithm (t 2.7 to 5.6), and the rule's word on forced reads |
| 6 | A listed peak overstates the score at the source by a quarter of a unit | survives, without the word "cancels" | fixed |
| 7 | The displaced reads are a fair null | unproven: all displaced reads lie 96 px away where the record said 64 or 96, their mean is positive in all nine sets, and band K2 is loose | accepted: a dated correction to the record; the slot table gives the mean by injection slot (+0.26 to -0.05 at 15 by 15 on one CCD); the cause of the positive mean is open |
| 8 | The tests would fail on a wrong mechanism | refuted: ten mutants pass | fixed: tests of the first row and column of a frame, a null scale of zero, the floor at its edge, a non-positive pair, the rule's width under the null scale, the degrees of freedom, the strongest segment and the five-segment split. Each of the ten now fails a test |
| 9 | Repository rules | refuted: two lines over 120 columns and a wrong count of records | fixed: the count and the result line. The second line is a line of a registered record and keeps its bytes: boundary |
| 10 | The fourth read measures the signal of the search | refuted: X' is computed on flux that is neither scaled by the spread of its frame nor clipped, where the null scale is measured on the clipped score | accepted: the result states X' as a statement on the flux. The fifth and sixth reads, registered before their pass, read the clipped score by segment |
| B1 | The expected excess of a maximum over d dimensions is d / (2 mu) | beyond the attack | accepted into the result with the measured d of 2.9 to 6.1 by score band and size |
| B2 | The weakest predictions: part (e) of record 24 and the mean clause of F2 | beyond the attack | accepted: (e) is labeled near a tautology once (a) holds |
| B3 | A null term without a peak list | beyond the attack | tried on the 256 displaced reads of each set: its error exceeds the gain (the logarithm of the ratio of spreads is -0.044, +0.042, +0.029 on three CCDs). It needs thousands of empty forced reads: open work |
| B4 | Displaced reads off the row of the injection, and on a cube without injections | beyond the attack | open work |

## Seven readers for derivation, analyzers and what is missing

The brief of these readers carried eight claims of the whole program on sector 19, five lenses and five planned
steps. Two seats of a free OpenCode model restated the claims as surviving and added no finding; they have no row
below. The table gives every finding of the other five.

| Reader | Finding | Disposition |
|---|---|---|
| agy | The stamp table of camera 3 CCD 2 holds columns the result does not use: at (213, 1966) the fit of the point-spread function has a chi-square of 1137 and an amplitude of 2.4e-5, 18 times the median of injections of like score | recomputed: the 52 injections of score 6 to 8 have a largest chi-square of 93, a median amplitude of 1.3e-6 and a largest of 1.1e-5; two of 64 reversed maxima exceed 1.6e-5. The stamp-width result already gave the chi-square; the amplitude is added to it. The peak has the stamp of the reversed maxima and not of a point source. Neither column was in the registered rule, so the registered word "undecided" stands; the fifth read gives the peak's score by segment |
| agy | On camera 1 CCD 3 the cores of the first column reverse both leans | recomputed from the retained peaks: noise peaks -0.60 and -0.57 (54 and 57 peaks), injections +0.38 (23). No table of the change carries it: open work |
| agy | The reversed neighbors of forward peaks are spread along the columns | recomputed and written into the third read: column shifts keep 0.038 to 0.101, row shifts 0.023 to 0.071 |
| agy | The net gain at the faintest injected flux is under half that at the brightest on two CCDs | recomputed: +0.018 and +0.020 at factor 0.55 against +0.044 and +0.043 at 0.85, each with an error of 0.011 to 0.015; +0.041 against +0.046 on the third. A difference of 1.5 errors: stated here, and the completeness by flux is open work |
| agy | A selection model of the lean: a maximum of score q leans by Delta / (6 + Delta) q toward a segment of added variance Delta | settled by the fifth read in direction and in size: a reversed maximum draws a median of 0.25 to 0.26 of its score from the third against 0.18 to 0.20 of the weight, an added variance of 0.4 to 0.5 of a segment, where the linear flux of the fourth read showed 3 to 14. The spread of the clipped score is pinned by the division and could not test the model; the share of a frame beyond the clip rises from 0.19 to 0.20 to 0.25 in the ramp |
| agy | Plan: read the clipped score by segment before any rerun; weights by frame in place of a cut of a third; a null by shell; a registered stamp veto tried blind on camera 1; drop the adjacent-sector cutout | the first is the fifth and sixth reads; the frame spread gives the arithmetic of the second (inverse-variance weights +1.4 to +3.7 percent, a cut of the third -0.9 to -5.6 percent); the others are open work; the cutout is the owner's decision |
| grok | The net gain is no detection gain at the threshold of the search | recomputed and written into the result: at the CCD-wide R recovery is 159, 176 and 188 at 15, 9 and 7 px on CCD 3 and 67, 61 and 67 on CCD 4 |
| grok | The leans of noise peaks and of sources were compared in different units | fixed: the result gives both as a share of the score (forward peaks +0.039, +0.044, +0.003; injections -0.022, -0.023, -0.048) |
| grok | Segment 3 holds the largest term of X' on half to three quarters of the reads | recomputed and written into the result: 124, 179 and 168 of 248 |
| grok | The division by the null scale shrinks X' | stated in the result with a test |
| grok | The rank correlation of a core's segment-3 excess with its reversed maximum is -0.08, +0.08, -0.02; 32 clipped bins give at most 3.67 in snr | not recomputed; neither number enters a result |
| grok | Register the chi-square of the stamp before any fetch for (213, 1966) | open work: the stamp veto |
| grok, GLM, Mistral, the free seat | Missing: recovery by shell; completeness by flux and distance at a fixed false-alarm rate; an extreme-value fit of the core maxima in place of one reversed pass; an error model of two variances; the power spectrum of the residual over the bins | open work; the frame spread measures a correlation of 0.21 to 0.40 between adjacent bins, which is the first number of the last item |
| the free seat | The largest reversed peak of a core and of a CCD answer different questions; on CCD 4 the CCD-wide R rises from 7.27 to 7.70 at 7 px | written into the result beside the gain |
| the free seat | "One distribution" overstates a Kolmogorov-Smirnov test that does not reject | fixed: the result says the test shows no difference where 250 reads a side resolve a distance of 0.12 |
| GLM | The excess of a listed peak may be a half-pixel effect and not a maximum over tracks | answered by the excess table: the excess falls with the score as d / (2 mu) (0.43 at a score of 5, 0.14 at 10.6), which a fixed offset of the pixel does not give |
| GLM, Mistral | The t over cores shares one sector's bins; the displaced reads may hold sources | the first is stated in the result, with a second sector as its test; the gains of neighboring cores correlate at -0.02 to -0.10 (recomputed, in no table). The second is part of the open cause of the positive mean of the displaced reads |
| GLM, Mistral | The segment excess is on three CCDs and the noise lean on two | stated as open in the result; the frame spread ramps on all three |
| Mistral | The size rule's condition on known bodies fails at 7 px on CCD 3 at a peak that may not be the body | open work: forced scores at the catalogued bodies |
| five readers | No default size follows from the present numbers | the result decides none; the default is the owner's decision |

The readers disagree on one step. agy holds that the stamp columns settle (213, 1966) and the adjacent-sector
cutout adds nothing; the free seat, GLM and Mistral hold that the cutout is the only read on independent data. The
record takes neither side: the fifth read gives the share of the peak's score by segment, and the fetch is the
owner's decision. That read is now in: by its registered rule the peak is carried by the last third of the first
orbit (a share of 0.304 against 0.228, the 95 percent point of injected reads of like score), which states no
body and no artifact and rests on the images of the same sector.

The reviews led to a read none of the readers ran: the spread of each frame in time on five cores. It ramps to 5
to 24 medians over the last day of the first orbit on all three CCDs, where the archive's summary of the sector
states a rise of the background at the end of each orbit. The background of a bin is the median of the bins 1.5
to 3.0 days from it, a window that holds no sample of that ramp and takes no account of the orbits.

## Later reader: a free OpenCode seat on the resolved head

The reader of the review tier, a paid seat, was at its weekly allowance; the script fell back to a free seat. Its
brief carried six claims with their falsifiers and three questions beyond them. It ended on "fix first".

| # | Claim attacked | Reader's verdict | Disposition |
|---|---|---|---|
| 1 | The net gain is the sum of its terms and the result reads them rightly | the recombination survives; the reading is refuted as the brief gave it, which named the flux over its error where the clipped score before the null is the term of the snr; the terms leave out the null mean | the result named both terms; it now says which one enters the snr and gives the size of what the null mean leaves, under 0.002. The brief's sentence was the shorter one |
| 2 | The excess of a listed peak differs between sizes | unproven: the bands hold other injections at each size | refuted for the term: `terms` takes the listed and the forced ratio on the same injections, those with a listed peak at both sizes. Accepted for the bands: the result calls them a description |
| 3 | The result decides no default size | survives | none |
| 4 | The tests would fail on a wrong mechanism | survives: no passing mutant found | none; `gain --check` runs in the audit test of the retained tables |
| 5 | The spread of a frame in time | survives with two caveats: a core has 9 to 18 hot bins, 9 to 13 of them in the third segment; the lag measure is a product without centering | fixed: both are stated |
| 6 | The sixth read's error method was amended before its pass | survives on the commit times; the start of the pass is in no tracked file | boundary: run logs stay outside the repository; the result of the sixth read cites the commits |
| A | The weakest sentences: recovery at one draw of R; the lag correlation as a cause | beyond the attack | the first stood with its caveat and the counts at the median threshold beside it; the second is labeled a hypothesis with its test, the null scale by the dwell of a track |
| B | The null scale that the lag profile predicts | beyond the attack | recomputed and written into the result: 1.12, 1.37 and 1.53 at a dwell of 2, 5 and 8 bins |
| C | What no check guards: the prose against the tables; the definition of the lag measure | beyond the attack | boundary: the prose is read against the tables by the reviewers of this record; the lag measure is defined in the script's first lines |

## Second later reader: the same seat on record 25 and the code of the fifth and sixth reads

The reader read commit 89eebefb0 on seven claims and two questions and ended on "fix first" for one finding.
Its brief is [brief-later-2.md](brief-later-2.md).

| # | Claim attacked | Reader's verdict | Disposition |
|---|---|---|---|
| 1 | Record 25 precedes its read, and the counts it calls unseen were unseen | survives: the record's commit touches the record alone; no earlier table of the branch prints a count it calls unseen | none |
| 2 | The threshold is that of record 19 and "found" follows the record | survives: the same fit and the same rule; the controls read six of six and nine of nine | none |
| 3 | The outcomes are scored by the letter | survives, recomputed from the tables | none |
| 4 | The error of the threshold | survives: 0.498 of the scale from the asymptotic covariance; a bootstrap of the 64 maxima gives 0.105 to 0.131 against 0.114 to 0.144; the thresholds of two sizes share their cores, and a joint bootstrap gives a difference error of 0.11 to 0.17 | none: "about 10" for a difference stands as a rough figure, and the result says the sign tests do not carry it |
| 5 | The CCDs differ in the score before the null | survives: the injection is the factor times one unit of flux over the sum of the kernel, equal in flux on every CCD | none |
| 6 | The nearest distance is found least | the trial grid is ruled out; the effect of distance is unproven, since each distance holds columns of its own, and on CCD 3 the deficit goes when one group of 16 injections is left out | accepted and traced: column 85 holds eight 33 au injections whose tracks leave the CCD in the last third of the second orbit, and none is found on either CCD of camera 1. The result is rewritten, `completeness.py` writes the count by column with the reads that lack a segment, and the hypothesis of motion within a bin is withdrawn |
| 7 | The code of the fifth and sixth reads follows its records | survives on reading: the share, the retained score without the third segment, the gain, the jackknife over cores and the order of a reversed read; the inputs do not exist yet | none; the reads follow on the card |
| A | The sentence most likely wrong | finding 6 | as above |
| B | What 9 by 9 needs before it replaces 15 by 15 | a threshold rule fixed beforehand with its error carried into the decision; the forced gain of 9 over 15 apart from 7; forced scores at catalogued bodies; a second sector | boundary: the result makes no default; the four are the conditions an owner decision weighs |

## Last reviewer

The Advisor read the whole change with every finding above. It found the bullet on the spread of the clipped
score resting on a number the division pins, the retained lines of the frame spread produced by a probe and not
by the script the result names, four sentences that disagreed with their tables, and a count of 104 where the
stamp table holds 52. Each is fixed: the bullet says what the measure cannot show and gives the share beyond the
clip, which is free to move; `run` was executed on the five cores and reproduces the probe; the sentences follow
the tables; the count is 52. It also asked which rule leaves the end of the second orbit without weight and the
end of the first with it, which the result now answers from `clean_cube`.

The Advisor read the change a second time after record 25 and the fifth and sixth reads were committed, with the
second later reader's findings. It found the outcome tables scored by their letter and seven sentences that went
past their data. Each is fixed. The forward-peak paragraph said five statistics lean to structure where the
orbit contrast leans to a source: it says four of five and how the two time splits fit. The rule of the fifth
read holds a peak against sources with 0.21 of their weight in the third, so the table now carries each peak's
own weight share: three of the four draw on the third as a noise maximum does, and the peak at (773, 1953) draws
less than its weight there. The score takes 26 to 39 percent of that segment's weight from a source, where the
text said a third to a half. The two reads agree on camera 1 and disagree on camera 3 CCD 2, which the text now
states. The jackknife of the sixth read is not a consistent error of a median, so the gain on eight disjoint
groups of cores is tabled beside it, labeled exploratory. The edge column of the lattice is confirmed from the
driver's track: a 33 au source moves 132 to 140 pixels along the columns and passes the first science column
before the sector ends. The sum of the gains of record 25 is 2.3 errors where the text said 2.4. The branch took
`origin/main` before the hosted round.

## Hosted round

One Codex round read commit dbb5789e5 and left two findings, both accepted and fixed with a test that fails
before the fix.

| Finding | Disposition |
|---|---|
| `segment_split.py`: the sixth read took its sources by retained snr and then dropped, without a word, a source whose score without the third is not positive, which is the source the cut harms most | fixed: the sources are taken by retained snr alone; a source that keeps no positive score ranks lowest in the median and is counted in a new column of `segment-drop.tsv`; the read stops when the median has no value or a source's whole score is not positive. The retained tables hold no such source, and no number of the result moves |
| `completeness.py`: control C2 took the factors and distances from the rows it was given, so a table that lacked a whole distance at one size passed it and the paired counts compared other injections | fixed: C2 requires the registered factors and distances and the places of the first size at every size, and the script stops on a failed control before it writes a table. The retained tables pass; the text of the control changes |
