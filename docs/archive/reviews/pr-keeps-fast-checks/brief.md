# Review brief: pull-request workflow keeps lint, types and spelling

You are a read-only reviewer in a git worktree of gororoba-quantum. Change no file, do not run `git add`, `git
restore`, `git checkout`, `git commit` or any command that changes the index or the tree, start no provider job and
spawn no subagent. Read with `git diff`, `git show`, `cat`, `rg`, `actionlint`.

Target: the two commits `git merge-base HEAD origin/main`..`HEAD` (`git diff $(git merge-base HEAD origin/main)..HEAD`).

Claims, each with its falsifier:

1. `.github/workflows/pr.yml` is valid and holds exactly the jobs lint, types and spelling; no remaining job
   `needs` a removed job. Falsifier: `actionlint` reports an error, or a `needs:` names tests-shard.
2. `.github/workflows/full.yml` runs, on its schedule, every test selection the removed jobs ran: the unit suite
   (`sh ci/pr_checks.sh tests`) and the contract suites (`sh ci/pr_checks.sh contracts`), on x64 and on arm64.
   Falsifier: a selection, marker, environment variable or checkout step of the removed jobs that no job of
   full.yml reproduces, so that some test ran on pull requests and now runs nowhere.
3. No script, workflow, test or guide in the tree still depends on the check names `tests`, `contracts`,
   `tests (K/N)` or `arm (ubuntu-26.04-arm)` being reported on a pull request. Falsifier: a file and line that
   waits on, queries or requires one of them (for example a wait script, `ci/kaggle_collect.sh`,
   `ci/red_main_issue.sh`, a merge helper).
4. Each edited guide sentence is true of the tree after the change. Falsifier: a sentence in AGENTS.md,
   ci/layout-and-gates.md, docs/runbooks/ci-runtime.md, docs/runbooks/codex-review-loop.md,
   docs/design/operating-rules-contract.md or docs/notes/topics/gurvits-computational-boundaries.md that the
   workflows contradict, or an unedited sentence elsewhere that the change makes false.
5. The push-to-main run of pr.yml still saves the caches later pull requests restore (pins venv, mypy cache).
   Falsifier: a cache that only a removed job saved.

Report: one numbered finding per defect with file, line and the evidence; for each claim state confirmed, refuted
or undecided. Say plainly when you find nothing.

## Earlier pass (one free reader, on the first commit)

It confirmed claims 1, 2 and 5 and raised two findings, both fixed in the second commit: the stale five-check
sentence of `.github/copilot-instructions.md` line 31 and of `docs/runbooks/codex-review-loop.md` line 147. Look for
what that pass missed. Two points to press in particular:

6. The removed pull-request shards deselected the `nightly` marker and fetched only the live records of
   `ci/test_live_records.txt`; full.yml selects more. Falsifier: a way in which a test that passed on pull requests
   can fail in full.yml for a reason unrelated to a change (a missing file, a time budget, a marker), which would
   make the nightly verdict red without a defect.
7. `ci/red_main_issue.sh` and the `report` job of full.yml open an issue on a red scheduled run and close it on a
   green one. Falsifier: a path where a failed, cancelled or timed-out job leaves no issue.
