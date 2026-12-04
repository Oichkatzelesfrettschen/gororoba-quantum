### Summary & Verification Commands

Branch `a5-iso-nm-polynomial-chart` at `b4bfa650b182f088782ec9aeed2b65b68a8177c1` (PR #1168) reproduces byte-for-byte and passes all 33 mutant checks (`computed`):
- `python3 -B -W error docs/evidence/a5-exceptional-fibers/working/runs/iso-nm-polynomial-chart/iso_nm_polynomial_chart.py --check` -> exit `0`, `iso_nm_polynomial_chart: record reproduced ; failed []`.
- `--self-test` and `-O --self-test` -> exit `0`, `iso_nm_polynomial_chart self-test: PASS` (both modes).
- `python3 ci/pinned_tool.py ruff check` and `ruff format --check` on `docs/evidence/a5-exceptional-fibers/working/runs/iso-nm-polynomial-chart/iso_nm_polynomial_chart.py` -> exit `0`, `All checks passed!`, `1 file already formatted`.
- `sha256sum` and `git log -n 1` on `lean/GororobaMath/LinearAlgebra/PfaffianSchurClasses.lean` -> `4396a2c808dc64c3594290d9000625574f3c3a981a3f4824c0c01d381cc54481` at commit `fe7603326`, matching `docs/evidence/a5-exceptional-fibers/working/runs/iso-nm-induced-map/theorem.md:139`.

---

### Defects (must fix before merge), ranked by consequence

1. **L'3 conflates ambient completed slice rings with `O_H^`, `O_W^` (modulo `I(Y)`)** (`proved`) — `docs/evidence/a5-exceptional-fibers/working/runs/iso-nm-induced-map/theorem.md:133-135` vs `docs/evidence/a5-exceptional-fibers/working/runs/iso-nm-induced-map/theorem.md:20`.
   Line 20 defines `O` (hence `O_H^`, `O_W^`) as the slice local ring **modulo the ideal of `Y`**. Line 133 states `psi^: O_H^ -> O_W^` is an isomorphism *before* line 134 uses L'1 to show `psi^` carries the completed ideal of `Y` on `S_H` onto that on `S_W`. The formal IFT first gives `psi^*: Q(i)[[t]] -> Q(i)[[s]]` (correctly stated in `docs/evidence/a5-exceptional-fibers/working/runs/iso-nm-polynomial-chart/README.md:70`); literal annihilation in Q3 gives `f_r(z_W(s)) = f_r(g(s) z_H(psi(s))) = f_r(z_H(psi(s)))`, equating the slice pullback ideals `(f_r o z_H)` and `(f_r o z_W)`, and only then does `psi^*` descend to `O_H^ -> O_W^`.

2. **L'4 overstates frame checking and omits L'4 from the un-machine-checked list** (`proved`) — `docs/evidence/a5-exceptional-fibers/working/runs/iso-nm-induced-map/theorem.md:141` and `docs/evidence/a5-exceptional-fibers/working/runs/iso-nm-induced-map/theorem.md:147`.
   Line 141 states "the record checks each [hypothesis] on the retained frame", whereas `docs/evidence/a5-exceptional-fibers/working/runs/iso-nm-polynomial-chart/README.md:54-60` and `docs/evidence/a5-exceptional-fibers/working/runs/iso-nm-polynomial-chart/iso_nm_polynomial_chart.py:407-421` re-read `hB` and `hSm` from A5-743 without recomputing `FH`, `Pf(B_H)(0)`, or `S_FH(0)`. Line 147 states "L'3 and L'5 are deductions and are not machine-checked", omitting **L'4**: while `pfaffianFourClass_mul_fromBlocks_mul_congr` is proved in Lean, L'4's instantiation on `T = FH^T C(z_H(psi(s))) FH`, congruence invariance of the 10-Pfaffian ideal, the `U1` / `Pf(B_H)` rescaling from `[Pf(T[B u q_j])]` to `[h_j o psi] = [H_j]`, and the Nakayama + faithful-flatness step that `h_j` generate `I_H` are all paper deductions.

3. **Dead globals left in the producer script** (`computed`) — `docs/evidence/a5-exceptional-fibers/working/runs/iso-nm-polynomial-chart/iso_nm_polynomial_chart.py:71-77`.
   `S`, `J0_LINEAR`, and `_require` are defined and never referenced (`grep -n -E '\b(S|J0_LINEAR|_require)\b'` hits only lines 71, 72, 75). Remove them and refresh `result.json` `producer_sha256`.

---

### Observations (non-blocking), ranked by consequence

1. **Transitive Python dependencies omitted from `inputs` hashes** (`computed`) — `docs/evidence/a5-exceptional-fibers/working/runs/iso-nm-polynomial-chart/iso_nm_polynomial_chart.py:49-58`, `docs/evidence/a5-exceptional-fibers/working/runs/iso-nm-polynomial-chart/result.json:33-43`.
   `SOURCES` hashes 8 direct inputs plus the producer, but omits transitive repo modules loaded at runtime that supply `_c_matrix` and `_schur_coordinates`: `holomorphic_kernel_lemma.py`, `holomorphic_gauss_fibers.py`, `cd_core.py`, and `parallel.py`.

2. **`predictions.md` items tested in a weaker or altered form** (`proved` / `computed`):
   - **Q7** (`docs/evidence/a5-exceptional-fibers/working/runs/iso-nm-polynomial-chart/predictions.md:55` vs `docs/evidence/a5-exceptional-fibers/working/runs/iso-nm-polynomial-chart/iso_nm_polynomial_chart.py:413-421`): predicted "the first three are values of the A5-743 record and are compared with it"; code re-reads A5-743's `result.json` instead of recomputing and comparing.
   - **K1** (`docs/evidence/a5-exceptional-fibers/working/runs/iso-nm-polynomial-chart/README.md:89` vs `docs/evidence/a5-exceptional-fibers/working/runs/iso-nm-polynomial-chart/iso_nm_polynomial_chart.py:503`): `result.json:65` records `k1_torus_generator.skew: true`, but `verdicts()` omits `k1["skew"] is True`.
   - **K5** (`docs/evidence/a5-exceptional-fibers/working/runs/iso-nm-polynomial-chart/predictions.md:63`): predicted "four generators of the W8 closure ideal"; W8 has 3 (`result.json:12`), correctly noted as informative only.
   - **Series solve** (`docs/evidence/a5-exceptional-fibers/working/runs/iso-nm-polynomial-chart/iso_nm_polynomial_chart.py:492-500`): `u_linear_nonzero == 6` is recorded (`result.json:209`) but not asserted in `verdicts()`.

3. **K7 boost control nuance** (`proved`) — `docs/evidence/a5-exceptional-fibers/working/runs/iso-nm-polynomial-chart/iso_nm_polynomial_chart.py:181-189`, `docs/evidence/a5-strata-regularity/strata_regularity.py:8`.
   Both scaling and boost preserve the `Iso` closure *ideal* `I(Y)`; K7 succeeds (`4` and `3` nonzero) because Q3 checks literal generator annihilation `(M z') . grad f == 0`, which is strictly stronger than ideal invariance.

4. **`--self-test` scope** (`computed`) — `docs/evidence/a5-exceptional-fibers/working/runs/iso-nm-polynomial-chart/iso_nm_polynomial_chart.py:514-566`.
   All 33 mutants alter a field read by `verdicts()` and are rejected in normal and `-O` modes; as in `iso_nm_induced_map.py`, `--self-test` tests JSON verdict logic rather than recomputing mutated inputs.

---

### Audit of Claims 1 to 8

1. **Q1 (nilpotency)** — **Verified** (`computed`): 1-based indexing `index - 1` matches `torus_generators` (`docs/evidence/a5-kernel-attachments/weight_slice_fiber_relations.py:180-182`); `powers = [x, x^2, x^3]` yields orders `(2, 2, 3, 3, 3, 3)` (`docs/evidence/a5-exceptional-fibers/working/runs/iso-nm-polynomial-chart/iso_nm_polynomial_chart.py:136-137`).
2. **Q2 (group identity)** — **Verified** (`computed`): symbolic in `U = sp.Symbol("u")`, checks `X + X^T = 0`, first-order `C(X e_k) = X C_k - C_k X`, `E(u) E(-u) = I`, `E(u)^T E(u) = I`, and `C(E(u) e_k) = E(u) C_k E(u)^T` on all 15 basis directions; K2 fails on 8 or 12 of 15 directions, confirming side and sign (`docs/evidence/a5-exceptional-fibers/working/runs/iso-nm-polynomial-chart/iso_nm_polynomial_chart.py:138-152`).
3. **Q3 (closure ideal)** — **Verified** (`computed`): both `split_matrix` and `strata.closure_ideals()["Iso"]` are in split coordinates `z'_1..z'_15`; 24/24 Lie derivatives vanish identically (`docs/evidence/a5-exceptional-fibers/working/runs/iso-nm-polynomial-chart/iso_nm_polynomial_chart.py:171-190`).
4. **Q4–Q6 (basepoints & Jacobians)** — **Verified** (`computed`): all columns in `header` and `weight` are in original coordinates (`phase` maps split to original with `det(phase) = i^32 = 1`, `prod_{k=10}^{15} phase_k = i^17 = i`), giving `z_H(0) = z_W(0)`, `det_header = -2`, `det_weight = -4096`, `minor_split = -2`, `minor_original = -2*I` (`docs/evidence/a5-exceptional-fibers/working/runs/iso-nm-polynomial-chart/iso_nm_polynomial_chart.py:108-125`, `docs/evidence/a5-exceptional-fibers/working/runs/iso-nm-polynomial-chart/iso_nm_polynomial_chart.py:202-222`).
5. **Q7 & Lean hypothesis table** — **Verified with Defect 2 / Obs 2** (`proved` / `computed`): `P' = FH^-1 g(s)^T FH` satisfies `P'^T (FH^T C(z_H(psi)) FH) P' = FH^T g C(z_H(psi)) g^T FH = FH^T C(z_W) FH` (correct side). Every hypothesis of `pfaffianFourClass_mul_fromBlocks_mul_congr` (`lean/GororobaMath/LinearAlgebra/PfaffianSchurClasses.lean:260-275`) is mapped in `docs/evidence/a5-exceptional-fibers/working/runs/iso-nm-polynomial-chart/README.md:51-58`; `hB`, `hSm`, `FH` are re-read from A5-743 (`docs/evidence/a5-exceptional-fibers/working/runs/iso-nm-induced-map/iso_nm_induced_map.py:205-232`).
6. **Deductions 1–4 & Part L'** — **Mathematically sound after fixing Defect 1 & Defect 2** (`proved`): `det([A|H]) * det(Dpsi(0)) = det([A|W])` gives `det(Dpsi(0)) = 2048 != 0`; Q3 gives `f_r(z_W(s)) = f_r(z_H(psi(s)))` directly; L'4's rescaling from `[Pf(T[B u q_j])]` to `[h_j o psi] = [H_j]` holds because `Pf(B_H(z_W(s))) = Pf(B_H(z_H(psi(s)))) = -2 mod m` is a unit; L'5's fiber-cone invariance under completion holds by flatness of `O -> O^`.
7. **Controls K1–K7, series solve, 33 mutants** — **Verified** (`computed`): Newton iteration through degree 3 solves `Phi(u(s), psi(s)) = z_W(s)` with 0 residual, invertible linear part, and exact Groebner reduction mod `J0 + m^4` (leading terms `s4, s7, s8, s5^2` are pairwise coprime) giving 0/4 nonzero (`docs/evidence/a5-exceptional-fibers/working/runs/iso-nm-polynomial-chart/iso_nm_polynomial_chart.py:319-396`).
8. **Bookkeeping** — **Verified with Obs 1** (`computed`): A5-751 (`proved`) is scoped to the exact polynomial identities and determinants while A5-743 stays `survives` (`docs/evidence/a5-exceptional-fibers/ledger.tsv:718`, `docs/evidence/a5-exceptional-fibers/ledger.tsv:725`); `result.json` is byte-stable under `--check`.

---

### Acceptance Checklist Score

- **(1) Six finite motions give charts with a checked local inverse**: **Partly meets** (`computed`). Exact Jacobian det `-2` plus degree-3 Newton solve (`residual_nonzero == 0`, `psi_linear_det_nonzero == True`), but formal IFT is paper-only. *Smallest closing check*: formalize the multivariate formal IFT for `MvPowerSeries` in Lean and instantiate it on `Phi`.
- **(2) Transport carries full graph ideal and kernel-coordinate ideals, bound to actual frames and Pfaffian ideals**: **Partly meets** (`computed` / `proved`). Literal annihilation of the 4 `Iso` generators (Q3) and `C(E_a(u) e_k)` equivariance (Q2) are exact, but frame invariants are re-read from A5-743, `[h_j o psi] = [H_j]` is unchecked even at degree 3 (`docs/evidence/a5-exceptional-fibers/working/runs/iso-nm-polynomial-chart/README.md:60`), and ideal-equality / `U1` rescaling are unformalized. *Smallest closing check*: verify `[h_j o psi] - [H_j] in J0 + m I_W + m^4` on the degree-3 series and formalize the `pfaffianFourIdeal(S_FH)` / 10-Pfaffian / `U1` bridge in Lean.
- **(3) Special-fiber map identified with retained 17-generator matrix degree by degree**: **Leaves open** (`proved`). Explicitly deferred to paper deduction L'5 + A5-743 part I. *Smallest closing check*: formalize fiber-cone functoriality and completion flatness (`F(I) ≃ F(I O^)`) in Lean and compose with A5-731/A5-733.
- **(4) Warning-free Lean module with clean print-axioms and `incidences.tsv` citation**: **Leaves open** (`computed`). Only pre-existing `PfaffianSchurClasses.lean` is cited; `docs/evidence/a5-exceptional-fibers/incidences.tsv:29` remains `partial`. *Smallest closing check*: land the Lean module for L'3–L'5 in `gororoba-math`, bump `ci/gororoba_math.pin`, and update `incidences.tsv:29`.

---

### Direct Answers & Conjectures

- **Is `proved` justified for A5-751 as worded? Weakest clause:** Yes, for the narrow claim cell in `docs/evidence/a5-exceptional-fibers/ledger.tsv:725`, which asserts only the nilpotency orders, polynomial equivariance `C(E_a(u) z) = E_a(u) C(z) E_a(u)^T`, Lie annihilation of the 4 `Iso` generators, and Jacobian det `-2` at the common basepoint. The weakest parts are `"every prediction held"` in the evidence cell (given Q7's weakening from compute-and-compare to re-read) and the omission of transitive `_c_matrix` / `_schur_coordinates` sources from `inputs`.
- **Weakest / wrong step of part L':** L'3 (`docs/evidence/a5-exceptional-fibers/working/runs/iso-nm-induced-map/theorem.md:133-134`) is wrong as stated (uses `O_H^ -> O_W^` before proving ideal invariance), and L'4 (`docs/evidence/a5-exceptional-fibers/working/runs/iso-nm-induced-map/theorem.md:141`) is the weakest-scoped step (claims frame hypotheses are checked here and omits L'4 from the un-machine-checked list).
- **Conjectures (unstated in retained records):**
  1. **Étale / Henselian descent (`hypothesis`):** Because `Phi(u, t)` is a polynomial map with Jacobian determinant `-2 != 0` at `(0, 0)`, `Phi` is étale at `(0, 0)`, so `u(s), psi(s)` are algebraic power series in the Henselization `O_W^h` and the local product + fiber-cone comparison holds without passing to completions `O^`. *Falsifier*: `psi_1(s)` transcendental over `Q(i)(s)` or `Phi` ramified at `(0, 0)`. *Cheapest test*: eliminate `u, t_2..t_9` from `Phi(u, t) = z_W(s)` along a 1D line `s = (x, 0, ..., 0)` to exhibit a nonzero polynomial relation `P(x, psi_1(x)) = 0`.
  2. **Universal six-motion polynomial chart for all nullity-8 sources at both `N-` and `N+` (`hypothesis`, partially probed):** The stabilizer `stab_{g_2}(z_0(N-))` has dimension 8 and derived series `8, 8, 8, 8` (`sl_3`, `computed`), and `X_1..X_6` already give `tangent_rank = 6`, `det_weight(N+) = +4096` at `N+` (`computed`). Because `D = chi_8` commutes with `g_2` and every nullity-8 closure (`W8`, `E8bar`, `Iso`, `X+`, `X-`) is `G_2`-invariant, the same six motions `X_1..X_6` provide a polynomial local-product chart between header and weight slices for all 10 `(source, N+-)` incidences. *Falsifier*: `det_header = 0` for some incidence or a `G_2`-closure generator whose Lie derivative along some `X_a` falls outside that closure ideal. *Cheapest test*: compute `det_header` at `N+` and reduce `(M_a z') . grad f` modulo each closure ideal for `Ehat`, `Xp`, `Xm`.
