# Review: disabled bdsc-drift-series schedule (PR #1080)

Owner-chosen local reviewers: none (owner, 2026-11-29), since the change repeats PR 1069 for the last enabled
schedule; the Advisor reviews last and the hosted Codex round follows. The PR 1069 record
([ascella-schedule-disabled](../ascella-schedule-disabled/review-record.md)) holds the reviewed mechanism: `step`
returns `stop` for a disabled schedule before any submission, recovery or collection, and `publish` syncs only that
schedule's state files to its own `quandela-runs/<name>` data branch.

## Checks on this change

- `scripts/qd_schedule.py status`: t1 to t7 `passed` (2026-10-24).
- Gate core-676 green; `scripts/qd_schedule.py list` prints no schedule.
- The pre-edit sha256 is pinned in no tracked file of the four repositories.
