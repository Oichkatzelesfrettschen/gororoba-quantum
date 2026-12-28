# Adversarial review: core-paired net gain, the size rule and a sixteen-core run

You are an adversarial reviewer. Read to break the change below. Edit no tracked file, fetch nothing from the
network, start no provider job, spawn no subagent, read no credential file, and write scratch files outside the
worktree only. Use at most 6 CPU threads and no CUDA. Report a numbered list; each finding names the claim, the
evidence (file and line, a command you ran, a number you recomputed), a verdict (survives, refuted, unproven) and
what to do instead. End with `findings N`.

## The artifact

Worktree: the worktree of the reviewed commit (gororoba-quantum at 4b7394cf5). The change is
`git diff origin/main...HEAD`. Read `AGENTS.md` and `ci/AGENTS.md` first. Files:
`docs/evidence/tess-tglc-star-model/background-box-size/` (`background_box_size.py`: commands paired, calibrate,
subset, pilot; `PREDICTION.md` record 20 and its amendment; `RESULT.md` sections "Core-paired net gain and the size
rule" and "Boxes of 13 to 21 pixels on sixteen cores"; `tables/` and `tables-ccd4/` with `paired-core.tsv`,
`rule-calibration.tsv`, `pilot/`), `docs/evidence/tess-tglc-star-model/blind_search_ccd.py` (the size table gains 17, 19, 21),
`tests/test_tess_background_box_size.py`, `tests/test_tess_blind_search_ccd.py`,
`docs/archive/reviews/background-box-rule/` (the review of the design: five readers and a last reviewer; its
dispositions are data for you, not conclusions to repeat), one seed allocation and its draw.
Interpreter: the pinned CI interpreter; export `GLIBC_TUNABLES=glibc.rtld.optional_static_tls=4096`. Tests:
`sh ci/pr_checks.sh tests tests/test_tess_background_box_size.py` with PYTHON set.

Background: the blind search subtracts a box median (default 15 by 15 px) from each frame before a shift-and-stack
search. The study asks whether a smaller box makes faint moving sources more detectable. A search admits a peak
against the largest peak of a time-reversed pass. Each CCD has 64 search cores of 256 px, four faint injected
sources a core.

## Claims, each with its status, support and what would refute it

1. The core of a pixel is ((column - 45) // 256, (row - 1) // 256), the engine's label (status: checked against
   `blind_search_ccd.py`). Refuted by: an injection assigned to a core whose search did not hold it.
2. `core_gains` computes the stated statistic: per core, the mean log score ratio of the injections with a
   positive score at both sizes, less the log ratio of the reversed maxima; `mean_error` gives the standard error
   over cores (status: tested by hand cases). Refuted by: a recomputation from the retained tables that differs
   from `paired-core.tsv`; a dependence between the two terms or between cores that makes the standard error
   wrong by more than a fifth (cores share stars and frames; adjacent cores share a 24 px margin).
3. Dropping an injection that lacks a positive score at either size does not bias the gain toward small boxes
   (status: unproven; the result gives the counts: 2 or 3 of 64 on CCD 3, 7 to 12 on CCD 4). Compute the gain with
   the dropped injections bounded both ways.
4. The rule (`choose`): family 7, 9, 11; pass at t of 2.30; largest gain; a tie within 2.0 errors goes to the
   larger box; 5 by 5 is scored and never taken (status: tested). Refuted by: an input where `choose` returns a
   size the text forbids, or the text and the code disagree (read record 20, its amendment, the docstring and
   the constants).
5. The calibration (`calibration`, 2,000 resamplings of cores with one seeded generator): with no gain the rule
   keeps 15 by 15 in 0.973 (CCD 3) and 0.982 (CCD 4); with 7 by 7 raised by 0.02 it takes 7 in 0.677 and 0.525
   (status: retained tables recomputed by `--check`). Refuted by: a null world that is not a null (centering the
   pair gains keeps their covariance but a resampling of 64 cores understates the tail of a t statistic), a
   false-take rate above 0.05 under a null you construct another way (permuting size labels inside cores, for
   example), or a seed reused elsewhere.
6. The amendment was stamped before the sixteen-core tables were read, and commit 2fd234517 conforms the code's
   family to it (status: commit order `git log --format='%h %cI %s' origin/main..HEAD`). Refuted by: a rule or
   threshold that moved after a table it reads existed. State plainly what a reader can and cannot verify here.
7. The sixteen-core run: `subset` takes, as the peak of an injection, the largest snr peak within 2.0 px, as
   `admit3` of the engine does; `pilot` reads each size on the run's cores; the controls equal the retained
   tables (status: `pilot --check` exits 0 on both folders; the search outputs themselves are outside the
   repository). Refuted by: a mismatch between `subset` and the engine's `near_in`; a "retained" row that reads
   cores outside the run; a control that could not fail.
8. The predictions (a) to (d) of record 20 are scored as written and the count-against line is not met
   (status: tables). Refuted by: a line scored on another quantity, or an interval the table value falls outside.
9. The result text is proportionate. Attack each sentence of the two new sections against the table that should
   carry it, in particular "7 by 7 leads 9 by 9 on both CCDs", "the gain is on both CCDs, in the bulk of the
   null", "on CCD 3 the gain falls with every step of the box", and the paragraph marked "computed after the
   run, not retained" (recompute its six numbers).
10. The tests would fail on a wrong mechanism (status: 40 pass). Run mutations on a copy: the core map, the sign of
    the null term, T_PASS, T_TIE, the tie direction, the family, the restriction of "retained" rows to the run's
    cores, the near-in radius, the statistic filter of `subset` (snr against robust).
11. Repository rules hold: no local path, host name, session label or work-ledger id in tracked text; the new
    seed has its draw and allocation; a retained-table replay in the test file is cheap enough for the
    pull-request lane or carries the audit marker; the engine edit changes no result of an existing variant.

## Beyond the attack

Derive what the net gain should be for white noise plus a flat background (the box median of b^2 pixels adds
variance and removes a share of a source's flux): does +0.04 at 7 by 7 with a loss above 15 fit any simple model,
and what does the model predict for the optimum? State the weakest prediction of record 20 and why. Name the
smallest structural reason the gain might hold trivially (an identity of the statistic, a selection effect of
taking a maximum on each side, regression to the mean in the reversed maxima: the gain correlates 0.58 with the
log of the 15 by 15 maximum across cores). Say what is missing.
