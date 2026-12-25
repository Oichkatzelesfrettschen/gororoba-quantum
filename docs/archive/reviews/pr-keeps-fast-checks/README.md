# Review record: the pull-request workflow keeps lint, types and spelling

Tier T3 by `workspace/review_tier.py` (a workflow and the repository guide change). Route: pull request 1454, merge
commit. The readers read the change on one [brief](brief.md); the second pass read the head that held the first
pass's fixes. Raw reports stay in ignored files.

## What the change does

`.github/workflows/pr.yml` keeps the jobs `lint`, `types` and `spelling`. The twelve test shards, the contract
suites and the two aggregates over the shards leave pull requests; `full.yml` runs the same suites nightly on x64
and arm64 and opens the issue "main is red: full.yml" on a red run. The guides, the `nightly` marker description
and three comments name where the suites run now.

Owner decisions of 2026-12-25: pull-request checks stay under 45 s a job and slower checks run nightly or weekly;
the required checks `tests`, `contracts` and `arm (ubuntu-26.04-arm)` come off the branch protection of `main`
together with this merge, leaving `lint` and `types`.

## Evidence

- Measured, GitHub-hosted runners, latest green `pr.yml` run before the change: lint 20 s, types 21 s, spelling
  11 s, contracts 78 s, test shards 80 to 92 s.
- Measured on the first head of the pull request: lint 21 s, types 21 s, spelling 10 s, all passing. On head 4a83203,
  which edits `pyproject.toml`: lint 21 s, spelling 11 s, types 58 s (mypy 35 s). hypothesis: the mypy cache key
  hashes `pyproject.toml`, so that head ran cold; the first pull request after main saves its cache decides it.
- Whole suite on the branch, `full.yml` dispatched (run 51729233820): x64 core 323 s, x64 scripts 417 s, x64
  contracts 150 s, arm64 whole suite 433 s, all passing.
- `actionlint .github/workflows/pr.yml` clean; `sh -n` and `shellcheck -S error` pass on `ci/pr_checks.sh`.
- `pytest tests/ci/test_agents_loaders.py tests/ci/test_seed_provenance.py tests/ci/test_shard_tests.py`: 110
  passed on the third commit (Linux x86-64).
- Scheduled run of `full.yml`: not run at the time of the review. The workflow dates from 2026-12-24 and had one
  run, a manual dispatch that passed.
- The red-main issue path: not run in production.

## Findings and dispositions

| # | Reader | Finding | Disposition |
|---|---|---|---|
| 1 | free reader (iceman-contributor-free) | `.github/copilot-instructions.md` still named five required checks | fixed |
| 2 | free reader | `docs/runbooks/codex-review-loop.md` said branch protection requires the five checks | fixed |
| 3 | tier-three reader (deepseek-v4.1-flash, high) | `ci/layout-and-gates.md` said `sh ci/pr_checks.sh tests` deselects the `nightly` marker; only `TEST_SHARD=K/N` does | fixed |
| 4 | tier-three reader | the layout note and `ci/test_live_records.txt` described a sparse live-record checkout no workflow performs | fixed: both say full.yml fetches all of results/live and the list serves a sparse local checkout |
| 5 | tier-three reader | `docs/runbooks/ci-runtime.md` and the `pr.yml` header said spelling runs on pushes to main | fixed |
| 6 | tier-three reader | `AGENTS.md` and `ci/AGENTS.md` required a `tests` check on pull requests for seed provenance and `live_run.py` changes | fixed: they name `sh ci/pr_checks.sh tests`, nightly and local |
| 7 | tier-three reader | `docs/design/operating-rules-contract.md` stated in four places that `pr.yml` runs the unit tests | fixed |
| 8 | tier-three reader | the layout note said a pin bump's pull request runs the provider regressions, and listed removed jobs among those restoring the venv | fixed: the nightly run covers them and a pin bump dispatches full.yml on its branch |
| 9 | tier-three reader | the layout note said no workflow runs a schedule | fixed |
| 10 | tier-three reader | `pyproject.toml` marker text and a `ci/pr_checks.sh` comment named shards of `pr.yml` | fixed |
| 11 | tier-three reader | a `full.yml` run dispatched on a branch, or cancelled as a whole, opens no red-main issue | boundary: the report job is scoped to `main` by design; recorded as residual risk |
| 12 | `lint` job on the third commit | the guide chains of `ci/AGENTS.md` and `kaggle_kernel/AGENTS.md` exceeded 32768 bytes by 68 and 49 (`ci/check_agents_chain_size.sh`) | fixed: the added guide sentences are shortened; chains read 32713 and 32716 |
| 13 | `types` job on the third commit | 50 s, over the 45 s limit, on the head that edits `pyproject.toml`, a key of the mypy cache | boundary: a cold cache follows any `pyproject.toml` change; 21 s on the first head |
| 14 | the Advisor | the shrink-only seed comparison with `origin/main` cannot fail on a nightly run of `main`, so moving it nightly drops it | fixed: `ci/seed_provenance.py --shrink` runs in the `types` job (1 s measured) |
| 15 | the Advisor | the nightly path, the whole suite on the head and the branch-protection step were unproven or unstated | whole suite dispatched on the branch: four jobs pass (150 to 433 s); the protection contexts are read before and after the removal; the scheduled run stays not run |
| 16 | Codex (one round, head 4a83203) | a `workflow_dispatch` run of `pr.yml` on a branch skipped the shrink comparison, the path of pull requests that `GITHUB_TOKEN` opens | fixed: both steps run unless the event is a push |

Both readers confirmed that `pr.yml` is valid with exactly three jobs, that `full.yml` selects a superset of what
the removed jobs ran (it adds the three `nightly` tests and all of results/live), that no script or workflow waits
on a removed check name, and that the `types` job still saves the caches pull requests restore. The second free
reader of the first pass reached its usage limit: not run. agy: not run, its quota is exhausted until 2026-12-26.

## Residual risk

A regression in the test suite surfaces the next morning on `main`. The seed-ledger accounting and the
provider-library regressions run nightly only; the shrink comparison stays on pull requests. Until the first scheduled `full.yml` run reports, the nightly path
rests on one manual run.
