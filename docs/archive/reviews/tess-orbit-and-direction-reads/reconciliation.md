# Review of five reads of the sector 19 search on retained data

The change adds five reads, each under a record committed before it: the orbit contrast of a peak with the noise of
each orbit, the reversed neighbor of a forward peak, the stamp width of the forward peaks of camera 3 CCD 2, the
long-list scores of the injections a core's peak list leaves out, and the printed shifts of Rice and Laughlin 2020
against their mirrors at six places. This file gives each reader's findings and what became of them. The briefs are
beside it: [brief.md](brief.md) and [brief-later.md](brief-later.md).

## First reader: agy on the first ten commits

The reader attacked twelve claims and added four items beyond them. Every number it reported was recomputed before
it entered a result.

| # | Claim attacked | Reader's verdict | Disposition |
|---|---|---|---|
| 1 | Each record precedes its read | refuted at C6: the admission table seen beforehand fixes all four contrasts, where the result named two | fixed: C6 is withdrawn as a prediction. The brief counted eleven commits where there were ten |
| 2 | A constant source has no orbit contrast | refuted: `score_images` divides each bin by the spread of its frame, so a constant source reads short in the noisier orbit; the comparison of C4 lacked the sign flip of the reversed pass | accepted as the main finding of the review: the result derives e / r = -d / (1 + sqrt(1 - d^2)), -0.022, -0.041 and -0.039 against measured -0.022, -0.023 and -0.048; the table gains the comparison in the sector's own orbits |
| 3 | The scaled contrast is a unit normal variable | refuted: the Huber clip, the selection over tracks of unequal spread and unequal orbit weights each move the spread; the bound on the unit's bias was misstated | accepted: the result gives the spread by score band (1.19 to 0.60 on camera 3 CCD 2) and by weight share, and calls the values near one measured and not derived; the bias statement is corrected |
| 4 | A tenth of the flux is missing from the first orbit | refuted: the flux of 105 injected copies is even between the orbits to 2 percent | accepted: recomputed (median ratio 0.982) and written beside the frame scaling; the two factors give 0.908, the measured ratio of orbit scores |
| 5 | The second read: gain of a per-orbit variance, control, scoring | refuted in three parts: the gain is d^2 / 8 and not d^2 / 2; camera 1 CCD 4 was scored in N3 after its control failed; the odd-even control moves all cores of a CCD together | fixed: 0.02 to 0.08 percent; N3 leaves that CCD unscored; the result states the common sign of the control. The same measurement on the scaled scores is named as the test of the lean of the noise peaks and is not run |
| 6 | The shape step on another CCD and the width rule | refuted: a docstring of the verdict; the injection factors of one task stayed set for the next task of a worker; the summary called every listed injection recovered | fixed: the docstring; the factors are restored for each task; a five-column table is summarized as listed. The retained summary keeps its bytes and the result says what its count means |
| 7 | The outcome of the stamp width | survives | S6 now reads "fails" first |
| 8 | The two ratios at (213, 1966) and "stays open" | refuted: the 4 to 1 rests on four injections in one bin; the fit of the point-spread function at the peak was unreported | accepted: the ratio is given for three bins and two null sets (1.2 to 3.9); the chi-square of the four peaks stands against that of 256 injections and 64 nulls; the result says "open on the registered rules" |
| 9 | The long-list fill and record 23 | refuted: the fill accepted a partial or repeated table and a row that hid a retained score; part (d) could hardly fail | fixed: the fill checks one row for each injection owed, the retained score of each row and repeats. The record stays as registered and the result calls part (d) near-forced. The reader's remark that a peak 2 to 3 px off stays absent is what the run shows |
| 10 | The direction driver and its record | refuted: a square of even side is one pixel off center; P14 cannot fail; the table checked no input; mypy errors; two limits unstated | fixed: the offset is stated; `table --check` checks the twelve score files against the geometry, the plan, the flux scale, the sign and the null; mypy passes. The result labels P14 a control of the implementation and states the two limits |
| 11 | The tests would fail on a wrong mechanism | refuted: 14 mutants passed | fixed for 13 with tests of the null scale, a Kolmogorov-Smirnov p at a known point, the bin floor, the verdict at its shares, the last quantile and the tolerance on both sides. The fourteenth, the reversed axis in the room of a square, is equivalent: both checks read the extremes of a track and the reversed axis has the same first and last time (234 squares on the retained axis, none differs) |
| 12 | Repository rules | refuted: a line over 120 columns, the mypy errors, two serial loops over 100 ms | fixed: the line; the six places of a side go through the process pool's map; the four variances of a core go through the thread map, with the cells of the fixture unchanged |
| B1 | The spread of the contrast of a maximum from first principles | beyond the attack | accepted into the result with the measured bands |
| B2 | The weakest predictions: C6, P14, record 23 (d) | beyond the attack | accepted: C6 withdrawn, the other two labeled in their results |
| B3 | The cheapest check of the first-orbit deficit | beyond the attack | run: the retained flux ratio, 0.982 |
| B4 | What is missing | beyond the attack | each item is one of the rows above |

The review also led to a read the reader did not ask for. The stamp table it cited holds the largest reversed peak
of a core 6.7 px from the forward peak at (213, 1966). The reversed neighbor of a forward peak was then registered
as a statistic and read: forward peaks have a reversed peak within 10 px 3.5 to 5 times as often as places drawn
evenly, and injection peaks and six known bodies do not.

## Later reader: a free OpenCode seat on the resolved head

The reader of the review tier, a paid seat, was at its weekly allowance; the script fell back to a free seat, which
read the head with the first reader's findings resolved and both card results in place. Its brief carried eight
claims with their falsifiers and four questions beyond them. It ended on "fix first".

| # | Claim attacked | Reader's verdict | Disposition |
|---|---|---|---|
| 1 | The frame scaling gives a constant source the measured contrast | survives as a mechanism on camera 3 CCD 2; unproven as a prediction across CCDs: camera 1 CCD 4 misses by a factor of 1.8, and its d is measured at another box size | accepted: the result gives each median its error (0.006 to 0.012, so that miss is 1.2 errors), marks the 7 by 7 row as testing no prediction, limits the three-digit closure to the one CCD with a measured flux ratio, and adds the clip term |
| 2 | Weighting the orbits by their variance gains d^2 / 8 | survives; the reader derived 1 + d^2 / 4 in the squared score | no change |
| 3 | The reversed neighbor | counts and tables recompute; the baseline of places drawn evenly ignores the clustering of the lists by core, the odds of 6 to 1 are not calibrated, the share of injections holds by one peak, and the amendment narrows V2 after the fact | accepted in part: `neighbor-controls.tsv` moves the reversed peaks by 40 px in eight directions and reads the reversed peaks of the other CCDs, and seven of the eight baselines give the even rate (0.02 to 0.08 against 0.13 to 0.21 in place; one cross-camera cell reads 0.060 where 0.037 is even); the result calls 6 a ratio of two measured shares. Refuted in part: the record's sentence on V2 stays as written, since a record is not rewritten after its read; the dated amendment and the result carry the count |
| 4 | The four statistics at (213, 1966) lean to structure and decide nothing | survives within the CCD; the comparison with a body of another camera is no fair control | accepted: the result calls that comparison an aside without a control |
| 5 | Record 23 | outcomes scored as recorded and tables recompute; the check does not bind the long-list table to the core files outside the repository | accepted: `forced-sources.tsv` holds the sha256 and the rows of each core file read, and `table --check` compares both tables with the files |
| 6 | The third read of the published shifts | the table recomputes and the wording at candidate 8 is adequate; the input check does not bind the scores themselves, so a score file and the table changed together would pass | boundary: a score recomputes only from the frames on a card, and the commit holds the bytes of the twelve files; the result now says which fields the check binds |
| 7 | The tests would fail on a wrong mechanism | two mutants run, both caught; the battery of the brief not run | run in full after the report: 24 mutants of the neighbor tables, the fill rules, the source digests, the direction input check and table, and the thread map of the noise cells. 17 failed a test at once; 7, each a refusal of the direction input check, passed. A test now tampers each field that check reads, and all 24 fail |
| 8 | Repository rules | survives; "local" before the card's name is vague | no change: the evidence class names its platform |
| B1 | The null law of the nearest distance between two clustered lists | missing | open: the shifts and the other CCDs stand in for it, and the result says so |
| B2 | The expected contrast under the Huber clip | missing | derived to third order and computed exactly: the clip shrinks the term by 0.89 at a per-bin amplitude of 0.8 and by 0.80 at 1.08, and predicts a lean that falls with the score; the fall on camera 3 CCD 2 is 0.037 +- 0.019 where the clip gives 0.006, which the result states |
| B3 | The weakest prediction: the odds for one peak | beyond the attack | accepted with finding 3 |
| B4 | The first question of a skeptic: do the lists share cores and not places | beyond the attack | answered by the control table of finding 3 |
| B5 | The flux ratio of the orbits on camera 1 | missing | open: the retained squares with injected copies lie on camera 3 alone |

## Last reader: the Advisor

The Advisor read both readers' findings with their dispositions and the three commits that resolved the later
reader's.

| # | Finding | Disposition |
|---|---|---|
| 1 | The cross-camera range in the neighbor result drops one of four cells, 0.060 where 0.037 is even | fixed: the four cells stand beside their even rates |
| 2 | Two numbers without a computation: the errors of the thirds, and a shrink of 0.81 | fixed: the errors are computed for each third; the factor is 0.80 |
| 3 | A shift without a wrap does not keep the count of a list | fixed: the result states the 2 percent that drop out |
| 4 | The lead of the Rice and Laughlin result omits the rule words of the third read | fixed: one "confirms", six "contradicts", five "undecided", with the chance of the first |
| 5 | A long list is no forced read, and the forced read at the injected tracks is not run | open: it needs its own record and a card run, and follows this change |
| 6 | The digests of the long-list inputs name files that only a scratch folder holds | accepted as a limit: the files stay outside the repository and the work ledger names where they are kept |

## Hosted round

One finding, on the head with the three readers' findings resolved.

| # | Finding | Disposition |
|---|---|---|
| 1 | `stamp_width.py` gives a candidate a verdict although the record withholds one where the injections on their injected tracks have a median width outside 0.9 to 1.4 | fixed: `control_holds` reads that median, and a candidate of a table that fails it, or has no fitted injection, reads "no verdict" with its shares kept. A test fails without the gate on widths of 5 and of 0.8 and holds at both ends of the band. The retained table is unchanged: its median is 1.249 |
