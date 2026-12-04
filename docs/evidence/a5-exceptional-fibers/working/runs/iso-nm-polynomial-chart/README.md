# Iso -> N-: a polynomial chart for the local product (ledger A5-751)

Part L of [the induced-map theorem](../iso-nm-induced-map/theorem.md) compares the weight slice and the header slice
through z(s) = g(s) z_H(psi(s)). The theorem took g and psi from the inverse function theorem, which makes psi
analytic. This record checks that six nilpotent G_2 derivations give a chart map that is a polynomial with unit
Jacobian. Part L' of the theorem deduces the comparison in completed local rings from these exact inputs, with
no analytic step; that deduction is a paper argument and is not machine-checked.
[predictions.md](predictions.md) was committed (6c52c440b) before [iso_nm_polynomial_chart.py](iso_nm_polynomial_chart.py)
existed; it lists what was read first. Every check is exact over Q(i), and [result.json](result.json) holds every
value. Q1 to Q6 and the series prediction held as written. Q7 held in a weaker form than predicted: three of its
values are re-read from the A5-743 record and not recomputed, and the matrix P' is not formed. K5 was written for
four generators of the W8 closure ideal; the strata record has three (a setup error of the prediction, recorded).

## The six motions

D_k is the k-th derivation, counted from 1, of `verify_regularity_independent.DERS`, lifted to both halves by
`weight_slice_fiber_relations._derivation_matrix(k - 1)` and conjugated by the phase matrix to original coordinates.

| a | X_a | Nilpotency order | E_a(u) = exp(u X_a) |
|---|---|---|---|
| 1 | D1 + D2 | 2 | I + u X |
| 2 | D1 - D2 | 2 | I + u X |
| 3 | D1 + D12 | 3 | I + u X + u^2 X^2 / 2 |
| 4 | D2 + D7 | 3 | I + u X + u^2 X^2 / 2 |
| 5 | D3 + D6 | 3 | I + u X + u^2 X^2 / 2 |
| 6 | D4 + D9 | 3 | I + u X + u^2 X^2 / 2 |

The list reached this record from the owner through a peer session. The predicted pattern (2, 2, 3, 3, 3, 3)
identifies the basis and the count; it held on the first reading of the convention.

## Results

| Item | Check | Result |
|---|---|---|
| Q1 | powers of X_a | orders 2, 2, 3, 3, 3, 3 |
| Q2 | X_a skew; C(X_a e_k) = X_a C_k - C_k X_a on 15 directions | 0 failures for each a |
| Q2 | E_a(u) E_a(-u) = I, E_a(u)^T E_a(u) = I, C(E_a(u) e_k) = E_a(u) C_k E_a(u)^T, as polynomials in u | 0 failures of 6 x 17 |
| Q3 | (X_a z') . grad f for the four generators f of the Iso closure ideal | the zero polynomial, 24 of 24 |
| Q4 | z_H(0) against z_W(0) | 0 of 15 coordinates differ |
| Q5 | det [X_a z_0, nine header directions] | -2 |
| Q5 | det [X_a z_0, nine weight normals] | -4096 |
| Q6 | the 6 x 6 minor of [X_a z_0] on the coordinates the header slice fixes (10 to 15) | -2 in split coordinates (candidate b, as predicted), -2i in original coordinates (a); candidate (c) is the first determinant of Q5 and (d) the second |
| Q7 | hypotheses of the Lean theorem on the frame FH (see the map below) | C_k alternating (15 of 15, computed); Pf(B_H)(0) = -2, S_FH(0) = 0, FH constant and invertible (values re-read from the A5-743 record); block size 6 (the A5-743 producer) and the 17 header quadruples of four distinct indices (the retained script) |

## The hypotheses of the Lean theorem, one by one

`pfaffianFourClass_mul_fromBlocks_mul_congr` is applied over R = O_W^ with n = 6, kappa the nine Schur indices,
iota the 15 columns, T = FH^T C(z_H(psi(s))) FH = [[B, X], [-X^T, D]], P' = FH^-1 g(s)^T FH and P'' = I, so that
P'^T T P' = FH^T C(z_W(s)) FH. Both sides are read in the header frame FH: H_j is g_j = pf4(N_H, q_j) restricted
to the weight slice, so the weight frame F does not enter here. F enters in part I of the theorem, which expands
[H_j] in the weight generators by exact certificates.

| Hypothesis | Meaning here | Source |
|---|---|---|
| hBs, hBd, hDs, hDd | B and D alternating | computed: each C_k is alternating, and congruence by FH keeps that |
| hB | det B = Pf(B_H)^2 a unit | re-read: Pf(B_H)(0) = -2 in the A5-743 record |
| hSm | the Schur complement has entries in m | re-read: S_FH(0) = 0 in the A5-743 record |
| hP | P' - P'' has entries in m | g(0) = I, since u(0) = 0: the formal inverse is centered at the common basepoint (Q4). The check that can fail is the zero constant residual of the series solve, with K6 as its failing control; E_a(0) = I holds for every matrix, so that entry of the record cannot fail |
| hl | the list has length n + 4 | l is the six pivot indices and a quadruple q_j, length 10; the block size is read from the A5-743 producer and the 17 quadruples q_j from the retained script |

This record computes nothing new about the frame FH or the Pfaffian ideals, and it does not form P'. It lists the
hypotheses and where each value comes from; a check of [h_j o psi] against [H_j] on the truncated series is not
part of it. The Lean theorem equates classes of 10-Pfaffians of congruent matrices; the retained generators are
h_j = pf4(N_H, q_j) = Pf(B) Pf(T[B u q_j]) for T = FH^T C(z_H(t)) FH with pivot block B, since the retained form
is N_H = Pf(B) S and U1 gives Pf(T[B u q]) = Pf(B) pf4(S, q); H_j is the same expression for
T = FH^T C(z_W(s)) FH. The step from one to the other (equal unit residues of the two pivot Pfaffians, and U1 for
the two ideals) is the paper argument of part L'4.

## What follows (deductions, not machine-checked)

1. **The chart.** Phi(u, t) = E_1(u_1) ... E_6(u_6) z_H(t) is a polynomial map with Phi(0, 0) = z_0 (Q4) and
   Jacobian determinant -2 (Q5). The formal inverse function theorem gives an isomorphism of completed local rings
   Q(i)[[z - z_0]] -> Q(i)[[u, t]]. Composing its inverse with the weight slice z_W(s) gives formal power series
   u = u(s), t = psi(s) with Phi(u(s), psi(s)) = z_W(s). The linear part of psi is the projection of the nine
   weight normals onto the header directions along the six tangent vectors; it is invertible because the six
   tangent vectors and the nine normals are independent (the second determinant of Q5): its determinant is
   (-4096) / (-2) = 2048, which the series solve reproduces. So psi induces an isomorphism Q(i)[[t]] -> Q(i)[[s]].
2. **The ideal of Y.** By Q3 each of the four retained generators f_r satisfies f_r(E_a(u) z) = f_r(z) as a
   polynomial identity, so f_r(z_W(s)) = f_r(z_H(psi(s))): psi carries the ideal J_H = (f_r o z_H) of Q(i)[[t]]
   onto J_W = (f_r o z_W) of Q(i)[[s]] and descends to the quotients. This does not use that Y is reduced. That
   the four polynomials generate the ideal of the closure is a statement of the strata record, not of this one;
   on the weight slice J_W = J0 by A5-744.
3. **The Pfaffian ideal and the classes.** By Q2, C(z(s)) = g(s) C(z_H(psi(s))) g(s)^T with g(0) = I. Congruence by
   an invertible matrix preserves the ideal of 10-Pfaffians, and the machine-checked form of U3 gives
   [h_j o psi] = [H_j] in I / m I over the completed ring, its hypotheses being Q7.
4. **Every degree.** A ring isomorphism that carries I_H onto I_W induces an isomorphism of the graded rings
   sum_n I^n / m I^n. The relations among the degree-one classes, in each degree, are therefore carried onto each
   other; no relation needs a separate check. The fiber cone of an ideal of a Noetherian local ring equals that
   of its completion, by flatness (the first paragraph of L6 with A' = O^).

So the fiber-cone clause of the theorem follows without an analytic germ, given the three deductions named below. The analytic clauses keep L3 to L5.
A5-743 stays `survives`: parts U2 and the deductions above are not machine-checked.

## Controls

| Control | Result |
|---|---|
| K1, the torus generator D7 | no power up to the third vanishes; it is skew and equivariant, so only Q1 fails |
| K2, the inverse congruence E(-u) C_k E(-u)^T | fails on 8 of 15 directions for a = 1, 2 and on 12 for a = 3 to 6 |
| K3, the boost generator | the first-order identity fails on 14 of 15 directions |
| K4, X_6 replaced by X_1 + X_2 | both determinants of Q5 are 0 |
| K5, the W8 closure ideal (informative; the prediction text said four generators) | its 3 generators are annihilated by all six motions too |
| K6, the header basepoint shifted by one slice direction (added with the series solve, not predicted) | the constant residual is nonzero and the solve fails |
| K7, the scaling and the boost in Q3 (added after the predictions, at review) | the scaling moves 4 of 4 generators and the boost 3 of 4, so Q3 can fail. Q3 tests invariance of each generator, which is stronger than invariance of the ideal: the scaling preserves the ideal by homogeneity, and the strata record states the same for the boost (not rechecked here) |

## Series solve (a control, not a proof input)

Order by order through degree 3, u(s) and psi(s) with Phi(u(s), psi(s)) = z_W(s): the residual vanishes on all 15
coordinates, the constant residual is zero, the linear part of psi has determinant 2048, all six u_a have a
linear term, and the four closure generators
at phase^-1 z_H(psi(s)) reduce to zero modulo J0 and degree 4. The series have 802 and 716 terms. A truncated solve
cannot prove the chart; it would refute a wrong one, as K6 shows.

## What stays open

Against the four conditions under which the local-product step counts as proved:

| Condition | State here |
|---|---|
| charts with a checked local inverse | partly: unit Jacobian and an exact inverse through degree 3; the formal inverse function theorem is cited, not checked |
| transport of the full graph ideal and the kernel-coordinate ideals, bound to the frames and Pfaffian ideals | open: four closure generators and the kernel congruence are exact; the frame values are re-read and [h_j o psi] = [H_j] is unchecked |
| the special-fiber map identified with the retained 17-generator matrix in every degree | open: the paper composite L'3 to L'5 with part I |
| a Lean module cited by the identification cell | open: only the abstract congruence theorem exists |

## Mathlib (searched at the pin of gororoba-math, Lean 4.35.0; file-name and identifier search, measured)

| Deduction | Found | Not found |
|---|---|---|
| formal inverse function theorem | `MvPowerSeries.subst` (substitution); `FormalMultilinearSeries.leftInv`, `rightInv` over a normed field (`Analysis/Analytic/Inverse.lean`) | an inverse function theorem for `MvPowerSeries` over a commutative ring; any identifier matching Henselian |
| fiber cone of an ideal and its functoriality | `reesAlgebra` (`RingTheory/ReesAlgebra.lean`) | fiberCone, specialFiber |
| flatness of the completion | `AdicCompletion` | a flatness statement for it under the names searched |

A negative here covers the patterns searched, not Mathlib. A Lean target for part L' starts from these.

## Scope

- One basepoint. The N+ statement follows by the chi_8 transport of A5-749, since D commutes with the 14
  derivations.
- The six motions are one choice; any six nilpotent elements with a nonzero determinant in Q5 serve.
- The first attempt at the series control used SymPy expansion and exceeded a 500 s ceiling at degree 3 after
  26 s at degree 2; the control now uses truncated exact arithmetic on Gaussian rationals. No prediction changed.

## Reproduce

```sh
"$PYTHON" -B -W error docs/evidence/a5-exceptional-fibers/working/runs/iso-nm-polynomial-chart/iso_nm_polynomial_chart.py --check
"$PYTHON" -B -W error docs/evidence/a5-exceptional-fibers/working/runs/iso-nm-polynomial-chart/iso_nm_polynomial_chart.py --self-test
```

4.7 s and 96 MB on the compute workstation (measured, one run); `--self-test` requires 49 mutated records to fail
their verdicts. The verdicts "inputs" and "values" are not predictions: the first compares each recorded digest,
the 12 repository modules the program loads included (the process-pool scheduler excepted, which computes no value), with the file on disk, and the second pins each exact
value that this file or the ledger row states beyond its prediction.
