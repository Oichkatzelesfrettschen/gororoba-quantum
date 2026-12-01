# Brief: review of PR 1131: one readout-error list per operand in orientation_bit_analysis

Read first: the workspace guide at ~/Projects/gororoba-workspace/AGENTS.md if you can reach it, then AGENTS.md of this checkout
(gororoba-quantum, branch orientation-merged-readout-qubit). Work read-only: change no file; never commit, push, stash, submit to any provider or start
a cloud resource; spawn no subagents. You may run git, rg and python3 with GLIBC_TUNABLES=glibc.rtld.optional_static_tls=4096,
each computation under 10 minutes, scratch files only under /tmp/review-orientation-merged-readout-qubit/.

Material: `git diff origin/main...HEAD` in this checkout, and the files it adds.

## Claims under review (each a claim, not a fact; justify or falsify each)

1. orientation_bit_analysis.readout_correlation now gives each operand its own readout-error list, and readout_errors.json holds the bit-4 qubit's readout error per operand read from each operand's control PUB in results/live/2026-11-28T053047.595383Z/isa.qpy. Status: computed. Falsifier: a region where the list does not match the qubit that operand's control measures into bit 4.
2. The corrected e1 + e18 correlation is Pearson r -0.016 (p 0.96), and the analysis records change only in exploratory_readout_correlation. Status: computed. Falsifier: a recomputation that differs, or another changed field.
3. Each swap member measures bit 4 on the same physical qubit as its control in 11 of 11 regions. Status: computed. Falsifier: one region where they differ.
4. The new test fails on the earlier code. Status: reasoning. Falsifier: the earlier readout_correlation accepting the mapping.

## Questions

- Defects in code, records and claims, with file:line.
- What the change asserts beyond its evidence, and the check that would settle it.
- Conjectures the data suggest, each with its falsifier and cheapest test.

Report ranked by consequence, each finding tied to a file:line or a command with its output and marked proved, computed, measured
or hypothesis. Print the report as your answer, under 200 lines.
