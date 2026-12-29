# Brief: per-bin patch tables of sector 59 and the column band (gororoba-quantum)

Read first: the workspace AGENTS.md, then AGENTS.md of the worktree you start in ("Code Review Rules"). Work read-only: edit no tracked file and add no file to the worktree; never commit, push, stash, submit to a provider or start a cloud resource; spawn no subagents. Read no credential, key, token or login file and nothing of the private documents repositories. Run code with interpreter "$PYTHON" and GLIBC_TUNABLES=glibc.rtld.optional_static_tls=4096 (numpy, scipy, git, rg available); keep each computation under 5 minutes with scratch under TMPDIR, outside every repository. Draw no random number. The worktree is a sparse checkout: docs/evidence/tess-tglc-star-model, gororoba_quantum, ci and scripts are present.

Change under review: `git diff origin/main...HEAD` (8 commits). All paths are under docs/evidence/tess-tglc-star-model/.

- PREDICTIONS-post-gap-carrier.md and post_gap_patches.py: commit d1c9dd1b8, before the run.
- post-gap-carrier/patches-59.npz (tables[window, track, bin, field], frames[bin, field]), sector-59.json: the run and its reading (3a01d967e).
- post_gap_patches.py `columns` subcommand and post-gap-carrier/columns-59.json: written after the table was read (7bb101517, d4e4c411a).
- post-gap-carrier-results.md, README.md: results; CW-1 (the weighted column profile) is recorded at e8944fafa and its run follows that commit.
- An earlier reader's findings are resolved in this head: the self-test (17 mutants rejected), the window spread attributed to pixel weights, labels, numbers, forward and reverse tracks in sector-59.json `reported`. Read the head as it stands and look for what remains wrong.
- Context: bin-order-results.md, annulus_residual.py, gls_forced_recovery.py, gororoba_quantum/tess/gls_photometry.py and primitives.py, gls-bins/tno2-59-gls-gap.npz.

The cutouts are on a compute host, so `measure` and `columns` cannot rerun here; `--self-test` and `read ... --check` can, and the npz and JSON files are open to any computation.

## Claims (status, support, falsifier)

1. The prediction precedes the read. Status: measured. Support: d1c9dd1b8 holds the prediction and every band constant; `measure` prints the replay and support lines only. Falsifier: `git diff d1c9dd1b8..HEAD` changes the prediction or a band constant or a scored definition, or `measure` prints or branches on a scored quantity.
2. `window_patch(..., "both")` returns the patch and variance of `gls_matched_patch`, and the one-sided windows change the background frames alone. Status: tested on synthetic input and by the replay at 0 difference. Falsifier: an input where they differ, or a one-sided window that changes the validity rule in a way the text does not state.
3. `statistics()` and `verdicts()` implement the definitions and bands of the prediction text. Status: read. Falsifier: a definition in the text that the code computes differently (the sums, the medians, the power checks, the bands), or a verdict in sector-59.json that the bands do not give.
4. Every number in post-gap-carrier-results.md is a key of sector-59.json or columns-59.json, or follows from them by the stated arithmetic. Falsifier: a number that does not tie.
5. `smooth_amplitude` measures what the prediction says (the amplitude of a quadratic surface fitted to annulus pixels and continued over the core), and the kernel leak bounds its response to a compact source. Falsifier: a patch where it misreports, or a reason the statistic cannot separate a smooth surface from a band of columns.
6. The reading "a band of columns beside the track carries the common part" follows from columns-59.json and the table. Status: exploratory. Falsifier: the table or the profile contradicts it (for example the per-track amplitudes of patches-59.npz do not follow the columns), or another mechanism fits the same numbers better. Test it on the arrays.
7. The results label every post hoc statement as exploratory or hypothesis, and claim no detection and no remedy. Falsifier: one unlabeled post hoc claim.
9. CW-1 is scored as its recorded text says (e8944fafa), from columns-59.json and sector-59.json; the strap identification is labeled a hypothesis and its column arithmetic (square column c is one-based FFI column 943 + c; science column = FFI column - 44) is right. Falsifier: a CW-1 number or verdict that the files do not give, or an arithmetic error in the column mapping.
8. The self-test rejects wrong implementations of `window_patch`, `smooth_amplitude`, `frame_rows`, `column_profile`, `column_amplitude` and `verdicts`. Falsifier: a mutant it accepts, shown by running it.

## Questions

- Derivation: the prediction's step 2 (a stationary field gives no common part; a field-wide convex surface does) failed. State exactly which assumption fails and whether step 1 survives the earlier-side result (1.77).
- Mathematics: is the factor 2.82 between the column amplitude under equal weights and the measured common part explained by the weights, the two-sided median, or the median over tracks? Compute what the retained files allow.
- Weakest claim of the results, and what is missing in the questions they ask. What does patches-59.npz answer that the record does not ask (forward and reverse tracks, per-track spread, frames table)?
- Conjectures with a falsifier and a cheapest test are welcome.

Report ranked by consequence, each statement tied to a file:line, a command with its output, or a derivation, marked proved, computed, measured or hypothesis. Under 120 lines. End with a last line VERDICT: proceed or VERDICT: fix first.

The first pass read the same brief at 94485f830 without claim 9 and without the note on resolved findings.
