# Brief: gororoba-quantum PR 1059, round 2: the Gram-moment pattern basis (head 3fd06eeec)

Read first: AGENTS.md of this repository, then the sections "Comments, commits and pull-request detail" and "Reviews and merges detail" of gororoba-infrastructure/workspace/reference.md. Work read-only: change no file except your report; never commit, push, stash, submit to a provider or start a cloud resource; spawn no subagents. This host runs no builds, Python batches or test suites (owner rule): read and reason; where a check needs computation, write the exact command and the output that would confirm or refute the claim, and the orchestrator runs it on the compute host.

Material: worktree worktrees/gororoba-quantum/pathion-gram-moment on branch pathion-gram-moment. Round 1 reviewed the kingston run (records in this directory). This round covers what was folded in since: `git diff 882f78998..HEAD -- gororoba_quantum tests results/live/2026-11-29T* docs/evidence/qrng_seeds docs/evidence/submitted_circuits docs/evidence/calibration results/live/qpu-job-*`. Key files: gororoba_quantum/pathion_gram_moment_tower.py, tests/gororoba_quantum/test_pathion_gram_moment_tower.py, results/live/2026-11-29T063605.864320Z/CASE.md (approved bytes) and CASE-approval.md (readout), the three runs 2026-11-29T164815.625191Z, 164915.521637Z and 165013.404827Z (collect.json), docs/evidence/qrng_seeds/allocations.json rows for draw 2026-11-28T081947Z indices 252 to 257.

## Claims under review (each is a claim, not a fact; justify or falsify it)

1. The circuit depends only on the block's sign pattern, so the 416 blocks of the signs, tower and complex operand sets use exactly 16 circuits up to global phase (pattern_key, basis_blocks), 8 of them at t = +-i. Falsifier: two blocks with one key that give different laws, or a block whose circuit is not its pattern's.
2. For t = +-i the second selector must encode W^* (w.conj().T), and the aligned blocks at t = +-i are exactly the misaligned blocks at t = +-1, so the count over C is D/2 - N(e_i + e_j). Falsifier: a sign or conjugation error that leaves the ideal tests passing.
3. The basis summary's derived nullities are the measured pattern classification weighted by the block census, and CASE.md and the PR body claim no more than that. Falsifier: text that presents them as independent device readings per block.
4. The readout in CASE-approval.md follows the preregistered rules of CASE.md, including the void rule on ibm_marrakesh replica 11, and the numbers match collect.json. Falsifier: a rule applied differently from its text, or a number that the retained records do not give.
5. The seed rows (each case dry run with its binding dry run as a resubmission, envelope CASE.md) and the retention registers follow AGENTS.md "Seeds" and "Records". Falsifier: a value used twice outside the resubmission rule, or a retained file rewritten.

## Questions to answer

- Does the module duplicate code that should be imported from pathion_gram_moment, given that pathion_gram_moment keeps its bytes because its retained run binds its digest?
- Defects with file:line.

Report ranked by consequence, each item tied to a file:line, marked proved, computed, measured or hypothesis. Print it as your answer, under 150 lines.
