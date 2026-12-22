### Verdicts

1. **Claim 1 (draft push runs `lint`, `types`, `contracts` only): Confirmed.**
   On `pull_request` (`opened`, `synchronize`, `reopened`) for a draft PR, `github.event.pull_request.draft` is `true`. `lint`, `types`, and `contracts` carry no `if:` guard and run; `tests-shard`, `arm`, and `arm-macos-shard` guard on `!github.event.pull_request.draft`, and `tests` and `arm-macos` guard on `always() && !github.event.pull_request.draft`, so all five are skipped ([pr.yml](../../../../.github/workflows/pr.yml#L84-L313)). (A PR with merge conflicts triggers no `pull_request` event at all, which is unchanged GitHub behavior.)

2. **Claim 2 (`ready_for_review`, ready push, push to `main`, `workflow_dispatch` run every job): Confirmed.**
   On `ready_for_review` and ready-PR pushes, `github.event.pull_request.draft` is `false`. On `push` to `main` and `workflow_dispatch`, `github.event.pull_request` is absent and evaluates to `null`, which is falsy in GitHub Actions expressions. In all four cases `!github.event.pull_request.draft` evaluates to `true`, every job runs, and each dynamic `name:` short-circuits to its required context name ([pr.yml](../../../../.github/workflows/pr.yml#L142-L313)).

3. **Claim 3 (no PR can merge before `tests` and both `arm` legs pass; skipped jobs never report a required context name): Partially confirmed (merge gate holds; sub-claim on `tests` job ID is unguarded).**
   No event sequence (`draft`, `ready`, `push`, `rerun`, `converted_to_draft`) allows a merge without a full run on the head:
   - GitHub blocks merging a draft PR; `converted_to_draft` is not in `types`; a `rerun` of a draft run replays `draft: true`; a `workflow_dispatch` on a draft branch runs the full suite.
   - However, GitHub Actions does not evaluate expressions in `jobs.<job_id>.name` when a job is skipped, displaying the raw expression or falling back to `job_id`. Because the job ID `tests` ([pr.yml](../../../../.github/workflows/pr.yml#L141)) equals the required context name `tests`, any fallback to `job_id` would report `tests` as `skipped` (which branch protection treats as passing). The two `arm` legs remain safe because their job IDs (`arm`, `arm-macos`) differ from their required context names (`arm (ubuntu-26.04-arm)`, `arm (macos-26)`), so the PR still cannot merge.

4. **Claim 4 (concurrency group cancels a draft run when the ready run starts and loses no required result): Confirmed.**
   Both the draft `pull_request` run and the `ready_for_review` run share `group: pr-${{ github.event.pull_request.number || github.ref }}` with `cancel-in-progress: ${{ github.event_name == 'pull_request' }}` ([pr.yml](../../../../.github/workflows/pr.yml#L22-L24)). The `ready_for_review` run cancels any in-progress draft run and executes all six required checks on the same head commit, losing no result a merge needs.

5. **Claim 5 (guide sentences agree with the workflow and with each other): Falsified.**
   [codex-review-loop.md](../../../../docs/runbooks/codex-review-loop.md) states that `gh pr ready` "starts the rest," contradicting the workflow, [AGENTS.md](../../../../AGENTS.md) ("starts the full set"), and [layout-and-gates.md](../../../../ci/layout-and-gates.md) ("starts every job"). Additionally, [operating-rules-contract.md](../../../../docs/design/operating-rules-contract.md) still says `pr.yml` runs `tests` on "every pull request and every push to main" (though that file is already stale on the 4-vs-6 check count).

---

### Findings (ranked by consequence)

1. **Medium — `tests` job ID matches the required context name (`tests`) under skipped-job `name` expression behavior.**
   - **Location:** [.github/workflows/pr.yml](../../../../.github/workflows/pr.yml#L141-L144).
   - **Mechanism:** Per GitHub's *Troubleshooting required status checks* documentation, a job skipped via `if` reports a `skipped` status that branch protection treats as passing. When a job is skipped, GitHub Actions skips evaluating expressions in `jobs.<job_id>.name` (rendering either the raw expression string or falling back to `job_id`). For `arm` (`arm (ubuntu-26.04-arm)`) and `arm-macos` (`arm (macos-26)`), the job IDs do not match the required context names; for `tests`, the job ID `tests` is identical to the required context name.
   - **Consequence:** Even though the two `arm` legs still block an accidental merge, renaming the job ID `tests` (e.g., to `tests-summary` or `tests-gate`) removes the reliance on GitHub never falling back to `job_id` for `tests`.

2. **Low — `codex-review-loop.md` misstates what `gh pr ready` runs.**
   - **Location:** [docs/runbooks/codex-review-loop.md](../../../../docs/runbooks/codex-review-loop.md).
   - **Mechanism:** The added sentence reads: *"A draft runs `lint`, `types` and `contracts` only, and `gh pr ready` starts the rest."* `ready_for_review` starts all jobs (including `lint`, `types`, and `contracts`) and cancels any in-progress draft run.
   - **Consequence:** A reader expecting `gh pr ready` to preserve an in-progress draft run or skip re-running `lint`/`types`/`contracts` will be misled. Changing "starts the rest" to "starts the full set" aligns it with [AGENTS.md](../../../../AGENTS.md) and [ci/layout-and-gates.md](../../../../ci/layout-and-gates.md).

3. **Informational — Pre-existing stale table row in `operating-rules-contract.md`.**
   - **Location:** [docs/design/operating-rules-contract.md](../../../../docs/design/operating-rules-contract.md).
   - **Mechanism:** Row states `pr.yml` runs `tests`, `lint`, and `types` on "every pull request and every push to main" (and lines 99 and 206 still refer to "the four `pr.yml` checks"). Not introduced by this diff, noted for completeness against Claim 5's falsifier.
