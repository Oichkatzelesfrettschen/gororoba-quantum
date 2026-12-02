# Brief: review of PR 1126: the bit-4 idle-phase producer and the CZ-phase competitor fit

Read first: the workspace guide at ~/Projects/gororoba-workspace/AGENTS.md if you can reach it, then AGENTS.md of this checkout
(gororoba-quantum, branch bit4-idle-phase-producer). Work read-only: change no file; never commit, push, stash, submit to any provider or start
a cloud resource; spawn no subagents. You may run git, rg and python3 with GLIBC_TUNABLES=glibc.rtld.optional_static_tls=4096,
each computation under 10 minutes, scratch files only under /tmp/review-bit4-idle-phase-producer/.

Material: `git diff origin/main...HEAD` in this checkout, and the files it adds.

## Claims under review (each a claim, not a fact; justify or falsify each)

1. `docs/evidence/pathion-kernel-map/bit4-idle-phase/bit4_idle_phase.py` reproduces the retained sweep records of docs/archive/reviews/a5-242-redesign/noise-sweep/out_*/result.json within rounding, draws no seed, and follows the producer rules of AGENTS.md (parallel.py, --out/--check/--self-test, float-free records). Status: computed. Falsifier: a mismatch, a seed, or a serial loop over independent items.
2. The CZ conditional-phase competitor M2 is fitted and scored exactly as the idle-phase model M1, and the README's verdict (twin clause holds 7/8, fit-parity clause fails 4/8, M2 predicts -0.167 under XX against +0.004 measured) follows from oos.json. Status: computed. Falsifier: an unequal fit procedure or a number the record does not support.
3. The self-test controls can fail (known-bad inputs) and the gate replays the records. Status: computed. Falsifier: a control that passes on a mutant.

## Questions

- Defects in code, records and claims, with file:line.
- What the change asserts beyond its evidence, and the check that would settle it.
- Conjectures the data suggest, each with its falsifier and cheapest test.

Report ranked by consequence, each finding tied to a file:line or a command with its output and marked proved, computed, measured
or hypothesis. Print the report as your answer, under 200 lines.
