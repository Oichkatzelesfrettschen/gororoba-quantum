# The annulus residual test of the sector 59 offset bias: review

Pull request 1377, tier T3 by size (560 added lines; no single file above T1). Two readers read 12db2f9d7 on one
[brief](brief.md) of six claims: `agy` on gemini-4-neon-low, and opencode on subq-savant-1.4-free at high effort. The
second reader had no shell. The first ran while the correction of finding 2 stood uncommitted in the worktree, which its
wrapper reports as a changed tree; the edit is one line of `detector-falsification.md`.

| # | Finding | Raised by | Disposition |
|---|---|---|---|
| 1 | `detector-falsification.md` says in its first table that ED138 sectors 12, 93 and 104 are unscored under GLS | Savant | Boundary: that table keeps the verdicts "as recorded", and the outcomes table below it reads 12 and 104 as scored |
| 2 | The same file asserts that a minority of heavy-tailed bins carries the bias | Savant, agy | Fixed: the sentence is marked as a hypothesis |
| 3 | The sector 59 offset amplitude is -0.831 and not -0.818 | Savant, by hand sorting | Refuted: `statistics.median` over the 84 offset rows gives -0.8175, from the middle pair -0.8216 and -0.8134; every other cell of the results table recomputes too |
| 4 | The order of prediction and measurement is unverified without git | Savant | Refuted: 393f8f809 (13:00:07) precedes 787593e4a (13:17:27), and the script differs between them by one blank line |

Findings: 4. Fixed 1, refuted 2, boundary 1. The first reader confirms claims 1 to 5 and recomputes every number of the
results table. Both readers falsify claim 6 at the sentence of finding 2. The Advisor, last among the local readers, found
nothing that changes a result.
