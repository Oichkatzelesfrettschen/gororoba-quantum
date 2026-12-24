# Codex review loop, stacked PRs and merging

Hosted review runs in a fixed order, each stage at most once per PR: Codex,
then the owner (AGENTS.md, "Reviews and merges"). No Copilot review is
requested, assigned or watched on any PR (owner, 2026-11-17).

The review scripts live in `workspace/` of the private gororoba-infrastructure
repository, whose checkout sits beside this repository's primary checkout.
Every `workspace/` path below, and every one a script prints, names a file
there and runs as `"$INFRA/workspace/..."`. The shell scripts read the
repository from the `origin` of the current directory, so run them from this
repository's checkout or any worktree of it:

```sh
INFRA=$(dirname "$(git rev-parse --path-format=absolute --git-common-dir)")/../gororoba-infrastructure
"${PYTHON:-python3}" "$INFRA/workspace/codex_usage.py" && gh pr ready PR
sh "$INFRA/workspace/codex_review_request.sh" PR
sh "$INFRA/workspace/codex_review_wait.sh" PR 3600 LOG
```

`codex_usage.py` runs before `gh pr ready`, because the Codex app can start a
round when a draft turns ready. It exits 0 when more than 25% of the shared
Codex usage remains, 3 at or below that, and 4 when the reading is unknown. Exits
3 and 4 skip the hosted round, except that the owner's word admits it on 4. The
review record then carries the reading, an `agy` delta read checks the fixes of
the Advisor's findings, and the owner decides the merge.

Codex, the chatgpt-codex-connector app, reviews only on request: an issue
comment `@Codex review` asks for a review of the current head; the mention
carries the capital C by the owner's ruling of 2026-11-15
([codex-review-stalls.md](codex-review-stalls.md) holds the measurements).
The operator
requests one when the PR is a merge candidate, through
`workspace/codex_review_request.sh PR`: it refuses a request when the PR's own
diff (`git patch-id --verbatim` of merge-base..head against current main,
without context lines) equals the last reviewed head's, so a merge of main
earns none, when a round was already requested, and when `codex_usage.py` exits
3 or 4. On an unknown reading (exit 4) the owner's word admits the request
through `CODEX_REVIEW_UNKNOWN_USAGE=proceed`. When the Codex app reports exhausted code-review
quota, the owner decides how the PR proceeds. A round that never completes
follows [codex-review-stalls.md](codex-review-stalls.md).

- *Progress.* The bot keeps one summary comment per PR, marked
  `codex-pull-request-review-summary`, which reads Running while a review is in
  progress.
- *Outcome.* A review with findings publishes inline review comments with P1 or
  P2 badges. A clean review either posts an issue comment whose text, after
  an optional `<!-- codex-review-receipt:v1 -->` marker, begins "Codex
  Review: Didn't find any major issues" with a reviewed commit matching the PR
  head, or adds an app-owned `+1` reaction after the completed summary update
  for the current head. A prior reaction cannot qualify a later review round.
- *Status tool.* `workspace/codex_review_status.sh PR...` prints each PR's head,
  summary head, review state, and head-bound clean signal, then every unresolved
  thread with its root comment id and full body. It accepts comments and
  reactions only from the stable app and bot identities, requires the clean
  comment to follow the current review request and the reaction to occur
  strictly after the completed summary update. It paginates every issue,
  reaction, thread, and thread-comment connection, then re-reads the head and
  PR update marker, and summary to reject a changing snapshot. While the newest
  request is unanswered the verdict stays `pending`, and threads of the earlier
  round print below it. A usage-limit reply of the bot reads
  `verdict=quota-limit` when it is newer than that request and than any clean
  receipt or completed summary of the head.

## One round, per PR

1. Wait until the Codex review completes: its summary stops reading
   Running. `workspace/codex_review_wait.sh PR DEADLINE LOG` waits on the
   review and the checks and repeats a request once when a round shows no
   result after 600 s, since up to one request in seven gets no result from the
   service ([codex-review-stalls.md](codex-review-stalls.md)).
   Then read every unresolved thread
   in full from `workspace/codex_review_status.sh` or the GraphQL thread connection.
   Threads can arrive between rounds and attach to the newest commit, so the
   open-thread list,
   not memory of the last round, is the work queue.
2. Triage each thread against reachability.
   - A defect a user reaches through a documented interface (the CLI, the
     record files the program writes, the default flow) gets a fix.
   - A claim the source refutes gets the refuting line in the reply.
   - Malformed or adversarial input outside the documented domain gets a reply
     naming the boundary and a follow-up issue.
3. Fix every reachable thread on the PR's own branch in one commit. A change to
   calibration admission, the approval comparison, the submission path or
   execution readiness also gets a live dry run, and a change to
   qiskit-ibm-runtime usage also gets `/migrate-qiskit-ibm-runtime`
   ([qiskit-skills.md](qiskit-skills.md)). Then push.
4. Reply to each thread's root comment with
   `gh api repos/OWNER/REPO/pulls/PR/comments/ID/replies -f body=...`. The reply
   begins with one of three markers, then says what changed or why:
   - `Fixed in <commit>`
   - `Refuted:` followed by the refuting source line
   - `Boundary:` followed by the documented limit and the follow-up issue
5. Run `workspace/resolve_answered_threads.sh PR`. It resolves only threads
   carrying a reply from the authenticated operator that begins with one of
   those markers, and lists every other open thread as unanswered. A comment
   such as "will fix" or a question resolves nothing. Never resolve a thread
   whose finding has not been read and answered.
6. The Codex round ends when every thread is answered and resolved; a round
   that produced no thread ends at once. The push that fixed its findings
   earns no second Codex request: `workspace/codex_review_request.sh PR`
   refuses one and names the owner.
7. Report to the owner: the head, the checks, each reviewer's findings and
   their dispositions, and anything left open. The owner decides the merge
   or a further round.

## Stacked PRs

- Each branch builds on the one below it, so a fix lands on the lowest branch
  that holds the code and then merges upward, branch by branch, with
  `git merge --no-ff`.
- Rebasing is out because the permission harness denies force-push.
- When one file conflicts heavily, take the lower branch's reviewed version and
  re-apply the upper branch's own changes on top, and run a dry run on every
  branch the merge touched.
- A scripted merge stops on a conflict before any later command stages:
  `git merge --no-ff origin/main || { git diff --name-only --diff-filter=U; exit 1; }`.
  The failed merge has already written the clean paths and the conflicting
  paths' stages 1 to 3 to the index and markers to the work tree, so resolve
  each listed path or run `git merge --abort`. A chain that runs `git add -A`
  instead records the marker text and clears the unmerged state, and the next
  commit seals it.

## Merging

A PR merges after this sequence:
1. The operator reviews the whole PR diff against origin/main, every commit
   regardless of author, and fixes what that review finds.
2. Codex reviews the head once; every thread is fixed, refuted or
   bounded and resolved (One round
   above). A merge of main or a regenerated view earns no request:
   `workspace/codex_review_wait.sh PR DEADLINE LOG 600 REVIEWED_HEAD` names
   the head that round reviewed, accepts its verdict, waits on the current
   head's checks and requests nothing (the plain form treats a new head as an
   unreviewed round and re-requests after the stall interval).
3. The five `pr.yml` checks `lint`, `types`, `tests`, `contracts` and
   `arm (ubuntu-26.04-arm)` pass on the head. A draft runs `lint`, `types`, `contracts` and `spelling` only, and
   `gh pr ready` starts the full set. A push that changes the head reruns them; a red job gets its fix commit on the branch.
4. GitHub reports mergeable_state clean. While a PR's mergeable_state is
   `dirty`, GitHub starts no new `pull_request`-triggered run (a
   `workflow_dispatch` run still can), so a wait loop exits on `dirty`
   (`workspace/codex_review_wait.sh` exit 4), merges main, and waits again
   rather than polling for checks that never start.
5. The owner, consulted with the report of step 8 above, says to merge.

When the owner says "just merge", that is the decision of step 5, given at
once: the operator merges and cleans up and does nothing else, with no edited
body, no exception record and no further review. Steps 3 and 4 still bind the
merge itself, because branch protection on `main` requires the five checks
with admins enforced and refuses an earlier merge; while they run, one
background loop polls them and calls the merge once they pass and the state
is clean.

Then, bottom-up, for each PR:
1. Merge it with a merge commit:
   `gh api -X PUT repos/OWNER/REPO/pulls/PR/merge -f merge_method=merge`.
2. Retarget the next PR to main: `gh api -X PATCH repos/OWNER/REPO/pulls/NEXT -f base=main`.
   Deleting a base branch closes every PR that targets it, so the retarget
   comes first.
3. Delete the merged remote branch:
   `gh api -X DELETE repos/OWNER/REPO/git/refs/heads/BRANCH`.
4. Pull main in the primary checkout, then `git worktree remove` and
   `git branch -d` the merged branch.

## API use

Everything goes through REST with `gh api`, except review threads, which only
GraphQL exposes: both scripts list them through the reviewThreads connection,
and resolution uses resolveReviewThread and unresolveReviewThread.
