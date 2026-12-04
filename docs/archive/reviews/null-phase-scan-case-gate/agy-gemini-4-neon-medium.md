### Red-Team Report: PR 1137 (`3fa9554ce`)

Read-only review at commit `3fa9554ce` (`null-phase-scan-case-gate`). No Python, pytest, or gate ran on this host (`not rerun` where execution is required). No claim of the brief was `changed` by later commits beyond the pre-merge `core-615` timing noted in Finding 2.

---

### Findings (ranked by consequence)

#### 1. Whole-directory exemption hides `prediction.json` and future files from the runner-image ledger (`proved`, `computed`, `not rerun`)
- **Locations:** `ci/runner_image_records.json:938-939`, `ci/runner_image_records.py:250-265`, `ci/runner_image_records.json:692`.
- **Mechanism:** Because both case directories appear directly in `exempt`, `replay_problems()` hits `if name in exempt: continue` (`ci/runner_image_records.py:252-253`) and skips directory traversal.
- **Consequences:**
  1. **Silent arithmetic drift on `prediction.json`:** Unlike sibling `pathion_null_rotation_scan_tuna_17`, which binds `prediction.json` in `records` (`ci/runner_image_records.json:692`) and exempts only `CASE.md`, `cases.json`, and `batch-*` (`ci/runner_image_records.json:818-840`), this PR leaves float-bearing `prediction.json` unbound. When an `ARITHMETIC_PINS` package or the runner image changes, `ci/runner_image_records.py check` (`tests/ci/test_runner_image_records.py:255`, `core-635`) raises nothing; because `core-pathion-null-phase-scan-case-replay` (3,864 s) is excluded from `pr.yml` and `ci/premerge_gates.py` (`DEFAULT_MAX_SECONDS = 5.0`), drift goes undetected until a manual on-demand run (`proved`).
  2. **Future files silently exempted on PRs:** Any new file added under either directory also bypasses `runner_image_records.py check`; only the on-demand `ps.check()` catches extra non-dotfiles (`scripts/qi_pathion_null_phase_scan_cases.py:1330-1336`) (`proved`).
  3. **Overstated pin rationale & single-arch check:** `submission.json` pins each `batch-NN/cases.json` and `.cq` file (verified on `batch-00`: `904af6e4...` for QX, `8d2667d1...` for Tuna-17), whereas neither top-level `cases.json` (`749d195d...`, `b03b63d1...`) nor `prediction.json` (`ab901a02...`) is digest-pinned anywhere in the tree (`computed`). Replay passed only on AMD Zen 4 AVX-512; Haswell/AVX2 and runner-image replay are unverified (`not rerun`).
- **Schema check:** Both `exempt` keys match `replays` with non-empty strings, so `replay_problems()` accepts the shape (`computed`, `not rerun`).

#### 2. `core-615` duration (`1212.0 s`) predates the `3fa9554ce` merge of `main` (`proved`, `not rerun`)
- **Locations:** `ci/gates.json:1685`, `docs/archive/reviews/null-phase-scan-case-gate/advisor.md:11-12`, `tests/scripts/test_cataldo_wormhole_stability.py:26-36`.
- **Mechanism:** `advisor.md:11` measures `core-615` at `8ff586368`. Merge `3fa9554ce` subsequently pulled in 8 test modules outside `tests/ci/` that `core-615` does not `--ignore`, including two new `@pytest.mark.audit` tests (`test_bronnikov_stable_and_mutant` and `test_ghost_scalar_equivalence_and_phantom_ill_posedness` in `tests/scripts/test_cataldo_wormhole_stability.py:26,36`).
- **Consequence:** `1,212.0 s` is a pre-merge lower bound rather than a measurement of `3fa9554ce` (`not rerun`). `core-615`'s `--ignore` list was unchanged by the merge, and `ci/premerge_gates.py` (`DEFAULT_MAX_SECONDS = 5.0`) already excluded `core-615` at `15.1 s`, so default premerge selection is unaffected (`proved`).

#### 3. Five remaining `audit` tests in `test_qi_pathion_null_phase_scan.py` still hit pooled `fit_flips()` serially in `core-615` (`proved`)
- **Locations:** `tests/scripts/test_qi_pathion_null_phase_scan.py:394-461`, `scripts/qi_pathion_null_phase_scan_cases.py:823`, `tests/conftest.py:82`.
- **Mechanism:** Removing `test_the_committed_case_matches_the_build` eliminates the only test calling `predictions()` / `operating_characteristics()` (45,500 simulated series, ~33 CPU-hours serially). However, five remaining `@pytest.mark.audit` test cases (`test_evaluate_reads_a_planted_q12_phase_through_the_analysis_path`, `test_evaluate_keeps_a_batch_whose_d2_readout_jumps_and_drops_its_splits`, and the three parametrized rows of `test_a_planted_truth_with_cz_damping_reads_its_label`) still call `ps.evaluate()` or `ps.decide()` with default `models="all"` and 25 `FLIP_GRID` flips, executing `fit_flips()` -> `ordered_map(fit_flip, ...)` serially under `GOROROBA_WORKERS=1` (`tests/conftest.py:82`).
- **Consequence:** Partial falsifier for Claim 1: the massive `operating_characteristics()` path is gone, so `core-615` now completes, but pooled `fit_flips()` + cold damped-table builds remain inside `core-615` (`proved`).

#### 4. New gate is unverified through `ci/run_gates.py` and omits `--self-test` (`computed`, `not rerun`)
- **Locations:** `ci/gates.json:7695-7706` vs `ci/gates.json:7683-7694`, `scripts/qi_pathion_null_phase_scan_cases.py:1322-1346`.
- **Mechanism:** Gate entry satisfies `tests/ci/test_manifest.py:17` and `ci/run_gates.py:227-237` (valid JSON, unique name, `"workers": "all"`, no `"requires"` needed since `build()`/`predictions()` read local files only). `--check results/quantum_inspire/cases` executes the exact same `check()` call as the removed test, including `CASE.md` table comparison (`proved`).
- **Gaps:** Execution through `ci/run_gates.py --gates core-pathion-null-phase-scan-case-replay` (with `set -eu` and `-W error`) is `not rerun`. Unlike sibling `core-pathion-null-rotation-scan-case-replay` (`ci/gates.json:7686`), the new gate does not chain `--self-test`, and `tests/test_cli_self_tests.py` omits `qi_pathion_null_phase_scan_cases.py` (`computed`; pre-existing gap, not a regression).

#### 5. Review index merge is clean, with four unrelated PR rows bundled (`proved`, `computed`)
- **Locations:** `docs/archive/reviews/README.md:10-18`.
- **Status:** Merge `3fa9554ce` preserved all four new `main` rows (`:10-13`) and all five branch rows (`:14-18`), with zero duplicate rows (`computed`) and every target file present on disk (`proved`). Four of the five added rows (`:15-18`, from `e498cab78`) index earlier PRs (1100, 1101, 1105, 1106) outside PR 1137's gate scope.

---

### Claim-by-Claim Summary

| # | Verdict | Basis |
|---|---|---|
| 1 | **Mostly justified; partial falsifier** | Removed test hit `predictions()`/`ordered_map` serially under `tests/conftest.py:82` (`proved`); 5 remaining `audit` tests still hit `fit_flips()`/`ordered_map` serially (Finding 3, `proved`). |
| 2 | **Justified** | No other gate or CLI wrapper (`ci/gates.json`, `tests/test_cli_record_checks.py`, `tests/test_cli_self_tests.py`) ran `qi_pathion_null_phase_scan_cases.py --check` (`computed`). |
| 3 | **Justified statically; runner unverified** | Schema, `replays`, `workers: "all"`, and `check()` parity hold (`proved`); execution via `ci/run_gates.py` is `not rerun` (Finding 4). |
| 4 | **Partially falsified** | Exemption shape passes `replay_problems()`, and no record pins `prediction.json` (`computed`), but whole-directory exemption hides `prediction.json` and future files from `core-635` and overstates `submission.json` pinning of top-level `cases.json` (Finding 1, `proved`). |
| 5 | **Falsified as a HEAD measurement** | `1,212 s` was measured at `8ff586368` before `3fa9554ce` merged 8 unignored test modules including 2 new `audit` tests (Finding 2, `proved`, `not rerun`). |
| 6 | **Justified** | All 5 added rows resolve and `main`'s 4 rows survived without duplication (Finding 5, `proved`, `computed`). |
