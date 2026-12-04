I'll review the pull request read-only against the six claims. First I'll load the repository guides and the branch diff.

The guides are loaded. Next I read the branch diff and the gate, ledger, and case sources the claims depend on.

The prediction.json exemption is sound, and the merge leaves `ci/gates.json` with one entry per gate name. No blocking defect. The new gate matches the removed `check()` call. Its `ci/run_gates.py` entry was not rerun. Python, pytest, and the gates were not rerun.

## Questions

**prediction.json.** No retained record pins its bytes. `sha256sum` of `results/quantum_inspire/cases/pathion_null_phase_scan_tuna_17/prediction.json` is `ab901a0222bbb0fb5f43c1b04df80ca1544f9a82ffedc51cfded3cd3f7d30fd4`, and that digest appears in no tracked file (proved). The runner-image `records` map has no key for it. The rotation scan's prediction is a different file and is bound at `ci/runner_image_records.json:692`. Git log dates this file to `e6e86e9e3`, 2026-11-15, before the 2026-11-21 runs (proved). `analyze()` at `scripts/qi_pathion_null_phase_scan_cases.py:1516` does not read it. The hardware claim cites the analysis records, not this file.

What does depend on it is `CASE.md`'s generated tables. `check()` compares those tables to a fresh `predictions()` render (`scripts/qi_pathion_null_phase_scan_cases.py:1340-1345`). That is a content check, not a digest pin.

The directory exemption also covers the request files, which the submissions do pin. All 33 `cases_sha256` values equal the 33 batch `cases.json` digests (proved). Sampled job sha256 values equal the `.cq` bytes: Tuna batches 00, 01, and 03, and QX batches 00 and 03, including `submission.json:8` and `:25` for Tuna batch 01. The other 84 circuit files were not rehashed one by one. A runner-image rewrite would move bytes those receipts pin. The exemption keeps the files out of the image ledger. The pins stay in `submission.json`.

**Merge consistency.** `jq` finds no duplicate gate name (proved). `origin/main...HEAD` adds one gate and changes `core-615`'s `seconds` from 15.1 to 1212.0. `ci/manifest.py:29-37` accepts file order and rejects a repeated id. The new name sits after `core-pathion-null-rotation-scan-case-replay` (`ci/gates.json:7687` then `:7699`), one lexicographic inversion. The file already has 197 such inversions. The loader does not sort names.

## Claims

1. **Holds. Mechanism computed. The 33 CPU-hours were not rerun.** The removed test called `ps.check(CASES)`. `check()` calls `predictions()` (`scripts/qi_pathion_null_phase_scan_cases.py:1322-1326`), which calls `operating_characteristics()` (`:1244`) and `ordered_map(..., min_items=2)` (`:1200`). `core-615` is `"workers": "all"` (`ci/gates.json:1686`). `ci/run_gates.py:307-310` exports that allocation, and `tests/conftest.py:79-82` then sets `GOROROBA_WORKERS=1` before xdist workers inherit it. `gororoba_quantum/parallel.py:237-239` runs the map in process when `workers()` is 1. No remaining test calls `check()`, `predictions()`, or `operating_characteristics()` on the committed case. Probe tests replace `decide`, `ordered_map`, `operating_characteristics`, or `oc_worker`. `test_a_planted_truth_with_cz_damping` (`tests/scripts/test_qi_pathion_null_phase_scan.py:456-461`) still calls `decide()` on one planted series. `3864 * 31 / 3600 = 33.27`, so the serial CPU-hour figure and the 31-worker wall figure are the same work (computed).

2. **Holds for a gate command and for the record-check groups. The strict sentence is false.** Before this change, `core-615` collected the audit test and ran `check()`. `ci/gates.json` on `origin/main` has no `--check` command for this script. The new command is the only match (`ci/gates.json:7698`). `tests/test_cli_record_checks.py` and `tests/test_cli_self_tests.py` do not name the script. The advisor's "no other gate" (`docs/archive/reviews/null-phase-scan-case-gate/advisor.md:10`) matches the search. "No gate ran the check" does not.

3. **Holds on the entry. The runner was not rerun.** The command, `"workers": "all"`, `seconds` 3864.0, and both `replays` directories are at `ci/gates.json:7695-7705`. Required fields `cmd`, `cwd`, `name`, and `seconds` are present (`tests/ci/test_manifest.py:17`). `workers: all` is accepted (`ci/run_gates.py:229-231`). `requires` is absent, and `select()` allows that (`:232-233`). The import chain is NumPy, SciPy, and local modules (`scripts/qi_pathion_null_phase_scan_cases.py:60-70`). `--check` calls the same `check()` the test called (`:1621-1622`). `3864.0` is the claimed wall time, not a figure far from it.

4. **Holds. Shape computed. `tests/ci/test_runner_image_records.py` was not rerun.** Both exempt values are non-empty strings that name the declaring gate (`ci/runner_image_records.json:938-939`). `replay_problems` accepts a directory exemption when the path is declared and the reason is non-blank (`ci/runner_image_records.py:250-271`). The QX tree has no `prediction.json`. The Tuna tree has one. The request-byte pins are the 33 manifest digests above.

5. **The recorded 1,212 s matches the pre-merge command. The merged suite is larger. The added cost was not rerun.** `ci/gates.json:1683-1686` keeps the command from `8ff586368` and sets `seconds` to 1212.0. `origin/main` still has 15.1. The merge adds modules that this command collects and does not ignore: `tests/gororoba_quantum/test_idle_phase_schedule.py`, `tests/scripts/test_a5_qpu_granular_audit.py`, `tests/scripts/test_cataldo_wormhole_bounds.py`, `tests/scripts/test_cataldo_wormhole_ledger.py`, `tests/scripts/test_cataldo_wormhole_stability.py` (audit grid solves at `:26` and `:36`), `tests/scripts/test_projection_identifiability_benchmark.py`, `tests/test_a5_w8_nm_real_limits.py`, plus a modification of `tests/gororoba_quantum/test_pathion_kernel_map_orientation_merged_check.py`. `tests/ci/` additions stay ignored. At `8ff586368` the file said 1211.0. `e2fa2f9e9` wrote 1212.0. The advisor cites the run at `8ff586368` (`advisor.md:11-12`).

6. **Holds. Proved.** `docs/archive/reviews/README.md:14-18` adds five rows. Each target is in the tree, each path appears once, and the diff against `origin/main` only inserts lines.

## Defects

No schema error, missing `requires`, dropped index row, or hidden digest pin.

The one consequence is the stale `core-615` estimate. `ci/gates.json:1685` records 1,212 s for a command string measured before the merge. The command is unchanged. The collected set grew by the modules listed under claim 5. How many seconds those modules add was not rerun.
