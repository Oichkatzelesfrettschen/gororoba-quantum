# Claims from retained hardware records: review record

Tier T3: over 300 changed lines, and paths under `ci/`. The brief is [brief.md](brief.md). Each finding was recomputed from the records
before its disposition.

| Pass | Reader | Commit read | Verdict |
|---|---|---|---|
| 1 | `agy`, Gemini 4 Neon high | 89ad9a38d | fix first |
| 2 | `opencode-go/deepseek-v4.1-flash` high | 98a925e1e | fix first |
| 2 | `vibe`, Mistral 5 Flash max | 98a925e1e | proceed |
| 2 | `andorra`, Qwen 4 35B | 98a925e1e | fix first |

## First pass

| # | Finding | Disposition |
|---|---|---|
| 1 | The change of T1 and T2 grows with time; no criterion tested it | Fixed in c57456084: heading, table by days between snapshots, claim text, `after_the_verdicts` in history-or-latest.json |
| 2a | The T1 entry lists 15 runs without a snapshot among the 58 and omits two | Refuted: docs/evidence/calibration/history/index.json maps its 68 runs, and no others, to the 58 snapshots. Boundary: runs outside that index are not named; the pinned collect.json is a retained run the entry names, which the registry rules ask for, and the scripts read the snapshots |
| 2b | Eight entries omit runs their record reads | Fixed in c57456084: 52, 6, 8, 14, 134, 32, 99 and 4 acquisitions |
| 3a | The 2026-11-30 placement at 151 passes the search on left-out operands | Fixed in c57456084: statement and boundary of the frame entry |
| 3b | The 2245 dt also hold 33 dt | Fixed in c57456084 |
| 3c | QB8 excess without gates sits in the pulsed trains, not the waits | Fixed in c57456084: README, entry, record by train |
| 4 | A center that stays in level 2 can give the leaves a common error | Fixed in c57456084: README and entry leave it open, with the split by prepared center. Boundary: the prediction file keeps its premise, since it was committed before the run |
| 4b | The shifted control has one pair at 3.8 errors | Boundary: the control was set to fail P1 and P2, and does; one of 36 pairs is reported in the record |
| 5 | Cached provider facts can go stale | Fixed in c57456084 for the self-test (cleared after each case). Boundary: a provider mutated between validate() and rendering is not a path of the program, where rendering follows validate() in one process |
| 6 | Three of seven links point to files without a result | Boundary: `documents` names the files of a claim, design and provenance included; the result stands in its `evidence` |
| 7a | The walk control uses later values | Fixed in c57456084: a second control from the first values, 2.75 and 3.19 |
| 7b | The last eight values do better than all | Fixed in c57456084: stated as a level that moves slowly |
| 7c | Values of qubits that the policy excludes enter the earlier values | Boundary: the predictor uses what was published; the scored value is admitted |
| 8 | A change of one dt inside the range of a folder passes played_timing --check | Fixed in c57456084: the record holds the sum of the played lengths |
| 9 | Program equality sits under circuit-conformance | Boundary: the nearest class of the schema; the boundary of the entry says what it leaves out |
| 10 | Entries without a replay gate | Boundary: an exploratory entry needs none by validate(); the scripts stand beside the records |

## Second pass

| # | Reader | Finding | Disposition |
|---|---|---|---|
| 11 | DeepSeek, andorra, Mistral | The table of changes by days shows no slow part of T1: a fixed level gives it too | Fixed: counted by qubit, 83 of 149 change more past 45 days than within 7 for T1 and 108 of 149 for T2. Two more pairs of spans give 90 and 92 for T1, so the text calls its drift not decided and states all three |
| 12 | DeepSeek | The photon entry omits 37 emulator runs, and its boundary omits 26 jobs without counts or spread | Fixed: 136 acquisitions, every group of jobs named. The two emulator jobs with enough events are no control, and the boundary says so |
| 13 | DeepSeek | The line entry omits 55 runs of the earlier corpus | Fixed: 189 acquisitions, from the inventory of the scanning script |
| 14 | DeepSeek, Mistral | Two changes of a length that cancel pass `played_timing.py --check` | Fixed: the record holds a sha256 over every name and length of a folder |
| 15 | DeepSeek | Four of the seven links point to files without the result | Boundary: `documents` names the files of a claim, design, script and provenance included. The statement in the brief, that they hold the result, was wrong |
| 16 | DeepSeek | The played-time entry does not count the folders without a plan | Fixed: four folders with 26 circuits named |
| 17 | DeepSeek | The admission rule could favor the history of a qubit | Refuted: with every qubit scored T1 gives 17 of 17 and a ratio of 0.79, now in the record |
| 18 | DeepSeek | A wrong share that changes during the job could give the covariance of a star | Refuted: a leaf and another in the next shot give 0.0004 (0.0002) and 0.0001 (0.0002) against 0.0064 and 0.0033 in one shot, now in the record |
| 19 | Mistral | The comparison of the stars quotes one kind of train of five | Fixed: the largest of the others, 0.00017 (0.00009), stands in the text |
| 20 | Mistral | The tomography entry is established while its model check fails | Boundary: a preregistered inference has no other status in the schema. It reports the decisions of the rule, and the failure stands in the statement |
| 21 | Mistral | The verdict on the walk control reads the control that uses later values | Boundary: the verdict stays as predicted. The control without later values stands beside it and is also above 1 |
| 22 | andorra | The band of H2 was tuned after the fact | Boundary: 3746d2764 commits the band before the script ran, but after the changes between the same snapshots had been read. The entry says so |
| 23 | andorra | Snapshots of one day can share a calibration | Refuted: a repeated value counts once in `series_of` |
| 24 | andorra | The check of a changed folder was not run | Run by DeepSeek: a change of one dt gives "differs" |
| 25 | agy, DeepSeek | The predictions D1 to D3 have wide bands and no term in time | Boundary: they stay as committed. The README says that none of them tests time |
| 26 | Mistral | Scatter that returns to a moving mean gives the same gain of the history | Fixed: named in the boundary of the entry |
| 27 | DeepSeek | Leaf covariance on QB16 does not depend on the prepared center, while the shots with all four wrong do | Fixed: both numbers stand in the README |

## The Advisor

The Advisor read d045a5b79 and confirmed rows 2a, 5, 17, 18, 20 and 21. Its findings:

| # | Finding | Disposition |
|---|---|---|
| A1 | Gates that the entries cite had not run | Fixed: all 17 run on the final head |
| A2 | "Only T2 drifts" rests on one of three cuts that were computed | Fixed: the record computes the three, and T1 reads "not decided" |
| A3 | Tests that the change can reach ran as a selection by hand | Fixed: `ci/pr_checks.sh tests` on the changed paths |
| A4 | Row 22 was graded too kindly | Fixed: row 22 and the boundary of the entry |
| A5 | No reader compared the new entries with those on record | Checked: no entry repeats one. The pair claim on the tomography states 0.832 inside a comparison of two runs; the new entry states the verdicts of one |
| A6 | The time before the change was read from `--write` | Fixed: `--check` timed on both commits |
| A7 | The id of the T1 entry asserted more than its statement | Fixed: renamed before the merge |

## The hosted round

Codex read eedf11432 and opened two threads. The hosted checks did not start, since the account is locked for billing; lint, types, spelling
and the tests ran locally and on the compute workstation.

| # | Finding | Disposition |
|---|---|---|
| H1 | A pair of snapshots in which few values changed has a 90th percentile of 0 and leaves the denominator unseen | Fixed: `later_snapshots.py` counts the changed values of each pair and scores every pair with one or more. No such pair exists here, since at least 93 percent of the values changed in every scored pair, so scores and ranges stay |
| H2 | The loops over qubits in `history_or_latest.py` run serially without a measured time | Fixed: the longest loop takes 19 ms, recorded in the script. A sorted median in place of `numpy.median` on the short lists took the script from 0.57 to 0.24 s with the same bytes |
