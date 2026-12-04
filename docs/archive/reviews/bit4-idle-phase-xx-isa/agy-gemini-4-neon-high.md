### Verdict

`bit4_xx_isa.py` reproduces `xx_isa.json` byte for byte (`bit4_xx_isa: xx_isa.json matches`), passes `ruff`, `mypy`, markdown links, seed provenance, and all 25 CI manifest/replay/self-test pytest checks (`computed`). The core scientific claim in `README.md:393-396` misses the dominant mechanism: **frozen baseline visibility mismatch (`v_M1` vs `V0` vs `V_xx`) drives 100% of the `M1` vs `M0` split and P4's 0-of-8 failure, not M1's phase terms** (`computed`). Findings rank by consequence below.

---

### 1. Central Scientific Finding: Visibility Confounds Claim 3, Claim 5, and P4 (SERIOUS)

- **Zero-phase `v_M1 * c0` reproduces `M1 < M0` in 40 of 40 `(unit, region)` pairs** (`computed`, read-only Python over `oos.json`, `xx_isa.json`, `results/live/2026-11-30T014017.250890Z/collect.json`). Under XX, M1 refocuses almost completely (`max |c(M1_own) - c0| = 0.011..0.048`), shifting RSS by only `0.011..0.062` relative to `v_M1 * c0`, whereas `v_M1 != V0` shifts RSS by `0.17..1.31`.
- **Why P4 fails `0 of 8` and splits `{0,1,2,5}` vs `{3,4,6,7}`** (`computed`): `v_M1` overshoots XX-arm optimal visibility `V_xx` in all 8 regions (`+0.063..+0.244`). In `{0,1,2,5}`, baseline coherent loss collapsed `V0` (`0.000..0.221`, unclipped `-0.0635` in region 1) far below `V_xx` (`0.271..0.435`), so `|v_M1 - V_xx| < |V0 - V_xx|`. In `{3,4,6,7}`, baseline M0 already fit (`R2 = 0.92..0.99`), keeping `V0` (`0.299..0.465`) near or above `V_xx` (`0.271..0.350`), so `v_M1` overshoots further (`+46%` to `+115%` RSS). On `ckmap_e1pe3`/`e1pie3` (125/136 CZs, higher `V_xx = 0.369..0.621`), the higher `v_M1` beats `V0` in `7/8` and `8/8`.
- **At matched XX visibility `V_xx` (shape-only, frozen `theta`)** (`computed`): `M1_own` agrees with `M0` within `0.00004..0.0057` RSS (`< 1.4%`, P4 would pass `8/8`; `M1 < M0` drops to `2/8` on regions `1, 5`), and **`M1` beats `M2` in `8/8` regions** (including region 3: `0.146` vs `0.155`). M2 beat M1 in region 3 at frozen visibility (`1.245` vs `2.010`) only because unrefocused CZ phase shrank M2's amplitude toward region 3's collapsed `V_xx = 0.271`.
- **Alternative reading of Claim 5 (`README.md:394`)** (`computed`): M2 degrades on `own` not merely from `+8` CZ (`149 -> 157`), but from a 26-CZ edge redistribution per arm (`+12` on `(1,5)`, `+5` on `(0,3)`, `-9` on `(3,5)`) breaking baseline phase cancellations; on `ckmap_e1pie3` (`136 -> 136`, `0` edge diff), `cross` and `own` match to 6 decimals. On `ckmap_e1pe26`, `103%` of the net 8-region RSS margin (`15.238 / 14.760`) comes from `{0,1,2,5}`; `{4,6,7}` flip `M1 < M2` by tiny margins (`+0.010, +0.214, +0.064`) while both models sit `~2x` worse than `M0`.

---

### 2. Code, Gate, and Documentation Defects (with `file:line`)

- **Unpinned cross-compile and duration inputs (`bit4_xx_isa.py:48-54,64-74,133,276-295`, SERIOUS)** (`proved` by inspection): `input_digests()` pins `XX/isa.qpy`, `XX/submitted-isa.qpy`, `XX/collect.json`, `oos.json`, and `bit4_idle_phase.py`, and omits `bip.input_digests()`. Baseline `isa.qpy`, baseline `collect.json`, and `docs/evidence/heron_platform/targets.json` — all read via `bip.region_data(r)` at `bit4_xx_isa.py:133` — enter `xx_isa.json` unverified.
- **Sign-blind, partial mutant (`bit4_xx_isa.py:192-196`, SERIOUS)** (`computed`): `wire_permuted_M1` rolls only `theta1[:6]` (omitting ZZ edges `theta1[6:]` and M2 phases) and checks `abs(mutant - base) > 1e-6 * base`. In regions `3, 6, 7`, permuting wires **lowers** RSS (`-0.020951`, `-0.007885`, `-0.009658` in `xx_isa.json`), so the mutant passes without proving physical wire assignment helps.
- **Weak `timeline_matches()` (`bit4_xx_isa.py:90-111,147-148`, SLOPPY)** (`computed`): compares only `(e - end, op.name, tuple(qs))` excluding `delay`/`barrier`, dropping start times, `op.params` (`rz` angles), gaplessness, and `reg.phys == sreg.phys`. Direct probe confirms the stronger check passes on `80/80` pairs (`0` mismatches).
- **Incomplete `--self-test` (`bit4_xx_isa.py:212-217,290-295`, SLOPPY)** (`proved`): checks only `input_digests()` and `score_region(0)`, leaving `summary()`, `predictions`, `decision`, and non-identity `kappa` units (`ckmap_e1pe3`, `ckmap_e1pie3`) outside the Aer check.
- **Unchecked `n_cz[False]` (`bit4_xx_isa.py:200-203`, COSMETIC)** (`computed`): `cz_per_arm` records `n_cz[True]` without checking `n_cz[True] == n_cz[False]` (verified equal on all 40 `(r, u)` pairs).
- **Inaccurate prose (`README.md:343,393-395`, `xx_isa_prediction.md:7,11-12`, `docs/README.md:525`, SLOPPY)** (`computed`, `proved`):
  - `README.md:343` and `xx_isa_prediction.md:7` state `157 vs 149` CZ unqualified; `e1pe3` is `125 vs 117` and `e1pie3` is `136 vs 136` (`xx_isa.json:25-39`).
  - `xx_isa_prediction.md:11-12` states `isa.qpy` holds "none" of X pulses and delays; `isa.qpy` holds `0` delays and `224` circuit `x` gates (`submitted-isa.qpy` adds `15,150` DD `x` pulses and `24,355` delays).
  - `README.md:393` calls P4's failure "in the opposite direction"; M1 splits symmetrically (`-68%..-37%` in `{0,1,2,5}`, `+46%..+115%` in `{3,4,6,7}`).
  - `docs/README.md:525` omits `bit4_xx_isa.py`, `xx_isa.json`, `xx_isa_prediction.md`, and gates `core-bit4-xx-isa-replay`/`-self-test`.
- **`ci/gates.json:7790-7807` and `ci/pr_checks.sh:68,123` (SOUND)** (`computed`): `ruff check`, `ruff format --check`, `mypy`, `--check`, `--self-test` (`5.06 s` real), `check_markdown_links.py` (1726 files), `seed_provenance.py --check` (619 literals), and 25 `tests/ci/` checks pass.

---

### 3. Claim-by-Claim Audit (Claims 1–6)

1. **Client XX padding & timeline match**: **Confirmed with caveat** (`computed`). All 80 pairs match on `(start - end, end - end, op.name, op.params, qs)` with `reg.phys == sreg.phys`, `0` barriers, `0` gaps. In `70/80` pairs, `submitted-isa.qpy` has a `339..490 dt` (`1.36..1.96 us`) packed-ALAP leading delay with `0` non-delay ops; on `|000000>`, `Z`/`ZZ` adds only a global phase (`proved`). Caveat: `timeline_matches` itself omits `start`, `op.params`, and `phys`.
2. **Parameter mapping (`kappa`, `eidx`, names)**: **Confirmed** (`computed`, `proved`). `frozen()` (`bit4_xx_isa.py:118-129`) matches `oos.json` keys against `bip.param_names(d.phys, d.reg[UNIT].edges)`. Non-identity `kappa` occurs on `e1pe3` (`[0,3,2,1,4,5]`) and `e1pie3` (`[0,4,3,2,1,5]`) across all 8 regions; direct check on region 0 gives `0` physical qubit/edge mismatches and `fused_vs_aer` `5.69e-16` / `6.04e-16`.
3. **Controls bind**: **Partially falsified** (`computed`). Cross-compile G16 parity (`max 4.3e-5 <= 1e-3`), zero-param ideal (`0.00e+00`), and region-0 Aer (`4.79e-16`) hold; `wire_permuted_M1` is weak/sign-blind (improves RSS in `{3,6,7}`), and `aer_law` checks only region 0 `e1pe26` (`kappa = id`).
4. **Result counts**: **Confirmed** (`computed`). Every number in `README.md:357-387` and `xx_isa.json` summary (`M1<M2`: `7/8` own vs `4/8` cross; `M1<M0`: `4/8` both; `P1-P3` true, `P4` false) reproduces exactly (`bit4_xx_isa.py --check`).
5. **README "Reading"**: **Partially falsified** (`computed`). M1's advantage over M2 survives and grows, and G16 cannot separate M1 from M0; however, `M1 vs M0` and P4 reflect baseline visibility bias (`v_M1` vs `V0`), not XX-arm phase predictions, and M2's degradation reflects edge-CZ redistribution concentrated in `{0,1,2,5}`.
6. **Prediction preceded run**: **Confirmed** (`measured` in git). `git log --stat -- .../xx_isa_prediction.md` shows one commit (`78271874f`, `2026-12-01 19:58:55 -0800`), preceding `bit4_xx_isa.py` (`915a79333`, `20:01:10`) and `xx_isa.json` (`33d42c623`, `20:05:46`) with zero subsequent edits.

---

### 4. Unweighted RSS vs Shot-Noise Weighting

- **Fairness** (`computed`): On `ckmap_e1pe26`, `c0 in {-1, +1}` (`0/32` zero bins), per-bin shot counts (`16384` shots/PUB) range `291..830`, and conditional binomial `Var(c(y))` (`gororoba_quantum/pathion_kernel_map.py:227-235`) spans only `1.58x..2.88x` across the 32 bins. Expected shot-noise RSS is `0.0259..0.0299`, `5.0x..24.1x` below even visibility-matched `RSS(V_xx * c0) = 0.146..0.722` (`chi2 = 326..9476` on 32 dof). Systematic mismatch swamps heteroscedastic shot noise.
- **Exact check result** (`computed`): Weighting by `1 / Var(c(y))` changes **zero** counts on `ckmap_e1pe26` (`M1<M2`: `7/8` own, `4/8` cross; `M1<M0`: `4/8`; P4: `0/8`). Across all 5 units x 2 compiles, only `ckmap_e1mie26` own `M1<M2` moves (`6/8 -> 7/8`, region 4). Cheapest check: 15-line vectorized `sum((pred - hw)**2 / var)` over `collect.json` (`< 1 s` offline).

---

### 5. Unstated Conjectures (Focus: Regions `{3, 4, 6, 7}` and `1`)

1. **Temporal coherence / TLS drift hit region 3 (and late-run regions 5, 7) during the 5-minute window** (`hypothesis`, supported by `measured` trend): Across `baseline (01:38Z, 149 CZ) -> dd_xx (01:40Z, 157 CZ) -> dd_xx_twirl (01:43Z, 149 CZ)`, region 3's `V_proj` collapses monotonically on every unit (`e1pe26`: `0.465 -> 0.271 -> 0.141`; `e1pe3`: `0.598 -> 0.408 -> 0.334`; `e1pie3`: `0.650 -> 0.570 -> 0.481`), despite `dd_xx_twirl` returning to 149 CZ and identical `placed_qubit_calibration` (`fp 85f6115f0fce`).
   - *Falsifier*: flat per-shot visibility across the `16,384` shots within each job and no correlation with PUB execution order. *Cheapest offline test*: regress shot-block `V_proj` against shot index in raw per-shot records (if retained under `raw/`) or against PUB timestamp/order in `collect.json`.
2. **Baseline M1 visibility overfitting + 8-CZ/200-X depolarizing overhead explains M1's loss in `{4, 6, 7}`** (`hypothesis`, supported by `computed` `v_M1 - V_xx = +0.074..+0.103` while `|V0 - V_xx| <= 0.011`): M1 absorbed baseline incoherent/coherent loss into `theta`, inflating `v_M1` above true depolarizing visibility.
   - *Falsifier*: refitting `M1` with `v` constrained by `e1pe3`/`e1pie3` depolarizing scaling still leaves `v_M1 > V_xx + 0.05` on `{4, 6, 7}`. *Cheapest offline test*: compare `v_M1` against an exponential-in-CZ depolarizing fit `V(n_cz)` across all 5 units of `dd_xx` (`< 2 s`).
3. **Region 1 retains an unrefocused non-Z / high-frequency coherent gate error under XX that Pauli twirling removes** (`hypothesis`, supported by `measured` `dd_xx` `R2 = 0.738`, `G16 = -0.141` jumping to `dd_xx_twirl` `R2 = 0.99`, `V = 0.310 > V_xx = 0.271`).
   - *Falsifier*: region 1's `dd_xx` residual does not correlate with a coherent CZ-phase or `sx` over-rotation model refit on `dd_xx`. *Cheapest offline test*: fit `M2` (CZ phase) directly to region 1's `dd_xx` `e1pe26` contrast and score on its `dd_xx` twins (`< 10 s`).

---

### 6. Next Step for QPU-80

**Close QPU-80 at `unresolved` (0 s QPU).** One 5-second offline addition to `bit4_xx_isa.py` — reporting visibility-matched (`V_xx`) RSS alongside frozen-visibility RSS (and pinning `bip.input_digests()`) — resolves the P4/region-3 confusion cleanly (`M1 = M0` within `1.4%` under XX, `M1 < M2` in `8/8`), and **does not change the closure decision**: A5-606 already removed algebraic content from `G16`, the comparison remains post hoc, and no QPU time can turn a deep-circuit coherent-phase artifact into an algebraic observable.
