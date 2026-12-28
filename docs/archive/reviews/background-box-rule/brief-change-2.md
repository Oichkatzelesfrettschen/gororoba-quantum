# Later reader: the resolved head of the box-size rule change

You read the head that exists after a first adversarial reader's eleven findings were resolved. Read to break it, and
then read it through four further lenses (derivation, mathematics, weakest prediction, what is missing). Edit no tracked
file, write scratch files outside the worktree only, fetch nothing from the network, start no provider job, spawn no
subagent, read no credential file, use at most 6 CPU threads and no CUDA. Report a numbered list; each finding names the
claim, the evidence (file and line, a command you ran, a number you recomputed), a verdict (survives, refuted,
unproven) and what to do instead. End with `findings N`.

## The artifact

The current directory is a worktree of gororoba-quantum at the reviewed commit. The change is
`git diff origin/main...HEAD`; the part made after the first reader is `git show HEAD`. Read `AGENTS.md` and
`ci/AGENTS.md` first. Files: `docs/evidence/tess-tglc-star-model/background-box-size/` (`background_box_size.py`,
`PREDICTION.md` record 20 with its amendment and note, `RESULT.md` sections "Core-paired net gain and the size rule"
and "Boxes of 13 to 21 pixels on sixteen cores", `tables/` and `tables-ccd4/`), `tests/test_tess_background_box_size.py`,
and `docs/archive/reviews/background-box-rule/reconciliation.md`, whose last section lists the first reader's findings
and their dispositions (data for you: check them, do not repeat them). Tests:
`PYTHON=python3 sh ci/pr_checks.sh tests tests/test_tess_background_box_size.py` (set PYTHON to the interpreter that
has the repository's packages; export `GLIBC_TUNABLES=glibc.rtld.optional_static_tls=4096`).

Background: a blind search for slow moving bodies subtracts a box median (default 15 by 15 px) from each TESS frame
before a shift-and-stack search, and admits a peak against the largest peak of a time-reversed pass. A CCD has 64
search cores of 256 px with four faint injected sources each. The net gain of a box size over 15 px is, by core, the
mean log score ratio of the core's injections less the log ratio of the core's largest reversed peaks; its error is the
spread over cores. A rule written before the last run takes a size of 7, 9 or 11 px that passes at 2.30 errors, with a
tie within 2.0 errors going to the larger box.

## Claims of the resolved head, each with support and what would refute it

1. `filled_gains` and `missing` (paired-missing.tsv) do what their docstrings say, and the conventions are fair: an
   injection scored at one size alone takes the smallest score the other table prints; one scored at neither counts
   as no net gain; `tip_score` is the largest score, on the hundredths grid, at which t falls under the bar. Refuted
   by: a recomputation that differs from a row; a convention that favors the small box more than the text admits
   (the docstring concedes that the table's smallest score is not the end of the core's own list); a t that is not
   monotone in the scanned score so that "largest" misleads; a "none" or "under" printed in the wrong case.
2. The sentence of the result that the gain of 7 by 7 "does not rest on" the dropped injections is proportionate to
   paired-missing.tsv on both CCDs. Refuted by: a plausible score for the five (or seven) injections under the tip.
   Their scores at the larger size are in `tables-ccd4/injections-grid7-b15.tsv` and `-b9.tsv`; say how far a score
   may fall between sizes from the paired injections' own distribution of log ratios.
3. The sign-flip world of `calibration` is a valid null for this rule and the first four rows of each
   rule-calibration.tsv keep their bytes (`git show HEAD -- '*rule-calibration.tsv'`). Refuted by: a dependence the
   sign flip breaks that the rule relies on, or a draw order that changed.
4. The disposition of finding 4b: for gains that add over the same cores, a lead of 7 over 9 and of 9 over 11 at 2.0
   errors each implies a lead of 7 over 11 at 2.0 errors or more, since the standard error of a sum is at most the
   sum of the standard errors. Refuted by: a counterexample with additive per-core gains, or a retained table where
   the gains fail to add by enough to matter.
5. `failed_controls`, the core-set check of `pilot` and the core-set check of `subset` fail closed, and the command
   exits nonzero after writing where a control fails. Refuted by: a control file or core layout that passes wrongly.
6. The identity in the result: with reversed maxima of equal spread at the two sizes and correlation rho, the net gain
   of a core correlates with the log of its 15 px maximum at sqrt((1 - rho) / 2); measured 0.58 and 0.57 against 0.58.
   And the share of the sixteen-core swing it accounts for (+0.007 of +0.030; -0.013 of -0.040). Refuted by: an error in
   the algebra (the injection term is taken as uncorrelated with the maxima: measured +0.02 and -0.04), or a recomputed
   number that differs.
7. The "Order of events" paragraph states only what can be known: push times come from the hosting service's log
   and run times from a run log outside the repository, neither of which you can read; the commit times are in
   `git log --format='%h %cI %s' origin/main..HEAD`. Say what a reader of the repository alone can and cannot check,
   and whether the paragraph claims more.
8. Every new or changed sentence of the two result sections is carried by a table. Attack each against its table.
9. The tests added at HEAD fail on a wrong mechanism. Mutate a copy outside the worktree: the three conventions of
   `filled_gains`, the bar chosen per pair, the direction and grid of the scan, each condition of
   `failed_controls`, the sign world's use of the measured (not centered) gains.

## Further lenses

- Derivation: for a frame of white noise plus a background whose autocovariance falls off over a few pixels, derive
  the signal kept and the noise left by subtracting a b by b box median (or mean, and say what the median changes) and
  matched filtering with a compact point-spread function. Does a gain of +0.04 at 7 px that turns to a loss of 0.015 above
  15 px follow, for which correlation length and share, and where is the optimum? What would the same model predict
  for a wider point-spread function (another camera)?
- Mathematics: is the net gain an estimator of the change of search depth at a fixed false-alarm rate? State the
  conditions (the null scales with the core maximum; the tail shape is unchanged) and which retained numbers speak to
  each. Name the smallest identity or selection effect that could produce a positive net gain without a real one.
- Weakest prediction: of record 20's lines and the rule's conditions, which could not have failed, and what sharper
  line should the next CCD's record carry?
- What is missing: a control, a table, a test, a statement.
