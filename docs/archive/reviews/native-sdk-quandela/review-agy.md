# Red-Team Review: PR 1052 (`native-sdk-quandela`, head `e37c8461a`)

Validation baseline on head `e37c8461a` (`ci-py3.14.7`, Perceval 1.3.1, exqalibur 1.4.2):
- `pytest tests/scripts/test_qd_live_noise_sim.py tests/scripts/test_qd_perceval_crosscheck.py tests/scripts/test_qd_offline_mitigation.py -v`: 22 passed (`measured`).
- `--self-test` and `--check` on all three scripts and retained JSON records (`belenos_live_noise_sim.json`, `belenos_perceval_crosscheck.json`, `belenos_offline_mitigation.json`): all pass and match (`measured`).
- `ci/pinned_tool.py ruff check` and `mypy` on all 6 touched Python files: 0 issues (`measured`).

## Findings (ranked by consequence)

### 1. Unsafe `perceval.serialization.deserialize` on untrusted service data — `blocking` (`proved`)
- **Locations**: `scripts/qd_live_noise_sim.py:154-156`, `scripts/qd_perceval_crosscheck.py:98-100,110-112,146,151`.
- **Evidence**: Perceval 1.3.1's `perceval/serialization/_parameter_serialization.py:104` executes `sp.S(serial_param.expression)` (`sympy.S`, which evaluates arbitrary Python expressions). Both `program-quandela-belenos/SKILL.md:24-25` and `docs/notes/quandela/README.md:182-184,420-421` forbid calling `perceval.serialization.deserialize` on service data (`raw/result.json`). Both scripts pass `entry["computed_circuit"]` straight from `raw/result.json` into `deserialize()`.
- **Fix**: Reconstruct the Perceval `Circuit` from the safe standard-library protobuf decoder `mesh_lib.decode(entry["computed_circuit"])` (couplers + numeric `PS` phases) instead of calling `deserialize()`.

### 2. Claim 4 falsified: `qd_perceval_crosscheck.py` invokes unseeded RNGs on every decomposition call and contradicts its own note — `blocking` (`proved`)
- **Locations**: `scripts/qd_perceval_crosscheck.py:169-206`, `docs/notes/quandela/perceval-native-integration.md:5-6,55-56,88-90`.
- **Evidence**: `perceval/utils/algorithms/decomposition.py:111` runs `x0 = [p.random() for p in params]` inside `decompose_triangle` on every call. Direct RNG-state check on `job-16` entry 0 (`random.seed(42)` before each call):
  - `decompose(fourier(24))`: `py_rng_changed=True` (`status=circuit`)
  - `decompose(served, allow_error=False)`: `py_rng_changed=True` (`status=none`)
  - `decompose(served, allow_error=True)`: `py_rng_changed=True` (`status=circuit`, `err=1.308e-4`, 294 components)
  - `optimizer_check(entry0)`, `qd_live_noise_sim.one_click_distribution`, `qd_offline_mitigation.read_run`: `py_rng_changed=False`, `np_rng_changed=False`.
- **Contradiction**: `perceval-native-integration.md:88-90` claims "the `allow_error` retries of `Circuit.decomposition` are unseeded as well, and no tool here calls them", directly contradicted by `scripts/qd_perceval_crosscheck.py:203` (`stable(decompose(served, allow_error=True))`) and line 55 of the same note. Because `allow_error=True` is unseeded, `--check` stability relies on random starts landing inside `"below_1e-2"`.
- **Fix**: Seed `pcvl.random_seed(seed)` from a retained ANU QRNG draw (`AGENTS.md`, "Seeds") before calling `Circuit.decomposition`, or drop `allow_error=True` and record the QRNG seed for the remaining decomposition calls; correct `perceval-native-integration.md:5-6,88-90`.

### 3. `qd_offline_mitigation.py` `DetectorBalancing` is a mathematical no-op on every Belenos threshold run — `blocking` (`proved`)
- **Locations**: `scripts/qd_offline_mitigation.py:80-105,168-178`, `docs/notes/quandela/perceval-native-integration.md:78-79`, `tests/scripts/test_qd_offline_mitigation.py:35-51`.
- **Evidence**: `read_run()` passes `detector_model("threshold", 24)` (`[Detector.threshold()] * 24`, unit efficiency `1.0`). In Perceval 1.3.1 `DetectorBalancing._parse_results`, every threshold-detected state `state` (entries in `{0, 1}`) has `compute_distributions(state, detectors, {}) == {state: 1.0}` with no sub-states, so `perf_factor == 1.0` and `final_res == raw` identically for *any* photon number. Verified on a 2-photon threshold distribution (`|1,1,0,0>=50, |1,0,1,0>=30, |0,1,1,0>=15, |1,0,0,0>=5`): `fac = 1.0`, `max_diff = 0.0` (`computed`).
- **Misattribution and test gap**: `perceval-native-integration.md:78-79` attributes the identity output on `tc-none-e1` to "single-photon inputs on threshold detectors" rather than unit-efficiency detectors. `test_qd_offline_mitigation.py:35-51` tests `balance_detectors` only on `Detector.pnr()` with `efficiency = 0.6`, never exercising the `threshold` unit-efficiency path that `read_run()` executes.
- **Fix**: State explicitly that unit-efficiency `Detector.threshold()` makes `DetectorBalancing` a strict identity on all threshold-detected counts (any `n`), and require calibrated per-mode efficiencies before claiming balancing was applied.

### 4. `optimizer_check` is a tautology that never checks `mesh_lib.mesh_phases` — `should-fix` (`proved`)
- **Locations**: `scripts/qd_perceval_crosscheck.py:128-159`, `docs/notes/quandela/perceval-native-integration.md:50-51`.
- **Evidence**: `perceval-native-integration.md:50-51` claims `optimizer_check` "fixes the parameter order of `mesh_phases` against Perceval's". In `scripts/qd_perceval_crosscheck.py:128-154`, `optimizer_check` never calls `mesh_lib.mesh_phases`; `symbolic_template(circuit)` extracts `phases` from `circuit._components` and feeds those same `phases` back into `template`. Independent check on `job-16` entry 0 confirms `tpl_phases == list(mesh_lib.mesh_phases(arch, elements))` (`max diff = 0.0`, `computed`), so the order does match, but the script does not test it.
- **Fix**: Pass `mesh_lib.mesh_phases(arch, elements)` as `first_guess` in `optimizer_check` so a permutation bug in `mesh_phases` fails the check.

### 5. `qd_offline_mitigation.py` reads `cases.json` instead of `job-body.json`, has an `and`/`or` bug in `--self-test`, and uses unregistered literal seeds — `should-fix` (`proved`)
- **Locations**: `scripts/qd_offline_mitigation.py:53-57,160-167,220,224`, `tests/scripts/test_qd_offline_mitigation.py:70-72`.
- **Evidence**:
  - `read_run` reads `cases.json` via `qd_records.load_run` (without `validate_run`) and never verifies `job-body.json` (`payload.mitigations`, which is `"pcvlar 0 1 0 list 0"` on `tc-none-e1` and absent on `job-16`). A manifest/body mismatch would allow double-mitigation.
  - Line 220: `if abs(dist[next(iter(dist))] - 0.75) > 1e-12 and abs(sum(dist.values()) - 1.0) > 1e-12:` uses `and` instead of `or`, so any wrong normalized distribution (e.g. `0.5/0.5`) passes `--self-test`.
  - Line 224 (`seeded_counts(dist, 100, 7)`) and `test_qd_offline_mitigation.py:70-72` (`12345`, `54321`) pass hardcoded non-QRNG seeds to `pcvl.random_seed()`, bypassing `ci/seed_provenance.py` (`measured`: `seed_provenance.py --check` ignores positional arg 3 of `seeded_counts`).

### 6. `belenos_perceval_crosscheck.json` rounds `max_abs_difference` to `0.0` and `perceval-native-integration.md` cites unretained external-branch runs — `should-fix` (`computed`)
- **Locations**: `scripts/qd_perceval_crosscheck.py:44,209-216`, `docs/notes/quandela/perceval-native-integration.md:27-44,47-48`.
- **Evidence**: Unrounded `served_unitary` differences across all 24 `job-16` entries are `5.33e-16` to `6.48e-16` (`computed`), matching the note's `5.3e-16` on entry 0, but `round_tree(DIGITS=9)` rounds every entry in `belenos_perceval_crosscheck.json` to `0.0`, making the retained JSON unable to distinguish `5.3e-16` from `4.9e-10`. Separately, `perceval-native-integration.md:32-44` tabulates `job16 replay a3eb02eb` and `off-cone jobs 7b918f1c, 74edcf2e, 21baf895` (`tvd` up to `0.898`) whose runs and records live on another branch (`qd-belenos-offcone-mechanisms-case`), not in this PR.

### 7. Minor defects in `qd_live_noise_sim.py` and `qd_perceval_crosscheck.py` — `nit` (`proved`)
- `scripts/qd_live_noise_sim.py:94-96`: `read_perfs` omits `"Transmission per mode (%)"` and `"t_out"` from its `require(...)` loop (raises raw `KeyError` instead of `SimError`).
- `scripts/qd_live_noise_sim.py:206-219`: `expected_counts` computes dark clicks using observed `served_perf` (`0.00835..0.02567`) rather than `simulated_global_perf` (`0.01902`), coupling observed run-to-run efficiency into the `noise_dark` prediction.
- `scripts/qd_live_noise_sim.py:250`: `read_run` calls `qd_records.load_run` without `qd_records.validate_run`.
- `scripts/qd_perceval_crosscheck.py:61-63`: `our_success` duplicates `(5 - 4M)/9` inline instead of importing `ascella_cz_tomography_reference_case.rail_rate_ratio`.
- `tests/scripts/test_qd_perceval_crosscheck.py:62-64`: `if plain["status"] == "circuit" and plain["max_abs_error"] > 1e-6` passes for both `"none"` and `"circuit"`, and never tests `allow_error=True`.

## Verdict on Claims Under Review

1. **Claim 1 (static `perfs_at_plan` arms cannot reproduce collapse)**: **Confirmed for static per-job `NoiseModel` (`computed`), with scope gap**. All 24 `job-16` entries match the JSON (`tvd` predicted `<= 0.1572`, observed up to `0.8190` in `job-16`; spread `0.0` vs `0.7415` on `29dc6ef8`; dark clicks `<= 69` vs `1243`). Note that `qd_live_noise_sim.py` omits Perceval's `NoiseModel(phase_error=...)` (which *does* push `tvd` to `0.477` at `0.5` rad and `0.603` at `1.0` rad via exqalibur's C++ RNG, `computed`), and the `noise_eff` `tvd = 0.1572` is an artifact of `t_out[20]=193.13%` vs `t_out[21]=370.21%` pulling opposite the observed healthy split (`4988` vs `3992`).
2. **Claim 2 (cross-checks)**: **Partially confirmed (`computed`), with two defects**. Unitary equality (`5.33e-16..6.48e-16`), postselected CZ (`1/9`, `(5-4M)/9`), heralded CZ (`2/27`), and `TRIANGLE` decomposition (`None` on served, 300-component `< 1e-6` on `fourier(24)`, `RECTANGLE` `NotImplementedError`) all recompute identically; `optimizer_check` is tautological (Finding 4) and `round_tree` erases the `5.3e-16` figure (Finding 6).
3. **Claim 3 (offline mitigations)**: **Refuted in utility (`proved`)**. `DetectorBalancing` at unit efficiency is a mathematical no-op on all Belenos threshold runs (Finding 3), and the double-mitigation guard reads `cases.json` rather than `job-body.json` (Finding 5).
4. **Claim 4 (no random numbers drawn)**: **Falsified (`proved`)**. `Circuit.decomposition` draws from Python's unseeded `random` on all three calls in `qd_perceval_crosscheck.py` (Finding 2), and `qd_offline_mitigation.py:224` / its test use hardcoded seeds (Finding 5).

## Most Likely Cause of Collapse & Cheapest Discriminating Check

`job-16` separates **two distinct phenomena** (`measured` from `raw/result.json`):
- **In-cone routing collapse** occurs only on `idx=0, 1` (`c0-s20`, `c1-s20`, mesh `29dc6ef8`, `ibc_obs = 0.450, 0.457`, `tvd = 0.819, 0.814`). Crucially, `idx=0` and `idx=1` produce **almost the same output histogram across modes 6..23** (`TVD(idx0, idx1) = 0.0263`, with mode 21 suppressed to `7` and `25` clicks vs `3992` on healthy `t3`), and loading mesh `14a96ca6` at `idx=2` (`r2-s46667`) immediately restores healthy routing for `idx=2..23` (`tvd = 0.078..0.104`).
- **Off-cone bursts** (modes 0, 1, 5, 9; up to `1243` clicks on healthy `t11`, `ibc_obs = 0.9927`) occur independently of routing collapse and outside the mesh's topological light cone.

**Most likely mechanism (`hypothesis`)**: **Entry-dependent thermo-optic / phase-controller state on initial mesh load** — specifically, either (a) a **stale/partially applied phase frame or global heater-power / phase-scale miscalibration** on the first mesh load of a job (`idx=0,1` share the same misapplied phase vector until a mesh transition at `idx=2` forces a full DAC/heater rewrite; a simple uniform phase scaling `1.15 * phases` alone drops `TVD(sim, idx0)` from `0.819` to `0.292`, `computed`), or (b) **incomplete thermal settling / thermal crosstalk** from the chip's pre-job idle state.

**Cheapest discriminating checks**:
1. **Local simulation (free, < 1 min)**: Fit `idx=0,1`'s modes 6..23 histogram against `qd_belenos_mesh` parameterized by (i) convex interpolation `(1 - alpha) * phi_prev + alpha * phi_29dc6ef8` (using the last retained job's mesh or idle/zero phases), (ii) a subset of frozen/unwritten MZI columns, and (iii) heater-power gain + thermal crosstalk. **Falsifier**: if no low-parameter phase perturbation of `29dc6ef8` fits `idx=0,1` within `TVD < 0.05` while reproducing `mode 21 < 0.005`, a pure phase-frame error is refuted in favor of coupler/loss/input-demux fault.
2. **Hardware follow-up (written case required before any submission)**: One `qpu:belenos` iterated job alternating `[mesh A (cold start), mesh A (repeat), mesh B (switch), mesh A (post-switch)]` with a known idle-mesh `A` vs non-idle `B` and two dwell budgets (short vs long `max_samples`), plus `mitigations: []`. **Falsifier**: if cold-start `A` repeats collapse identically on both short and long dwell and clears immediately after `B`, the cause is a controller/DAC load bug rather than thermal settling; if long dwell relaxes `tvd` toward `0.09` within `A`, the cause is thermal settling.
