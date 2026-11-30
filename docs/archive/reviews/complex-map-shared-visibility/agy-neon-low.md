# Review of gororoba-quantum PR 1088 (head `ec5005b43`)

Ranked by consequence. Each item is tagged **proved**, **computed**, **measured**, or **hypothesis**.

---

## 1. Defects (Code, Claims, and Records)

1. **[proved] `compare_submitted_circuits.py` offline check accepts mutated/empty `rebuild_checks`, forged `submitted-samplex.json.gz`, and mutated `submitted-program.json` fields** (`scripts/compare_submitted_circuits.py:86-108`, `tests/scripts/test_compare_submitted_circuits.py:269`):
   - `all(item["rebuild_checks"].values())` passes when `rebuild_checks` is `{}` or omits required keys (indeed, `test_compare_submitted_circuits.py:269` passes a `SamplexItem` with only `{"circuit": True}`).
   - `item["template_qpy_sha256"]`, `manifest["policy"]`, `manifest["runtime_versions"]`, and `job["shots"]` are never checked.
   - `submitted-program.json` itself is not hashed by `docs/evidence/submitted_circuits/jobs/.../*.json`, so replacing `submitted-samplex.json.gz` and updating its hash in `submitted-program.json` passes `--check-rows`.
   - `manifest["files"]["samplexes"]["file"]` is not pinned to `"submitted-samplex.json.gz"` (unlike `templates`, line 100), allowing a path-traversal or arbitrary-file entry.
   - **Fix**: require exact `rebuild_checks` key sets per item kind (`{"kind", "circuit"}` vs `{"kind", "circuit", "shape", "samplex_arguments", "samplex"}`), pin `samplexes.file == "submitted-samplex.json.gz"`, verify `template_qpy_sha256`, and bind `submitted-program.json`'s sha256 in the row file (or a dedicated check).

2. **[proved] `retain_submitted_program.py` compares `samplex_arguments` by `repr()` and drops `samplex_arguments`/`shape` from retained files** (`scripts/retain_submitted_program.py:88`, `scripts/retain_submitted_program.py:150-161`):
   - `repr(rebuilt.samplex_arguments) == repr(submitted.samplex_arguments)` is unsafe for NumPy arrays exceeding `np.get_printoptions()["threshold"]` (1000 elements), where `repr()` truncates interior values with `...`.
   - `submitted-samplex.json.gz` retains `samplex_to_json(item.samplex)` but neither `samplex_arguments` nor `shape`, so those cannot be re-verified offline.
   - Compute-host check to confirm whether `samplex_arguments` is empty or array-bearing on `dc6da0ds2omc738hsga0`:
     ```sh
     GLIBC_TUNABLES=glibc.rtld.optional_static_tls=4096 "$PYTHON" -c "import gzip, json; d=json.loads(gzip.decompress(open('results/live/2026-11-30T014308.566921Z/submitted-samplex.json.gz','rb').read())); print(len(d), list(d)[:2])"
     ```
     (Confirms retained samplex count = 11; inspecting `samplex_arguments` requires the live `service.job("dc6da0ds2omc738hsga0").inputs["quantum_program"]`.)

3. **[proved] Hardcoded `"static"` kind in `retain_submitted_program.py` and `reconcile_qpu_inventory.py` breaks mixed static/dynamic runs** (`scripts/retain_submitted_program.py:135-137`, `scripts/reconcile_qpu_inventory.py:545-557`, `gororoba_quantum/live_run.py:6297-6329`):
   - `live_run.configure_sampler` applies DD and twirling only when `kind == "static"`. Both `retain_submitted_program.py` and `reconcile_qpu_inventory.expected_register_shots` assume every job in a run with `policy.dd` or `policy.twirl` is static. Fail-closed (false-reject on a mixed run), not a false-accept.
   - In `retain_submitted_program.py:135-137`, `rep_delay` and `max_execution_seconds` are omitted from `configure_sampler`; they do not alter `prepare()`'s `QuantumProgram`, so the rebuild of `quantum_program` is unaffected, though execution options are not audited by this script.

---

## 2. Claim-by-Claim Verdict

- **Claim 1 (Algebraic identities for $\hat{N}_C(B)$ and $c(e_1+e_3)$)** — **proved**.
  From `results/live/2026-11-29T183039.871579Z/CASE-approval.md:48-55`: with $|U|=16, |L_M|=16-N_R, |L_A|=N_R$, $c_C = (16 v_U + (16-N_R)v_M - N_R v_A)/32$ and $c_R = (16 v_U - (16-N_R)v_M + N_R v_A)/32$, giving $c_C + c_R = v_U$. For pair B ($N_R=4$), $\hat{N}_C(B) = 16 c_C / v_U = 8 + (6 v_M - 2 v_A)/v_U$. For pair A ($N_R=0, v_M=v_0$), $c(e_1+e_3) = (v_U - v_0)/2$. Exact.

- **Claim 2 (Measured numbers and Student $t$ intervals on `ibm_kingston`)** — **measured**.
  All pooled visibilities, $\hat{N}_C$ values, and `ckmap_e1pe3_contrast` means/intervals in `results/live/2026-11-30T012150.797374Z/CASE-approval.md:21-29` match `collect.json` (`measured_statistics.summary` lines 12629–12689 and `summary_interval` lines 13325–13330, `method: "student_t_over_8_replicas"`):
  - Pair B $\hat{N}_C$ (+i / -i): `9.75 / 9.79` → `12.04 / 12.00` → `12.05 / 12.11`.
  - $c(e_1+e_3)$: `0.075 [-0.024, 0.175]` → `0.023 [0.003, 0.042]` (2.78 SE) → `0.007 [-0.002, 0.017]`.
  - Note: per-replica $\hat{N}_C$, twin correlations, and $B$ are derived from `summary_per_replica` / outcome laws outside `summary_interval`; compute-host check:
    ```sh
    GLIBC_TUNABLES=glibc.rtld.optional_static_tls=4096 "$PYTHON" -m pytest tests/scripts/test_reconcile_twirl_shots.py tests/scripts/test_retain_submitted_program.py tests/scripts/test_compare_submitted_circuits.py tests/scripts/test_retain_run.py
    ```
    (Confirms all 36+ script tests pass.)

- **Claim 3 (Preregistered rules of `CASE.md` applied as written)** — **proved (with caveat)**.
  Rule 2 (`results/live/2026-11-30T012150.797374Z/CASE.md:50-51`) requires per-replica correlation $> 0.8$ in baseline; min is `0.59`, so reporting rules 3–5 as "reported, not decided" matches the text. **Caveat**: had Rule 2 passed, Rule 3 would have *failed* on $B$ (`0.216` and `0.118` are not $\le \frac{1}{2} \times 0.064$) and Rule 4 would have *triggered* (both lie inside `[-1.45, 1.57]`) because $B = (|v_U - v_0| + |v_M - v_A|)/V_{\text{out}}$ blows up when $V_{\text{out}} \approx 0$. The readout candidly notes this pathology.

- **Claim 4 (`expected_register_shots` = `shots_per_pub * 32` for twirled jobs)** — **measured / proved**.
  Matches `dc6da0ds2omc738hsga0` (`512 * 32 = 16384`) and `scripts/reconcile_qpu_inventory.py:640` enforces `register["num_shots"] == register_shots == len(bits)`, so no short register can pass. (Boundary: mixed static/dynamic runs, Defect 3 above.)

- **Claim 5 (`retain_submitted_program.py` rebuild and equality checks)** — **partially refuted (see Defects 2 & 3)**.
  - **Confirmed**: `same_circuit` (`scripts/retain_submitted_program.py:65-74`) binds name-matched `Parameter` objects and checks `rebuilt == submitted`, which *does* catch parameters at different gate positions. No file is written before all `require()` checks pass (lines 130–163 precede 164–183).
  - **Weakness**: `repr()` comparison of `samplex_arguments` (Defect 2) and hardcoded `"static"` kind (Defect 3).

- **Claim 6 (`compare_submitted_circuits.py` offline guarantees)** — **refuted (see Defect 1)**.
  Multiple mutations to `submitted-program.json` and `submitted-samplex.json.gz` pass `--check-rows` undetected.

---

## 3. Physics Reading and Conjectures

- **Is "coherent phase, mostly idle-window, part gate" the strongest reading?** — **No (overstates gate-phase attribution)** (**hypothesis**).
  `live_run.configure_sampler` (`gororoba_quantum/live_run.py:6322-6323`) enables **both** `enable_gates = True` and `enable_measure = True` under `--twirl`. Because $c(e_1+e_3) = (v_U - v_0)/2$ depends solely on the single bit $y_h$, asymmetric readout error ($|1\rangle \to |0\rangle$ decay during measurement) on the $y_h$ qubit produces $v_U \neq v_0$ and is removed by `enable_measure = True` without any coherent gate phase. Moreover, there is no `--twirl`-only arm, and adding `--twirl` to `--dd XX` *reduced* pooled visibility by 20–27% (pair A `0.578 -> 0.465`, pair B `0.355 -> 0.258`).
  - **Cheapest discriminating follow-up**: one 11-PUB job on the same placement with `--dd XX` + `enable_measure=True, enable_gates=False` (~11 s billed). If $c(e_1+e_3)$ drops from `0.023` to $\approx 0$ without the ~0.10 visibility loss, the residual offset is readout asymmetry, not coherent gate phase.

- **Unposited conjectures**:
  1. **[hypothesis] Readout asymmetry on $y_h$ drives the post-DD residual $c(e_1+e_3) = 0.023$**: *Falsifier*: `enable_measure=True, enable_gates=False` with `--dd XX` leaves $c(e_1+e_3) > 0.015$. *Cheapest test*: the single ~11 s job above (or checking $y_h$ marginal bias in Job 2 vs Job 3 raw bitstrings offline).
  2. **[hypothesis] `samplomatic` boxing overhead causes Job 3's 20–27% visibility drop**: *Falsifier*: gate counts and `scheduled_duration` of `014308/submitted-isa.qpy` do not exceed `014017/submitted-isa.qpy`. *Cheapest test*: offline QPY gate-count/duration diff between the two retained `submitted-isa.qpy` files (0 QPU s).
