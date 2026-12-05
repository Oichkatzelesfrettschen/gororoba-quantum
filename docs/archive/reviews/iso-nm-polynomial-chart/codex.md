**Verdict**
- **REQUEST CHANGES.**
- `[proved]` A5-751’s **narrow claim cell** is mathematically supported: the six matrices, polynomial identities, closure-generator derivatives, common basepoint, and determinants reproduce exactly.
- `[proved]` A5-751 does **not** prove the local-product or fiber-cone comparison. The row scopes that boundary correctly, A5-743 remains `survives`, and `incidences.tsv:29` still records the checked local-product proof as owed.
- `[proved]` The weakest clause in the A5-751 claim cell is “the four generators of the Iso closure ideal.” The run proves exact invariance of four imported polynomials; their status as the full closure ideal comes from the strata record rather than this computation.

**Defects — Must Fix**
1. **SERIOUS — The input manifest omits operative repository sources.** `[proved]`
   - `iso_nm_polynomial_chart.py:49` hashes nine files, but execution loads six additional local modules: `gororoba_quantum/cd_core.py`, `gororoba_quantum/parallel.py`, `composed_limit_sections.py`, `holomorphic_gauss_fibers.py`, `holomorphic_kernel_lemma.py`, and `nakayama_rees_fibers.py`.
   - `weight_slice_fiber_relations.py:185` uses `holomorphic_kernel_lemma.py` to generate every `C_k`; `nullity16_basepoints.py:215` uses `holomorphic_gauss_fibers.py`; `verify_regularity_independent.py:52` derives DERS from `cd_core.py`.
   - Command output: `LOADED_LOCAL_UNHASHED` listed all six files.
   - Add these authored dependencies to `SOURCES`, regenerate `result.json`, and add a self-test mutation for an input digest.

2. **SERIOUS — The verdict accepts wrong exact determinant values claimed by A5-751.** `[computed]`
   - `ledger.tsv:725` claims `det_header = -2` and `det_weight = -4096`; `result.json:46` records them.
   - `iso_nm_polynomial_chart.py:479` checks only that both determinants are nonzero. It never checks `minor_original = -2i`.
   - Mutation output:
     - `det_header_nonzero_wrong verdicts=[]`
     - `det_weight_nonzero_wrong verdicts=[]`
     - `minor_original_wrong verdicts=[]`
   - Check the exact four Q6 values in `verdicts()` and add nonzero-but-wrong mutants. The current byte comparison reproduces the values, but the calibrated verdict does not protect the ledger claims.

3. **SERIOUS — Q7 and L'4 overstate the checked binding to the Lean theorem and actual generators.** `[proved]`
   - The Lean theorem inspected at commit `fe7603326`, lines 260–271, requires `hBs`, `hBd`, `hB`, `hDs`, `hDd`, `hSm`, `hP`, and `hl`.
   - `frame_binding()` at `iso_nm_polynomial_chart.py:407` computes alternation and merely re-reads A5-743 booleans for the pivot, Schur value, and frame.
   - Its `group_identity_at_origin` field checks only the tautology `E_a(0)=I`; it does not check the formal solution’s `u(0)=0`, construct `P' = FH^-1 g^T FH`, or check `P'-I ∈ m`.
   - `hl` appears in `README.md:57` but has no result field or verdict check.
   - The Lean theorem equates classes of the corresponding 10-Pfaffians. `README.md:74` skips the explicit bridge to the retained generators:
     `h_j = Pf(B_H) Pf(T_H[B∪q_j])` and
     `H_j = Pf(B_W) Pf(T_W[B∪q_j])`,
     followed by equality of the two Pfaffian-unit residues and U1’s identification of the 10-Pfaffian and Schur ideals.
   - The side of `P'` is correct: `P' = FH^-1 g^T FH` gives `P'^T T P' = FH^T C(z_W) FH`.
   - Add the missing scalar/ideal bridge, bind the actual `q_j` and ten-entry lists, record `hl`, and attribute `u(0)=0` to the centered formal inverse rather than Q4 alone.

4. **MODERATE — L'3 is ill-typed under the document’s own ring definitions.** `[proved]`
   - `theorem.md:20` defines `O_H` and `O_W` as slice local rings **already modulo the ideal of Y**.
   - `theorem.md:132` then says `psi^` carries “the completed ideal of Y” inside those rings. That ideal has already become zero.
   - Introduce ambient slice rings `A_H`, `A_W` and restricted ideals `J_H`, `J_W`; prove `psi^J_H = J_W`; then descend to `O_H=A_H/J_H` and `O_W=A_W/J_W`.
   - The intended mechanism survives: the direct substitution probe found `0` failures among all 24 identities `f(E_a(u)z)-f(z)`, and the linear slice map has determinant `2048 = (-4096)/(-2)`.

5. **MODERATE — The pre-run K5 description contradicts the retained result.** `[proved]`
   - `predictions.md:63` says the W8 closure ideal has four generators.
   - `result.json:12` and `README.md:93` report three.
   - `verdicts()` omits K5, and a mutation to `k5_w8_generators=99` returns `verdicts=[]`.
   - Record this as a pre-run setup deviation. Replace the unconditional “Every prediction held as written” at `README.md:10` and `ledger.tsv:725` with the narrower Q1–Q7/series statement.

**Part L'**
- **L'1:** `[computed]` Sound. Nilpotency orders, skewness, inverse and orthogonal identities, kernel equivariance, and exact closure-generator invariance hold.
- **L'2:** `[computed]` Sound. The chart Jacobian is `-2`; the weight-normal determinant is `-4096`; the induced linear `psi` determinant is `2048`.
- **L'3:** `[proved]` The intended ambient-ring argument is sound, but the statement needs the `A/J` repair above. Formal inverse existence remains a paper theorem rather than a machine-checked application.
- **L'4:** `[proved]` This is the weakest substantive step. The congruence orientation is correct, but the written argument omits the explicit binding from the Lean theorem’s 10-Pfaffian classes to the retained `h_j`, `H_j`, frame, and Pfaffian ideals.
- **L'5:** `[proved]` Sound after L'3–L'4. A local-ring isomorphism carrying `I_H` onto `I_W` carries every power and therefore the fiber cone. Completion preserves the fiber cone by flat local base change with the same residue field.

**Prediction Coverage**
- `[computed]` Q1–Q4 pass exactly as written.
- `[computed]` Q5 tests precisely its predicted condition—both determinants are nonzero. The later exact values are stronger record claims and currently lack verdict calibration.
- `[computed]` Q6 computes all four candidates and exactly guards the predicted split minor `-2`; it does not guard the subsequently claimed original minor `-2i`.
- `[proved]` Q7 is tested in weaker form: three facts are trusted from A5-743 rather than independently compared, `hP` is reduced to `E_a(0)=I`, and `hl` is absent from the executable record.
- `[computed]` K1–K4, K6, K7 and the degree-three series control pass for their stated reasons. K5 passes for three generators, contrary to its pre-run count.
- `[computed]` All 33 listed mutants change fields read by their named verdict and are rejected. The suite does not cover every exact ledger claim or any input digest.

**Acceptance Checklist**
1. **Partly meets.** `[computed]` The unit Jacobian and degree-three inverse series provide an exact finite check, but the full formal inverse is only a paper application. Close it with a Lean formal inverse theorem application and the exact determinant-ratio argument.
2. **Partly meets.** `[computed]` Equivariance and closure-generator invariance hold, but the full graph ideal and actual FH/kernel-coordinate/Pfaffian ideals remain unbound. Close it with both ideal inclusions and explicit U1 identities on the retained frame and quadruples.
3. **Leaves open.** `[proved]` A5-743 supplies the retained degree-one matrix, but this change does not identify the actual 17 class images under `psi`, then propagate that map through every fiber-cone degree. Close the 17 degree-one identities first; apply graded functoriality afterward.
4. **Leaves open.** `[not rerun]` The change adds no L' Lean module or identification-cell citation. Build the module warning-free in gororoba-math, retain a clean `#print axioms` report, bump `ci/gororoba_math.pin`, and cite it in `incidences.tsv:29`.

**Conjectures**
- `[hypothesis]` The six motions form a nilpotent complement to the stabilizer modulo brackets, making the product chart a genuine unipotent local cell. Falsifier: some `[X_a,X_b]` has a component outside the six-motion span plus the stabilizer. Cheapest test: exact commutator reduction in the retained 14-dimensional DERS basis.
- `[hypothesis]` The formal slice map `psi` respects the torus-weight filtration and becomes triangular after ordering the nine slice coordinates by weight. Falsifier: a degree-three series monomial whose weight differs from its target coordinate. Cheapest test: annotate the retained 716 terms with the weight vectors from `build_slice`.
- `[hypothesis]` The formal inverse is rational, possibly polynomial after localization at the Jacobian determinant. Falsifier: elimination gives a generic fiber degree above one or an inverse coordinate with an unavoidable nonunit denominator. Cheapest test: bounded Gröbner elimination of the chart graph over Q(i).

**Executed Checks**
- `[computed]` Pinned `--check`: `record reproduced ; failed []`, 5.27 s, 93,984 KiB.
- `[computed]` Normal and `-O` self-tests: `PASS`.
- `[computed]` Ruff format and lint: pass. Mypy passes with `--cache-dir=/dev/null`; its first `--no-incremental` invocation hit a mypy 2.4.1 internal error.
- `[computed]` `git diff --check`, JSON parsing, shell syntax, and ShellCheck: pass.
- `[computed]` Final worktree remains clean at `b4bfa650b182f088782ec9aeed2b65b68a8177c1`.
- `[not rerun]` Hosted CI and a new Lean local-product proof were not run.
