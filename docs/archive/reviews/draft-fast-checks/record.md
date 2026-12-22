# Review record: draft pull requests run the fast jobs only (PR 1358)

Tier T3 (a path under `.github/`). The owner chose fast checks only for drafts on 2026-12-21 through the question tool,
and no further reader after the pair. agy on `gemini-4-neon-low` and opencode on `opencode/subq-savant-1.4-free` read
b4233257f on [one brief](brief.md): [review-agy.md](review-agy.md), [review-savant.md](review-savant.md). Savant's
session refused shell execution.

| Finding | Disposition |
|---|---|
| Claims 1, 2 and 4 (which events run which jobs, cancellation) | Confirmed by both |
| agy 1, Savant residual: the job id `tests` equals the required name, so a fallback to the id would report it skipped | Fixed in 9624c650f: the id is `tests-summary`. Draft run 50983637259 shows the unevaluated `name` expression, not the id |
| agy 2: "`gh pr ready` starts the rest" | Fixed in 9624c650f: it starts the full set |
| agy 3, Savant 1 and 2: `operating-rules-contract.md` says the unit tests run on each pull request, and "four" checks | Fixed in 9624c650f for the current-state rows. Boundary: the recommendation list and the appendix record the text adopted at the time |
| Savant 3: the shard names stay static, so a future required shard would pass when skipped | Fixed in 9624c650f: `ci/layout-and-gates.md` states the rule for a new required check |
| Savant 4: a pull request that edits `pr.yml` runs its own version | Boundary: it holds for every workflow edit and predates this change |
| Savant 5: "each later push runs them all" is false after a conversion back to draft | Fixed in 9624c650f: "while it stays ready" |
| Savant 6: a conflicted or first-time fork pull request starts no run | Boundary: neither can merge |
| Savant 7: a later draft push cancels a ready run | Boundary: the required names stay unreported, so the merge stays blocked |
| Session: the text said a skipped job shows the evaluated name | Fixed in 9624c650f |

Draft run 50983637259 on b4233257f started lint, spelling, types and contracts, and skipped the five test and arm
jobs under names that match no required context. The ready run is read on the pull request before the merge.

## Last readers

The Advisor read 0cf28c2d9 and upheld every disposition.

| Finding | Disposition |
|---|---|
| Advisor 1: the reviews index conflicts with main after pull request 1353, and a conflicted pull request starts no run | Fixed: main is merged into the branch with both index rows |
| Advisor 2: a watch that accepts skipped checks reads a finished draft run as green | Boundary: branch protection still refuses the merge. This merge waits for each of the six required names to report success |
| Advisor 3: only the ready run shows that the full path reports the exact required names | Read on the pull request before the merge |
| Advisor 4: the pull-request text misstated the name of a skipped job and left out spelling | Fixed in the pull-request text |

The hosted Codex round reads the ready head; its result stands on the pull request.
