# Justifications: agy Neon low red team of PR 1106 (head f2f5182de)

1. **retain_run.sh would break the next retention's CI** (a per-change report name absent from core-287's replays). Confirmed against
   ci/AGENTS.md (every bound record must be listed under a gate's replays). Fixed in b5d1d7c43: the folded report has one
   path, `docs/evidence/ghost_runs/result.chain/report.json`, rewritten and rebound with each change, so core-287's
   command and replays stay fixed.
2. **An empty merge writes a change file.** Confirmed: `merged_result()` records a merge entry even with nothing added.
   Fixed in b5d1d7c43: `ghost_run.merge` returns before writing when it adds no run, pair or replacement.
3. **The chain test misses a skipped report step.** Confirmed. Fixed in b5d1d7c43:
   `test_folded_report_covers_every_audited_run` requires the folded report's rows to name every audited run. A byte
   comparison stays on demand (core-287), since the report is a runner-image float record.
4. **apply() accepts a run named twice in order.** Confirmed. Fixed in b5d1d7c43 with `test_a_run_named_twice_fails`.
   The `latest` command-line helper and its unchained fallback left with the fixed report path.
5. **Claims 1, 3 and 5 hold.** Accepted.
6. **Uncovered #1082 items** (core-280, core-615). Boundary: core-280 is fixed by PR 1104 (merged); core-615's timeout and the
   full on-demand rerun stay open on #1082.

Validation after the fixes (compute workstation, `ci-py3.14.7`): ruff, mypy, shellcheck clean; 21 tests of the chain,
coverage, retain and merge files pass; the ledger tests (`-k "replayed_record or runner_image"`) pass; the folded
report and the base report each match their files byte for byte; every Markdown link resolves.
