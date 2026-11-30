# Brief: review of PR 1112: the IQM Garnet replication of A5-669

Read first: the workspace guide at ~/Projects/gororoba-workspace/AGENTS.md if you can reach it, then AGENTS.md of this checkout
(gororoba-quantum, branch a5-complex-kernel-garnet-replicate). Work read-only: change no file; never commit, push, stash, submit to any provider or start
a cloud resource; spawn no subagents. You may run git, rg and python3 with GLIBC_TUNABLES=glibc.rtld.optional_static_tls=4096,
each computation under 10 minutes, scratch files only under /tmp/review-a5-complex-kernel-garnet-replicate/.

Material: `git diff origin/main...HEAD` in this checkout, and the files it adds.

## Claims under review (each a claim, not a fact; justify or falsify each)

1. `scripts/iqm_complex_kernel_replicate.py` changes only the case name, shot count and ceiling of `scripts/iqm_complex_kernel_case.py`, and its build matched bytes under `check`. Status: computed. Falsifier: any other difference in circuits, rule or audit between the two cases.
2. The Garnet run (results/iqm/runs/2026-11-30T212019Z-garnet-a5-complex-kernel-garnet-replicate-kernel) reads "complex strata within tolerance" with every control holding. Status: measured (analysis.json). Falsifier: a recomputation of analysis.json from the raw files that differs.
3. The preregistered s124 rule (CASE.md, written before the run) reads "recurs" (Delta 4.8 s), and CASE-approval.md bounds it by the common shift from the s808 null. Status: measured plus inference. Falsifier: a reading of the same numbers that the bound misstates.
4. CASE.md was written before the submission and the approval quote is exact. Status: record. Falsifier: git order or a quote mismatch.

## Questions

- Defects in code, records and claims, with file:line.
- What the change asserts beyond its evidence, and the check that would settle it.
- Conjectures the data suggest, each with its falsifier and cheapest test.

Report ranked by consequence, each finding tied to a file:line or a command with its output and marked proved, computed, measured
or hypothesis. Print the report as your answer, under 200 lines.
