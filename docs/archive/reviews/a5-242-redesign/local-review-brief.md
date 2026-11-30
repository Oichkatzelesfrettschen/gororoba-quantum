# Brief: review of PR 1114: the QPU-80 red-team record and the bit-4 gap under decoupling

Read first: the workspace guide at ~/Projects/gororoba-workspace/AGENTS.md if you can reach it, then AGENTS.md of this checkout
(gororoba-quantum, branch a5-242-redesign-review). Work read-only: change no file; never commit, push, stash, submit to any provider or start
a cloud resource; spawn no subagents. You may run git, rg and python3 with GLIBC_TUNABLES=glibc.rtld.optional_static_tls=4096,
each computation under 10 minutes, scratch files only under /tmp/review-a5-242-redesign-review/.

Material: `git diff origin/main...HEAD` in this checkout, and the files it adds.

## Claims under review (each a claim, not a fact; justify or falsify each)

1. The reconciliation table states each reviewer's verdict on the four claims of brief.md faithfully. Status: record. Falsifier: a report that says otherwise.
2. `g16_dd_reading.py` computes G16 = lambda_16 - lambda_0 the same way as docs/evidence/pathion-kernel-map/nhat-bias/nhat_spectral.py, and its numbers (g16_dd_reading.json) hold. Status: computed. Falsifier: a recomputation that differs, or an estimator mismatch.
3. The hypothesis "the bit-4 gap is refocusable by XX decoupling, device dependent" is the narrowest statement the six runs support. Status: hypothesis. Falsifier: a confound in the runs (seed, schedule, placement, replica visibility) that explains the collapse.
4. Each antipattern row cites a record that shows it, and the "carried today" column is right. Status: record. Falsifier: a row whose record does not show it, or a rule or gate that does carry it.

## Questions

- Defects in code, records and claims, with file:line.
- What the change asserts beyond its evidence, and the check that would settle it.
- Conjectures the data suggest, each with its falsifier and cheapest test.

Report ranked by consequence, each finding tied to a file:line or a command with its output and marked proved, computed, measured
or hypothesis. Print the report as your answer, under 200 lines.
