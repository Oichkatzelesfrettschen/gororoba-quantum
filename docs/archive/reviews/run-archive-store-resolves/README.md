# Review record: PR 1094, the store archives that retained pointers name

Local reviewers: none (owner's choice, 2026-11-30). The Advisor reviewed last, then the hosted Codex round.

## Advisor, on head e9dc9d472 (findings and dispositions)

| # | Finding | Disposition |
|---|---|---|
| 1 | The lost-archive claim rested on a narrower search than the body stated | A filename search by digest prefix covered the whole compute-workstation home (trash included) and the build host's trash, worktrees, workspace and session temporary tree, and found none; the body and issue 1095 state that search |
| 2 | A green CI run does not show that the new test runs | Gate row `core-615` (suite core) collects `tests/` and its ignore list omits `tests/test_run_archive.py` |
| 3 | The gate can turn open pull requests red | No open pull request adds an `isa.qpy.sha256`; the failure message names the fix (commit `results/live/archives/<sha256>.qpy`) |
| 4 | The loss needs a resolution path beyond a test table | Issue 1095, cited in `LOST_ARCHIVES`'s comment and the pool |
| 5 | The first commit body says fifteen pointers where it is fifteen archives for 22 pointers | Kept; the history is never rewritten, and the pull-request body gives the counts |
| 6 | A hosted reviewer may cite the parallel rule on the test's loop | Answered in advance: the loop reads about 60 archives in 0.13 s on the compute workstation, I/O-bound test code with no CPU-bound item work |

## Hosted Codex (chatgpt-codex-connector), on head df4eec268

| # | Finding | Disposition |
|---|---|---|
| H1 (P1) | The retained-archive check ran in the pull-request workflow, where `AGENTS.md` ("Record integrity ... on bounded fixtures; historical replays, digest and source checks ... run on demand") forbids it | Fixed: `@pytest.mark.audit`; `ci/pr_checks.sh` deselects the marker and gate `core-615` runs it on demand (`pyproject.toml` marker text) |
