# Reviews of the label shifts on ibm_kingston, the level check on Garnet and the herald share

Subject: gororoba-quantum pull request 1521, tier T3, which holds the former pull request 1520. The reviews of the two cases before their jobs are summed up in their CASE files; this record holds the reads of the results.

**Brief.** Recompute every number of the two RESULT files and of docs/evidence/iqm-garnet-herald-share from the raw data; name each sentence that says more than its evidence; check that the cases keep their approved bytes, that the gates fail on altered records, and that the plan check admits no wrong family.

## Gemini 4 Neon (high), Garnet at 79a597bb6: fix first

| Finding | Disposition |
|---|---|
| The correlations of the copies take 0 as the reference on every qubit, which turns the sign for circuits that should read 1 | Fixed at 487bf3c81: each circuit has its own reference; QB13 goes from 0.34 to −0.45, QB8 from −0.36 to −0.27 |
| "At least 0.99 of the variance stands with the circuit" compares insensitive circuits with sensitive ones | Fixed: withdrawn, and the question stays open |
| The second test cannot see an error that acts alike on 0 and 1 | Adopted: stated, and whole bit strings are compared as well |
| The pairs of coupler circuits hold a plain offset between an ideal 0 and an ideal 1 | Adopted: 0.037, and 0.036 of scatter without it |
| A deaf share of 0.11 is refused without an error on the limit of 0.103 | Fixed: the error stands beside it, and 0.11 is not excluded |
| 0.90 for level 2 is the reading of a mixture; the swap share lacks its error and its bias | Fixed: about 0.93, 0.78 ± 0.01, and about 0.75 if the empty preparation holds level 1 |
| Shots of 4,000 are assumed where the coupler check took 4,800 | Fixed: read from the run |
| 0.1755 is printed as 0.176 | Fixed: 0.175 |

## Gemini 4 Neon (high), Kingston at dda08d78f with the uncommitted result: fix first

| Finding | Disposition |
|---|---|
| The claim on Garnet says that the vote reads the kernel dimension; the script compares votes with the ideal table | Fixed: claim and overview say what the script does |
| "The plain circuit is the weakest choice, in both jobs" fails on placement 109, and on 143 in the first job | Fixed: withdrawn; it is the greatest risk on a bad placement |
| The ratios divide by the frame part alone | Fixed: label part included |
| Each cell stands in units of its own contrast, which raises the ratio at 53 | Adopted: the ratios in plain contrast stand beside them |
| 0.16 and 0.05 are root mean squares, not the worst label, and hold neither shots nor the label part | Fixed: stated, with the greatest shifts |
| "No shots on copies" is too strong | Fixed: copies pay as a watch for drift, and where circuits are dear |
| Placement 67 alone gives 0.67, 0.08 and 0.25 | Fixed |
| 0.971 in the first job mixes cells with and without an echo; with an echo it is 0.914 | Fixed |
| The second prediction follows from the first | Adopted: stated in the result |
| CASE.md was edited after the approval | Fixed: both cases have their approved bytes |
| The claim on the IBM jobs names a fifteenth job and pins none of the fourteen | Fixed |
| The self-test of sign_decode.py runs in no gate | Fixed: it runs in core-a5-kernel-sign-vote |

## Iceman, Garnet at 11f70af6f: ready

| Finding | Disposition |
|---|---|
| Under the same assumption the limit on a deaf share is tighter, 0.061 | Partial: a narrow limit is printed with its formula, 0.075. The value 0.061 counts the deaf share twice, since the observed 0.795 already holds it |
| The center dropout record says pulses where the new one says circuit or frame | Boundary: the older record defines its two causes in these words |

## Iceman, Kingston at a677620e0: fix first

| Finding | Disposition |
|---|---|
| The ratios of the brief differ from the data; the "no copies" rule lacks its boundary | Boundary: the brief quoted an older text; the result already held the right ones |
| Placement 67 alone gives 0.07 and 0.26 | Refuted: the unrounded parts 0.000444, 0.003853 and 0.001455 give 0.077, 0.670 and 0.253 |
| The 1.1 and the 0.2 belong to different labels | Fixed: each is named as the greatest of any label |
| "Belongs to the frame" is a reading of a variance split | Boundary: the claim names the source as open |
| No repeat on a second day | Boundary: stated as a limit |

## Iceman, whole change at 09c96ad45: fix first

The paid row of the T3 order was closed, its weekly allowance spent, and the script went on to this free one.

| Finding | Disposition |
|---|---|
| The limit of 0.075 cannot be derived from the text | Fixed: the formula is printed; the value holds |
| The sentence on the missed readout figures is an account and no datum | Fixed: it now names what the case lacks |
| `kernel_echo_frames_check.py` refuses a plan of this family when `--family` is left out | Boundary: it refuses and never admits; the case gives the full command |

## Codex, hosted, 9b8f05236

| Finding | Disposition |
|---|---|
| The permutation trials run serially | Fixed at 14851cd75: drawn in order, evaluated through parallel.py, same bytes |
| A test replays a retained job in the nightly suite | Fixed at 14851cd75: removed; its gate holds the replay |

## Advisor

First read, at a677620e0: not done. It asked for the tier, the T3 reader, the hosted round, one merge order for the two pull requests, and the disposition of each finding. All are met; the two requests are one.

Second read, at 14851cd75: not ready. It asked for the causes of two red checks, this record, the ratios in plain contrast and a run of the touched tests. Both red checks fail on main in the same way.
