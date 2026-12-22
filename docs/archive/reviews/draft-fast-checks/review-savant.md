I'll start by reading the repository's AGENTS.md, then look at the material under review.

The shell is denied in this session, so I'll work with the file tools only (read-only, as briefed). Let me locate the material.

The workflow is clear. Now the guide files that describe it.

Let me look for a plan record or any other file that describes this change, which could pin down the diff without git.

# Review: draft pull requests run the fast jobs only

## Scope and method

I read `AGENTS.md` first as asked. This session has no shell (the shell tool is denied), so I could not run `git diff origin/main...HEAD`: I reviewed the files at the worktree HEAD and could not confirm which lines are new. The four guide files that state the draft rule are `AGENTS.md`, `ci/layout-and-gates.md`, `docs/runbooks/ci-runtime.md` and `docs/runbooks/codex-review-loop.md`; I also read `ci/AGENTS.md`, `docs/design/operating-rules-contract.md`, `.github/copilot-instructions.md`, `README.md`, and the other workflows. No subagent ran. There is no web tool here, so GitHub documentation statements are from knowledge and are marked as not re-verified against docs.github.com.

## Verdicts

**Claim 1 - holds.** `pr.yml` has eight jobs. On a draft `pull_request` payload (`draft: true`), `lint` (line 31), `types` (58) and `contracts` (153) have no `if` and run. `tests-shard` (84), `arm` (201) and `arm-macos-shard` (249) are gated on `!draft`; `tests` (144) and `arm-macos` (313) are gated on `always() && !draft` and also need a skipped job. Three run, five are skipped, and no other job exists.

**Claim 2 - holds for the workflow's own conditions, with two external exceptions.** On `ready_for_review`, on `synchronize` of a ready PR, on `push` to main and on `workflow_dispatch`, `draft` is `false` or null. GitHub casts null to false, so `!null` is true, and `null && 'x' || 'y'` yields `'y'`: every `if` and every `name` takes the ready form. The concurrency expression at line 24 (`github.event.pull_request.number || github.ref`) already relies on the same null dereference for push events, so if null handling errored, main pushes would already fail for reasons unrelated to drafts. Exceptions: GitHub starts no `pull_request` run for a conflicted PR ("Workflows will not run on pull_request activity if the pull request has a merge conflict", *Events that trigger workflows*; quoted from memory), and a first-time fork PR may wait for approval. Neither can merge.

**Claim 3 - holds.** The six required contexts are produced only by `tests` (142), `arm` (200) and `arm-macos` (311), plus the unguarded `lint`, `types`, `contracts`; no other workflow in `.github/workflows/` defines those job names. On a draft the three guarded jobs are skipped and each name expression evaluates to the `..., once ready` form. The verdict does not depend on whether GitHub treats a skipped required check as passed: if it does, the rename is what blocks the draft; if it does not, the skip blocks it. Payload staleness errs safe: a stale `draft: true` gives fewer jobs, and a stale `draft: false` (or a `workflow_dispatch`, where the field is null) runs the full set, so a green required context still means the tests and both arm legs ran and passed. `converted_to_draft` starts no run and cannot create a context, and a draft cannot be merged. Reruns keep the original payload, so a rerun of a draft run stays fast and renamed. Boundaries: a PR that edits `pr.yml` runs its own version of it, and a commit already validated in another PR or on main keeps its check runs.

**Claim 4 - holds.** The group `pr-<number>` is identical for the draft and ready runs (line 24), and `cancel-in-progress` is true for both because `ready_for_review` is a `pull_request` event (line 25). GitHub cancels the older in-progress run when the newer run enters the group. The ready run is a superset on the same head - `ready_for_review` does not move the head - so the only cancelled results are ones it recomputes. Push-to-main runs keep `cancel-in-progress` false, so a merged result is never replaced. One caveat: the group is last-writer-wins, so a later `pull_request` event (for example a push after converting back to draft) cancels a ready run; the merge then stays blocked because the required names remain unreported.

**Claim 5 - holds within the four guide files; the falsifier is met outside them.** `AGENTS.md:36-38`, `ci/layout-and-gates.md:21-28`, `docs/runbooks/ci-runtime.md:5` and `docs/runbooks/codex-review-loop.md:136-137` agree with each other and with `pr.yml`: a draft runs `lint`, `types` and `contracts`; marking ready starts the full set; six checks are required. But `docs/design/operating-rules-contract.md:20-21` (and `:166`) still says `pr.yml` runs the unit tests on each pull request, which a draft no longer does, and `:99`/`:206` say "the four `pr.yml` checks" where branch protection requires six. If that document is outside the brief's four guide files, the claim is confirmed for the material and those lines are a follow-up defect the change exposes.

## Findings, ranked by consequence

1. **Stale statement of what runs on a pull request.** `docs/design/operating-rules-contract.md:20-21`: "`pr.yml` runs lint, types and the unit tests on each pull request and each push to main"; repeated at `:166`. After this change a draft runs no unit tests (`pr.yml:84,144`). Same file at `:60` and `:74` states the CI runs on every PR without the draft qualifier. Remedy: add the draft qualifier or point at `pr.yml`.

2. **Four checks versus six.** `docs/design/operating-rules-contract.md:99` and `:206` say "the four `pr.yml` checks admit a merge", while `ci/layout-and-gates.md:73-75`, `AGENTS.md:36` and `docs/runbooks/codex-review-loop.md:136` say six. This is not draft-specific and may predate the change, but it contradicts the guides.

3. **Only the aggregation jobs are renamed.** `pr.yml:83` and `:248` keep static names (`tests (core)`, `tests (scripts)`, `arm (macos-26, core)`, `arm (macos-26, scripts)`) and are skipped on a draft. Today none is a required context, so claim 3 holds; if branch protection ever requires one, a draft skip would satisfy it under the skipped-means-passed rule the repo relies on (`pr.yml:9`, `ci/layout-and-gates.md:26`). Any new required check must be an aggregation job with a draft rename.

4. **The name-based guarantee is only as strong as the workflow file.** `pr.yml:14-16`: `pull_request` runs the workflow from the merge commit, so a PR that edits `pr.yml` can remove the guards or rename the jobs and report green required contexts without the real lanes. Branch protection matches names, not workflow content; the control is the required human review (`AGENTS.md` Reviews and merges), not branch protection.

5. **`converted_to_draft` is not subscribed.** `pr.yml:16` lists `opened, synchronize, reopened, ready_for_review`. A run started while ready continues after conversion to draft, and the guides' "each later push runs them all" (`ci/layout-and-gates.md:26`, `pr.yml:8-9`) is false after converting back to draft. No merge consequence: drafts cannot be merged, check runs are per commit, and the next `ready_for_review` runs the full set.

6. **`ready_for_review` does not literally run every job in two external cases.** A conflicted PR starts no run, and a first-time fork PR may await approval (*pull_request* docs, quoted from memory). Both leave merging impossible, so claims 2 and 3 are unaffected in practice.

7. **Concurrency is last-writer-wins.** `pr.yml:23-25`: if a draft-payload run (a push after converting to draft) is queued after a ready run, it cancels the ready run. The required names then remain unreported and the merge stays blocked; the cost is a repeated full run, never an admitted merge.

## What is sound

The aggregation design is the right shape: `tests` and `arm-macos` are the only jobs bearing the required names, they depend on their shards, and `always()` makes them report a failure instead of leaving the context pending when a shard fails or is cancelled (`pr.yml:141-151,310-320`). Main pushes keep `cancel-in-progress` false, so every merged result is checked. The three name expressions evaluate to the required names only when `draft` is false or null, which is exactly the full-set path.

## Residual uncertainty

I could not run a workflow, so the skipped-job check name rests on GitHub evaluating `jobs.<id>.name` for skipped jobs (as it does for skipped matrix jobs); if it ever fell back to the job id, the `tests` job id coincides with the required context `tests`. Renaming that job id (keeping `name`) would remove that single assumption. I also could not run the diff, so the operating-rules-contract findings are reported as out-of-diff unless that file is one of the four guide files.
