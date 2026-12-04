I'll review the pull request read-only against the eight claims and the four-item acceptance checklist, starting with the workspace and repository guides and the branch diff.

The guides are loaded. Next I read the branch diff and the record files, then rerun the program's own checks if the Python stack is present.

The record's claim is narrower than part L'. I am checking the motions, the slice frames, and the Lean hypotheses against the code that produces them.

The Lie-derivative and Jacobian checks depend on coordinate conventions in the slice producers. I am rerunning the record and checking the Lean hypotheses against that code.

`proved` is justified for ledger row A5-751 as its claim cell is worded. The weakest clause is the Jacobian determinant `-2`: it is the ordered 15×15 determinant of `[X_a z_0 | header directions]`, and the `-2` named in predictions.md is a different matrix, the 6×6 split minor, which the same run also finds equal to `-2`.

No step of part L' is false as stated. The weakest step is L'4–L'5, where the machine-checked congruence of 10-Pfaffian classes is asked to supply `[h_j ∘ psi] = [H_j]` and then the fiber cone in every degree.

`--check` printed `record reproduced ; failed []`. `--self-test` printed `PASS`, and the same command under `-O` printed `PASS`. Ruff 0.17.4 printed `All checks passed!`. mypy was not rerun. The Mathlib search in the README was not rerun.

## Claims

**Q1. Computed.** `torus_generators` sets `d7 = _derivation_matrix(6)` (`weight_slice_fiber_relations.py:180`), so D_k counted from 1 matches the prediction. `original` is `phase * M * phase.inv()` (`iso_nm_polynomial_chart.py:92-94`). The order test builds `X`, `X^2`, and `X^3` (`:136-137`) and returns the first vanishing index. Orders 2, 2, 3, 3, 3, 3 in `result.json` mean `X_1^2 = X_2^2 = 0` with `X_a ≠ 0`, and `X_a^3 = 0` with `X_a^2 ≠ 0` for `a = 3..6`. The rerun reproduced those orders.

**Q2. Computed.** `U` is a symbol. `E(u) E(-u) - I`, `E(u)^T E(u) - I`, and `C(E e_k) - E C_k E^T` are expanded and tested with `is_zero_matrix` (`:145-149`). For skew `X`, `E(u)^T = E(-u)`, so the transpose check is the other-sided inverse `E(-u) E(u) = I`, which is a second identity beside `E(u) E(-u) = I`. The rerun kept `group_failures`, `inverse_holds`, and `orthogonal` at the recorded zeros. The identity is on the 15 basis matrices; linearity of `C` extends it to every `z`.

**Q3. Computed, coordinate match proved by the source.** The closure ideal is in split coordinates `z_1..z_15` (`strata_regularity.py:128`, `rederive_strata_equations.py:75`). The Lie derivative uses `split_matrix`, the unconjugated derivation (`iso_nm_polynomial_chart.py:179-188`), on those exponent vectors (`:163-165`). K7 on that same operator moves 4 of 4 generators under scaling and 3 of 4 under the boost (`result.json`, reproduced). The 24 zeros are six motions times four generators.

**Q4–Q6. Computed.** Header directions are the phase columns of the header producer’s slice columns (`:116-118`), which is `z_H(t) = phase(z'_0 + Σ t_i e_{c_i})` in `theorem.md:15-16`. Weight normals come from `build_slice("N-")` in original coordinates (`weight_slice_fiber_relations.py:255-277`). Both 15×15 determinants are stacked in that one coordinate system (`iso_nm_polynomial_chart.py:202-206`). The rerun reproduced `basepoint_differ = 0`, `det_header = -2`, `det_weight = -4096`, fixed rows `[9..14]` (coordinates 10..15), `minor_split = -2`, and `minor_original = -2*I`.

**Q7. Partly computed.** The cited file hashes to `4396a2c808dc64c3594290d9000625574f3c3a981a3f4824c0c01d381cc54481`, the digest in `theorem.md:139`. `pfaffianFourClass_mul_fromBlocks_mul_congr` (`PfaffianSchurClasses.lean:260-275`) assumes `hBs`, `hBd`, `hB` (`IsUnit B.det`), `hDs`, `hDd`, `hSm`, `hP`, and `hl` (`l.length = n + 4`). The README table (`README.md:52-57`) lists each of these. `P' = FH^{-1} g^T FH` is the side that sends `T = FH^T C(z_H) FH` to `FH^T C(z_W) FH` when `C(gz) = g C g^T`, which is the side Q2 checks. The A5-743 record holds `pf_BH_0 = "-2+(0)*i"`, `S_FH_0_zero`, `FH_constant`, `det_FH_nonzero`, and `FH_pivot_invertible`; the last of those is `det B(0) ≠ 0` (`iso_nm_induced_map.py:221`). The program re-reads those flags (`iso_nm_polynomial_chart.py:413-424`). It does not read `n = 6` (`iso_nm_induced_map.py:55`) or a list of length 10, and it does not form `P'`.

**Q8, deductions. Proved as paper, with one evidence sentence overstating the check.** L'1–L'2 match Q1–Q5. L'3: a unit Jacobian gives a unique formal inverse of `Φ`, and `z_W(0) = Φ(0,0)` gives `u(s)`, `psi(s)` with `psi(0) = 0`. Generator invariance `f(E(u) z) = f(z)` follows from the Lie derivative being the zero polynomial, so the pullbacks of the four ambient generators agree. That is equality of the restricted ideals. A5-744 identifies the weight side with `J0`; the header side has no such certificate. The series control checks `f(z_H(psi(s))) ∈ J0` through degree 3 only (`:319-348`, `:386`). L'4: the Lean theorem equates the classes of the 10-Pfaffians of `P'^T T P'` and of `P''^T T P''`. The sentence that this gives `[h_j ∘ psi] = [H_j]` still uses U1 and the relation of `pf4(N_H, q_j)` to those Pfaffians, which is the paper argument of L4. L'5: a local isomorphism carrying one ideal onto another identifies the fiber cones in every degree, and the first paragraph of L6 applies to the completion with flatness. The composite sends `[h_j]` to `[h_j ∘ psi]`, and L'4 is what names that class `[H_j]`. The record already keeps A5-743 at `survives` (ledger line 718, unchanged; the diff only adds A5-751 at line 725).

## Predictions tested in a weaker form

predictions.md has one commit, `6c52c440b`, and the program commit is later. Q1, Q2, Q3, Q4, Q5 (nonzero), Q6 (candidate b equals `-2`, all four values stored), K1, K4, and the series residual, the linear determinant of `psi`, and the degree-3 pullback are tested as written.

- **Q7** (`predictions.md:51-55`). Alternating of `C_k` is recomputed (`:417`), not compared with the A5-743 record. `hP` is `E_a(0) = I` (`:422-424`). For `E(u) = I + u X + u^2 X^2 / 2` that identity holds for every `X`. The content that can fail is the series constant residual, which is a separate verdict. `hl` and `n = 6` are not read.
- **K2, K3, K7.** The verdict accepts any positive failure count (`:504-508`). The README’s counts 8, 12, 14, and 3 are locked by the byte compare, not by the predicate. K5 is recorded and is not a verdict, as predicted.

The 33 self-test mutants (`:521-554`) each change a field the verdict reads. The passing self-test is that check. K5 is outside the 33. A stage with nilpotency order 0 omits the polynomial keys, and Q2 then fails because those keys are not `True`.

## Acceptance checklist

1. **Partly met.** The chart Jacobian is the 15×15 determinant `-2`, a unit, and the Newton solve through degree 3 has residual 0 on all 15 coordinates (reproduced). The inverse in the completed local ring is the formal inverse-function theorem, which this record does not prove. Smallest closing check: an inductive certificate that this Newton step kills the residual in every degree, or a formal-inverse lemma over `Q(i)[[u, t]]` applied to this Jacobian.
2. **Open.** The four generators of the ideal of `Y` have zero Lie derivative. The graph ideal of the slice correspondence, the kernel-coordinate ideals, and the Pfaffian ideals are not transported; the README says the record computes nothing new about `FH` or those ideals (`README.md:59-60`). Smallest closing check: the finite pullback, in `u`, of those generators on the retained frames, with the 10-Pfaffian generators included.
3. **Open.** No degree of the fiber cone is compared with the retained 17-generator matrix. A5-743 stays `survives`. Smallest closing check: cofactors for `[h_j ∘ psi] - [H_j] ∈ m I` and the ideal equality `psi^* I_H = I_W`, which fix every degree together.
4. **Open.** This change adds no Lean module, and `incidences.tsv` is not in the diff. The cited theorem file’s hash matches. Smallest closing check: a warning-free build of a module whose `print-axioms` report is clean, cited from the identification cell.

## Conjectures

1. **Hypothesis.** `det(D psi(0)) = 2048`, the ratio `(-4096)/(-2)`. The linear-algebra identity `det[A | N] / det[A | B] = det(L)` gives this for the projection in README deduction 1, and the series stores only that the determinant is nonzero. Falsifier: the 9×9 determinant of the `t`-block of `J^{-1} N`, or `linear.det()` inside `series_solve`, differs from 2048. Cheapest test: print that determinant from the Jacobian already built in `chart_data`.
2. **Hypothesis.** The three nonzero boost derivatives lie in the Iso ideal, so the ideal is boost-invariant while three generators are not. K7 shows the derivatives are nonzero; `strata_regularity.py:8` already claims the boost carries each closure ideal into itself. Falsifier: one of those three polynomials lies outside `(μ', η(u',u'), η(v',v'), η(u',v'))`. Cheapest test: ideal membership of the three Lie derivatives.
3. **Hypothesis, hand count.** The ratio of the two Q6 minors is the product of `i^{popcount(k)}` on coordinates 10..15, which multiplies to `i`, and `-2i / i = -2`. Falsifier: that product is not `i`. Cheapest test: multiply the six diagonal phase entries.

## Defects

1. `theorem.md:139-141` says the record checks each hypothesis of the Lean theorem on the retained frame. `hl` and the block size `n = 6` are not read (`iso_nm_polynomial_chart.py:407-425`, against `PfaffianSchurClasses.lean:264-266` and `iso_nm_induced_map.py:55`). `P'` is not formed. Fix the sentence so it names the re-read flags, the recomputed alternating check, and the unchecked length and block size.
2. `inputs` hashes eight paths (`iso_nm_polynomial_chart.py:49-58`). The derivation signs come from `cd_core.left_mult_matrix_exact` (`verify_regularity_independent.py:56-79`), the closure coefficients from `cd_core.cd_sign` (`rederive_strata_equations.py:72`), and `C(z)` from `cd_sign` in `holomorphic_kernel_lemma.py:260-267`. The weight-slice producer hashes `cd_core.py` and `holomorphic_kernel_lemma.py` (`weight_slice_fiber_relations.py:71-75`). This record’s hash list does not. `parallel.py`, `holomorphic_gauss_fibers.py`, and `composed_limit_sections.py` are imported on the same path and are also unhashed; the sign table and `C(z)` are the value-bearing pair.

## Observations

- `S` and `J0_LINEAR` (`iso_nm_polynomial_chart.py:71-72`) are unread. The degree-3 reduction inlines the same indices (`:332-346`). Ruff passed; F841 does not cover module-level names.
- README line 10 says every prediction held as written. Q7, K2, K3, and K7 are the exceptions above. The equalities those items predict did hold on the rerun.
- The Q5 predicate accepts any nonzero determinant string (`:479`). The values `-2` and `-4096` are pinned by the byte compare that the rerun reproduced.
- `group_identity_at_origin` cannot fail while `exponential` is the truncated series (`:97-99`, `:422-424`). The self-test mutates the stored boolean.
- The on-demand gates in `ci/gates.json` are the house place for this check. `pr.yml` lints and typechecks the file; mypy was not rerun here.

The six nilpotency orders, the polynomial group identities, the 24 Lie derivatives, the common basepoint, and both Jacobians are exact `Q(i)` checks, and this session reproduced `result.json`. That is the claim cell of A5-751. The identification of the special-fiber map with the retained 17-generator matrix remains the paper composite L'3–L'5, and row A5-743 stays `survives`.
