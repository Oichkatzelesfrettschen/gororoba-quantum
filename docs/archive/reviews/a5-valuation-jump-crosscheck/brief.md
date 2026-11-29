# Brief: gororoba-quantum PR 1071, valuation_jump_crosscheck.py against the surreal_algebra_py binding

Read first: the workspace AGENTS.md, then the sections "Comments, commits and pull-request detail" and "Reviews and merges detail" of workspace/reference.md (gororoba-infrastructure), then AGENTS.md at the root of <worktree>. Work read-only: change no file except your report (named at the end); never commit, push, stash, submit to a provider or start a cloud resource; spawn no subagents.

Commands: on this host run git, grep and file reads only (the host runs no computation jobs). Run Python computations on the compute workstation through the compute workstation, whose checkout <workstation checkout> sits at the review head 1409aaf13, with the interpreter `"$PYTHON" (ci-py3.14.7)`; keep each computation under 10 minutes and write scratch files under <scratch directory> there, outside every checkout. If your sandbox refuses ssh, say so and review by reading. No random sample is needed; every arc and pair in these scripts is deterministic.

Material: worktree <worktree>, branch a5-valuation-jump-crosscheck, head 1409aaf13c067e6683d7d8fb6d1a214a8265b053 (fixed for this round). Read the change as `git diff origin/main...1409aaf13c067e6683d7d8fb6d1a214a8265b053`.
The branch merges origin/main at its head; review only the files the PR adds or changes: docs/evidence/a5-zero-product-jets/valuation_jump_crosscheck.py, valuation-jump-crosscheck.json, README.md, PREDICTIONS.md (P-L1), docs/PYTHON.md, and ledger row A5-714 in docs/evidence/a5-exceptional-fibers/ledger.tsv. The binding is built on the workstation at <binding directory>; set SURREAL_ALGEBRA_PY_DIR to it. Its Rust source is the gororoba-open crate surreal_algebra (hahn.rs, cd multiply) and the binding crate surreal_algebra_py, at gororoba-open commit 86af6ba6d.

## Claims under review (each is a claim, not a fact; justify or falsify it)

1. The binding's hahn_cd_multiply on constant basis elements equals zero_product_jets.mul on all 256 basis pairs of A_4 and all 1024 of A_5, so both sides use one multiplication table. Status: computed. Support: the convention section of the record. Falsifier: a basis pair whose products differ, or a check that compares a table with itself.
2. On 823 deterministic arcs (constant, annihilator, basis tangent, ker dmu jets, pair jets, the degree-3 truncation of exp(tD) for 21 octonion derivations at p = (e_1 + e_18, e_4 - e_23), two pairs with nonzero product) the jump v(xy) - v(x) - v(y) from cd_core coefficients equals the binding's valuation_jump. Status: computed. Falsifier: an arc whose two jumps differ, or an arc family where both sides are computed from the same intermediate so agreement is forced.
3. The three mutants (negated sign at (1,4), jump shifted by one, binding truncated at precision 2) each produce disagreements, so the comparison can fail. Status: computed. Falsifier: a mutant that the check misses, or a mutant that fails for a reason unrelated to the comparison.
4. The truncation precision used for binding coordinates is high enough that no arc's jump is cut off (a jump above the precision would read as a false agreement or a false disagreement). Status: hypothesis supported by the predicted ranges in P-L1. Falsifier: an arc whose true jump exceeds the precision.
5. Exit 77 with a "skipped:" line when the module is absent, and --check reproduces the record bytes. Status: computed. Falsifier: a run that exits 0 without the module, or a byte difference.
6. docs/PYTHON.md's install route (PYO3_PYTHON build, copy of the cdylib to DIR/surreal_algebra_py$EXT_SUFFIX, no abi3) builds a module this interpreter imports. Status: measured on the workstation. Falsifier: a step of the route that fails as written.

## Questions to answer

- Does each record follow from its script, and does each `pass` flag test what the README sentence claims? Name any check that would pass for the wrong reason.
- Conjectures where nothing is posited: structure the tallies suggest and no record states, each with its falsifier and cheapest test.
- Remaining work: for each open ledger row the PR adds, the computation, its cost estimate with evidence, and whether it fits the workstation (WSL, about 30 GiB).
- Defects: code, claims, ledger rows and documentation, with file:line.

Report ranked by consequence, every claim tied to a file:line, a command with its output, or a theorem name, each marked proved, computed, measured or hypothesis. Write it to <worktree>/docs/local/briefs/pr1071-codex-report.md (codex: print it as your answer; the -o flag writes it), under 150 lines.
