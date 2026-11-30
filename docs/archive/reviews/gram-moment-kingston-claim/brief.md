# Brief: review of PR 1117: the ibm_kingston Gram-moment claim

Read first: the workspace guide at ~/Projects/gororoba-workspace/AGENTS.md if you can reach it, then AGENTS.md of this checkout
(gororoba-quantum, branch gram-moment-kingston-claim). Work read-only: change no file; never commit, push, stash, submit to any provider or start
a cloud resource; spawn no subagents. You may run git, rg and python3 with GLIBC_TUNABLES=glibc.rtld.optional_static_tls=4096,
each computation under 10 minutes, scratch files only under /tmp/review-gram-moment-kingston-claim/.

Material: `git diff origin/main...HEAD` in this checkout, and the files it adds.

## Claims under review (each a claim, not a fact; justify or falsify each)

1. Claim `ibm-kingston-pathion-gram-moment` in docs/state/research_state.json states only what results/live/2026-11-28T231158.410069Z/collect.json shows against the preregistered rules of results/live/2026-11-28T230656.807321Z/CASE.md and CASE-correction.md. Status: measured. Falsifier: a number in the statement that the collect or the rules do not support, or a rule that fails.
2. The evidence sha256 values match the files. Status: computed. Falsifier: a mismatch.
3. The boundary names every limit the case and its correction state. Status: record. Falsifier: an omitted limit.

## Questions

- Defects in code, records and claims, with file:line.
- What the change asserts beyond its evidence, and the check that would settle it.
- Conjectures the data suggest, each with its falsifier and cheapest test.

Report ranked by consequence, each finding tied to a file:line or a command with its output and marked proved, computed, measured
or hypothesis. Print the report as your answer, under 200 lines.
