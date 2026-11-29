# Review: Ascella check split (PR #1066)

Owner-chosen reviewers: an opencode-go free red team (opencode-go/hy4-flash-free, first model of the list, report in the
ignored `docs/local/reviews/ascella-ci-check-split/`), then the Advisor.

## Red-team findings and dispositions

1. `--plan-check` and a first retention fail on the current sources. Boundary: a repeat that would execute stays bound
   to the producers it was preregistered with; re-arming it needs a successor campaign that binds the current
   producers. The plan path is now tested directly (`test_plan_check_binds_the_current_producer_digests`).
2. Frozen mode copied producer digests from `campaign-v2.json` without binding that file. Fixed: the checker pins the
   successor's sha256 (`SUCCESSOR_CAMPAIGN_SHA256`) and the replay refuses other bytes
   (`test_replay_refuses_an_edited_frozen_successor`); the drift test now changes the built side, as a producer edit
   does.
3. A first retention cannot succeed with drifted producers: confirmed by the red team's own measurement.
4. No caller uses the old one-argument signature; the schedule calls the script by CLI, and `ci/gates.json` holds no
   entry for it. Confirmed by grep.
