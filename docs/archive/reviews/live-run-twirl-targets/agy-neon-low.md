# Red-Team Review: PR 1105 (`live-run-twirl-targets`, head `68e9b4675`)

Findings are ranked by consequence. No files were modified, and no builds or Python batches were run on this host.

## 1. [Falsifies Claim 6] `approved_run.sh` does not guard cross-job placement or 07:40Z staleness (**proved**)

- **Mechanism**: [scripts/approved_run.sh](../../../../scripts/approved_run.sh#L59-L76) runs a fresh dry run (`live_run.py "$@"`) on the live calibration, checks it with `--check`, and passes that *fresh* dry run to `--submit --approved-record "$run"`. It therefore only stops (exit 3) if calibration changes in the seconds between its own dry run and `--submit`.
- **Gap**: [scripts/pathion_kernel_map_check.py](../../../../scripts/pathion_kernel_map_check.py#L25-L45) checks only `len(replicas) >= 4`, excluded qubits, plus/minus CZ equality, and estimated charge `<= 20 s`. It does not bind `replicas[*].physical_qubits` or `isa.qpy` to Job 1 (or to the 07:40Z dry runs).
- **Consequence**: A recalibration of `ibm_kingston` between Job 1 and any later job will submit without stopping, silently move or permute replicas, break replica-index pairing ([CASE.md](../../../../results/live/2026-11-30T074018.802086Z/CASE.md)), and fail Rule 0 *after* spending 11–14 s per affected job.
- **Fix before submission**: Add a cross-job check (or pass Job 1's `isa.qpy.sha256` / replica qubit list to `--check`) so jobs 2–5 refuse before `--submit` if `isa.qpy` or `replicas[*].physical_qubits` departs from Job 1.

## 2. [Falsifies Claim 4 / Missing Control] Unmeasured run-to-run drift confounds Rule 3, and Rule 3 has an unclassified outcome (**proved**)

- **Missing control**: Jobs 1–5 run in fixed order ([CASE.md](../../../../results/live/2026-11-30T074018.802086Z/CASE.md)), placing Job 3 (and queue time) between Job 2 (`--dd XX`) and Job 4 (`--dd XX --twirl measure`). Neither a repeat of Job 2 nor a drift floor exists in Rule 3 ([CASE.md](../../../../results/live/2026-11-30T074018.802086Z/CASE.md)): any downward drift in `c(e_1 + e_3)` over the minutes between Job 2 and Job 4 that pushes the paired 95% t-interval below 0 and Job 4 within 2 SE of 0 triggers a false "measurement-channel term" verdict.
- **Control cost**: Repeating Job 2 (`--dd XX`) as Job 6 at the end of the sequence costs **11–13 s expected billed** (40 s worst-case cap), raising total expected cost to 66–81 s (240 s worst case) inside the 350 s usable budget (`370 - 20`).
- **Unclassified region in Rule 3**: [CASE.md](../../../../results/live/2026-11-30T074018.802086Z/CASE.md) defines two outcomes—(a) paired interval `< 0` AND Job 4 within 2 SE of 0, vs. (b) paired interval contains 0—leaving a partial reduction (paired interval `< 0`, Job 4 still `> 2 SE` above 0) unclassified.
- **Minor**: Rule 5 ([CASE.md](../../../../results/live/2026-11-30T074018.802086Z/CASE.md)) compares point estimates without an uncertainty threshold (acceptable because it is report-only).

## 3. Claim-by-claim verdicts on Claims 1, 2, 3, and 5

- **Claim 1 (Flag & policy mapping)**: **Proved** (with one minor test gap).
  - [gororoba_quantum/live_run.py](../../../../gororoba_quantum/live_run.py#L6270-L6287) maps `None`/`False` → `False` `(False, False)`, `True`/`"all"` → `True` `(True, True)`, `"gates"` → `"gates"` `(True, False)`, `"measure"` → `"measure"` `(False, True)`, and rejects unknown strings.
  - `configure_sampler` ([live_run.py](../../../../gororoba_quantum/live_run.py#L6343-L6348)) gates on `twirl and kind == "static"`, keeping dynamic jobs untwirled.
  - Readers audited: `collect` reads `job_entry["options"]["twirling"]["enable_measure"]` directly ([live_run.py](../../../../gororoba_quantum/live_run.py#L7221)); [scripts/retain_submitted_program.py](../../../../scripts/retain_submitted_program.py#L210) and [scripts/compare_submitted_circuits.py](../../../../scripts/compare_submitted_circuits.py#L115-L116) preserve `"gates"`/`"measure"` strings; [scripts/reconcile_qpu_inventory.py](../../../../scripts/reconcile_qpu_inventory.py#L556) uses truthiness only to check `shots_per_pub * 32`, which is valid for all three twirl targets; [gororoba_quantum/native_preflight.py](../../../../gororoba_quantum/native_preflight.py#L217) forwards `policy["twirl"]` unchanged.
- **Claim 2 (Approval comparison distinguishes all five arms)**: **Proved** (untested in PR).
  - `APPROVED_RECORD_FIELDS` includes `"policy"` ([live_run.py](../../../../gororoba_quantum/live_run.py#L4500)), compared by Python dict equality (`approved.get(field_name) != record.get(field_name)` at [live_run.py](../../../../gororoba_quantum/live_run.py#L4661)). In Python, `False`, `True`, `"gates"`, and `"measure"` are pairwise unequal.
  - **Defect (test gap)**: [tests/gororoba_quantum/test_live_run_twirl_targets.py](../../../../tests/gororoba_quantum/test_live_run_twirl_targets.py#L1-L57) does not test `approved_record_mismatches()` across `"gates"` vs `"measure"` vs `True` vs `False`.
- **Claim 3 (Identical ISA & `precheck.py` counts)**: **Proved** on the 07:40Z dry runs.
  - All five `isa.qpy.sha256` files equal `2915661b85b228e39c5fad3c1773496c6a7e6b679e13629fdf103723a8b28399`.
  - [precheck.json](../../../../results/live/2026-11-30T074018.802086Z/precheck.json#L53-L250) sums match [CASE.md](../../../../results/live/2026-11-30T074018.802086Z/CASE.md): `dd` and `dd-twirl-measure` both have 14,925 pulses (`delay_total` 1,143,940 vs 1,142,644, 0.11% difference); `dd-twirl-gates` and `dd-twirl-all` both have 58,900 pulses and 157,248 parameters.
  - **Minor**: [precheck.py](../../../../results/live/2026-11-30T074018.802086Z/precheck.py#L72-L74) omits `rep_delay` when calling `configure_sampler` (does not affect `prepare()`'s per-circuit DD schedule, and matches `retain_submitted_program.py:210`).
- **Claim 5 (Cost & cap)**: **Proved** for per-job cap; **hypothesis** for 11–14 s estimate.
  - `--max-execution-seconds 40` sets `sampler.options.max_execution_time = 40` ([live_run.py](../../../../gororoba_quantum/live_run.py#L6340)), bounding 5 jobs to 200 s worst case against `370 - 20 = 350 s`. The 11–14 s estimate is grounded on PR 1088's 11, 11, 12 s billed on the same circuit family.

## 4. Other defects & compute-host verification command

- **Branch base**: [CASE.md](../../../../results/live/2026-11-30T074018.802086Z/CASE.md) cites `scripts/pathion_complex_map_coherent_record.py` (merged in PR 1100, `121da9949` on `origin/main`), which is absent on this branch (`a08981642` base) until rebased/merged.
- **Compute-host check** (verifies unit tests and `approved_record_mismatches` distinction):
  ```sh
  GLIBC_TUNABLES=glibc.rtld.optional_static_tls=4096 sh ci/pr_checks.sh tests tests/gororoba_quantum/test_live_run_twirl_targets.py
  ```
  - **Confirms**: Exit 0 with all parametrized cases passing.
  - **Refutes**: Non-zero exit or failure in `test_flag_policy_and_targets` / `test_sampler_options_follow_the_target`.
