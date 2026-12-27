# Review of four reads of the sector 19 search on retained data

The change adds four reads, each under a record committed before it: the orbit contrast of a peak with the noise of
each orbit and the reversed neighbor of a forward peak, the stamp width of the forward peaks of camera 3 CCD 2, the
long-list scores of the injections a core's peak list leaves out, and the printed shifts of Rice and Laughlin 2020
against their mirrors at six places. This file gives each reader's findings and what became of them. The brief of
the first reader is beside it: [brief.md](brief.md).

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
