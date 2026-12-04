# Local review round, PR 1137

The owner chose the reviewers of PR 1153 for this pull request on 2026-12-03: codex daybreak-blue high, grok and
agy Hydrogen high as reviewers; opencode glm and agy Neon medium (in place of the absent agy Flash) as red teams.
All read 3fa9554ce. The [Advisor's earlier note](advisor.md) left the merge with the owner; the Advisor read this
round last.

Reports: [codex](codex.md), [grok](grok.md), [agy Hydrogen high](agy-gemini-4-hydrogen-high.md),
[opencode glm](opencode-glm-5.3.md), [agy Neon medium](agy-gemini-4-neon-medium.md).

| Finding | Reviewer | Disposition |
|---|---|---|
| The directory exemption leaves prediction.json and any new file unbound, and its reason does not follow for prediction.json; the rotation scan binds its own | Hydrogen, Neon, opencode | owner decision of 2026-12-03: merge now, bind later. b001237d6 states the exemption of prediction.json as a choice, and issue 1161 tracks the binding |
| core-615's 1,212 s was measured at 8ff586368, before the merge of main | codex, grok, Hydrogen, Neon | fixed in the pull-request text: an estimate at the merged head, core-615 not rerun |
| "A dedicated gate already ran this check" had no source | codex, grok | fixed in the pull-request text: no gate ran it; core-615 reached it through the removed test only |
| The docstring said the gate runs the rebuild on every worker | Hydrogen | fixed in b001237d6: one process whose pooled maps use every allocated worker |
| The gate chains no --self-test; other audit tests of the module still run pooled fits serially in core-615 | Neon, opencode, Hydrogen | boundary: both predate this change; stated as residual risk |
| The gate was not run through ci/run_gates.py | Neon, codex | boundary: its command ran with an explicit worker cap (3,864 s, exit 0); stated as not run |
| Four index rows belong to other pull requests | Neon | boundary: a hosted Codex finding asked for them (e498cab78) |

Validation at b001237d6 on the compute workstation: the runner-image and manifest test modules pass (8 with the
audit tests deselected, 19 with them).
