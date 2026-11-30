# Brief: gororoba-quantum PR 1101, the pathion evidence table's family selection and ideal rounding (head 3cf7eb530)

Read first: the workspace AGENTS.md (gororoba-infrastructure workspace/AGENTS.md) (the workspace guide), then the sections "Comments, commits and pull-request detail" and "Reviews and merges detail" of gororoba-infrastructure/workspace/reference.md, then AGENTS.md of this repository. Work read-only: change no file except your report; never commit, push, stash, submit to a provider, contact IBM Quantum or start a cloud resource; spawn no subagents. This host runs no builds, Python batches or test suites (owner rule): read and reason; where a check needs computation, write the exact command (run from the repository root with GLIBC_TUNABLES=glibc.rtld.optional_static_tls=4096) and the output that would confirm or refute the claim, and the orchestrator runs it on the compute host.

Material: this worktree, branch pathion-evidence-table-group-scope; `git diff origin/main...HEAD`. Key files: scripts/pathion_evidence_table_build.py (ibm_selection), gororoba_quantum/pathion_evidence_table.py (is_table_run, make_row), tests/gororoba_quantum/test_pathion_evidence_table.py (two new tests), ci/gates.json (core-pathion-evidence-table), and the regenerated docs/evidence/pathion-kernel-map/evidence_table.csv and evidence_pivots.md. Issue 1096 holds the failure.

## Claims under review (each is a claim, not a fact; justify or falsify it)

1. The builder crashed because ibm_selection admitted collected runs of every pathion_ group while ideal_inputs knows only IBM_GROUPS; admitting only runs whose every group is in IBM_GROUPS removes the crash without dropping a run the table could parse. Status: computed. Falsifier: a retained run of a table family that the new selection excludes, or a run with mixed groups handled wrongly.
2. Rounding ideals to 12 decimals and writing -0.0 as 0.0 makes the CSV byte-stable across numeric stacks without changing any reading: ideals are exact quantities, and the drift measured between hosts was at most of order 1e-15 relative. Status: measured (40 cells differed, 16 residues near 1e-32, 24 last-ulp drifts). Falsifier: an ideal whose true value needs more than 12 decimals for a downstream comparison (a pivot, a test tolerance, a ledger reading), or a value near a rounding boundary that can still flip.
3. The regenerated files differ from main only in the ideal column and the exclusion list. Status: computed. Falsifier: a changed measured value, row count or row order.
4. The new tests fail on main's module and pass with the fix. Status: measured. Falsifier: a test that passes on main or checks a weaker property than its name.

## Questions to answer

- Should the table instead gain parsers for the later families (wide coset, orientation, Gram-moment, complex map)? Name the cost and what the pivots would gain.
- Defects with file:line.

Report ranked by consequence, every item tied to a file:line, a command with its output, or a record path, each marked proved, computed, measured or hypothesis. Print it as your answer, under 100 lines.
