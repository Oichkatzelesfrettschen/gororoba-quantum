# Review reconciliation: the 8-bit integer per-clock gap (pull request 1435)

This record was written on 2026-12-25, after pull request 1435 merged as 896920787 without one.
- The brief beside this file is the agy brief as sent, with the local worktree path replaced by a description.
- The agy report was recovered from the reader's own session store, since the raw copy was deleted with its worktree.
- The dispositions come from the branch's commits, and each cited commit was checked to hold its fix.

The diff is 1,363 added lines, over the 300-line limit of tier T3. It took a shorter route than the T3 chain: the
owner named agy as the reader and approved merging without waiting on gates. No opencode reader and no hosted Codex
round ran. The required checks passed before the merge.

Readers:
- V: the Advisor, on 01889ee22. Its text is not readable in the session transcript, so its points are read from the
  commit that applied them.
- A: agy `gemini-4-neon-high`, started on cf3bec1c8. The branch moved during its run, so the runner reported exit 5;
  the report also reads 90e1ec733 and is complete.
- C: a Sonnet subagent that recomputed the numbers, on cf3bec1c8.
- F: an Opus subagent on the mechanism. It cites the text of 90e1ec733.
- D: a Sonnet subagent on prediction order and scoring, on f1ef82d2c.
- E: a Haiku subagent that searched the diff at cf3bec1c8 for private strings.

| Finding | Disposition |
|---|---|
| V: the record lists some rows' locked ratios and not all | Fixed in d70d7b8b3 |
| V: claims reach past the card they were measured on | Fixed in d70d7b8b3: scoped to the RTX 4070 Ti |
| V: H4 is scored as confirmed by a run that could not reject it | Fixed in d70d7b8b3, reworded in 423c2fd7d after D |
| V: the cycle arithmetic that refutes H1 is loose | Fixed in d70d7b8b3 |
| V: the L2 mechanism is stated too firmly | Fixed in d70d7b8b3: one reading, with the evidence against it |
| V: the shared card and the sudo profile are not disclosed | Fixed in d70d7b8b3 |
| A1: the locked L2-to-SM ratio omits the second launch, 0.972 | Fixed in 423c2fd7d |
| A2: the duration ratio cites one launch, 1.39-fold, and omits 1.43 | Fixed in part in 423c2fd7d; one sentence kept 1.39 alone until the commit that adds this record |
| A3: the revision precedes the commit of the RTX 4070 Ti records, and the JSON holds no wall-clock time | Fixed in 423c2fd7d: the record states the commit order |
| C1 (blocking): `sfu_sin` (0.989) is missing from the rows the shared card depressed | Fixed in 90e1ec733 |
| C2: 1,548 MHz is attributed to the wrong cycle count | Fixed in 90e1ec733 |
| C3: the profile table uses one of two launches, and the other shows no L2 plateau near 2.24 GHz | Fixed in 90e1ec733: the plateau reading is withdrawn |
| C4: "about 467 on both cards" does not fit 463.3 | Fixed in 90e1ec733 |
| C5: the FP32 ratio is 1.005, not 1.006 | Fixed in 90e1ec733 |
| F1 (blocking): the L2 ratio is too small to carry the loss | Fixed in f1ef82d2c: at most about 43 percent |
| F2 (blocking): DRAM latency in SM cycles is an unnamed rival | Fixed in f1ef82d2c, with its prediction committed before any sweep step; its listed step values were corrected in 3eafdb7d2, also before any step. Boundary: F also notes that the sweep separates the readings by the shape of the curve alone, since clocks and throughput percentages do not show where the stall cycles go. No stall counter was added |
| F3: equal DRAM percentages over unequal durations imply unequal traffic | Fixed in f1ef82d2c: stated, with `dram__bytes.sum` added to the sweep |
| F4: the RTX 4090 profile has no L2 or DRAM clock | Fixed in f1ef82d2c: it fits either reading |
| D1: "no surviving hypothesis predicted a different result" is wrong, since H3 was open | Fixed in 423c2fd7d |
| D2: H4's unfired rejection clause is not stated, and a later judgment is unlabeled | Fixed in 423c2fd7d |
| D3: H3 has no registered rejection clause | Fixed in 423c2fd7d: stated |
| D4: the 30 MHz condition is not reported | Fixed in 423c2fd7d |
| D5: the title claims more than the registered tests carry | Narrowed in 423c2fd7d, not fully fixed. Boundary: the title still states the clock reading. The later sweep measured the clock dependence at fresh steps, and the refutation of H1 still rests on a check that was not pre-registered, as the text says |
| E: no private host name, address, path, token or credential in the diff | No finding; its patterns are its own, and it ran no secret scanner |

The sweep that tests the two readings is recorded in pull request 1442, with its own review record in
[int8-clock-sweep](../int8-clock-sweep/reconciliation.md).

## Reader of this record

agy `gemini-4-neon-high` read 7bc92c8bf against the reports of A, C, D and F; the owner chose this single pass. The
runner reported exit 5 for branch-tracking entries in the shared git config; the report is complete.

| Finding | Disposition |
|---|---|
| Row F2 omits that the sweep cannot attribute the stall cycles | Fixed in the row, and stated in the sweep's open items |
| Row D5 calls a narrowed title fixed | Fixed in the row |
| The H4 sentence still says the clock dependence rests only on two runs | Fixed: scoped to the runs of that section |

It could not check reader E, whose report it was not given, or the text of V.
