# Review: on-demand replay gate for the Ascella day-repeat analysis (PR #1075)

Owner-chosen reviewers: `codex` on gpt-daybreak-blue at high effort and an opencode-go free red team
(opencode-go/hy4-flash-free, the first model of the list; opencode-go/glm-5.3-flash as the paid fallback did not
run). Both read head 156d730f34a657964d777b440e4917139ab542fd on one brief built from the workspace template; the
Advisor reviews last. Raw output stays in the ignored `docs/local/reviews/ascella-day-repeat-replay-gate/`.

The codex run was stopped by the operator after its analysis and before its final report: its browser tool wrote two
snapshot files into the worktree, and it then tried to remove them through a tool outside its read-only sandbox. The
findings below are taken from its progress messages; the two files went to the trash, and the tree was clean after. Its session store shows one `node_repl` call that ran
outside the sandbox: both renames it attempted (to `/dev/shm`) failed with EXDEV, and a second call failed at `mkdir`
under `~/.cache`, so nothing moved.

## Findings and dispositions

1. codex and opencode, should-fix: the gate compares a float record that its command names internally, but declares no
   `replays` and the record sits in neither the ledger's `records` nor its `exempt` map, unlike the field-wise
   replays core-205, core-206 and core-613. Fixed in 477bee0d3: the gate declares the record under `replays`, and
   `ci/runner_image_records.json` lists it under `exempt` with the reason that the gate skips the identity fields
   `campaign_sha256` and `scheduled_analysis_source_sha256`, so a runner-image rewrite reproduces the values but not
   the file. `ci/runner_image_records.py check` stays clean.
2. codex, candidate: "the runbook overstates what `add` enforces". Codex's reasoning for it is encrypted in its session
   store and its report was never written, so its argument was not recovered. Checked against `add` and `receipted`
   in `ci/runner_image_records.py`: `add` refuses bytes without a receipt for the current image, so the binding
   clause holds; the overstatement found was the plural "the scripts that wrote it", since only
   `scheduled_analysis_source_sha256` differs from today's sources (item 3). Fixed in 11aef88b8: the runbook names the two
   skipped identity fields and states that `add` binds only bytes that carry a runner-image receipt.
3. opencode, nit: the brief's claim 3 premise was wrong in part. `analysis_source_sha256` in the record equals today's
   `scripts/ascella_transition_day_repeat.py`; only `scheduled_analysis_source_sha256` differs from today's checker.
   The conclusion stands on the receipt rule of `add` (`ci/runner_image_records.py`), and the runbook claims no
   current mismatch.
4. codex: a mutation probe changed each of the 81 non-identity leaves of the record and the replay rejected every one
   (claim 1). Both reviewers ran the gate under the gates-lane interpreter: PASS.
5. opencode: `seconds`, `workers`, `requires` and `runtime` fit the conventions of neighboring gates (claims 5 and 6
   survive; the runbook's pre-edit sha256 is pinned nowhere).
