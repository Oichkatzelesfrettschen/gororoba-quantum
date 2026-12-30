# Review record: Codex review scripts run from gororoba-infrastructure

Pull request 1340 removes the four Codex review scripts of `scripts/` and points the guide and runbooks at the shared
copies in `workspace/` of gororoba-infrastructure. `workspace/review_tier.py` reads T3 from the line count (581 changed
lines, 526 of them deletions).

Readers: `agy` on gemini-4-neon-low and `opencode` on subq-savant-1.4-free, one brief over 3f875ac61. Both hold the
claims on argument order, retained behavior, the three defects of the old copies and the unchanged review order.

| # | Finding | Raised by | Verdict | Evidence or fix |
|---|---|---|---|---|
| 1 | No document says where `INFRA` points, so a cold worktree cannot find the scripts | agy, Savant | survives | the runbook computes it from `git rev-parse --git-common-dir`; run from a worktree and the primary checkout, it finds the scripts |
| 2 | Bare `workspace/...` commands fail from this repository | agy, Savant | survives | the runbook states that each runs as `"$INFRA/workspace/..."`, and the guide points to the runbook |
| 3 | The `quota-limit` sentence omits that a newer clean receipt or summary clears it | Savant | survives | the sentence names both conditions |
| 4 | "Each script reads the repository" is wrong for `codex_usage.py` | Savant | survives | the sentence names the shell scripts |
| 5 | The request script prints a `workspace/...` wait command that fails when copied here | agy, Savant | boundary | the text belongs to gororoba-infrastructure; the runbook covers paths a script prints |
| 6 | The text shows script names and the usage threshold of a private repository | Savant | boundary | `AGENTS.md` on `main` already names that repository and `workspace/review_tier.py`; the new text adds script names and the usage rule, and no address, host, account or credential location |

Findings: 6. Survives and fixed 4, boundary 2.

The owner chose no further reader. The Advisor read c5c672e71, confirmed the six verdicts and raised three points:

| # | Finding | Verdict | Evidence or fix |
|---|---|---|---|
| 7 | "The PR stays a draft" on usage exits 3 and 4 has no source | survives | the workspace reference skips the round, records the reading and takes an `agy` delta read; both runbooks say so |
| 8 | `scripts/resolve_answered_threads.sh` is pinned by sha256 in two `results/ripple/` records | refuted as a blocker | no script, test, gate or workflow names `principal-integration-validation.json` or `review-scope-validation.json`; only other records of `results/ripple/` link them. Their digest of `codex_review_status.sh` already differed on `main` |
| 9 | The request and wait scripts have not run from this repository | survives | the hosted Codex round of this pull request ran the runbook block from a worktree: usage 96 percent left, one request posted, a verdict read |

Hosted Codex, one round on a1d8e0c4f (requested by the shared `codex_review_request.sh`): clean comment at
2026-12-22T00:07:53Z, no findings.
