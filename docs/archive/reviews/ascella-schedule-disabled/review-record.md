# Review: disabled Ascella day-repeat schedule (PR #1069)

Owner-chosen reviewers: `codex` on gpt-daybreak-blue at high effort, and an opencode-go free red team
(opencode-go/hy4-flash-free, the first model of the list, with opencode-go/glm-5.3-flash as the paid fallback, which
did not run). Both read head 6ab21150880705c0b86459289bbb0b3ad2453a48; the Advisor reviews last. Raw reports stay in
the ignored `docs/local/reviews/ascella-schedule-disabled/`.

## Findings and dispositions

1. codex, should-fix: a manual `run` dispatch that names a disabled schedule bypasses the enabled-only `list`, and
   the tick calls `publish` after `step` returns `stop`, so the no-push wording of the brief's claim 2 is too broad.
   Refuted as a defect of this change: the loop in `scripts/qd_schedule_tick.sh` calls `publish` after every `step`
   outcome, and on origin/main the same named dispatch of this schedule (enabled, its one job `passed`) gets `done`
   and reaches the same `publish`. `publish` syncs the schedule's state files to its own `quandela-runs/<name>` data
   branch and commits only a difference, so the push behavior is identical before and after; `step` returns `stop`
   for a disabled schedule before any submission, recovery or collection. The pull-request body claims only that the
   schedule plans and never submits. Advisor: confirmed.
2. opencode red team: no findings; its claim-2 sentence that no push path exists is wrong on the point codex raised (item 1); claims 1 to 5 survive with the falsifiers run (status `passed`, the enabled guard
   at `qd_schedule.py` `step`, no reference to the pre-edit sha256, no retirement rule in the runbook, gate core-676
   green).
3. Both reviewers: `bdsc-drift-series` stays the one listed schedule with all seven jobs `passed`, so a full tick
   disables `quandela-schedule.yml`, as the runbook's "every enabled schedule done or stopped" row states.

## Advisor

The Advisor confirmed item 1 as identical behavior before and after the change, confirmed item 2 with the claim-2
correction, and asked that the body's `list` comparison be measured; `python3 scripts/qd_schedule.py list` on origin/main
60ecd9e53 prints both `ascella-transition-day-repeat.json` and `bdsc-drift-series.json`. The opencode stream reads only
files inside the worktree under review.
