# Review: gororoba-quantum PR 1077 (`pathion-complex-kernel-map`, head `1616de7d4`)

Read-only review; no builds, Python batches, or test suites executed on this host.

## Findings ranked by consequence

1. **Replica-level sign inversions on `ibm_kingston` and outlier replicas drive Pair B below 12 and are omitted from `CASE-approval.md` [measured]**
   - `collect.json (kingston)` (`results/live/2026-11-29T184443.771480Z/collect.json#L17031`): replicas 1 and 3 have **negative** Pair B visibilities (`-0.0626`, `-0.3219`) while Pair A stays positive (`+0.6118`, `+0.6453`); replica 4 has `e1pie3 = -0.0550`, `e1pe3 = +0.1757` (`vis_A = +0.1207`, narrowly escaping Rule 6 voiding, giving `N_A = -7.29`) and `e1pie26 = +0.0251`, `e1pe26 = +0.1853` (`N_B = 1.91`).
   - `collect.json (fez)` (`results/live/2026-11-29T184307.452373Z/collect.json#L12309`): replica 1 has `e1pe3 = +0.0785`, `e1pe26 = +0.0781`, `e1pie26 = +0.0148` (`N_B = 2.54`), pulling pooled Pair B down.
   - `CASE-approval.md` (`results/live/2026-11-29T183039.871579Z/CASE-approval.md#L30`) omits the per-replica visibilities required by Rule 4 (`CASE.md` (`results/live/2026-11-29T183039.871579Z/CASE.md#L73`)) and omits the `-i` visibilities (`0.143`, `0.217`, `0.160`).

2. **Reporting inconsistencies in `CASE-approval.md` against `CASE.md` [measured / computed]**
   - `CASE-approval.md` (`results/live/2026-11-29T183039.871579Z/CASE-approval.md#L19-L20`) defines replica intervals as 95% Student-$t$, yet `CASE-approval.md` (`results/live/2026-11-29T183039.871579Z/CASE-approval.md#L26`) reports `ibm_fez` Pair A as `(replicas 14.51 to 16.21)` (min–max range) beside Student-$t$ CIs for `ibm_kingston` and `ibm_marrakesh`.
   - `CASE-approval.md` (`results/live/2026-11-29T183039.871579Z/CASE-approval.md#L19`) uses pooled binomial SE for Rule 2 (`c_R` within 3 SE of 0), which understates replica-to-replica spread (e.g., `c_R` spans `-0.018` to `+0.176` on kingston).

3. **Missing guard in `complex_template` and partial mutation coverage in unit tests [proved]**
   - `pathion_complex_kernel_map.py` (`gororoba_quantum/pathion_complex_kernel_map.py#L48-L58`) checks `if not selector_done: raise RuntimeError(...)` but has no `diagonal_done` guard; a template without a 5-qubit `diagonal` gate silently omits the data-qubit `S`/`Sdg`.
   - `test_pathion_complex_kernel_map.py` (`tests/gororoba_quantum/test_pathion_complex_kernel_map.py#L32-L52`) checks only `count_ops()` (+2 `s`/`sdg`) and removing the selector `s` gate; it does not test removing/moving the data-qubit `s` gate or cross-checking `NULLITIES` (`pathion_complex_kernel_map.py` (`gororoba_quantum/pathion_complex_kernel_map.py#L32`)) against `cd_core`.

4. **Empty lockfiles committed in raw archives [measured]**
   - `.collection.lock` and `.publication-staging/.lock` (0 bytes) are tracked under `results/live/2026-11-29T184{307.452373,443.771480,621.210235}Z/raw/<job_id>/`.

---

## Claim verdicts

### Claim 1: Complex circuit construction and ideal contrast $N_{\mathbb{C}}/16$ — **Justified [proved]**
- In `pathion_complex_kernel_map.py` (`gororoba_quantum/pathion_complex_kernel_map.py#L40-L59`), `S` ($t=+i$) or `Sdg` ($t=-i$) on `upper_bit` $h$ after the 5-qubit `diagonal` (commuting with `P(ORIENTATION)` on $h$) multiplies upper pair members $k \oplus m$ by $t$, and `S`/`Sdg` on selector `DATA` after its first `H` prepares $(|0\rangle + t|1\rangle)/\sqrt{2}$.
- On each XOR pair $\{k, k \oplus m\}$, $(L_i + t L_j)(|k\rangle \pm t s_k |k \oplus m\rangle)$ has $s=0$ coefficients $(1 \mp s_k s'_k)$ on $L_i|k\rangle$ and $t s_k(1 \pm 1)$ on $L_i|k \oplus m\rangle$ (using $t^2 = -1$). Contrast $P_+(s=0|\text{pair}) - P_-(s=0|\text{pair})$ is $0$ on real-aligned pairs ($s_k s'_k = +1$) and $+1$ on real-misaligned pairs ($s_k s'_k = -1$), averaging to $N_{\mathbb{C}}/16 = (16 - N_{\mathbb{R}})/16$.
- **Falsifier check**: `test_pathion_complex_kernel_map.py` does not test a misplaced data-qubit phase gate. Confirmation command:
  `GLIBC_TUNABLES=glibc.rtld.optional_static_tls=4096 sh ci/pr_checks.sh tests tests/gororoba_quantum/test_pathion_complex_kernel_map.py` (passes if all 3 tests pass; fails if any ideal contrast departs from `NULLITIES[k]/16`).

### Claim 2: Shared visibility cancellation in $\hat{N}_C = 16 c_C / (c_C + c_R)$ — **Falsified as unbiased [proved]**
- **Shared additive offset** ($c_C = V N_C/16 + \delta$, $c_R = V(16-N_C)/16 + \delta$):
  $$\hat{N}_C = N_C + \frac{2\delta(8 - N_C)}{V + 2\delta}.$$
  For $N_C > 8$ (Pairs A and B), $\delta > 0$ biases $\hat{N}_C$ **negatively** (fez/kingston: $c_R(e_1+e_3) \approx +0.020$, Pair A reads $15.21, 15.39$); $\delta < 0$ biases $\hat{N}_C$ **positively** (marrakesh: $c_R \approx -0.020$, Pair A reads $16.76$).
- **Twin visibility mismatch** ($V_C \neq V_R$, $\delta = 0$):
  $$\hat{N}_C = \frac{16 N_C}{N_C + (V_R/V_C)(16 - N_C)}.$$
  Zero bias on Pair A ($16 - N_C = 0$); **negative** bias on Pair B ($N_C = 12$) whenever $V_C < V_R$.

### Claim 3: `CASE-approval.md` matches `CASE.md` rules and `collect.json` — **Partially falsified [measured / computed]**
- All pooled numbers (`vis_A`, `vis_B_pi`, `N_A`, `c_R`, `N_B_pi`, `N_B_mi`, and pass/fail verdicts) match `collect.json` `[1].measured_statistics.summary_per_replica` (excluding marrakesh replica 4, `vis_A = -0.449 <= 0`).
- **Falsified on rule application**: Rule 4 (`CASE.md` (`results/live/2026-11-29T183039.871579Z/CASE.md#L73`)) requires per-replica visibilities (omitted in `CASE-approval.md` (`results/live/2026-11-29T183039.871579Z/CASE-approval.md#L30`)), and `CASE-approval.md` (`results/live/2026-11-29T183039.871579Z/CASE-approval.md#L26`) substitutes min–max range for the Student-$t$ interval on `ibm_fez`.

### Claim 4: "The strata order, the integer nullities do not hold" — **Justified [measured]**
- Pair A ($15.21$–$16.76$) separates cleanly from Pair B ($8.91$–$11.40$) on all three devices, and $+i$/$-i$ agree within $0.17$.
- A stronger reading (exact integer nullities) is refuted by Rule 2/3 failures and $\pm 0.02$ null-arm offsets; a weaker reading (no ordering) is refuted by $> 70\sigma$ resolution and non-overlapping Pair A / Pair B bands across all three devices.

### Claim 5: Retention follows `AGENTS.md` "Seeds" and "Records" — **Justified [measured]**
- `allocations.json` (`docs/evidence/qrng_seeds/allocations.json#L2589-L2660`) allocates draw `2026-11-28T081947Z` indices 258–263 in order, pairing each case dry run with its `approved_run.sh` binding dry run under `resubmissions`.
- `research_state.json` (`docs/state/research_state.json#L4652-L4671`), `qpu-job-inventory.json`, and `qpu-job-retention-audit.json` append the three acquisitions (`17 + 19 + 22 = 58 s`, consumed `138 -> 196 s`) without rewriting any prior raw file or approved `CASE.md`.
- Confirmation command:
  `GLIBC_TUNABLES=glibc.rtld.optional_static_tls=4096 python3 ci/seed_provenance.py && python3 scripts/research_state.py --check` (passes with exit 0 and zero seed/state violations).

---

## Why Pair B reads 1–3 below 12 on fez and kingston while Pair A reads near 16

- **Mechanism [hypothesis grounded in measured data]**:
  1. **Additive offset** ($\delta \approx +0.020$ on fez/kingston) pulls Pair B down by $\sim 1.1$ (fez) and $\sim 0.7$ (kingston) while moving Pair A by only $-0.8$ and $-0.6$ (because Pair A has $2.5\times$ higher visibility).
  2. **Replica-specific coherent/calibration faults + $V_C < V_R$**: On Pair A ($N_R = 0$), $V_C \neq V_R$ causes **zero** bias; on Pair B ($N_R = 4$), $V_C < V_R$ (e.g., anisotropic $X/Y$ or coherent $Z$-rotation errors rotated by the two virtual `S`/`Sdg` gates, plus outlier replicas fez r1 and kingston r1/r3/r4 where Pair B visibility collapses or inverts) directly depresses $\hat{N}_C$.
- **Cheapest discriminating check [offline, zero QPU cost]**:
  Recompute $\hat{N}_C$ per replica and on the trimmed median (excluding kingston r1, r3, r4 and fez r1) from existing `collect.json`, and compare per-replica $V_C / V_R$ via `ckmap_*_nullity_estimate` and `output_contrast` sign matches:
  `jq '.[1].measured_statistics.summary_per_replica | to_entries | map({r:.key, N_A:(16*.value.ckmap_e1pie3_contrast/.value.visibility_from_ie3), N_B:(16*.value.ckmap_e1pie26_contrast/.value.visibility_from_ie26), vis_A:.value.visibility_from_ie3, vis_B:.value.visibility_from_ie26})' results/live/2026-11-29T184443.771480Z/collect.json`
  If trimming the inverted/faulted replicas moves Pair B into `[10, 14]`, outlier-replica faults dominate; if well-behaved replicas still read $< 11$ after subtracting $\delta$, twin visibility mismatch $V_C < V_R$ dominates.
