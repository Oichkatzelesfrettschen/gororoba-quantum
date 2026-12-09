# Review record: the standing reviewer pair in the repository guide

Pull request 1201 changes the first bullet of "Reviews and merges" in `AGENTS.md`: run the standing local pair
without a question, offer further readers through the question tool when a change needs a deeper reading, and close
with the Advisor, as the workspace guide states. The owner's answer of 2026-12-09, through the question tool:
"Standing pair unless it seems like we need some additional deep dives and models, red team has the opencode-go and
reviewers have grok as well and opencode go: so standing pair unless more will help".

Reviewers: `codex` on gpt-daybreak-blue-latest at medium effort and `agy` on gemini-4-neon-medium, one brief over
this pull request and the workspace guide's own, reading 1a500128d here; the Advisor last. Raw output stays in the
session's ignored files; the findings on the workspace guide are recorded with its own pull request.

| # | Finding | Raised by | Verdict | Evidence or fix | Advisor |
|---|---|---|---|---|---|
| 1 | The bullet states a rule in the indicative and the passive ("further readers are offered") | agy, codex | survives | the bullet now reads "run ... offer ... close" | confirmed |
| 2 | "Needs a deeper reading" carries no example here | agy | boundary | the bullet defers to the workspace guide, which gives the examples | confirmed as boundary |

Both reviewers found no other guide, runbook or skill of this repository that still tells the operator to ask which
local reviewers run; `ci/AGENTS.md` and `docs/runbooks/codex-review-loop.md` hold no reviewer-selection rule.
