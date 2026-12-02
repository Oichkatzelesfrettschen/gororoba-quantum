# Red-Team Review: PR 1106 (`f2f5182de`)

## Findings Ranked by Consequence

### 1. [HIGH] `retain_run.sh` breaks PR CI on the next retention (`ci/gates.json` / `runner_image_records.json` drift) — **proved**
- `scripts/retain_run.sh:62-65` writes `<latest>-report.json` (on the next retention, `docs/evidence/ghost_runs/result.chain/0002-report.json`) and binds it in `ci/runner_image_records.json` via `ci/runner_image_records.py add "$report"`.
- `retain_run.sh` never updates `core-287`'s `"replays"` list in `ci/gates.json:2280-2283`. Per `ci/AGENTS.md:214-217`, the unmarked PR test `test_every_replayed_record_is_declared_bound_float_free_or_exempt` requires every bound record in `ci/runner_image_records.json` to appear in some gate's `"replays"`. The next retention will therefore fail PR `tests` until `ci/gates.json` is edited by hand.
- Even after adding `0002-report.json` to `"replays"`, `core-287`'s command (`ci/gates.json:2277`) only replays `record_chain.py latest` (`0002-report.json`), leaving `0001-report.json` bound and listed in `"replays"` but never replayed. The same orphan problem compounds on two retentions in one change.

### 2. [MEDIUM] `ghost_run.py --merge` writes a spurious change file when nothing is added — **proved**
- `scripts/ghost_run.py:860-867` (`merged_result`) unconditionally appends `record = {**provenance, "runs": [], "pairs": []}` to `header["merged"]`, even when `missing_pairs()` returns `added == {}`, `pairs == []`, `replaced == {}`.
- `scripts/ghost_run.py:945-949` then passes `merged` to `record_chain.append()`, where `serialize(current) != serialize(merged)` because `header["merged"]` grew by one empty entry. Unlike `scripts/local_idle_falsifier.py:394` (which guards `if added`), `ghost_run.py --merge` writes a new empty `NNNN.json` change file instead of returning `None`.
- If `retain_run.sh` is run when `ghost_run` already covers all audited runs (e.g., a re-run or retry), it mints an empty `0002.json` and `0002-report.json`.

### 3. [MEDIUM] `test_run_audit_chains.py` misses a skipped report update — **proved**
- `tests/scripts/test_run_audit_chains.py:22-36` folds `ghost_runs/result.json` and `local_idle_padding/result.json.gz` and checks that both list `ghost_run.audited_runs()` once (plus `lif.decision`).
- It does not check that `<latest>-report.json` exists or matches `ghost_run.report()` or is bound in `ci/runner_image_records.json`. A retention that runs both `--merge` commands but skips the `runner_image_records.py` report step passes PR checks and fails `core-287` on demand.

### 4. [LOW] `record_chain.apply()` does not reject duplicate run names in `step["order"]` — **proved**
- `gororoba_quantum/record_chain.py:52-53` (`change()`) rejects duplicate run names in `refreshed["runs"]`, but `apply()` (`gororoba_quantum/record_chain.py:71-83`) builds `"runs": [runs[n] for n in step["order"]]` without checking `len(set(step["order"])) == len(step["order"])`. A hand-authored change file with a duplicated run name and matching `sha256` passes `fold()` (caught later only by caller-level uniqueness checks like `ghost_run.check()`).
- `gororoba_quantum/record_chain.py:123`: if `latest()` is `None`, `record_chain.py latest docs/evidence/ghost_runs/result.json` prints `docs/evidence/ghost_runs/result`, so `retain_run.sh:62` would produce `docs/evidence/ghost_runs/result-report.json` instead of `report.json` on an unchained base.

---

## Claim-by-Claim Verdict

1. **Pinned files keep their bytes**: **Proved (holds).**
   - `git diff origin/main...HEAD -- docs/evidence/ghost_runs/result.json docs/evidence/ghost_runs/report.json docs/evidence/local_idle_padding/result.json.gz` is empty.
   - `sha256sum` matches all pins in `ci/runner_image_records.json:5`, `docs/evidence/algebra-device-conjectures-{14,15,16}/{census,manifest}.json`, `docs/evidence/ghost_error_scale/idle_budget.json:3`, `docs/state/plans/heron-local-idle-padding.json:47`, and `docs/state/research_state.json:8433,8437`. None of those pin entries changed; `ci/runner_image_records.json` only added `0001-report.json`.
2. **`fold(base, chain)` reproduces in-place merge byte-for-byte and refuses forks, edits, and gaps**: **Partially falsified (Finding 4).**
   - Byte-for-byte reproduction, key order (`step["keys"]`), run order (`step["order"]`), fork rejection (`previous_sha256`), edit rejection (`sha256`), and gap rejection (`number != position` in `changes()`) hold in `gororoba_quantum/record_chain.py:33-83`.
   - Gap: `apply()` does not reject duplicate entries in `step["order"]` if the change file's `sha256` is recomputed.
3. **Readers split cleanly between folded chain and pinned base**: **Proved (holds).**
   - Folded (`read_result`): `scripts/ghost_run.py` (`report(base_only=False)`, `merge`, `check_provenance`, `check`), `scripts/local_idle_falsifier.py` (`check`, `--inserted`, `--merge`), `tests/scripts/test_run_audit_chains.py`.
   - Pinned base (`read_base` / direct `GHOST_RESULT` read): `scripts/ghost_run.py` (`report(base_only=True)`), `scripts/ghost_error_scale.py:802,812`, `scripts/ghost_event_scale.py:987`, `scripts/ghost_idle_budget.py:201`.
4. **`retain_run.sh` writes one change file + bound report per retention, and PR tests catch skipped merges**: **Falsified (Findings 1, 2, 3).**
   - `retain_run.sh` breaks PR CI on the next retention (`ci/gates.json` `replays` not updated), `ghost_run.py --merge` writes a change file on a no-op merge, and `test_run_audit_chains.py` does not verify the report step. Non-default instances (`retain_run.sh:54`) correctly skip the default-instance merges.
5. **Restricting `ghost_error_scale --check` to the pinned ghost base population keeps the check meaningful**: **Proved (holds).**
   - `scripts/ghost_error_scale.py:802-807` enforces `set(population) <= set(ghost_run.audited_runs())` and `sorted(listed) == population and len(set(listed)) == len(listed)`, which is a bijection with the 30-run pinned base; no part file can omit, duplicate, or add a run.

---

## Uncovered Items in the #1082 Failure Family

- **`core-280`** (`ci/gates.json:2150`, `scripts/kaggle_run.py self-test`): fails with `cpu: run.py exceeds KERNEL_SOURCE_LIMIT` per issue #1082; untouched by this PR (**proved**).
- **`core-615`** (`ci/gates.json`, full behavioral suite): times out at 30 minutes per issue #1082; untouched by this PR (**proved**).
- **Other `audited_runs()` callers**: `scripts/ghost_error_scale_branching.py:466,1197`, `scripts/ghost_branching_benchmark.py:340`, `scripts/jax_bridge_sweep.py:841` only use `audited_runs()` for `--runs all` sweeps, not `--check` gates (**proved**).

---

## Verification Commands for the Compute Host

Run from the repository root with `GLIBC_TUNABLES=glibc.rtld.optional_static_tls=4096`:

1. Confirm PR tests pass on current head (`f2f5182de`):
   ```sh
   GLIBC_TUNABLES=glibc.rtld.optional_static_tls=4096 sh ci/pr_checks.sh tests tests/gororoba_quantum/test_record_chain.py tests/scripts/test_run_audit_chains.py tests/scripts/test_local_idle_falsifier_merge.py tests/scripts/test_retain_run.py
   ```
   Expected: exit 0 (confirms current chains fold and cover `audited_runs()`).

2. Confirm Finding 2 (`ghost_run.py --merge` no-op writes a change file):
   ```sh
   GLIBC_TUNABLES=glibc.rtld.optional_static_tls=4096 "$PYTHON" -B -W error -c 'import sys; sys.path.insert(0, "scripts"); import ghost_run, json; r = ghost_run.read_result(ghost_run.ROOT / "docs/evidence/ghost_runs/result.json"); m = ghost_run.merged_result(r, {}, [], [], {"device": "CPU", "versions": {}, "seed": ghost_run.SEED}, {}); print(len(r.get("merged", [])), len(m.get("merged", [])), ghost_run.serialize(r) == ghost_run.serialize(m))'
   ```
   Expected: prints `N N+1 False`, confirming `record_chain.append()` will write a spurious `0002.json` on an empty merge.
