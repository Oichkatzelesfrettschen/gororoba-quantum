# Review reconciliation: evidence lint scope and the standalone campaign contract (pull request 1182)

The brief is [brief.md](brief.md). Both reviewers read head 7b7fdccadc3d199702f3f83d146c2bb1ea70a6d2:
- codex on gpt-daybreak-blue-latest at medium effort (code review).
- agy on gemini-4-neon-medium (red team).
- The Advisor last.

| Finding | Source | Disposition |
|---|---|---|
| The thirteen pathion names keep the contract's invariant | codex 1, agy 1 | No findings. The runtime sets match, and their intersection with the default groups is empty. `live_run` enforces co-run isolation from the same function. |
| Ruff scope: an explicit path under `--extend-exclude` stays linted | codex 2, agy 2 | No findings. Ruff 0.17.4 without `--force-exclude` lints all four analysis files. Every other scratch-runs file is hash-pinned in its directory's `SHA256SUMS` and already outside sources-122. |
| The typing edits change no result | codex 3, agy 3 | No findings. agy reran `scratch_ranks.py` and reproduced the committed TSVs byte for byte. Codex could not run the nuisance replay in its read-only sandbox. |
| Claim 4 ("no pin") is false: `scratch-runs/closure-windows/transport-manifest.json` and four receipts record `maximal_contracts.py` at digest 7d7e3f2e..., and `closure-windows-stage.py` treats it as a frozen input | codex (important) | Confirmed as a wording error. The edit stays: the manifest is a historical full-tree snapshot of an earlier commit. Of its 483 file digests, 69 already differ from or are missing on origin/main. No gate or test runs `closure-windows-stage.py`. The pull-request body now states this. |

## Advisor verdicts

The Advisor accepted claims 1 to 3. It ruled Codex's claim-4 finding a wording error, with the edit standing, and asked for four changes, now made:
- remeasure the snapshot count on origin/main;
- cite the `SHA256SUMS` pins;
- state that the nuisance no-change claim rests on inspection;
- report `review_checks.py`'s B023 findings as open on #1122, with no other branch named as their fix.

`sh ci/pr_checks.sh lint`, `types` and `tests tests/ci` passed on b9de0e076.
