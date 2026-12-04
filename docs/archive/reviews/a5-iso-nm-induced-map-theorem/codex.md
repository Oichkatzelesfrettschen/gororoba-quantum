# Review verdict

A5-744 merits `proved` only because A5-366 already supplies the prime, normal complete-intersection closure. Part P’s shorter replacement proof has an irreducibility gap. A5-743 correctly remains `survives`: the retained matrix is the inverse transpose in the stated header-to-weight direction, but U and L still require formal repair and checking.

## Ranked defects

1. **High — [proved defect] The theorem overclaims an algebraic Rees-algebra isomorphism.** `docs/evidence/a5-exceptional-fibers/working/runs/iso-nm-induced-map/theorem.md:43` claims isomorphisms of the algebraic Rees algebras and fiber cones. L5 proves analytic Rees and fiber-cone isomorphisms; L6 descends only the fiber cone (`docs/evidence/a5-exceptional-fibers/working/runs/iso-nm-induced-map/theorem.md:82`). An analytic germ map need not descend to an algebraic Rees-algebra map. Narrow item 2 to the analytic Rees algebras and algebraic fiber cones, or prove that `psi` is algebraic.

2. **High — [proved defect] U2 is not well-typed over its stated universal base.** U2 uses `Pf(B)(0)`, `E(0)` and residue-field coefficients as elements of an arbitrary commutative local ring (`docs/evidence/a5-exceptional-fibers/working/runs/iso-nm-induced-map/theorem.md:58`, `docs/evidence/a5-exceptional-fibers/working/runs/iso-nm-induced-map/theorem.md:63`). A general local ring has a residue map but lacks an evaluation-at-origin map or a residue-field section. This is the first proof step a referee should reject. State the identity directly in `I_S / m I_S` with coefficients in `κ = R/m`.

3. **Medium — [proved defect] Part P’s direct irreducibility argument omits a required theorem.** Irreducible base and irreducible fibers alone do not imply an irreducible total space (`docs/evidence/a5-exceptional-fibers/working/runs/iso-nm-germ-equality/README.md:21`). Supply flatness plus geometrically integral generic fiber, or describe the open family as an associated irreducible quadric bundle. The later reducedness step is valid once irreducibility holds: complete intersection gives `S1`, and the smooth Iso point gives `R0` at the unique minimal prime. The weakest step of P is therefore irreducibility, not reducedness.

4. **Medium — [proved defect] The theorem reverses the germ map in item 1.** `psi : S_W -> S_H` cannot carry “the Iso germ of the header slice onto `V(J0)`” (`docs/evidence/a5-exceptional-fibers/working/runs/iso-nm-induced-map/theorem.md:41`). It maps `V(J0) ⊂ S_W` onto the header germ; its pullback carries the header ideal to `J0`.

5. **Low — [proved defect] K3’s latent vacuity branch tests the wrong scalar.** The prediction declares K3 vacuous when `Pf(B)(0)=1`, but the producer emits `"vacuous"` only when `pf_b==0`, after already requiring its inverse (`docs/evidence/a5-exceptional-fibers/working/runs/iso-nm-induced-map/iso_nm_induced_map.py:348`, `docs/evidence/a5-exceptional-fibers/working/runs/iso-nm-induced-map/iso_nm_induced_map.py:354`). The retained instance has `Pf(B)(0)=32`, so this defect does not affect A5-743.

## Claims 1–8

1. **[proved from source; computed record not rerun] A5-744 E holds scheme-theoretically.** The four formulas at `docs/evidence/a5-exceptional-fibers/working/runs/iso-nm-germ-equality/README.md:43` follow directly from the four polynomials at `map-im-qi.sing:226`. They use polynomial cofactors and witness `1`; neither localization denominators nor radicals enter. `unit_checks()` verifies both polynomial inclusions (`docs/evidence/a5-exceptional-fibers/working/runs/iso-nm-germ-equality/iso_nm_germ_equality.py:189`).

2. **[computed, not rerun] A5-744 R binds distinct sources.** The producer obtains the slice from `build_slice("N-")`, applies the inverse phase, constructs the four forms from the independent `ETA`, parses line 226 separately, and compares against `closure_ideals()["Iso"]` (`docs/evidence/a5-exceptional-fibers/working/runs/iso-nm-germ-equality/iso_nm_germ_equality.py:90`, `docs/evidence/a5-exceptional-fibers/working/runs/iso-nm-germ-equality/iso_nm_germ_equality.py:103`, `docs/evidence/a5-exceptional-fibers/working/runs/iso-nm-germ-equality/iso_nm_germ_equality.py:110`, `docs/evidence/a5-exceptional-fibers/working/runs/iso-nm-germ-equality/iso_nm_germ_equality.py:282`). This is not a file-self-comparison.

3. **[proved through A5-366; computed rank not rerun] A5-744 may retain `proved`.** A5-366 already records Iso as a normal complete intersection with dimension 11 and the required orbit closure. Part P’s alternative proof needs the repair above. P1 verifies membership before taking Jacobian ranks (`docs/evidence/a5-exceptional-fibers/working/runs/iso-nm-germ-equality/iso_nm_germ_equality.py:253`); the retained result reports ranks 4 and 3.

4. **[computed, not rerun] M1–M6 test their stated mutations.** M1 uses `(s4,s7,s8²,q)`, whose radical is `J0`; M2 changes to the W8 germ; M3 reads the N+ script; M4 omits the phase; M5 mutates a cofactor; M6 shifts by zero-based normal index 7, namely `n_8` (`docs/evidence/a5-exceptional-fibers/working/runs/iso-nm-germ-equality/iso_nm_germ_equality.py:331`). Each control can fail and the retained counts are nonzero.

5. **[paper proof with defects; instance computed, not rerun] The algebraic fiber-cone map is `Lm=G^-T` after repairing U2 and narrowing the Rees claim.** A5-731 gives `[H_j]=Σ_k Lm[k,j][PF_k]`; A5-733 gives uniqueness; U2 supplies `c SC^T M`; L3–L6 identify the header-to-weight pullback. The retained equality of all 289 entries is not an independent map computation (`docs/evidence/a5-exceptional-fibers/working/runs/iso-nm-induced-map/README.md:58`). Reducedness and a particular slice choice are not used by U or L beyond G0 and transversality.

6. **[proved implication; ranks computed, not rerun] A5-733’s truncation argument is sound.** A local constant relation clears to `w f ∈ J0+mI` with `w(0)=1`; then `(w-1)f∈mI`, hence `f∈J0+mI` already in the polynomial ring (`docs/evidence/a5-exceptional-fibers/working/runs/iso-nm-induced-map/theorem.md:99`). Every quotient by `s2^K` preserves such a relation. A local relation therefore cannot hide from the `K=3` quotient; quotienting can add relations, not erase them.

7. **[computed, not rerun] A1–A8 and K1–K6 match their rows.** The producer implements frames, polynomial Schur identities, the closed formula, retained independence, header binding, transversality and Lie-algebra equivariance in separate routines (`docs/evidence/a5-exceptional-fibers/working/runs/iso-nm-induced-map/iso_nm_induced_map.py:205`, `docs/evidence/a5-exceptional-fibers/working/runs/iso-nm-induced-map/iso_nm_induced_map.py:239`, `docs/evidence/a5-exceptional-fibers/working/runs/iso-nm-induced-map/iso_nm_induced_map.py:335`, `docs/evidence/a5-exceptional-fibers/working/runs/iso-nm-induced-map/iso_nm_induced_map.py:406`). K5 selects a visible minor row; K6 is genuinely vacuous because `X(0)=0`.

8. **[proved bookkeeping]** A5-743 remains `survives`; A5-744 is `proved`; the incidence identification cell remains `partial` at `incidences.tsv:29`. Four gates invoke the two `--check` and two dual-mode `--self-test` paths (`ci/gates.json:6759`). Both producers enter Ruff and mypy lists (`ci/pr_checks.sh:108`, `ci/pr_checks.sh:164`).

## Exact Lean targets

- **[proved specification] U2:** For a local commutative ring `(R,m)` with residue field `κ`, a skew block matrix `T=Eᵀ(B⊕S)E`, `Pf(B)` a unit, and every entry of `S` in `m`, define `I_S` from the principal four-Pfaffians of `S`. For every matrix `P` and ordered ten-subset `K`, prove in `I_S/mI_S`
  \[
  [\operatorname{Pf}((P^TTP)_K)]
  =\sum_{|q|=4}
  \bigl(\overline{\operatorname{Pf}(B)}
  \det((\bar E\bar P)_{B\cup q,K})\bigr)
  [\operatorname{Pf}(S_q)].
  \]
  The formal proof must state the subset ordering/sign convention, Pfaffian minor-summation formula, and that the six- and eight-index `S` terms lie in `mI_S`.

- **[proved specification] L6:** For a flat local map `φ:(A,m,k)→(A',m',k)` with `m'=mA'` and the induced residue-field map an isomorphism, prove for every ideal `I` and every `n`
  \[
  I^n/mI^n \;\cong\; (IA')^n/m'(IA')^n,
  \]
  naturally in multiplication and in classes of elements. Assemble these maps into a graded `k`-algebra isomorphism `F_A(I)≅F_{A'}(IA')`. The application must separately instantiate this theorem for the algebraic-to-analytic local map and completion, and prove scalar base change `Q(i)→C` for the algebraic local fiber cone.

## Structural conjectures

- **[hypothesis] Universal closed formula:** every retained two-slice nullity-8-to-nullity-16 cell has degree-one map `c SCᵀM`. Falsifier: one exact retained lift differs in any entry. Cheapest test: replay the formula against the smallest existing X or W8 lift using its retained frames and span certificate.

- **[hypothesis] Zero-jet slice invariance:** a nonlinear transverse-slice perturbation with the same tangent slice and frame value induces the same map on `I/mI`; higher Taylor coefficients land in `mI`. Falsifier: two such slices give different degree-one matrices. Cheapest test: add one quadratic term to the retained Iso slice and compare the 17 classes modulo `J0+mI`.

## Commands and limits

- **[proved]** `git rev-parse HEAD` returned `f41ff51d201f4822ba609edc422de68cb2c6bcc8`.
- **[proved]** `git status --short` and `git diff --check origin/main...HEAD` produced empty output.
- **[proved]** Git history shows prediction commits `2e00e3fd7` and `9bf01fd33` before their producers.
- **[not rerun]** Python, Singular, Ruff, mypy, and all four replay gates were withheld by the brief. The retained computations therefore remain exact recorded results rather than current-machine reproductions.
- **[proved]** The review changed no file.

