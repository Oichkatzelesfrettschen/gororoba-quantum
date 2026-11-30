# Deep dive: pair-B selector-contrast deficit of the six-qubit complex kernel map

All findings below are tied to source lines or retained values and tagged `[proved]`, `[computed]`, `[measured]`, or `[hypothesis]`. Commands are written for the compute host from the repository root with `GLIBC_TUNABLES=glibc.rtld.optional_static_tls=4096`.

---

## 1. Red team

1. **Exact three-set structure of the output bins `[proved]`:** From `pathion_kernel_map.py` (`gororoba_quantum/pathion_kernel_map.py#L131-L210`) and `pathion_complex_kernel_map.py` (`gororoba_quantum/pathion_complex_kernel_map.py#L41-L62`), for any operand $e_i + t e_j$ ($t \in \{1, \pm i\}$, $m = i \oplus j$, $h = \text{upper\_bit}(m)$), the 32 output bins $y$ split into:
   - $U$ (16 bins with $(y \oplus i)_h = 1$; for $i = 1$, $y_h = 1$): the selector phase ratio is $r_\varepsilon(y) = \varepsilon$ independent of $t$ and pair alignment, so $c_{\text{ideal}}(y) = +1$ for **both** complex and real twins.
   - $L_A$ ($N_R$ bins with $y_h = 0$, real-aligned): $c_{\text{ideal}} = +1$ for real, $-1$ for complex.
   - $L_M$ ($16 - N_R$ bins with $y_h = 0$, real-misaligned): $c_{\text{ideal}} = -1$ for real, $+1$ for complex.
   This confirms the brief's bin splits: pair B ($h = 4$, $N_R = 4$) has $|B_+|/|B_-| = 28/4$ (complex) and $20/12$ (real); pair A ($h = 1$, $N_R = 0$) has $32/0$ and $16/16$.

2. **"Equal per-output visibility" does not imply uniform visibility across bins `[proved]`:** Let $v_U, v_A, v_M$ be the mean signed contrasts $c_{\text{obs}}(y)\operatorname{sign}(c_{\text{ideal}}(y))$ on $U, L_A, L_M$ (and $v_0 = (N_R v_A + (16 - N_R) v_M)/16$ on $y_h = 0$). Under any bin-dependent visibility $V(y)$ shared by the twins:
   $$V_{\text{out}, C} = V_{\text{out}, R} = \frac{16 v_U + 16 v_0}{32} = \frac{v_U + v_0}{2}$$
   holds **identically**, while the unweighted selector contrasts ($S/32 = \text{half\_sum}/16$) obey:
   $$c_C + c_R = v_U, \qquad c_C - c_R = \frac{(16 - N_R) v_M - N_R v_A}{16}, \qquad \hat{N}_{C, B} = 8 + \frac{6 v_M - 2 v_A}{v_U}.$$
   `CASE-approval.md` (`results/live/2026-11-29T183039.871579Z/CASE-approval.md#L53-L60`) treats $V_{\text{out}, C} \approx V_{\text{out}, R}$ as ruling out visibility loss, which is false: it only rules out a global shift of $\bar{V}$ between twins while hiding any $v_U \neq v_0$ or $v_A \neq v_M$ split.

3. **Solving $(v_U, v_A, v_M)$ directly from the retained `half_sum` and `visibility` `[computed]`:** Using $T = 32 V_{\text{out}}$ and $S = 2\,\text{half\_sum}$ from `collect.json` (`measured_statistics.summary`):
   - **ibm_fez** (`collect.json` (`results/live/2026-11-29T184307.452373Z/collect.json#L11148-L11172`)): $v_A = (T_C - S_C)/8 = 0.1554$, $v_M = (T_R - S_R)/24 = 0.0837$, $v_U = ((T_R + S_R)/2 - 4 v_A)/16 = 0.1425$. Independent check on $B_{+,C}$: $16 v_U + 12 v_M = 3.284$ vs observed $3.355$ ($0.0025$/bin). Predicted $\hat{N}_{C,B} = 8 + (6 v_M - 2 v_A)/v_U = 9.34$ vs measured `9.08`.
   - **ibm_kingston** (all 10 replicas, `collect.json` (`results/live/2026-11-29T184443.771480Z/collect.json#L15648-L15671`)): $v_A = 0.1251$, $v_M = 0.1218$, $v_U = 0.2126$ ($v_0 = 0.1226$). Independent check: $16 v_U + 12 v_M = 4.863$ vs $4.953$ ($0.0032$/bin). Predicted $\hat{N}_{C,B} = 10.26$ vs measured `9.96`.
   - **ibm_marrakesh** (all 8 replicas, `collect.json` (`results/live/2026-11-29T184621.210235Z/collect.json#L13290-L13422`)): $v_A = 0.1166$, $v_M = 0.1214$, $v_U = 0.1405$ ($v_0 = 0.1202$). Independent check: $16 v_U + 12 v_M = 3.705$ vs $3.824$ ($0.0043$/bin). Predicted $\hat{N}_{C,B} = 11.52$ vs measured `11.40` (non-void).

4. **Refuting both one-sided framings `[proved]`:**
   - **Against the "real-twin excess only" reading:** When $v_M = v_A = v_0$, both twins receive the **exact same** additive shift $\Delta = (v_U - v_0)/4$ relative to $\frac{N}{16} V_{\text{out}}$: $c_C = \frac{3}{4} V_{\text{out}} + \Delta$ and $c_R = \frac{1}{4} V_{\text{out}} + \Delta$. Dividing by $\frac{N}{16} V_{\text{out}}$ gives $1 + \frac{1}{3}\frac{v_U - v_0}{v_U + v_0}$ for complex and $1 + 3\frac{v_U - v_0}{v_U + v_0}$ for real — a **9:1 leverage asymmetry** that makes the same $v_U > v_0$ gap look like $+80\%$ on $c_R$ (`1.84` on kingston) and $+9\%$ on $c_C$ (`1.07`). On ibm_fez, $v_M = 0.084 < v_A = 0.155$ additionally pulls $c_C$ **down** (`0.86`) and $c_R$ **up** (`2.19`).
   - **Against `CASE-approval.md` (`results/live/2026-11-29T183039.871579Z/CASE-approval.md#L56-L60`) "negative offset" and slope = 3 test:** Under a shared $\Delta$, $c_C - 3 c_R = -2\Delta$, so $c_C - 3 c_R = -0.107$ on fez means $\Delta = +0.054 > 0$, not a "negative offset". Moreover, regressing $c_C = \frac{3}{4}V + \Delta$ on $c_R = \frac{1}{4}V + \Delta$ across replicas yields OLS slope $(\frac{3}{16}\sigma_V^2 + \sigma_\Delta^2 + \operatorname{Cov}(V,\Delta)) / (\frac{1}{16}\sigma_V^2 + \sigma_\Delta^2 + \frac{1}{2}\operatorname{Cov}(V,\Delta))$, which attenuates from $3$ toward $1$ whenever $\Delta$ varies across replicas (and turns negative when $\operatorname{Cov}(V,\Delta) < 0$, explaining why dropping kingston's inverted replicas 1 and 3 collapses the slope to `-1.02` in `CASE-approval.md` (`results/live/2026-11-29T183039.871579Z/CASE-approval.md#L51-L52`)).

5. **Marginal-weight ($P(y)$) vs per-output contrast ($c(y)$) check `[computed]`:** Comparing selector contrast $c$ to unweighted $\text{half\_sum}/16$ shows $c - \text{half\_sum}/16$ is only $-0.0020/+0.0042$ (fez), $-0.0014/+0.0074$ (kingston), and $+0.0027/+0.0054$ (marrakesh) for $e_1+ie_{26}$ / $e_1+e_{26}$. Thus $>85\%$ of the deficit sits inside the conditional contrasts $c(y)$, not in non-uniform $P(y)$.

---

## 2. Black team

Failure modes ranked by plausibility given the retained data:

1. **Coherent $ZZ$ / idle-phase / routing-dependent coherent errors (Rank 1 — High) `[measured]`:** `record.json` (`results/live/2026-11-29T184307.452373Z/record.json#L28-L29`) and `lines 27209–27230` (`results/live/2026-11-29T184307.452373Z/record.json#L27209-L27230`) show `dd: null` and `twirl: false` across all three runs, with ALAP idle padding up to `1862 dt` (7.4 $\mu$s) on fez (`record.json` (`results/live/2026-11-29T184307.452373Z/record.json#L4045-L4050`)) and `4183 dt` scheduler residual on marrakesh (`collect.json` (`results/live/2026-11-29T184621.210235Z/collect.json#L45`)). Kingston replica 4 (`collect.json` (`results/live/2026-11-29T184443.771480Z/collect.json#L15936-L15995`)) exhibits `mean_abs_output_contrast = 0.222–0.231` alongside `visibility = 0.0004–0.0034` and `17–18/32` sign agreement, proving half the bins coherently inverted sign; kingston replica 3 (`collect.json` (`results/live/2026-11-29T184443.771480Z/collect.json#L15875-L15933`)) inverts 30–32/32 bins of pair B (`V = -0.25 to -0.26`) while pair A stays `+0.63`.
2. **Void rule admitting severely inverted/collapsed replicas (Rank 2 — High as amplifier, Low as sole cause) `[measured]`:** Rule 6 only voids `visibility_from_ie3 <= 0`, admitting kingston r4 (`e1pie3` contrast `-0.055`, `N_A = -7.29`, pair-B `V = 0.0004`, `c_R = 0.185`), kingston r1/r3 (pair-B inverted), and marrakesh r6 (pair-B `c_C + c_R = -0.011`). Yet every single clean 32/32-sign replica across all three devices still reads `ratio_ie26_over_e26` in `1.94–2.65` (fez r4 `2.13`; kingston r0 `2.37`, r7 `2.59`, r9 `2.39`; marrakesh r1 `2.65`, r3 `1.94`, r7 `2.57`) and `e1pe26_nullity_estimate` in `4.63–5.82` (`fez` (`results/live/2026-11-29T184307.452373Z/collect.json#L11456-L11491`), `kingston` (`results/live/2026-11-29T184443.771480Z/collect.json#L15712-L15747`), `marrakesh` (`results/live/2026-11-29T184621.210235Z/collect.json#L12773-L12808`)).
3. **Packing crosstalk between replicas (Rank 3 — Medium) `[measured]`:** `marrakesh collect.json` (`results/live/2026-11-29T184621.210235Z/collect.json#L13740-L13772`) flags `packed_degradation_detected` (`difference = -0.0275`, `z = -8.43`, `tvd = 0.1460`), unmentioned in `CASE-approval.md`. Fez (`+0.0049`, `z = 1.30`) and kingston (`+0.0018`, `z = 0.62`) pass on r0 `e1pie3_minus`, but no isolated reference exists for pair B or replicas 1–9.
4. **Correlated / in-circuit readout asymmetry (Rank 4 — Medium) `[hypothesis]`:** Product readout correction (`measured_summary_readout_corrected`) leaves `c_C/c_R` unchanged (`1.315`, `1.644`, `2.408`). Earlier parallel-coset runs (`PATHION_KERNEL_MAP_FINDINGS.md` (`results/live/PATHION_KERNEL_MAP_FINDINGS.md#L368-L370`)) showed calibration overstating readout asymmetry; correlated selector-data readout could shift $c_C$ and $c_R$, but cannot generate the `0.25`-amplitude sign inversions on kingston r3/r4.
5. **Compilation differences beyond CZ count (Rank 5 — Low-to-Medium) `[measured]`:** Pair A has different `target_gate_lower_bound_dt` between complex and real even at equal 130 CZ: kingston `4153` vs `4137` dt (`collect.json` (`results/live/2026-11-29T184443.771480Z/collect.json#L42-L163`)), marrakesh `3988` vs `4073` dt (`collect.json` (`results/live/2026-11-29T184621.210235Z/collect.json#L42-L163`)). Pair B has identical `dt` across all 6 PUBs on all 3 devices (`3618/5336` fez, `4598/6843` kingston, `4532/8714` marrakesh), making major routing divergence unlikely, but `isa.qpy` must be diffed.
6. **Leakage to $|2\rangle$ (Rank 6 — Low-to-Medium) `[hypothesis]`:** Leakage on data qubit $h$ classified as $|1\rangle$ dilutes $y_h = 1$ with incoherent shots, pushing $v_U < v_0$ (wrong sign for pair B on all three devices, though consistent with marrakesh pair A).
7. **$T_1$ bias toward $|0\rangle$ data strings (Rank 7 — Low) `[proved]`:** Post-SELECT $T_1$ on data cannot change $P(s=0)$; if $P(y_h = 0) = \frac{1}{2} + \delta_h$ weighted uniform $V$, $c_C/c_R = (3 - 2\delta_h)/(1 - 6\delta_h) > 3$ (wrong sign).
8. **Within-job calibration drift (Rank 8 — Low) `[measured]`:** Each job executed in 16–21 s with `calibration_changed_during_shots: false` (`fez` (`results/live/2026-11-29T184307.452373Z/collect.json#L5740-L5743`)); `e1pie26` and `e1mie26` agree to `0.002–0.005`, and all three devices shift in the same direction $v_U > v_0$.

**Retained-data check commands (run on compute host):**
```sh
GLIBC_TUNABLES=glibc.rtld.optional_static_tls=4096 python3 - <<'PY'
import json, pathlib, numpy as np
from qiskit import qpy
runs = [
    ("fez", "results/live/2026-11-29T184307.452373Z"),
    ("kingston", "results/live/2026-11-29T184443.771480Z"),
    ("marrakesh", "results/live/2026-11-29T184621.210235Z"),
]
for name, rdir in runs:
    c = json.loads((pathlib.Path(rdir)/"collect.json").read_text())[1]
    r = json.loads((pathlib.Path(rdir)/"record.json").read_text())
    # 1. Check isa.qpy non-rz skeleton identity between pair-B twins
    qpy_path = pathlib.Path(rdir)/"isa.qpy"
    if qpy_path.exists():
        with qpy_path.open("rb") as f:
            circs = {qc.name: qc for qc in qpy.load(f)}
        def skel(qc):
            return [(i.operation.name, tuple(qc.find_bit(q).index for q in i.qubits))
                    for i in qc.data if i.operation.name != "rz"]
        p_keys = [k for k in circs if "e1pie26_minus" in k or "e1pe26_minus" in k]
        print(name, "pairB_skel_equal:", len(p_keys)==2 and skel(circs[p_keys[0]])==skel(circs[p_keys[1]]))
    # 2. Check V_C(y) vs V_R(y) bin-by-bin & (v_U, v_M, v_A) per replica
    ideal = {m["name"]: np.array(m["ideal"]) for m in r["groups"][0]["members"]}
    def c_y(p, m):
        def cond(x): t = x[:32]+x[32:]; return np.divide(x[:32], t, out=np.zeros(32), where=t>0)
        return cond(p) - cond(m)
    ic = np.sign(c_y(ideal["ckmap_e1pie26_plus"], ideal["ckmap_e1pie26_minus"]))
    ir = np.sign(c_y(ideal["ckmap_e1pe26_plus"], ideal["ckmap_e1pe26_minus"]))
    U, LM, LA = (ic==1)&(ir==1), (ic==1)&(ir==-1), (ic==-1)&(ir==1)
    m_d = c["measured"]
    for idx in range(len(m_d["ckmap_e1pie26_plus"])):
        vc = c_y(np.array(m_d["ckmap_e1pie26_plus"][idx]), np.array(m_d["ckmap_e1pie26_minus"][idx])) * ic
        vr = c_y(np.array(m_d["ckmap_e1pe26_plus"][idx]), np.array(m_d["ckmap_e1pe26_minus"][idx])) * ir
        corr = float(np.corrcoef(vc, vr)[0,1])
        rms = float(np.sqrt(np.mean((vc - vr)**2)))
        print(f"{name} r{idx}: r={corr:.3f} rms={rms:.3f} vU={vc[U].mean():.3f}/{vr[U].mean():.3f} "
              f"vM={vc[LM].mean():.3f}/{vr[LM].mean():.3f} vA={vc[LA].mean():.3f}/{vr[LA].mean():.3f}")
PY
```
*Confirming criterion for shared $V(y)$ + identical skeleton:* `pairB_skel_equal: True`, per-replica `r > 0.85`, `rms <= 0.04`, and `vU`, `vM`, `vA` matching across `vc` and `vr` within `0.02`. *Refuting criterion:* `pairB_skel_equal: False`, or `rms > 0.08` with systematic `vc[U] != vr[U]`.

---

## 3. White team

Referee audit of `CASE-approval.md` (`results/live/2026-11-29T183039.871579Z/CASE-approval.md`) against `CASE.md` (`results/live/2026-11-29T183039.871579Z/CASE.md#L63-L77`):

- **Rule 1 (Resolution) — Faithful, minor omission `[measured]`:** All pairs resolve; `CASE-approval.md` (`results/live/2026-11-29T183039.871579Z/CASE-approval.md#L25`) omits SE multiples for kingston and marrakesh.
- **Rule 2 (Pair A) — Faithful `[measured]`:** Pooled `N_C_hat` passes on fez (`15.21`), kingston (`15.39`), fails on marrakesh (`16.76 > 16.5`); `c_R` fails on all three under preregistered pooled binomial SE (`13–17 SE`). Noting that Student-t replica intervals cover 0 (`CASE-approval.md` (`results/live/2026-11-29T183039.871579Z/CASE-approval.md#L19-L20`)) while keeping the `fail` verdict is proper.
- **Rule 3 (Pair B) — Faithful, minor omission `[measured]`:** `N_C_hat` fails on fez (`9.08, 8.91`) and kingston (`9.96, 9.83`), passes on marrakesh (`11.40, 11.37`). Sign agreement (`+i` vs `-i`) omits the replica interval bounds on kingston and marrakesh (`CASE-approval.md` (`results/live/2026-11-29T183039.871579Z/CASE-approval.md#L29`)).
- **Rule 4 (Visibility) — Partially complete `[measured]`:** Omits per-replica `-i` visibilities and per-device model values (gives only range `0.52 to 0.74`).
- **Rule 5 & Rule 6 (Output signs & Void rule) — Violation on ibm_marrakesh `[computed]`:** Rule 6 (`CASE.md` (`results/live/2026-11-29T183039.871579Z/CASE.md#L75`)) mandates that void replica 4 "is void for every rule". Yet `CASE-approval.md` (`results/live/2026-11-29T183039.871579Z/CASE-approval.md#L33`) copies the **all-8-replica** sign means (`27.6, 24.6, 27.1, 26.5, 27.0`) from `collect.json` (`results/live/2026-11-29T184621.210235Z/collect.json#L13212-L13470`); excluding void replica 4 gives `31.6, 28.0, 27.9, 27.0, 27.9`. Likewise, `measured_summary_readout_corrected` and the brief's marrakesh per-output nullities (`13.42, 12.24, 8.52`) include void replica 4.
- **Rule 7 (Stopping rule) — Faithful `[measured]`:** One job per device, all exit 0, no resubmission.
- **Post-hoc labeling:** Slope, per-output visibility, `c_C - 3 c_R`, and paired strata ordering (`N_A - N_B`) are correctly marked post hoc. The conclusion attributing the deficit to "an offset-like term of the selector contrast" (`CASE-approval.md` (`results/live/2026-11-29T183039.871579Z/CASE-approval.md#L59-L60`), `L70-L72` (`results/live/2026-11-29T183039.871579Z/CASE-approval.md#L70-L72`)) must remain labeled **post hoc and hypothesis-level** (and revised per Section 1). Marrakesh's `-8.4 sigma` packing degradation (`collect.json` (`results/live/2026-11-29T184621.210235Z/collect.json#L13748-L13764`)) is an unrecorded omission.

---

## 4. Wizard

**Proposed mechanism: Twin-shared, bin-dependent visibility contraction $V(y)$ dominated by the orientation-qubit character $y_h$ (and, on fez, the $L_M$ vs $L_A$ subspace) `[hypothesis]`:**
Each compiled twin pair shares one physical gate/idle schedule, so coherent $ZZ$ and coherent gate-phase errors accumulate a **twin-identical** per-output multiplier $V(y) \approx \cos\phi(y)$ (with damping envelope $D(y)$), where $\phi(y) = \phi_0 + \theta_h y_h + \sum_{b \neq h} \theta_b y_b + \dots$ depends on the output register $y$, most strongly on the orientation qubit $h$ (the same character-16 anomaly already found on the 2026-11-06 ibm_fez full map in `nhat-bias/README.md` (`docs/evidence/pathion-kernel-map/nhat-bias/README.md#L234-L250`)).

**How this single mechanism explains all five observations `[proved]`:**
1. **Pair A near 16:** $\hat{N}_{C,A} = 8(1 + v_0/v_U)$ stays near 16 whenever $|v_U - v_0| \ll v_U$, reading $<16$ when $v_U > v_0$ (fez `15.21`, kingston `15.39`) and $>16$ when $v_U < v_0$ (marrakesh `16.76`).
2. **Pair A real twin $e_1 + e_3 = \pm 0.02$ with device-varying sign:** $c(e_1 + e_3) = (v_U - v_0)/2$, positive when $v_U > v_0$ (fez `+0.0196`, kingston `+0.0205`) and negative when $v_U < v_0$ (marrakesh `-0.0196`).
3. **Pair B slope 1.2–1.7 instead of 3:** $c_C = \frac{3}{4} V_{\text{out}} + \Delta_r$, $c_R = \frac{1}{4} V_{\text{out}} + \Delta_r$ (with $\Delta_r = (v_{U,r} - v_{0,r})/4$ plus the $v_A - v_M$ term); replica-to-replica variance of $\Delta_r$ attenuates the OLS slope from 3 toward 1 (and negative when $\operatorname{Cov}(V,\Delta) < 0$, as on kingston without r1, r3).
4. **Equal per-output visibility:** $V_{\text{out}, C} = V_{\text{out}, R} = \frac{1}{32}\sum_y V(y)$ identically.
5. **Readout correction does not close the gap:** $V(y)$ is generated before measurement, so inverting product confusion matrices rescales $v_U, v_M, v_A$ together and leaves $(6 v_M - 2 v_A)/v_U$ invariant.

**Quantitative outcome-law predictions & falsifier `[proved]`:**
- On every replica, $V_C(y) \equiv c_C(y)\operatorname{sign}(c_{\text{ideal},C}(y))$ equals $V_R(y) \equiv c_R(y)\operatorname{sign}(c_{\text{ideal},R}(y))$ across all 32 bins up to shot noise ($\approx 0.02$/bin); on kingston r4, $V(y)$ is positive on $y_4 = 1$ ($\approx +0.22$) and negative on $y_4 = 0$ ($\approx -0.22$); on fez, $V(y)$ on $L_M$ averages $\approx 0.084$ vs $\approx 0.143–0.155$ on $U$ and $L_A$.
- **Falsifier:** If the retained-data script in Section 2 finds $V_C(y) \neq V_R(y)$ systematically (e.g., $V_C(y) - V_R(y)$ nonzero on $U$, or $r < 0.7$ on clean replicas), or if $V(y)$ shows no $y_h$ / $L_M$-vs-$L_A$ contrast, this mechanism is refuted.

---

## 5. Quantum wizard

**Circuit-level error mapping `[proved]`:**
The circuit (`pathion_kernel_map.py` (`gororoba_quantum/pathion_kernel_map.py#L194-L209`), `select_lcu.py` (`gororoba_quantum/select_lcu.py#L92-L112`)) applies $H_d^{\otimes 5}$, 5-qubit `DiagonalGate`, virtual `S`/`Sdg` + `P(ORIENTATION)` on qubit $h$, $H_s$ + virtual `S`/`Sdg` on selector $s$, 6-qubit `DiagonalGate`, `X(0)`, `CX(s, b)` for $b \in \text{bits}(m)$ (bit 1 for pair A; bits 0, 1, 3, 4 for pair B), and final $H_s$.

1. **Post-SELECT data-only errors ($T_1$ after `CX(s, b)` or independent data readout):** Trace-preserving on the data register, so $P_\pm(s=0)$ is **strictly invariant**; $c_C/c_R = 3$ and $c(e_1 + e_3) = 0$ always. They only bias `nullity_estimate` via bin mixing (`nhat-bias/README.md` (`docs/evidence/pathion-kernel-map/nhat-bias/README.md#L85-L89`)).
2. **Arm-symmetric selector-only errors (selector $T_1$, independent selector readout, or data-independent phase $\phi_s$):** Map $P_\pm(s=0) \to a P_\pm(s=0) + b$, scaling $c_C$ and $c_R$ identically by $a$ and cancelling $b$. Hence $c_C/c_R = 3$ and $c(e_1 + e_3) = 0$ always. (A data-independent $\phi_s \approx \pi$ explains full-32-bin inversions like kingston r3 and marrakesh r4, not $c_C/c_R \neq 3$.)
3. **Pre-`CX(s, h)` data-$h$ amplitude damping ($T_1$ during the diagonal):** The no-jump Kraus operator attenuates $x_h = 1$ by $\sqrt{1-\gamma}$ on $s=0$ (for $y_h = 1$) and on $s=1$ (for $y_h = 0$), while jumps $|1\rangle_h \to |0\rangle_h$ add equal incoherent weight $\gamma$ to $y_h = 0$ ($s=0$) and $y_h = 1$ ($s=1$). Both halves scale identically by $\sqrt{1-\gamma}$, leaving $v_U = v_0$ and $c_C/c_R = 3$.
4. **Errors that move $c_C/c_R$ away from 3 while keeping $V_{\text{out}, C} = V_{\text{out}, R}$:**
   - **Coherent $ZZ$ between selector and data** ($\exp(-i \frac{1}{2} Z_s \otimes \Phi(Z_0..Z_4))$ accumulated during the un-decoupled 149–155 CZs and ALAP idle windows): commutes with `DiagonalGate` and the control of `CX(s, b)`, shifting the selector phase before final $H_s$ by $\phi(y) = \phi_0 + \sum_b \theta_b y_b$ (plus multi-qubit $Z$ terms from $ZZ$ propagated through routed CZs). This yields $c_{\text{obs}}(y) = \cos\phi(y)\,c_{\text{ideal}}(y)$ with twin-identical $V(y) = \cos\phi(y)$, directly producing $v_U \neq v_0$, $v_A \neq v_M$, $V_{\text{out},C} = V_{\text{out},R}$, $c(e_1+e_3) \neq 0$, and half-register inversions (kingston r4).
   - **Coherent gate errors (`cz` conditional phase $\delta\phi_{ZZ}$ or `sx` over-rotation $\delta\theta_{sx}$) inside the routed SELECT:** Break diagonal symmetry between the $y_h = 1$ and $y_h = 0$ paths (and across $L_A$ vs $L_M$) identically for both twins when schedules match; also absent from the incoherent Aer model.
   - **Correlated selector readout** ($P(s_{\text{meas}}=0 \mid s_{\text{true}}, y)$ varying with $y$): can shift $v_U \neq v_0$ weakly, but cannot produce sign inversions.

**Cheapest decisive study (ranked by QPU cost):**
- **Tier 1 (0 s QPU time — retained-data + coherent-noise Aer study, run first):**
  1. Run the retained-data script in Section 2 to test $V_C(y) = V_R(y)$ and `isa.qpy` schedule identity.
  2. Replay the retained `isa.qpy` circuits in Aer with (a) static $ZZ$ on routed edges (`10–50 kHz` during ALAP delays), (b) coherent `cz` phase error (`0.01–0.05 rad`), and (c) `sx` over-rotation (`0.01–0.03 rad`) to test which channel reproduces $v_U > v_0$, $v_A > v_M$, $c(e_1+e_3) \approx \pm 0.02$, and $\hat{N}_{C,B} \approx 9–11$.
- **Tier 2 (only if Tier 1 confirms coherent $ZZ$/gate phase; ~17–19 s on 1 Heron device, e.g., `ibm_kingston` or `ibm_fez`):**
  - **Design:** 6 qubits/replica, 8–10 packed replicas, 16,384 shots/PUB, 20 PUBs total (~17–19 s billed, scaled from 11 PUBs at 32,768 shots = 17–19 s):
    - **Condition 1 (Baseline, 8 PUBs):** `e1+ie3`, `e1+e3`, `e1+ie26`, `e1+e26` ($\pm$ arms), no DD, no twirl (reproduces the retained $v_U - v_0$ on the same calibration; drops `e1-ie26` since $\pm i$ agreed to `0.003`).
    - **Condition 2 (Mitigated, 8 PUBs):** Same 8 circuits with `--dd` (XX) + `--twirl` (gate + measurement Pauli twirling).
    - **Condition 3 (Orientation-swap control, 4 PUBs):** `e1+ie26`, `e1+e26` ($\pm$ arms, no DD/twirl) with `X(h)` before and after `P(ORIENTATION)` (swaps $U \leftrightarrow L$ without changing SELECT).
  - **Preregistered readout:** Compute $v_U, v_M, v_A$, $\hat{N}_{C,B}$, and $c(e_1+e_3)$ per replica (voiding any replica with $|V_{\text{out}}| < 0.05$ on pair A or pair B).
    - **Coherent $ZZ$ / coherent gate phase:** Condition 2 reduces $|v_U - v_0|/V_{\text{out}}$ by $>50\%$ vs Condition 1, moves $\hat{N}_{C,B}$ into $[11, 13]$, and moves $|c(e_1+e_3)|$ within 3 replica SE of 0.
    - **In-circuit non-unital dissipation:** Condition 2 leaves $(v_U - v_0)/V_{\text{out}}$ unchanged; Condition 3 keeps the excess on physical $y_h = 1$ (reversing the sign of $\hat{N}_{C,B} - 12$).
    - **Correlated readout:** Measurement twirling alone removes the gap, and Condition 3 does not reverse the physical-$y_h$ bias.

---

## Recommendation and current claim

- **Recommended next step:** Run **Tier 1 (0 s QPU time)** first: execute the Section 2 retained-data script (`V_C(y)` vs `V_R(y)` and `isa.qpy` skeleton diff) and the coherent-$ZZ$/gate-phase Aer replay on the compute host. Only if Tier 1 confirms $V_C(y) = V_R(y)$ with identical skeletons and coherent $ZZ$/gate phase as the driver, submit the **Tier 2** 17–19 s `--dd --twirl` + orientation-swap paired experiment on one Heron device.
- **Expected outcome under each surviving mechanism:**
  - *Coherent $ZZ$ / coherent gate phase:* Tier 1 shows $V_C(y) \approx V_R(y)$ ($r > 0.85$), identical `isa.qpy` skeletons, and Aer+$ZZ$/phase reproduces $v_U \neq v_0$ and sign inversions; Tier 2 `--dd --twirl` restores $\hat{N}_{C,B} \in [11, 13]$ and $c(e_1+e_3) \approx 0$.
  - *Compilation divergence:* Tier 1 `isa.qpy` diff detects non-`rz` differences between pair-B twins; fix compilation rather than running Tier 2.
  - *Correlated readout / non-unital dissipation:* Tier 1 shows $V_C(y) \approx V_R(y)$ without coherent-Aer reproduction; Tier 2 separates measurement twirling (readout) from Condition 3's sign flip (in-circuit dissipation).
- **One sentence the claim may state today:** On ibm_fez, ibm_kingston, and ibm_marrakesh, the six-qubit complex kernel map resolves both twin pairs and orders the $N_C = 16$ and $N_C = 12$ strata on every device, while its preregistered integer nullity bands fail for $e_1 + e_3$ on all three devices and for $e_1 \pm i e_{26}$ on ibm_fez and ibm_kingston because bin-dependent visibility ($v_U \neq v_0$, and $v_M < v_A$ on ibm_fez) shifts the twin estimator without breaking per-output visibility equality.
