The pooled-gate migration is mechanically sound. Two review-claim defects remain; one affects the timing metadata.

## Findings, ranked by consequence

1. **Moderate — [computed] `core-615`’s 1,212-second value is not a HEAD measurement.**
   `ci/gates.json:1683` still runs the broad behavioral suite, while the merge added seven included test modules containing at least 45 test functions and modified another included module. The retained measurement explicitly belongs to commit `8ff586368` in `docs/archive/reviews/null-phase-scan-case-gate/advisor.md:11`. The command text stayed unchanged, but its collected suite changed. The 1,212-second value remains a plausible estimate; it cannot be described as measured for `3fa9554ce`. **[hypothesis]** The direction and size of the runtime change remain unknown. **[not rerun]** `core-615`.

2. **Low — [proved] Claim 2 is false as written.**
   `origin/main:tests/scripts/test_qi_pathion_null_phase_scan.py:472-474` contained the audit test calling `ps.check(CASES)`, and `ci/gates.json:1683` ran that module through `core-615`. The defensible claim is: “No other or dedicated gate ran the CLI check.” The checked-in review already uses that narrower wording in `docs/archive/reviews/null-phase-scan-case-gate/advisor.md:10`.

## Claim audit

1. **[proved] Confirmed.** The removed test called `ps.check(CASES)`. `check()` invokes `predictions()` at `scripts/qi_pathion_null_phase_scan_cases.py:1322`; `predictions()` runs both pooled expected decisions and operating characteristics at line 1234. Pytest fixes every xdist worker at `GOROROBA_WORKERS=1` in `tests/conftest.py:79`. Current-tree searches found no remaining null-phase test that calls `ps.check`. **[measured, not rerun]** The approximately 33 CPU-hour figure is retained only as the historical report.

2. **[computed] Falsified as phrased.** `core-615` already covered the call. `tests/test_cli_record_checks.py` supplied no separate coverage.

3. **[proved] Confirmed statically.** The new entry at `ci/gates.json:7698` invokes the same directory and reaches the same `check()` function through the CLI at script lines 1609-1622. `"workers": "all"` makes `ci/run_gates.py` export the full allocation; the script’s ordered maps consume it. The script uses the current pinned NumPy/SciPy runtime and local files, so `requires` for QI, Singular, or gororoba-math does not apply. **[measured, not rerun]** The 3,864-second run is historically reported; the gate entry itself was not run.

4. **[computed] The exemption is sound for exact-byte provenance.** The two reasons at `ci/runner_image_records.json:938` match the tree:

   - All 33 submission receipts match their retained batch manifest and circuit bytes.
   - Both retained analyses bind the same 4 QX and 29 Tuna-17 batch-manifest digests.
   - `prediction.json` has SHA-256 `ab901a…0fd4`, last changed on 2026-11-15; a tracked-tree search found neither that digest nor a submitted or analysis record naming the prediction.
   - `results/quantum_inspire/cases/pathion_null_phase_scan_tuna_17/CASE.md:51` depends semantically on prediction values through generated tables, but it does not depend on the exact JSON bytes. The check regenerates both values and tables.
   - The directory exemptions exactly match the gate’s `replays` entries and carry nonblank reasons, which is the shape accepted by `replay_problems()`.

   **[not rerun]** `test_runner_image_records.py` and the replay gate.

5. **[computed] Historically true, current applicability falsified.** The branch replaces 15.1 with 1,212 seconds, but the subsequent main merge changes the selected suite as finding 1 describes.

6. **[computed] Confirmed.** All five new index targets at `docs/archive/reviews/README.md:14` exist. Their targets appear once. The merge preserves the ordering of all 858 first-parent gate entries and all 863 main-parent entries; the review index likewise retains both parents’ rows.

## Gate-manifest decision

**[computed] Consistent.** `ci/gates.json` parses as JSON, contains 864 unique gate names, preserves both parent sequences, and places the branch-only null-phase gate once. `git diff --check` passes. **[not rerun]** Python manifest loading, pytest, and every gate.

The worktree remains clean at `3fa9554ce`.
