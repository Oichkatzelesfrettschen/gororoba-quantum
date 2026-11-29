# Brief: gororoba-quantum PR 1077, the six-qubit complex kernel map (head 1616de7d4)

Read first: AGENTS.md of this repository, then the sections "Comments, commits and pull-request detail" and "Reviews and merges detail" of gororoba-infrastructure/workspace/reference.md. Work read-only: change no file except your report; never commit, push, stash, submit to a provider or start a cloud resource; spawn no subagents. This host runs no builds, Python batches or test suites (owner rule): read and reason; where a check needs computation, write the exact command and the output that would confirm or refute the claim.

Material: worktree worktrees/gororoba-quantum/pathion-complex-kernel-map on branch pathion-complex-kernel-map; `git diff origin/main...HEAD`. Key files: gororoba_quantum/pathion_complex_kernel_map.py, tests/gororoba_quantum/test_pathion_complex_kernel_map.py, results/live/2026-11-29T183039.871579Z/CASE.md (approved bytes) and CASE-approval.md (readout), the runs 2026-11-29T184307.452373Z, 184443.771480Z and 184621.210235Z (collect.json), the retention registers of commit 1616de7d4.

## Claims under review (each is a claim, not a fact; justify or falsify it)

1. The complex circuit is the pinned real template of e_i + e_j plus S (or S-dagger) on data qubit h and on the selector after its first H, and its ideal selector contrast is N/16 with N the nullity over C. Falsifier: a placement of the phase gates that reads a different stratum, or an ideal law that the tests do not check.
2. A complex operand and its real twin share one SELECT and one compiled CZ skeleton, so N_C_hat = 16 c_C / (c_C + c_R) removes a shared visibility. Falsifier: a mechanism (an additive offset, a visibility that differs between twins) under which the estimator is biased, with its sign.
3. CASE-approval.md applies the preregistered rules of CASE.md as written, and every number matches collect.json: pair A passes the range on fez and kingston and fails it on marrakesh; the real twin's null rule fails on all three; pair B fails the range on fez and kingston and passes on marrakesh. Falsifier: a rule applied differently from its text, or a number the records do not give.
4. The reading "the strata order, the integer nullities do not hold" is the strongest claim the data carry. Falsifier: a stronger reading the data support, or a weaker one they force.
5. The retention (seed rows 258 to 263 with each case dry run and its binding dry run as a resubmission, the inventory, audit, submitted circuits, calibrations, three acquisitions) follows AGENTS.md "Seeds" and "Records". Falsifier: a value used outside the resubmission rule, or a retained file rewritten.

## Questions to answer

- What explains pair B reading 1 to 3 below 12 on fez and kingston while pair A reads near 16? Name the cheapest discriminating check.
- Defects with file:line.

Report ranked by consequence, each item tied to a file:line, marked proved, computed, measured or hypothesis. Print it as your answer, under 150 lines.
