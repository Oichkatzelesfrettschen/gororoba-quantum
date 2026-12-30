# Brief: gororoba-quantum PR 1349, what a Cayley-Dickson XOR-shuffle null can and cannot establish

Read first: the workspace AGENTS.md, then AGENTS.md of this repository ("Code Review Rules" especially). Work read-only: change no file; never commit, push, stash, submit to a provider or start a cloud resource; spawn no subagents. You may run git, rg and python3 (numpy present) for checks under 2 minutes each, writing only to a scratch directory outside every repository.

Material: this worktree, branch codex/tess-shuffle-observation at 4d6b0ae2e. The change is `git diff origin/main...HEAD` (also saved as docs/local/briefs/pr1349.diff): docs/evidence/tess-tglc-star-model/cd-shuffle-null/{README.md,AMENDMENT-T4-full-reading.md,t4_full_analyze.py} and tests/test_tess_cd_shuffle_null.py. Code under test: docs/evidence/tess-tglc-star-model/blind_search_ccd.py (cd_shuffle, apply_cd_shuffle). Records it must agree with: AMENDMENT-T4-full.md, ERRATUM-T4-full.md, PREDICTION-T4-full-2adic.md, RESULT-T4-full.md in the same directory. Sign convention: gororoba_quantum/cd_core.py.

## Findings so far (first pass: agy Neon low, Savant, Nemotron)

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
| Kimi 1 | the README states the rejection without the core-independence premise of the band | survives, fixed in a837c5cce | the README names the premise and the 0.354 sd of full dependence |
| Kimi 2 | the retained result omits the tie count | survives, fixed in a837c5cce | the erratum states 0 ties in each family |
| Kimi 3 | the Gaussian probabilities need a zero mean | survives, fixed in a837c5cce | "centered" |
| Kimi 4 | the file test passes for a reader that broadcasts one core | survives, fixed in a837c5cce | core-dependent scores; the broadcast mutant fails |
| Kimi 5 | a dated prediction writes 0.594 as inclusive | boundary | dated text; no count gives that mean |
| Kimi conjecture | same-core association across families beyond the reference | open, not claimed | exploratory lead |
| acting session and the record's author | the cube holds 189 bins, not 140 | survives, fixed in a837c5cce and 4d6b0ae2e | ERRATUM-T4-bin-count.md; no independent reader has read it |

Check each fixed row against the source, test the evidence of each refuted row, then read the whole resolved change for what no earlier reader found. Report a resolved finding again only with new evidence that its disposition fails.

Order of work: write your first draft of the report within 10 minutes of starting, then improve it. Read at most 12 files. Run at most 6 short commands. The run is stopped after 40 minutes, and a run without a report counts for nothing. End with the full report as your final message.

Priority: ERRATUM-T4-bin-count.md and the README changes that follow from it. Test each number in the erratum table with cd_shuffle at 189 bins.

## Claims under review (each is a claim, not a fact; justify or falsify it)

1. The signed gather reads y_q = sign(p,q) x_(p XOR q), and on column vectors implements A = P L_p^T P^T = -P L_p P^T for nonzero p; A squared is minus the live-bin mask, and the unsigned version squares to plus the mask. Falsifier: a p, n or convention for which a sign or a transpose is wrong.
2. For n observed bins the labels whose XOR preserves the prefix 0..n-1 form a group of order 2^v2(n). At n = 140 only 1, 2, 3 are nonzero, all three pairs anticommute on 256 coordinates, and of 2,499 full-space two-term isometry supports exactly three survive the crop with the fixed 1/sqrt(2) normalization. Falsifier: a counterexample n or label, a different count, a survivor outside the three, or a step of the written argument that does not follow (the "unit column norms" sentence, the free-action step).
3. Per-bin output variances of (L_i +- L_j)/sqrt(2) are all one and cannot see the kernel; the paired off-diagonal entries are 0 or +-2 in C, giving directional variances 0 and 2 and nullity d/2 for d nonzero rows. Falsifier: a pair with another entry size or a nullity that differs.
4. The T4 statistic is a necessary condition only: the middle-rank construction gives a pooled mean of exactly 0.5 with the reference never largest. Falsifier: a flaw in the construction, or a sentence that draws more than that from it.
5. t4_full_analyze.py after the change returns the counts the RESULT-T4-full.md table states, refuses a missing, duplicate or non-finite score, counts a tie as not below, and reports ties. Falsifier: an input it wrongly accepts, a statistic whose definition moved from the registered one, a test that passes for another reason than the one given.
6. AMENDMENT-T4-full-reading.md is dated during the run and changes no registered core, unit, statistic or band; its README links and the T4 table row agree with RESULT-T4-full.md. Falsifier: a sentence that rewrites a registered rule after the fact, a wrong count or probability, a stale statement now that the result is on main, or a wrong date.
7. A static-image residual can survive on a moving track (the four-bin example), so pairwise cancellation holds for equal residuals at the same pixel only. Falsifier: the example computed by hand gives another value.

## Questions to answer

- Which statement in the README is wider than what its test or argument decides?
- Which new test would still pass with a wrong implementation? Name the mutant.
- Conjecture where nothing is posited: what structure do the shuffle maxima suggest that no record states? Give its falsifier and cheapest test.
- Defects in code, claims and records, with file:line.

Print the report as your answer, ranked by consequence, every finding tied to a file:line or a command with its output, each marked proved, computed, measured or hypothesis. Under 120 lines.
