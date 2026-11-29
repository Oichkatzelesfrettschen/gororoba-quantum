# Review: disabled Ascella day-repeat schedule (PR #1069)

Owner-chosen reviewers: `codex` on gpt-daybreak-blue at high effort, and an opencode-go free red team
(opencode-go/hy4-flash-free, the first model of the list, with opencode-go/glm-5.3-flash as the paid fallback, which
did not run). Both read head 6ab21150880705c0b86459289bbb0b3ad2453a48; the Advisor reviews last. Raw reports stay in
the ignored `docs/local/reviews/ascella-schedule-disabled/`.

## Findings and dispositions

1. codex, should-fix: a manual `run` dispatch that names a disabled schedule bypasses the enabled-only `list`, and
   the tick calls `publish` after `step` returns `stop`, so the no-push wording of the brief's claim 2 is too broad.
   Boundary: `scripts/qd_schedule.py` `step` returns `{"outcome": "stop"}` for a disabled schedule before any
   submission, recovery or collection, and `publish` in `scripts/qd_schedule_tick.sh` syncs that schedule's state
   files to its own `quandela-runs/<name>` data branch and commits only a difference. The behavior predates this
   change and holds for every disabled schedule; the pull-request body claims only that the schedule plans and never
   submits.
2. opencode red team: no findings; claims 1 to 5 survive with the falsifiers run (status `passed`, the enabled guard
   at `qd_schedule.py` `step`, no reference to the pre-edit sha256, no retirement rule in the runbook, gate core-676
   green).
3. Both reviewers: `bdsc-drift-series` stays the one listed schedule with all seven jobs `passed`, so a full tick
   disables `quandela-schedule.yml`, as the runbook's "every enabled schedule done or stopped" row states.
