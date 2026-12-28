# Brief: gororoba-quantum PR 1394, the Gram-moment levels record (scripts/cd_gram_moment_levels.py and its record)

Read first: <workspace>/AGENTS.md, then the sections "Comments, commits and pull-request detail" of
<gororoba-infrastructure>/workspace/reference.md and <gororoba-infrastructure>/workspace/reviews.md, then <worktree>/AGENTS.md, <worktree>/ci/AGENTS.md,
<worktree>/scripts/AGENTS.md and <worktree>/docs/PYTHON.md. Work read-only: change no file except your report; never commit,
push, stash, submit to a provider or start a cloud resource; spawn no subagents. You may run git, the pinned
interpreter "$PYTHON" (with OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1), and short Python checks; keep each computation
under 10 minutes and write scratch files only under <scratch>/scratch. Do not run `--check` or `--out` of the producer
(about 9 to 15 minutes on six cores); call its item functions on chosen inputs instead. Any random sample takes its
seed from docs/evidence/anu_qrng/draw-2026-12-23T183835Z.json (unused by the record), indices 0 to 1023; name the
indices you use.

Material: worktree <worktree>, branch cd/gram-moment-levels, head aafc95ac2. The change is
`git diff origin/main...HEAD` there: predictions committed alone first (e915a43b7), then the producer, its test, the
record, its README, 17 ANU draw files, their ledger rows, two gate entries and a map row (aafc95ac2). The producer
imports the merged and digest-bound scripts/cd_gram_chebyshev_moments.py unchanged.

## Claims under review (each is a claim, not a fact; justify or falsify it)

1. The predictions in docs/evidence/cd-gram-moment-levels/predictions.md were fixed before the draws and the producer,
   and the producer decides each prediction exactly as written there (support rule, consumption order, levels, sizes,
   degrees, thresholds, the L1c branch rule). Status: computed. Support: git log, the producer's `verdicts`.
   Falsifier: a threshold, inequality direction, level set or branch condition in the code that differs from the text.
2. The cursor implements the predicted support rule (bytes high first at n <= 8, dropped pending byte before n > 8,
   v mod 2^n at 9..16, (65536 v + w) mod 2^n above 16, repeats skipped, order L1, L3, L4, L2). Status: computed.
   Support: `Cursor`, `drawn_items`. Falsifier: any input where the code reads a different index sequence.
3. The lambda brackets are sound: at n <= 9 exact bisection on the radical of the charpoly; at n >= 10 the lower end is
   an exact Rayleigh quotient of an integer vector (a true lower bound on lambda) and the upper end is a float Lanczos
   value moved outward by 1e-4 grid units. Status: lower ends proved by construction, upper ends float. Support:
   `largest_root_floor`, `lanczos_bracket`. Falsifier: a lower end above the true lambda, or a support where the
   Lanczos upper end is below lambda by more than its offset (compare with an exact method at n <= 9, or dense eigh).
4. README statement 1: lambda / m shows no bound on the tested levels; the saturating fit is rejected by the L1c rule.
   Status: computed plus inference. Support: result.json lambda.summary. Falsifier: a fit or holdout sum that the
   record mis-states, or a README sentence stronger than the rule (for example a claim about n > 20).
5. README statement 2 (gap ratios): exact levels, fourth powers on all 1200, means and the offset against the
   exploratory sample. Status: computed. Support: `gap_item`, `ratio_mean`, result.json gap. Falsifier: a ratio that
   counts degenerate or integer levels wrongly, or a comparison with Atas et al. 2013 that misreads that table.
6. README statement 3 (truncation and normalization). Status: computed. Support: `truncation_item`, `truncation`,
   `rho_star`. Falsifier: a truncation degree that differs from the merged rule, or a normalization N_J that is not
   sum_{j<=J} |t_j| (M_1/m^2)^j.
7. README statement 4 (second moment): the block decomposition by d = u xor v is exact and equals enumeration; the
   floor ratio and mu are as tabled; mu = 2^(1+n-rho) is exploratory and its mechanism a hypothesis. Status: computed
   (record) and hypothesis (mechanism). Support: `block_item`, `moment_combine`, the self-test control at n = 5.
   Falsifier: a block that omits letters, a wrong sign convention, a floor ratio below 1, or mu computed on the wrong
   operator.
8. Every README sentence that states a number of the record has a `require` in `validate`, and the self-test
   controls each fail on a mutant. Status: computed. Falsifier: a stated number without a check, or a control that
   compares a value with itself.
9. Repository conformance: the ledger rows in docs/evidence/qrng_seeds/allocations.json describe the indices read; the
   gate entries in ci/gates.json follow their neighbors; the test file is bounded; the README follows the voice rules.
   Status: computed. Falsifier: a ledger reason that mis-states the indices (the record reads 16,153 values: all of
   draws 1 to 15 and indices 0 to 792 of draw 16), or a gate entry that cannot run.

## Questions to answer

- Is any README claim stronger than the record supports? Name the sentence and the narrower wording.
- The operational choices made after the predictions (outward offset of the float bracket ends; skipping a support with
  fewer than three levels after integer removal): do they change any verdict, and are they stated?
- Conjecture where nothing is posited: the dependence of mu on the difference rank; the reason m is always an integer
  level; the gap-ratio offset. Each conjecture with its falsifier and cheapest test.
- Defects: code, claims and records, with file:line.

Report ranked by consequence, every claim tied to a file:line, a command with its output, or a theorem name, each
marked proved, computed, measured or hypothesis. Print it as your answer, under 200 lines.
