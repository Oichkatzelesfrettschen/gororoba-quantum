# Review of PR 1164 at `42df5e0d`

Verdict: A5-749’s `proved` status is substantively justified for the transport claim. It does not prove A5-743 itself. The weakest clause is the final conditional transport of A5-743. The implementation has two material oracle/provenance defects, although the omitted identities passed independent exact checks.

## Findings

1. **SERIOUS — computed: the verdict accepts a record that falsifies N4’s claimed polynomial ideal equality.**

   `cofactors()` computes `det_degree`, but N4’s verdict requires only reconstruction and a determinant nonzero at the origin (`docs/evidence/a5-exceptional-fibers/working/runs/iso-np-chi8-transport/iso_np_chi8_transport.py:213`, `docs/evidence/a5-exceptional-fibers/working/runs/iso-np-chi8-transport/iso_np_chi8_transport.py:432`). A nonconstant determinant proves equality only after localization where that determinant is invertible; N4 claims polynomial cofactors in both directions (`docs/evidence/a5-exceptional-fibers/working/runs/iso-np-chi8-transport/predictions.md:32`).

   Command output:

   ``text
   mutant germ.direct.det_degree = 1
   verdicts(mutant) -> []
   ``

   The retained result itself has `det_degree: 0` and reconstructs all four generators (`docs/evidence/a5-exceptional-fibers/working/runs/iso-np-chi8-transport/result.json:10`). Thus N4 is true at this head, while the oracle and 34-mutant self-test fail to guard its strongest clause. Require `det_degree == 0` and add that mutant.

2. **SERIOUS — computed: “the program checks every prediction exactly” overstates N2, N6, and K4 coverage.**

   N2 predicts the full \(15\times15\) frame congruence \(T_+(Ps)=QT_-(s)Q\) and the \(9\times9\) Schur congruence \(W_+(Ps)=Q_KW_-(s)Q_K\) (`docs/evidence/a5-exceptional-fibers/working/runs/iso-np-chi8-transport/predictions.md:23`). The producer constructs the two Schur forms but compares only their 4-Pfaffians (`docs/evidence/a5-exceptional-fibers/working/runs/iso-np-chi8-transport/iso_np_chi8_transport.py:336`, `docs/evidence/a5-exceptional-fibers/working/runs/iso-np-chi8-transport/iso_np_chi8_transport.py:419`).

   An independent exact probe found:

   ``text
   direct N2 congruence: T_differ 0 of 225; W_differ 0 of 81
   ``

   N6 predicts transport of parts U, L, and G (`docs/evidence/a5-exceptional-fibers/working/runs/iso-np-chi8-transport/predictions.md:42`); `verdicts()` contains no N6 verdict. H1 checks one premise, not the deduction.

   K4’s verdict requires positive changed-Pfaffian and lift counts, rather than the predicted support “only through that column” and “rows that use it” (`docs/evidence/a5-exceptional-fibers/working/runs/iso-np-chi8-transport/iso_np_chi8_transport.py:458`). The retained values, 56 changed Pfaffian signs and 30 lift entries, are correct (`docs/evidence/a5-exceptional-fibers/working/runs/iso-np-chi8-transport/README.md:66`).

3. **SLOPPY — computed: deduction (3) uses premises beyond N1–N3 and H1 without placing them in this record’s oracle.**

   The minimum additional premise is T3 of A5-742: \(D(Y)=Y\), where \(Y\) is the Iso closure. The actual N+ theorem also uses N4 to transport G0 and N5 to identify the named matrix. Transporting proof part L verbatim additionally requires \(D\) to normalize the \(G_2(\mathbb C)\times\mathbb C^\*\) local action. The README asserts that \(D\) commutes with the \(G_2\) derivations and scaling and negates the boost (`docs/evidence/a5-exceptional-fibers/working/runs/iso-np-chi8-transport/README.md:49`); the producer does not check it.

   An independent exact matrix probe found:

   ``text
   g2_commutator_failures 0 of 14
   boost_anticommutator_zero True
   scaling_commutator_zero True
   ``

   Therefore deduction (3) survives its falsifier. A shorter proof can avoid the stronger action claim: conjugate the N− analytic germ map by \(D\), using T3, H1, N1, N4, and N5.

4. **SLOPPY — computed: H1’s retained provenance omits inputs that determine its verdict.**

   `header_slice()` reads the basepoint census and the kernel-basis producer (`docs/evidence/a5-exceptional-fibers/working/runs/iso-np-chi8-transport/iso_np_chi8_transport.py:274`). Neither appears in `SOURCES` (`docs/evidence/a5-exceptional-fibers/working/runs/iso-np-chi8-transport/iso_np_chi8_transport.py:41`) or the retained input hashes (`docs/evidence/a5-exceptional-fibers/working/runs/iso-np-chi8-transport/result.json:89`). Byte replay catches semantic drift, but the record does not identify all sources behind H1.

## Claim dispositions

- **N1 — computed, holds.** The current replay found zero differences across 105 independently parsed entries. `read_cell()` rebinds `cc.SCRIPT` around each read (`docs/evidence/a5-exceptional-fibers/working/runs/iso-np-chi8-transport/iso_np_chi8_transport.py:66`); the two sides therefore read distinct scripts.

- **N2 and N3 — computed, hold.** Both frame changes are sign diagonals. All 126 weight and 17 header Pfaffian identities hold. `products()` correctly maps one-based kernel index \(i\) to frame column `5+i` (`docs/evidence/a5-exceptional-fibers/working/runs/iso-np-chi8-transport/iso_np_chi8_transport.py:168`); `pf4()` converts the same indices to zero-based coordinates (`docs/evidence/a5-exceptional-fibers/working/runs/iso-lift-column-certificate/check_column.py:244`). The direct T and W identities also pass the independent probe above.

- **N4 — computed, holds for the retained inputs.** Four generators reconstruct, and the actual determinant has degree zero and nonzero constant term. The verdict remains weaker than the result.

- **H1 — computed, holds.** The result records zero basis failures, rank 15, equal slice columns, and zero differences on six fixed coordinates (`docs/evidence/a5-exceptional-fibers/working/runs/iso-np-chi8-transport/result.json:70`). The theorem’s header slice uses the same universal phase function for both cells (`docs/evidence/a5-exceptional-fibers/working/runs/iso-nm-induced-map/theorem.md:13`).

- **N5 — computed, holds but is correlated with A5-732.** `lift_of()` rebinds `cc.RECORD` separately (`docs/evidence/a5-exceptional-fibers/working/runs/iso-np-chi8-transport/iso_np_chi8_transport.py:77`); `retained_lift()` then reads that binding and solves \(G^T L=I\) (`docs/evidence/a5-exceptional-fibers/working/runs/iso-nm-induced-map/iso_nm_induced_map.py:312`). Zero of 289 entries differ, with 40 nonzero entries.

- **Deductions (1) and (2) — proved.** T3/A5-742, A5-744, N1, N4, and the monomial isomorphism \(P\) transport the closure germ, maximal ideal, and 10-Pfaffian ideal. A5-731 and A5-733 then transport their identities.

- **Deduction (3) — proved as a conditional equivalence.** It does not upgrade A5-743 from `survives`. The incidence remains `partial`, correctly preserving the open U and L proofs (`docs/evidence/a5-exceptional-fibers/incidences.tsv:30`). This conditional clause is A5-749’s weakest clause.

- **K1–K6 — computed, all fail at their intended mechanism.** The reproduced counts are 105, 56, 14, 56/30, 4, and 2-of-4 plus 0-of-4 respectively (`docs/evidence/a5-exceptional-fibers/working/runs/iso-np-chi8-transport/README.md:59`). K4’s verdict should guard exact support.

- **Bookkeeping — computed from source.** A5-749 is `proved`; A5-743 stays `survives`; the incidence stays `partial` (`docs/evidence/a5-exceptional-fibers/ledger.tsv:723`). Two gates exist at `ci/gates.json:6876–6891`. The lint and type lists include the producer at `ci/pr_checks.sh:108` and `:164`. The self-test contains 33 table mutants plus the zero-sign mutant, totaling 34 (`docs/evidence/a5-exceptional-fibers/working/runs/iso-np-chi8-transport/iso_np_chi8_transport.py:482`).

## Verification commands

**Computed:**

``text
python3 -B -W error .../iso_np_chi8_transport.py --check
iso_np_chi8_transport: record reproduced ; predictions held

python3 -B -W error .../iso_np_chi8_transport.py --self-test
iso_np_chi8_transport self-test: PASS

python3 -B -W error -O .../iso_np_chi8_transport.py --self-test
iso_np_chi8_transport self-test: PASS

git diff --check origin/main...HEAD
[empty output]

git status --short --branch
## a5-iso-np-chi8-transport...origin/a5-iso-np-chi8-transport
``

**Not rerun:** repository lint and type lanes. Their inclusion was inspected in `ci/pr_checks.sh`; the brief authorized the record’s `--check` and `--self-test` modes.

## Conjectures

- **Hypothesis: grading-character functoriality.** Every linear Cayley–Dickson grading character satisfies \(D_mB_kD_m=\chi_m(k)B_k\), not only \(m=8\). Falsifier: one of 240 pairs \((m,k)\) fails. Cheapest test: loop over 16 linear masks and 15 basis matrices.

- **Hypothesis: compound-sign transport is general.** Any monomial slice isomorphism whose two frame changes are sign diagonals transports every Schur 4-Pfaffian and induced lift by the corresponding fourth compound representation. Falsifier: another retained incidence has diagonal frame changes but violates one Pfaffian or lift entry. Cheapest test: parameterize this producer over the next retained N−/N+ script pair with a lift record.

- **Hypothesis: the N+ cofactor matrix is the signed-permutation transport of the N− cofactor matrix.** The current record proves ideal equality but discards both matrices. Falsifier: the full matrices fail the predicted row, column, and coordinate substitutions. Cheapest test: return both matrices from `cofactors()` and compare them symbolically under \(P\).

