# Brief: gororoba-quantum PR 1100, the coherent-phase record of the complex map, four claims, and the recovered dry-run archives (head 35d6c8f94)

Read first: the workspace AGENTS.md (gororoba-infrastructure workspace/AGENTS.md) (the workspace guide), then the sections "Comments, commits and pull-request detail" and "Reviews and merges detail" of gororoba-infrastructure/workspace/reference.md, then AGENTS.md of this repository. Work read-only: change no file except your report; never commit, push, stash, submit to a provider, contact IBM Quantum or start a cloud resource; spawn no subagents. This host runs no builds, Python batches or test suites (owner rule): read and reason; where a check needs computation, write the exact command (run from the repository root with GLIBC_TUNABLES=glibc.rtld.optional_static_tls=4096) and the output that would confirm or refute the claim, and the orchestrator runs it on the compute host.

Material: this worktree, branch a5-complex-map-coherent-record; `git diff origin/main...HEAD`. Key files:
- scripts/pathion_complex_map_coherent_record.py (new) and its record results/live/pathion_complex_map_coherent_phase.json; gates core-pathion-complex-map-coherent-phase and -self-test in ci/gates.json.
- The three runs it reads: results/live/2026-11-30T013833.990255Z (baseline), 014017.250890Z (--dd XX), 014308.566921Z (--dd XX --twirl): collect.json, record.json, isa.qpy, submitted-isa.qpy.
- results/live/2026-11-30T012150.797374Z/CASE-approval.md, new section "Correction: compilation and schedule of the arms"; docs/evidence/a5-complex-kernel-map/README.md "Open".
- docs/state/research_state.json: four new claims at the end of "claims" (ids ibm-pathion-gram-moment-pattern-basis, ibm-pathion-complex-kernel-map-six-qubit, ibm-kingston-pathion-complex-kernel-map-coherent-phase-case, ibm-kingston-pathion-complex-kernel-map-arm-readings); their sources results/live/2026-11-29T063605.864320Z/CASE-approval.md and 2026-11-29T183039.871579Z/CASE-approval.md.
- results/live/archives/: four recompiled archives (8211e8f5..., 3efd3d6f..., fea4ca47..., 25e9acbb...); tests/test_run_archive.py drops LOST_ARCHIVES; gororoba_quantum/run_archive.py docstring names the recovery route.

## Claims under review (each is a claim, not a fact; justify or falsify it)

1. The record reproduces every number of the PR 1088 readout table from retained files. Status: computed. Falsifier: a value in the JSON that differs from CASE-approval.md's table, or a formula that differs from the definitions there.
2. Each arm compiled under its own transpiler seed (QRNG indices 266, 268, 270); the DD arm's ISA circuits differ from both other arms on PUBs 3 to 10 (pair B and the real twins) beyond a commuting reordering, with 157 against 149 and 125 against 117 cz per replica, while baseline and twirled arms share every qubit's cz partner order on all 11 PUBs. Status: computed. Falsifier: a flaw in per_qubit_partners or reorder_within_blocks (for example a reordering they call non-equivalent that is equivalent, or the reverse), or PUB-to-member mapping read wrongly.
3. Twirling boxes the circuit before DD pads it, so the twirled templates carry 3.6 to 4.2 times the DD pulses at 0.25 to 0.43 of the delay. Status: computed. Falsifier: an x gate in the templates that is a twirl gate rather than a DD pulse, or delays counted on the wrong qubits.
4. The per-bin regression (classes U, L_M, L_A against output bits) is a fair test of P1, and its null result (p 0.53, 0.49) is reported at the right strength. Status: computed. Falsifier: a design-matrix error, a normalization by a near-zero visibility that dominates the profile, or a stronger statement than the data allow.
5. The four claims state their evidence class and status as research_state.py defines them, each statement matches its source, and none overstates: the six-qubit map missed its bands; the coherent-phase case is undecided on rules 3 to 5; the arm readings are exploratory with both confounds. Status: reading. Falsifier: a number or verdict a claim gives that its source does not.
6. The four recompiled archives are the lost bytes: each equals its pointer's sha256, after a control recompile of the retained run 2026-11-29T184307.452373Z reproduced its own archive. Status: measured. Falsifier: a pointer that does not name the added file, or a route by which a different archive could carry the same digest.

## Questions to answer

- Does the compile confound (claim 2) change any statement in the PR 1088 readout beyond what the correction section says?
- Conjecture where nothing is posited: what the decoupling arm's different routing predicts for the per-member visibilities, with its falsifier and cheapest zero-QPU test.
- Defects: code, claims and records, with file:line.

Report ranked by consequence, every item tied to a file:line, a command with its output, or a record path, each marked proved, computed, measured or hypothesis. Print it as your answer, under 150 lines.
