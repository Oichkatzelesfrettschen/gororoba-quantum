# Brief: faster replays of retained records, gororoba-quantum pull request 1693

Read first: AGENTS.md, then the sections of gororoba-infrastructure/workspace/reference.md on comments and commits, then AGENTS.md and ci/AGENTS.md of the worktree you start in. Work read-only: edit no tracked file and add no file to the worktree; never commit, push, stash, submit to a provider or start a cloud resource; spawn no subagents. Read no credential, key, token or login file (~/.ssh, ~/.config, ~/.aws, ~/.oci, ~/.netrc, any auth.json or .env) and nothing of the private documents repositories. Run code and tests with the interpreter "$PYTHON", environment GLIBC_TUNABLES=glibc.rtld.optional_static_tls=4096 OPENBLAS_NUM_THREADS=1 GOROROBA_WORKERS=3. Tests: `"$PYTHON" -m pytest -q -p no:cacheprovider tests/scripts/test_pinned_replay.py tests/ci/test_runner_image_records.py`. Keep each computation under 4 minutes and under 3 processes, with scratch files under TMPDIR, outside every repository.

Material: the git worktree you start in. The change is `git diff origin/main...HEAD`; the earlier pass read 5091aecde, and `git diff 5091aecde..HEAD` holds the fixes since. Do not run `ci/runner_image_records.py write`.

## Claims under review (each is a claim, not a fact; justify or falsify it)

1. Each function that scripts/pinned_replay.py installs returns what the pinned function returns, on every input its program gives it. Support: tests/scripts/test_pinned_replay.py; whole records replayed. Falsifier: an input the program can produce on which the two differ, or a route in which a pool worker or the parent still runs, or silently skips, the pinned check.
2. growing_rank is right for every sequence of calls, and its float64 products are exact. Falsifier: a sequence of calls with a wrong rank, or a sum above 2^53.
3. may_drop_rank never returns False for a matrix with dependent columns over Q, and no int64 product or sum in it overflows; `restricted` in census_chunk fits int64. Falsifier: a counterexample.
4. reduce_by_lead may leave the basis less reduced than the pinned reduce_into without changing anything group_route returns. Falsifier: a use of a basis entry's value.
5. scripts/ghost_run.py gives the same counts for any number of shards and workers, since a shard's seed is that of its first circuit in the whole run, and fusion on the processor changes no retained bit. Status: computed for 49 merged runs and 4 pairs; the run over all pairs is open. Falsifier: a shard boundary at which a seed differs, a retained comparison that the new code no longer makes, a failure it no longer reports.
6. ci/runner_image_records.py write through the overlay records what a copy would: the same files are visible, .git is hidden, the output reaches the live tree only through the intended path, and a tree that changed during the run is refused. Falsifier: a file visible or writable that the copy did not show, or a changed tree accepted.
7. conv2_stack in outer_tail_riccati.py adds the same terms in the same order as the loop before it. Falsifier: two orders or shapes that differ in a bit.
8. The launcher weakens no gate: a gate that failed before still fails. Falsifier: a wrong record that passes through scripts/pinned_replay.py.
9. The text of docs/runbooks/quantum-run-performance.md ("Costly replays") and ci/layout-and-gates.md states what the code does.

## Findings so far (reader one; check the fixes, and find what it missed)

| Finding | Disposition |
|---|---|
| Fusion moves a density-matrix probability by up to 9.7e-17, and 811 of 818 merge-added pairs are unread under it | open: the run over all pairs decides, and fusion goes if one count differs |
| tree_state missed *_cache directories, directory links, empty directories, modes and an edit that is reverted | fixed in bfdf0706b: change time, mode, directories; only the caches of Python, mypy, ruff and pytest stay out |
| A nested .git stayed visible; a separator in the cache path was not refused | fixed in bfdf0706b |
| growing_rank: wrong after an in-place change, after an error, or for entries above 2^53 | the last two fixed in bfdf0706b; the first is stated as a condition, since neither caller changes a row |
| may_drop_rank: int32 overflow, and an error for fewer rows than columns | fixed in bfdf0706b |
| structure_item returns 2 of 12 entries | kept: type_item reads those two alone; a test compares them |
| reduce_by_lead returns another remainder | kept: the reader proved that group_route reads only span invariants |
| The environment chose the program over the command line | fixed in bfdf0706b |
| conv2_stack differs from conv2 on 0 * inf | stated: finite entries |
| The seconds of a gate are processor seconds while --max-seconds reads like wall time | kept: ci/layout-and-gates.md ("Gate cost") asks for CPU seconds; the field's definition now says so |
| Text: fusion above 7 qubits, what a shard is, the docstring "without Aer" | fixed in bfdf0706b |
| Tests: no spawned pool, no sampled zero row, structure_item never called | fixed in bfdf0706b |

## Questions to answer

- Defects with file:line, in code, tests and text. Which test passes for the wrong reason?
- What does the change leave unguarded, and what is the smallest check that would guard it?
- Which statement here is weakest?

Report ranked by consequence, every claim tied to a file:line or a command with its output, each marked proved, computed, measured or hypothesis. Print it as your answer, under 120 lines. Stop each shell job you left in the background, then end with a last line `VERDICT: proceed` or `VERDICT: fix first`.
