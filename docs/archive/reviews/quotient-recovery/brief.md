# Brief: gororoba-quantum PR 1299, branch analysis/quotient-recovery

Read first: AGENTS.md, then this checkout's AGENTS.md. Work read-only: change no file except your report; never commit, push or stash; spawn no subagents; start no provider job. You may run git, read files and run the repository's pytest on the three new test files (tests/test_quotient_recovery.py, tests/test_coefficient_recovery.py, tests/test_control_observability.py) if the interpreter is available. Keep the review under 30 minutes.

Material: `git diff origin/main...HEAD` (three commits, 16 new files, 6816 lines; 3919 of them are the two JSON records). Start from docs/evidence/coefficient-recovery/README.md, docs/evidence/quotient-recovery/README.md and the four topic notes under docs/notes/topics/, then the four Python modules.

## Claims under review

1. Rank-one Gram residues are unique given the two-class fiber, in dimension at least three; the docs cite the Lean module LowRankObservation.lean of gororoba-math at commit 1a2e7036e, which assumes the fiber as a hypothesis. Falsifier: a doc sentence that presents the fiber, or the Python refinement, as machine-checked.
2. The magnitude and sign bounds for integer boxes are sharp, the primitive bounds are stronger, and ratio recovery holds under an unbounded odd common scale. Falsifier: a box, a scale or a pair of vectors that violates a stated bound or attains a bound the text calls unattainable.
3. The counterexamples to known norm, positivity, PSD priors and magnitude-only annihilator inference are valid as stated. Falsifier: a counterexample whose vectors do not collide under the stated observation.
4. coefficient_recovery.py decodes what the notes state, and coefficient_recovery_audit.py is independent of the decoder. Falsifier: an import or shared helper that makes the audit reuse the decoder's logic, or a decoder branch the notes do not describe.
5. The audit record (316,104 residue vectors, 108 signed-box populations, 76,356 visits) is deterministic and its counts match the README. Falsifier: a count mismatch between README and audit.json, or a source of nondeterminism.
6. The topic notes state each result's scope with its assumptions (real pure inputs, labeled controls, gain, promised gaps) and no full-control rank-dimension impossibility. Falsifier: a sentence asserting more.

## Report

Rank defects by consequence, each tied to file:line, a command with its output, or a counterexample, each marked proved, computed, measured or hypothesis. Then one conjecture where nothing is posited, with its falsifier and cheapest test. Print the report as your answer, under 150 lines.
