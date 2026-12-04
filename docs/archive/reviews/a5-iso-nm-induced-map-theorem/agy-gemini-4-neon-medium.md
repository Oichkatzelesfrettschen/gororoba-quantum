### Red-team review: PR 1154 (`a5: Iso -> N- induced-map theorem and germ equality`)

**Scope and tree state.** Read-only review of branch `a5-iso-nm-induced-map-theorem` at commit `43e07df1dbec083890809bc7f1096c27adc39588` (15 files changed, +1837/-4). No Python or Singular computation ran on this host; every computed check is marked `not rerun` and judged from producer source and retained records. Every claim in the brief matches the tree at `43e07df1d` (none `changed`; commits `515721c91` and `43e07df1d` already landed the U2 residue-field typing, analytic-vs-algebraic Rees restriction, part P irreducibility/reducedness steps, L4/L6 flatness notes, and K3 self-test mutants).

**Overall verdict.** No fatal defect breaks A5-743 or A5-744. The algebra of part E is verified by hand (`proved`); the paper proofs of parts P, U, L, and the A5-733 independence bound are mathematically sound (`proved`, with one minor local-vs-global cover imprecision in L1); and the remaining defects are minor verdict-guard and provenance-binding gaps.

---

### Findings (ranked by consequence)

1. **[SLOPPY | proved] `verdicts()` accepts malformed control and rank values (`bool`, negative ints, and for M6 `None`/strings).**
   - Locations: `docs/evidence/a5-exceptional-fibers/working/runs/iso-nm-germ-equality/iso_nm_germ_equality.py:385-394`, `docs/evidence/a5-exceptional-fibers/working/runs/iso-nm-induced-map/iso_nm_induced_map.py:566-567`.
   - Mechanism: In both producers, `not isinstance(value, int) or value == 0` accepts `True` (`bool` subclasses `int` in Python) and negative integers. Worse, `iso_nm_germ_equality.py:391` checks `value.get("differ", 0) == 0 or value.get("nonzero_normal_forms", 0) == 0` with no type or sign guard, so `{"differ": None, "nonzero_normal_forms": "x"}` or negative ints pass `verdicts()`. Likewise `0 <= jr["z0_minus"] < 4` (`iso_nm_germ_equality.py:385`) accepts `True`/`False`.
   - Impact: Does not affect the retained `result.json` files (all values are positive ints, `not rerun`), but weakens `--self-test`'s verdict contract.
   - Remedy: Guard integer fields with `isinstance(v, bool) or not isinstance(v, int) or v <= 0` (and `0 <= v < 4` for `z0_minus`).

2. **[SLOPPY | proved] Basepoint and slice-column cross-binding is implicit in `iso_nm_induced_map.py`, and two read JSON inputs are unhashed in `SOURCES`.**
   - Locations: `docs/evidence/a5-exceptional-fibers/working/runs/iso-nm-induced-map/iso_nm_induced_map.py:44-54`, `docs/evidence/a5-exceptional-fibers/working/runs/iso-nm-induced-map/iso_nm_induced_map.py:406-448`, `docs/evidence/a5-exceptional-fibers/working/runs/iso-nm-induced-map/iso_nm_induced_map.py:467-479`, `docs/evidence/a5-exceptional-fibers/working/runs/iso-nm-germ-equality/iso_nm_germ_equality.py:43-51`.
   - Mechanism: `header_binding()` loads `task.boundary_point` from `nullity16_basepoints.CENSUS_RESULT` (`incidence-census-result.json`), while `transversality()` (`w8r.slice_binding`) loads `z0` from `weight_slice_fiber_relations.BASEPOINTS_RESULT` (`nullity16-basepoints-result.json`). Neither producer asserts that the two basepoints agree (or that `const` at line 426 equals `C(0)` of `map-im-qi.sing`), nor hashes those two JSON files in `SOURCES`. `transversality()` also reads `tangent` and `joint` from `kernel-equivariance-result.json` without checking that its slice columns equal `header_binding.slice_columns` (`[0..8]`).
   - Impact: A6a (`FH` equality) and A1 (`B_H(0)` invertible, `X_H(0) = D_H(0) = 0`) constrain the basepoint in practice, so the defect is a provenance-binding looseness rather than a broken identity.
   - Remedy: Assert `task.boundary_point == ws.build_slice("N-").boundary_point` in `header_binding()`, verify A5-415 slice columns if present, and include both JSON files in `SOURCES`.

3. **[SLOPPY | proved] Global vs local $\mathbb{C}^*$ equivariance in `theorem.md` (L1).**
   - Locations: `docs/evidence/a5-exceptional-fibers/working/runs/iso-nm-induced-map/theorem.md:11`, `docs/evidence/a5-exceptional-fibers/working/runs/iso-nm-induced-map/theorem.md:83-84`.
   - Mechanism: `theorem.md:11` states $C(g z) = \rho(g)^{-T} C(z) \rho(g)^{-1}$ on $G = G_2(\mathbb{C}) \times \mathbb{C}^*$, and `L1` states "Exponentiating gives the group statement." Because scaling satisfies $R = -\frac{1}{2} I$, $\rho(\lambda) = \lambda^{-1/2} I$ is double-valued on $\mathbb{C}^*$; it is single-valued only on a neighborhood of $1 \in \mathbb{C}^*$ (or on the double cover).
   - Impact: Does not break L3 or L4, which only apply $\exp(\xi)$ near $\xi = 0$ with $R(0) = I$.
   - Remedy: State that $\rho$ acts on a neighborhood of $1$ in $G$ (or on the double cover of $\mathbb{C}^*$).

4. **[MINOR | proved] Minor verdict and self-test coverage omissions.**
   - Locations: `docs/evidence/a5-exceptional-fibers/working/runs/iso-nm-induced-map/iso_nm_induced_map.py:568-588`, `docs/evidence/a5-exceptional-fibers/working/runs/iso-nm-induced-map/iso_nm_induced_map.py:597-622`, `docs/evidence/a5-exceptional-fibers/working/runs/iso-nm-germ-equality/iso_nm_germ_equality.py:189-217`, `docs/evidence/a5-exceptional-fibers/working/runs/iso-nm-germ-equality/iso_nm_germ_equality.py:404-425`.
   - Mechanism: (a) `equivariance.flipped_failures` (`result.json:19`, `README.md:30`) is never checked in `verdicts()` (`iso_nm_induced_map.py:585-587`). (b) `span.nonconstant` (`iso_nm_induced_map.py:569`) and `inclusion.raw_generators` (`iso_nm_germ_equality.py:375`) are checked in `verdicts()` but have no mutants in `self_test()`. (c) `unit_checks()` (`iso_nm_germ_equality.py:189-217`) does not assert `v`-freeness of `CW`/`CJ`; this is mathematically harmless because `raw`, `W = 1`, and `JG` are `v`-free (evaluating at `v = 0` preserves the identity) and `docs/evidence/a5-exceptional-fibers/working/runs/iso-lift-column-certificate/unit.txt:1-27` contains no `v`.

---

### Claim-by-claim disposition (Claims 1–8)

1. **A5-744 part E (ideal equality in $\mathbb{Q}(i)[s_1,\dots,s_9]$ with witness 1): SOUND (`proved` by hand; producer `not rerun`).**
   - Direct algebraic expansion of `docs/evidence/a5-exceptional-fibers/working/runs/iso-induced-slice-map/map-im-qi.sing:226` against `docs/evidence/a5-exceptional-fibers/working/runs/iso-lift-column-certificate/unit.txt:1-27` and `docs/evidence/a5-exceptional-fibers/working/runs/iso-nm-germ-equality/README.md:52-57` confirms all 4 `CW` and all 4 `CJ` identities with `W = 1` and polynomial cofactors in $\mathbb{Q}(i)[s_2]$. No denominators, no radical-only relaxation.

2. **A5-744 part R (pullback binding): SOUND (`not rerun`, verified by source).**
   - `docs/evidence/a5-exceptional-fibers/working/runs/iso-nm-germ-equality/iso_nm_germ_equality.py:90-138` pulls back along `z' = phase^-1 z(s)` using `weight_slice_fiber_relations.build_slice("N-")` (`z_orig = phase * z_split`, verified at `docs/evidence/a5-kernel-attachments/weight_slice_fiber_relations.py:150-156`) and `independent.ETA`, comparing against `docs/evidence/a5-exceptional-fibers/working/runs/iso-induced-slice-map/map-im-qi.sing:226` (R2), `w8r.slice_binding` (R1), and `strata_regularity.closure_ideals()["Iso"]` in $z'$ (R3, lines 282–298). No self-comparison occurs.

3. **A5-744 part P (primality of $I = (\mu', \eta(u',u'), \eta(v',v'), \eta(u',v'))$ and $V(I) = Y$): SOUND (`proved`).**
   - `docs/evidence/a5-exceptional-fibers/working/runs/iso-nm-germ-equality/README.md:12-41`: fibering over the 6-dim null cone gives rank-5 quadric fibers (dim 5, irreducible), $\{u'=0\}$ has dim 6, so $\dim V(I) = 11 = 15 - 4$ (complete intersection, hence Cohen-Macaulay / $(S_1)$). $SO(7, \mathbb{C})$ is connected and transitive on nonzero null vectors (the stabilizer in $O(7,\mathbb{C})$ contains a reflection in $(u')^\perp / \mathbb{C} u'$), so $V(I) \cap \{u' \ne 0\}$ is irreducible; Krull's height theorem ($\dim \ge 11$) excludes components in $\{u'=0\}$. At `REPS["Iso"] = (e'_1+e'_3, 0, e'_2+e'_5)` (`docs/evidence/a5-strata-regularity/strata_regularity.py:114`), the four differentials have disjoint coordinate supports, so Jacobian rank is 4 by inspection (`proved`), giving $(R_0)$. $(R_0)+(S_1)$ gives reducedness, hence primality. $H$-invariance + $\dim(\text{Iso orbit}) = 11$ (A5-366, `proved`) gives $Y = V(I)$.

4. **A5-744 controls M1–M6: SOUND (`proved` for M1, M2, M5, M6; `not rerun` for M3, M4).**
   - M1 (`s8^2` in place of `s8`, same radical as $J_0$) leaves 3 nonzero normal forms (`g_2, g_3, g_4`), M2 (W8 germ) leaves 2 (`g_2, g_3`), M5 (negated `CW 1 2`) gives 1 residual, M6 (`s8 -> s8 + 1`) gives 3 differing and 3 nonzero normal forms—all verified by hand against `result.json` (`_reduce_part` computes true normal forms because leading terms are pairwise coprime). M3, M4 are non-vacuous by source (`not rerun`). See Finding 1 for `verdicts()` type guards.

5. **A5-743 parts U, L, I, G (`theorem.md`): SOUND (`proved` for U, L; `not rerun` for I).**
   - U1–U3 (`docs/evidence/a5-exceptional-fibers/working/runs/iso-nm-induced-map/theorem.md:58-79`): $T = E^T (B \oplus S) E$ holds with skew $B$ ($E^T$ has $-X^T B^{-1}$); Pfaffian Cauchy-Binet gives U2 mod $\mathfrak{m} I_S$ and residue-field action gives U3.
   - L1–L6 (`docs/evidence/a5-exceptional-fibers/working/runs/iso-nm-induced-map/theorem.md:81-116`): L3 uses $G$-invariance of the reduced ideal $I(Y)$ so $\psi^*$ carries the scheme-theoretic ideal $I(Y)|_{S_H}$ onto $I(Y)|_{S_W}$. In L4, $P(0) = I$ and block upper-triangular $E_H(0)$ give $\det(E_H(0)[B\cup q, B\cup q_j]) = \delta_{q, q_j}$ even without $X_H(0) = 0$, so $[h_j \circ \psi] = [H_j]$; Nakayama + faithful flatness of $\mathcal{O}_H \to \mathcal{O}_H^{\mathrm{an}}$ proves $h_j$ generate $I_H$. L6's flatness of $\mathcal{O} \to \mathcal{O}^{\mathrm{an}}$ via faithful flatness of $\mathcal{O}^{\mathrm{an}} \to \widehat{\mathcal{O}}$ and base change $\mathbb{Q}(i) \to \mathbb{C}$ (flat localization of flat base change) hold. `c = Pf(B_H)(0)/Pf(B)(0)^3 = -2/32^3 = -1/16384` matches (`proved`). See Finding 3 on L1's $\mathbb{C}^*$ double cover. `README.md` makes no claim stronger than `theorem.md`.

6. **Independence (A5-733): SOUND (`proved` for the bound; `not rerun` for ranks).**
   - `docs/evidence/a5-exceptional-fibers/working/runs/iso-nm-induced-map/theorem.md:121-125` and `docs/evidence/a5-exceptional-fibers/working/runs/iso-lift-column-certificate/independence.py:55-136`: clearing a local unit $w = 1 + (w-1)$ drops $(w-1)\sum c_k \operatorname{PF}_{\mathrm{sel}_k}$ into $\mathfrak{m} I_{\mathrm{poly}}$, lifting any local relation to $\mathbb{Q}(i)[s]$ mod $J_0 + \mathfrak{m} I_{\mathrm{poly}}$. Projecting to $B_K = \mathbb{Q}(i)[s_1,s_2,s_3,s_5,s_6,s_9]/(s_2^K)$ maps $J_0 + \mathfrak{m} I_{\mathrm{poly}}$ into the homogeneous weight-$d$ span `rows` (including $s_2^r \operatorname{PF}_q$ for $1 \le r < K$ and $\text{mono}\cdot Q$). No local relation can escape; rank 17 at $K = 3$ (`not rerun`) bounds the local rank below by 17.

7. **A1–A8 and K1–K6 (`iso_nm_induced_map.py`): SOUND (`not rerun`, verified by source, modulo Findings 1, 2, 4).**
   - Each of A1, A1x, A2, A3, A4, A5, A6a–c, A7, A8 and K1–K6 implements the exact check named in `predictions.md` and `README.md`, with K5's deviation accurately documented (`README.md:48-56`) and K6's vacuity guarded by `X_F_0_zero is True` (`iso_nm_induced_map.py:562`).

8. **Bookkeeping: SOUND (`proved` by diff inspection).**
   - `docs/evidence/a5-exceptional-fibers/ledger.tsv`: A5-743 is `survives` (honestly citing open checked Lean proofs of U and L); A5-744 is `proved` (every cited theorem dependency—A5-366, A5-731—is `proved`; A5-421 is cited only for the affine slice definition `build_slice("N-")`). `docs/evidence/a5-exceptional-fibers/incidences.tsv:29` keeps `Iso -> N-` identification `partial`. `ci/gates.json:6759-6793` defines all four `--check` and `--self-test` (normal + `-O`) gates accurately, and `ci/pr_checks.sh:108` / `ci/pr_checks.sh:164` lints and type-checks both scripts (`not rerun`).

---

### Steelman and closing

The strongest defensible reading of PR 1154 is already the one it claims: A5-744 proves scheme-theoretic germ equality $(g_1,\dots,g_4) = J_0$ on the weight slice, and A5-743 provides a clean paper proof of the slice-change induced map together with an exact acceptance harness over $\mathbb{Q}(i)$ while keeping the `Iso -> N-` identification cell `partial` until U and L are machine-checked. Tightening `verdicts()` type guards (Finding 1), adding the explicit basepoint/JSON-hash binding in `iso_nm_induced_map.py` (Finding 2), and qualifying the local/double-cover $\mathbb{C}^*$ action in `theorem.md:11,83` (Finding 3) will close every remaining edge without altering any mathematical conclusion.
