# Review: does a speed change alter any result?

Run `date` first. You are in a git worktree of a public research repository. Report by minute 12. Write plain English. Use no web search and no subagents. Change no tracked file.

Read `git diff $(git merge-base origin/main HEAD) HEAD -- gororoba_quantum tests` and `docs/evidence/live-run-cost/RESULT.md`.

PYTHON is the repository's pinned interpreter. Set GLIBC_TUNABLES=glibc.rtld.optional_static_tls=4096. You may run small Python checks of your own. Nothing here sends a quantum job; never pass --submit.

## Claims, each with what would refute it

1. `packing.fuse`'s direct path gives the same circuit as the composed path. Refuted by: a circuit for which `_moves_natively` is true and the QPY bytes differ (try global phase, several classical registers, labels, durations, names, delays with units, an instruction with a condition, shared operation objects).
2. `live_run._ops`, `target_violations`, `local_compute.is_dynamic`, `aer_resources.active_support` and `idle_padding` give the old answers without `instruction.operation`. Refuted by: any instruction kind (box, switch, while, unitary, parameterized gate, delay with a non-dt unit) with another answer.
3. Reading each (name, qubits) pair once in `fingerprint`, `check_target_matches_properties` and `_excluded_operations` loses nothing. Refuted by: a case where a repeat mattered.
4. One relaxation error per (duration, unit, qubits) gives the same noise. Refuted by: a pair of delays with one key and different errors.
5. Running circuits side by side never changes counts, and only a CPU density-matrix batch does it. Refuted by: a seed or batch with other counts, or a memory limit that changes the method.
6. The registry in `experiments.py` returns the same groups in the same order, and `plan` and `collect` see every group they need. Refuted by: a caller that relied on an unnamed group, or a record whose group is missing from its own list.
7. The numbers in RESULT.md follow from what it describes. Refuted by: a comparison that is unfair or a sentence stronger than its evidence.

## Report

For each claim: HOLDS, FAILS or NOT CHECKED, the check you ran or the file and line you read, and one sentence. Then every defect with file:line, the input that triggers it and its consequence. Then the most useful question nobody asked.

Example: "Claim 2 FAILS. `_ops` on a circuit with a box returns [] where the old code returned [('x', (0,))]; checked with a 1-qubit box. Consequence: an excluded qubit passes."
