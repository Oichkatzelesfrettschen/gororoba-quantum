# Review record: the bin-shuffle null on the 189-bin cube

Pull request 1349, branch `codex/tess-shuffle-observation`. Tier T3 (over 300 changed lines). First pass: agy on gemini-4-neon-low, Savant and
Nemotron. Second pass, chosen by the owner: Grok, Kimi and a free Savant run on `brief.md`. The Advisor read last, at 92ea67b65.

## First pass

| Reader | Finding | Disposition | Evidence |
|---|---|---|---|
| Neon 1 | summarize accepts a non-finite reference or score from a direct caller | survives, fixed in 2f2c5ada5 | summarize raises ValueError; tested with nan and inf on both inputs |
| Neon 2, Savant 2 | the adjacency list and the correlation are untested; a doubled list passes | survives, fixed in 2f2c5ada5 | 84 pairs and a nonconstant correlation are asserted against np.corrcoef; the mutants `a != b` and a constant nan fail |
| Neon 3 | a wrong sign on the second score image passes | survives, fixed in 2f2c5ada5 | the one-step test asserts all three images; the mutant fails |
| Neon 4 | an infinite score is untested | survives, fixed in 2f2c5ada5 | `isnan` in place of `isfinite` fails |
| Neon 5 | the dated reading names a branch for the 2-adic prediction | boundary | the file is a dated record of its writing time; the README table links the merged prediction |
| Neon, wider than its test | 2,499 full-space supports have no test | boundary | the count is the record of RESULT-T6.md; the acting session recounted it on an independently built table (2,499 of 32,385 pairs) |
| Neon conjecture, Savant conjecture | the four unit maxima of a core are correlated beyond the design | refuted | exchangeability with one shared reference already gives intraclass correlation 1/3 against 0.26 observed; on the 448 files the unit maxima correlate at 0.13 (unsigned) and -0.09 (signed), k_c with the reference at 0.65 and 0.75 |
| Savant 1 | every band assertion sits at a mean of 0.5, so an unconditional "holds" passes | survives, fixed in 2f2c5ada5 | eight counts at the band edges, both sides; the mutant fails |
| Savant 3 | "at every level" has no argument | survives, fixed in 2f2c5ada5 | the README cites the theorem negSign_xor_right of gororoba-math by path, sha256 and commit |
| Savant 4 | the 448-file path and a missing file are untested | survives, fixed in 2f2c5ada5 | main runs on 448 synthetic files and stops on a removed one |
| Savant 5 | the reading adds an admission condition; its date is later than its README copy | boundary | the file states both times and changes no registered rule |
| Savant 6 | the zero-divisor test asserts no nullity | survives, fixed in 2f2c5ada5 | rank 12 of 16 is asserted for both signs |
| Nemotron 1 | variances 0 and 2 against a test that reads 0 and 4 | refuted | the test reads twice the covariance |
| Nemotron 2 | the 127-realization sentence is wider than the support test | refuted | the sentence is conditional on a family that proves exchangeable, and its counts are arithmetic |
| Nemotron conjecture | the shift follows the 2-adic valuation of the unit | open, not claimed | all four units are odd; no scored unit separates it |

## Second pass

| Reader | Finding | Disposition | Evidence |
|---|---|---|---|
| Kimi 1 | the README states the rejection without the core-independence premise of the band | survives, fixed in a837c5cce | the README names the premise and the 0.354 sd of full dependence |
| Kimi 2 | the retained result omits the tie count | survives, fixed in a837c5cce | the erratum states 0 ties in each family |
| Kimi 3 | the Gaussian probabilities need a zero mean | survives, fixed in a837c5cce | "centered" |
| Kimi 4 | the file test passes for a reader that broadcasts one core | survives, fixed in a837c5cce | core-dependent scores; the broadcast mutant fails |
| Kimi 5 | a dated prediction writes 0.594 as inclusive | boundary | dated text; no count gives that mean |
| Kimi conjecture | same-core association across families beyond the reference | open, not claimed | exploratory lead |
| acting session and the record's author | the cube holds 189 bins, not 140 | survives, fixed in a837c5cce and 4d6b0ae2e | ERRATUM-T4-bin-count.md; no independent reader has read it |
| Savant b 1 | the erratum's arithmetic holds | no finding | recomputed by the reader |
| Savant b 2 | the README quotes the deviations without the core-independence premise in its table | survives, fixed in ffb6ef50e | "under independent cores" in the table row |
| Savant b 3 | the 2-adic prediction holds only as two inequalities, which any narrowing satisfies | survives, fixed in ffb6ef50e | the README row says so; the widths are not recomputed (erratum) |
| Savant b 4 | a reader without its rank or statistic filter passes | survives, fixed in ffb6ef50e | three decoy rows; the three mutants fail |
| Savant b 5 | the half rule at equality is untested | refuted | no bin count from 2 to 512 has a label that keeps exactly half |
| Savant b 6 | 16 rows of stamps.tsv are unnamed | survives, fixed in ffb6ef50e | the erratum names their range |
| Savant b conjecture, Grok conjecture | the retained-bin set, not the sign, sets the fraction; units 83 and 121 drop the same bins yet differ | open, not claimed | the controls of MATH-453 test it under their own prediction |
| Grok 1 | the result file's operating sentence still uses 140 bins | survives, fixed in 92ea67b65 | a correction beside the dated sentence |
| Grok 2 | the erratum misstates what the result says of unit 127 | survives, fixed in 92ea67b65 | reworded |
| Grok 3, 5 | the lost-image, mirror, time-axis and lag numbers have no script | survives, fixed in 92ea67b65 | t4_bin_checks.py prints them from the cube |
| Grok 4 | 189 bins against 190 in another record | refuted | the 190 bins are those of CCD 4; the CCD 3 cube holds 1,124 accepted frames in 189 bins |
| Grok 6 | a tie counted below in the per-unit fraction passes | survives, fixed in 92ea67b65 | the tied fraction 55/56 is asserted; the mutant fails |
| Grok, README | "192 retain 122 to 128" covers two values only | survives, fixed in 92ea67b65 | 64 retain 128 and 128 retain 122 |
| Advisor 1 | the correction in the result file overstates the lost-bin route | survives, fixed with this record | unit 9 loses no supported image, and the signed order does not follow the count |
| Advisor 2 | two named mutants had not been rerun | survives, fixed with this record | eleven mutants run, all fail |
| Advisor 3 | the window-edge margin is not in the script | survives, fixed with this record | the erratum says so |
| Codex (hosted round on 82b5aa2ae) | t4_bin_checks.py computes 840 independent tracks per core in a serial loop | survives, fixed | parallel.ordered_map; the printed figures are unchanged |

The cause of the low maxima stays open.
