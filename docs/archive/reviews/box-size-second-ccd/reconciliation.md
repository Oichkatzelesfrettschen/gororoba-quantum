# Review reconciliation: box sizes on a second CCD

First reader: agy, gemini-4-neon-high, on the host in a detached worktree, on the brief beside this file, at commit
5f93148f2 (exit 0, nine findings). Second reader: OpenCode Go, iceman-contributor-free, on a second-pass brief that
carried the dispositions below and asked for the derivation, the weakest prediction and what is missing, at commit
a2995b48a (exit 0, four findings). Raw reports are in the ignored local review directory of the primary checkout.

## First reader

| Finding | Disposition | Evidence and fix |
|---|---|---|
| A1. mypy fails on the fixed-track test with its subject | survives, fixed | The table rows of the test are typed as tuples; mypy passes under both interpreters |
| A2. RESULT.md gives Chaos 10.99 at 7 by 7 | survives, fixed | `tables-ccd4/peaks-b7.tsv` has 10.9847 at (1220, 230); 10.99 is the 9 by 9 value |
| A3. The score ratio between the CCDs is given as 0.82 to 0.85 at two sizes | survives, fixed | Medians by factor give 0.81 to 0.85 at 7 by 7 and 0.84 to 0.85 at 15 by 15 |
| A4. A limits sentence says the readings of record 12 are tested on no data | survives, fixed | Record 12 tests the weight ratio, the band and the far shell on CCD 4; the paired peaks stay untested |
| A5. `fixed_track_stack.table` lets a NaN sum pass its comparisons | survives, fixed | A finite check on the five sums of both sizes and on the search score, with six test cases |
| A6. No test holds the control rows of `catalog-check.tsv` | survives, fixed | The controls equal the bodies of the fixed-track table at snr 5 or more, each at its largest peak, with rates under 12 arcsec an hour |
| A7. The CCD 4 tables lack the row counts and cross-table invariants | survives, fixed in part | Counts, and the threshold of every shell equal to the largest shell threshold, the largest listed reversed peak and the largest core maximum, on both CCDs. Boundary: a shell's own threshold is the largest reversed peak of the listing by shell (`shell_maxima` of the engine), which the retained peak tables do not hold, so the injection flags alone hold it |
| A8. The rounding window at T has no test; `gumbel_fit` accepts a NaN or an infinity; its docstring reverses the direction of the fixed-point map | survives, fixed | A hand-built size with T at 7.1297 and scores at 7.130 and 7.131; a finite guard with three test cases; the docstring states that the right side rises as b falls |
| A9. A separation of 116 arcsec is attributed to a peak | survives, fixed | The 115.9 arcsec of `catalog-check.tsv` is from the body's catalog position; the peak lies 5 pixels away |

Eight mutations fail the tests after the fixes: the rounding guard at T, the finite guard of the fit, the largest reversed
peak of two peak tables, three changes of a control row and the finite check of the fixed-track table.

## Second reader

| Finding | Disposition | Evidence and fix |
|---|---|---|
| B1. The law of record 19 assumes 64 independent draws of one Gumbel law, which cores that differ in their stars do not supply; "half the time" is an exchangeability statement | survives, fixed in the text | The limits name the assumption and say that T, the spread of R and the 13 to 21 injections it moves are values of that model; the sentence on the forward maximum now reads "under a null that is symmetric in time". No refit by core is added |
| B2. A changed body name in `catalog-check.tsv` leaves the tests green | refuted for the control rows, fixed for the setting rows | A control row renamed from (2010 WD81) fails the test added for A6; a test now holds the four setting rows with the one body the catalog names, and a renamed setting row fails it |
| B3. Line (c) of record 18 could not fail on CCD 4 | survives, fixed | RESULT.md says that the line held at zero and that its ceiling of 2 came from the counts of CCD 3, so it carries little weight |
| B4. The sums over both CCDs and the rule of record 17 are prose alone | survives, fixed | A test recomputes 226, 237, 255 and 221, 260, 252 from the retained tables and applies the rule (7 by 7 at R, 9 by 9 at T; 15 by 15 on CCD 4 alone by the rule of record 5) |
| B5. Remarks: line (c) of record 17 is anchored to the CCD 3 values; the non-blind status of five of the six values at T is implicit | true; the first stands as recorded, the second fixed | Record 17 names CCD 3 as the source of its intervals; RESULT.md now says the other five values at T were computed after their data |

The reader recomputed the percent rise of R, both rows of sums, the place of R in the law at three sizes and the score
ratios by factor, and confirmed each; two of its three mutations failed the tests and the third is B2.

## Last reviewer

The Advisor read both tables against the tables and code and confirmed the thirteen dispositions. It grounded the
boundary of A7 in the engine (`shell_maxima` over the listing by shell) and the attribution of B2 (the control-row
comparison includes the body name), and asked for two changes, both made: the sentence on line (c) of record 18 now
says that the line held at zero with a ceiling taken from CCD 3, and the raw reports are filed in the ignored review
directory.

## Hosted round

One hosted Codex round on dc9b017e8, two findings, both fixed.

| Finding | Disposition | Evidence and fix |
|---|---|---|
| C1. `targets` accepts a pass that lost a core table, so a largest reversed score and the peak counts read short | survives, fixed | A pass is refused unless its core tables fill a rectangle of cores from 0, 0, and the reversed and grid7 passes unless their cores equal those of the forward pass; four cases in a test. Boundary: a row or column of cores absent from all three passes alike is not detected, since the search writes no count of its cores |
| C2. The match of 256 injections against 12,800 grid7 peaks is a serial loop of 0.5 s | survives, fixed | The peaks are held by cell of 4 pixels and an injection reads nine cells: 9 ms on the build host at that size, stated in the docstring. A test compares the match with the scan of the whole list, ties included, and the targets of the retained CCD 4 search (2,379, 20 injections without a peak) are equal before and after |
