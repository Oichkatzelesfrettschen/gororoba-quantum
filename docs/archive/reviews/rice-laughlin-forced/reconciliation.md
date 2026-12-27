# Review of the forced reads at the Rice and Laughlin sector 19 places

The change reads eleven published candidate places of Rice and Laughlin 2020 (arXiv:2010.13791, table 2, sector 19)
with a fixed-track form of the stage 3 reader on small TESScut squares, under records committed before each run. This
file gives each reader's findings and what became of them. The briefs are beside it: [brief.md](brief.md) for the
first reader and [brief-later.md](brief-later.md) for the reader of the resolved head.

## First reader: agy on the first read

The reader attacked ten claims of the first read and added three items beyond them.

| # | Claim attacked | Reader's verdict | Disposition |
|---|---|---|---|
| 1 | The record precedes the data | survives; the time printed inside the record reads a minute after its commit | accepted: the result states that the commit time governs |
| 2 | `table --check` binds the tables to the score files | refuted: a tampered score file passed (a failed injection dropped from the reach; null, mask, coverage and flux fields unread) | fixed: a missing score counts as not recovered and stays in the denominator; the check reads every one of those fields and the presence of all eleven files; a test tampers a copy in each way and fails |
| 3 | A real source of the published flux at a published place would have been read | refuted at candidates 11 and 12, whose published shifts lie 4.7 and 3.6 px outside the bound family; the flux scale rests on one body's color | accepted: the first read's verdicts at 11 and 12 are qualified in the result, and the second read stacks along the published shifts themselves; the flux limit is stated |
| 4 | Verdicts follow the rule; controls are exchangeable | refuted for the fallback translate rule and for forward against reversed controls | accepted: the result states the limits at 13 and 14, gives forward and reversed medians beside each verdict, and the set statistic under six choices of places and controls |
| 5 | The set statistic and its p | unproven: the tiles of 10 and 11 overlap, so ranks are not independent | accepted: stated; the statistic without 10 and without 11 is in the sensitivity table |
| 6 | The null of the scores is the engine's | refuted: a 101 px pooling box on an 84 px tile, edge pixels replicated; the track pool lies mostly under 77 au; the check covers one time axis | stated for the first read; the second read pools inside the tile with no replication, draws its tracks from the family's own rates, and checks both axes |
| 7 | The wording is proportionate | refuted: the chance of the PCA level was misstated; "contradicts" at four places said more than the reads show | fixed: 27/196 in place of 4/14, recomputed from the control counts; the four verdicts carry their limits; the lead states the set statistic and the injections before the verdict counts |
| 8 | P1, P2 held, P3 failed, P4 held under the fallback | survives | kept |
| 9 | The tests would fail on a wrong mechanism | refuted: 12 of 20 mutants passed | fixed: tests for the verdict without controls, the translate edge at 12 against 11 px, both branches of the translate rule, the reversed axis, the sign of the shift, the mean and scale of the null, the guard, and the reach on a missing score and a tie; the twelve mutants now fail |
| 10 | Repository rules hold | refuted: serial loops over 100 ms, mypy errors, no guard on an empty tile, a seed outside the ledger | fixed: `family_snr` and the null are vectorized, the tracks of each distance come from the process pool (0.53 s serial, 0.29 s on a warm pool, equal output), mypy is clean, `read_tile` refuses a tile with no science or unmasked pixel or usable frame, and the second read's seed is a recorded ANU draw |
| B1 | The injected medians run 8 percent over the linear prediction of the record | beyond the attack | accepted as data: the result reports the injected median of each place beside its verdict |
| B2 | P2 passes 95 percent of the time under noise and has little power against two or three real sources among eleven | beyond the attack | accepted: the result calls P5 and P6 consistency lines, and the second read adds a direct flux and a reach at three flux factors |
| B3 | Unasked: the published shifts against the frame list and the sign convention; a flux limit in e/s; whether 10 PCA persists | beyond the attack | the second read is the check the reader proposed, on the tiles already held; the sign of the published shifts against the physical track is a finding of the result and an open item; no limit in e/s is drawn, because the formal errors understate the scatter of a track sum |

## The positive control

The first reader's question "would a real source have been read" has a direct test that neither read had: a
catalogued body. 2010 WD81 on an 84 px square of camera 1 CCD 4 scores 9.69 against 4.48 and returns "cannot reach",
because a 60 px track leaves no translate inside the square; the prediction of "confirms" failed on that rule. On a
142 px square, the smallest that holds the track family with six translates, the first reader's chain returns
"confirms" (9.89 above all 21 controls, reach 1.00) and the second read's matched family returns "confirms" (7.54
above all 29 controls, reach 1.00, 1.00 and 0.57 at factors 1.0, 0.7 and 0.5), each under a prediction committed
before its run. The second prediction missed two numbers: the score lies under its predicted range, and the reach at
half flux lies under 0.8. The opposite family is not read on that square.

## Later reader: an OpenCode free reader on the resolved head

The paid seat of the tier was refused at its weekly allowance and the free seat read the head with the positive
control. Eleven findings:

| # | Finding | Reader's verdict | Disposition |
|---|---|---|---|
| 1 | The amendment says "while candidate 8 ran"; the run of candidate 8 had ended 102 s before its commit | timing statement inaccurate | accepted: a dated correction under the amendment, which stays as written, and the times in the result |
| 2 | `table --check` does not bind the control's score files: a changed `vectors_sha256` passes | partially refuted | fixed: `check_control_inputs` reads the three files of the record, the spacecraft vectors, the flux scale, the null of each family read and the bins of each copy; ten tampered copies fail, one of them through `table` itself |
| 3 | The lead paragraph against the tables | survives | kept |
| 4 | The second read's null, members and levels | survives; a source's wings enter a control 8 px away | accepted: stated among the limits, with its direction (against "confirms" alone) |
| 5 | P7 by one copy; the fallback at candidate 14 | survives; asks for a code revision in each score file | boundary: a score file is a run's output and is not edited after the run; the result names the three runs of candidate 14 and the commit history dates the code |
| 6 | "Both on a CCD 3" misleads: candidate 7 is on a CCD 3 and runs the other way | partially survives | fixed: the cameras and CCDs are named, and the sentence says the CCD number does not give the sign |
| 7 | The positive control and its chain | survives | kept; the 84 px geometry needs the binned field and has no test without it |
| 8 | Tests against wrong mechanisms | survives, less the control files | fixed with 2 |
| 9 | A "contradicts" at reach 1.00 bounds a source of the published flux on that family, epoch and place only; asks for a flux bound a place | survives | accepted: the smallest flux factor with a reach of 0.8 is given for each place from the three factors read |
| 10 | P5, P6, P8 and P9 could hardly fail; the mid-rank law assumes independence | low power | accepted: the result says so and names P7 as the line that could have failed |
| 11 | Plan, provenance and cones are inputs the check does not bind | unproven end to end | boundary, as for the first reader: they are inputs of the reads; the control files are now bound |

## Last reviewer

The Advisor read the session at the head that resolves the later reader's findings. It found nothing that changes a
verdict or the outcome of a prediction, and asked for four checks and for stale text to be brought up to date:

| # | Item | Disposition |
|---|---|---|
| 1 | The later reader compared times only: was the reader's code frozen between each prediction and its run? | checked from the history. Second read: the reader was committed 22 s before its prediction and changed afterwards only by the two commits of the fallback at candidate 14, which the result names. Controls on 142 px: the code is part of each prediction commit and no script changed before the result commit. Control on 84 px: its script first appears in the report commit, after the run; the result now says so |
| 2 | Twelve mutants failing and two loops under 100 ms were the implementer's measurements | three of the mutants rerun here fail a test each (the verdict without its guard on empty controls, the edge at 11 px, a missing score counted as recovered). Timed on the build host, one thread, at the tile's shape: the null maps 0.066 s; `family_snr` at the largest family (418 tracks at 11 pixels) 0.032 s |
| 3 | The pooled track builder had run on synthetic geometry only | candidate 7 rerun on the card into a scratch folder: every field of its score file outside the run's time, its duration and the null check equals the retained one to 5 parts in 10^8, the level at which two card runs differ; the integer tracks are equal by the test |
| 4 | Stale text: the count of tests, the binding of the control files, this section | fixed |
| 5 | The implementer asked whether to run the control on a 204 px square, the first that holds both exact tracks | declined: the opposite family is not the motion of that body, so the square would add a read with no source in it |

`table --check` is the one check command; it reads the first read, the second read and the control.

## Hosted round

The hosted Codex round read the head of the last reviewer's record and raised one finding.

| # | Finding | Disposition |
|---|---|---|
| 1 | The tests that recompute the retained tables run in the ordinary test lane; the repository keeps replays of a retained record on demand | holds. The four test classes that read the retained tables (the tables of both reads and the control, and the tampered copies of the score files) carry the `audit` marker, which the ordinary lane deselects and the on-demand gate of the behavioral suite runs. The rules, the planted sources, the second read, the reach and the tile fetch stay in the ordinary lane on their own fixtures |

## What the record does not settle

- One commit of the branch holds a test that fails until the next commit; the branch merges by a merge commit and
  the pair is not separable without a history rewrite.
- A fallback at candidate 14 was coded after all eleven second reads had run, and 14 was run three times; the result
  says so and gives the reason the other ten are unchanged.
- The card runs used the system interpreter with the card libraries; the tables recompute from the score files
  under the repository's interpreter.
