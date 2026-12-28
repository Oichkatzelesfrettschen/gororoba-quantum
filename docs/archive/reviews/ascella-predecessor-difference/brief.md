# Brief: gororoba-quantum 902aa170f, the difference between two Ascella jobs

Read first: workspace/AGENTS.md, the section "Comments, commits and pull-request detail" of workspace/reference.md, workspace/reviews.md, then AGENTS.md of the worktree. Work read-only: edit no tracked file and add no file to the worktree; never commit, push, stash, submit to a provider or start a cloud resource; spawn no subagents. Read no credential, key, token or login file (credential paths) and nothing of the private documents repositories. Run code and tests: interpreter "$PYTHON", with `export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 GLIBC_TUNABLES=glibc.rtld.optional_static_tls=4096`; commands: `"$PYTHON" -B -W error scripts/ascella_predecessor_difference.py --check docs/evidence/ascella-associator-predecessor/job-difference.json`, the same script with `--self-test`, and `"$PYTHON" -B -m pytest -q -p no:cacheprovider tests/scripts/test_ascella_predecessor_difference.py`. Keep each computation under 5 minutes and 2 threads, with scratch files in a new directory under /tmp outside every repository.

Material: the git worktree you start in, <worktree>, a detached checkout of gororoba-quantum at 902aa170f. The whole change is `git diff origin/main...HEAD`.

## Claims under review (each is a claim, not a fact)

The record is docs/evidence/ascella-associator-predecessor (job-difference.md, job-difference.json, dark-count-predictions.md, burst-predictions.md) with scripts/ascella_predecessor_difference.py.

1. The clicks on modes 8 to 10 in job 00 change with the circuit fixed (eight cold predecessors, 1 to 37 clicks, dispersion 17.9 against 2.1 on modes 4 to 7). Status: measured. Falsifier: a difference between those eight circuits or their sample counts, or an order of iterations that is not the order in time.
2. The pattern by predecessor between the jobs follows from the schedule, and no effect of the predecessor is needed. Status: inference. Falsifier: a predecessor effect that survives a fit with the on and off states held fixed.
3. The two-photon visibility is lower by 0.0083 +- 0.0025 in job 01. Status: fitted after the counts were read. Falsifier: an error estimate that ignores a correlation, or another parameter that absorbs the shift.
4. The rest of the routed difference between the jobs is no larger than the scatter inside a job. Falsifier: a like-for-like comparison that says otherwise.
5. The target-over-predecessor click ratio of job 01, 1.98, is explained by bunched pairs (1.87 expected). Status: inference. Falsifier: a derivation error in role_ratio, or a deviation larger than its error.
6. Outcomes B1, D2, D5 hold and B2, B3, D1, D3, D4 fail, each read as the committed prediction states it. Falsifier: git history or a rule in the code that differs from the prediction text.
7. The claim ascella-associator-predecessor-jobs-differ in docs/state/research_state.json states no more than the record.

## Report

Attack each claim: try to falsify it before you accept it. For each record script compare the self-test and --check with the code, tie each README number to a key of the result file, and list the README statements that no require() covers. Name conjectures the evidence suggests and no record states, each with its falsifier and cheapest test. Rank findings by consequence. Tie every finding to a file:line, a command with its output, or a theorem name, and mark it proved, computed, measured or hypothesis. Say which claims you could not falsify and how you tried. Print the report as your answer, under 200 lines.
