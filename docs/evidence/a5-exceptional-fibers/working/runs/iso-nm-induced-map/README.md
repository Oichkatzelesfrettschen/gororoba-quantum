# Iso -> N-: the induced-map theorem and its acceptance test (ledger A5-743)

[theorem.md](theorem.md) states the map that the change of slice induces for Iso -> N-, with a proof in four parts:

- U, a universal Pfaffian lemma;
- L, the local product;
- I, the instance equality Lm = c SC^T M;
- G, the germ hypothesis.

[predictions.md](predictions.md) fixes the acceptance test, its six controls and its cost. Both files were committed
(2e00e3fd7) before the checking program existed.
[iso_nm_induced_map.py](iso_nm_induced_map.py) replays the retained certificates against the test exactly over Q(i),
with no Singular run, and [result.json](result.json) holds every value. One control needed a correction, described
under Deviation. Every other prediction held as written.

## Results

| Item | Check | Result |
|---|---|---|
| A1 | frames F and FH constant and invertible; pivot blocks invertible at the origin; rank C(z_0); Schur complements at the origin | all hold; rank 6; Pf(B)(0) = 32, Pf(B_H)(0) = -2 |
| A1x | X(0) and D(0) in both frames | both zero in both frames, so E_0 = I |
| A2 | PF_q = Pf(B)^3 Pf(T_F[B u q]) and H_j = Pf(B_H) Pf(T_FH[B u q_j]) as polynomials | 0 of 126 and 0 of 17 differ |
| A3 | Lm = c SC^T M, with Lm = G^-T of the retained map | 0 of 289 entries differ; c = -1/16384 = Pf(B_H)(0) / Pf(B)(0)^3 |
| A4 | SC on the 17 selected rows | the identity; every SC entry is constant |
| A5 | the retained independence record (A5-733) | 12, 15, 17, 17 at K = 1 to 4 |
| A6a | FH against the header producer's pivot frame at z_0(N-) | 0 of 225 entries differ |
| A6b | the 17 header quadruples against `chosen_coordinate_indices_one_based` of Iso->N- | equal, in order |
| A6c | the 126 4-Pfaffians of N_H on the header slice, from the retained FH, against the header producer's Schur coordinates | 0 of 126 differ; the producer's coordinates hash to the retained `schur_coordinate_sha256` |
| A7 | weight slice: the C block against build_slice("N-"), tangent and joint rank; header slice: the A5-415 row | 105 entries, 0 differ, tangent 6, joint 15; header tangent 6, joint 15 |
| A8 | C(xi e_k) + R^T C_k + C_k R = 0, with R = xi for the 14 G_2 derivations and R = -1/2 for the scaling | 0 of 225 fail; the sign-flipped lifts fail 112 of 210 |

The header slice moves the first nine split coordinates (slice columns 0 to 8).

## Controls

| Control | Change | Entries of A3 that differ |
|---|---|---|
| K1 | G in place of Lm | 53 |
| K2 | the complex conjugate of Q | 24 |
| K3 | Pf(B)(0)^2 in place of Pf(B)(0)^3 in c | 40 |
| K4 | FH with its kernel columns 7 and 8 exchanged | 39 |
| K5 | SC[47, 5] negated | 2 |
| K6 | E_0 replaced by the identity | vacuous: X(0) = 0, so E_0 = I already (A1x) |

`--self-test` rejects 25 mutated records, in normal and -O modes. Those mutants alter recorded fields and test the
verdict function; the mathematical controls are K1 to K5 inside `--check`.

## Deviation

The first K5 negated the first nonzero SC entry off the selected rows, SC[37, 4]. A3 did not change, and the control
failed as a control. Row 37 of M is zero, and so are 74 of the 126 rows of M. M is built from minors of the
block-triangular matrix F^-1 FH, so A3 sees no SC entry on such a row. 24 nonzero SC entries lie on these rows; A3
does not test them, and A5-731's span certificate does.

The corrected K5 picks an entry on a row with a nonzero minor. The record carries both counts as `minor_rows_zero`
and `entries_on_zero_rows`. The prediction "K5 fails A3" is unchanged, and it now holds.

## What a pass establishes

- **Instances of U.** A2 and A3 hold exactly on the two retained frames, with the scalar c that the lemma
  predicts. This checks consequences of U on this instance; it does not prove U.
- **I.** The retained inverse transpose Lm is the frame-change map c SC^T M. A5-733 makes it unique, and A5-731
  certifies the classes [H_j] it carries.
- **B.** The h_j of the theorem are the header computation's generators: the frame, the selection and all 126 Schur
  coordinates agree.
- **The exact inputs of L.** These are equivariance on the Lie algebra (A8) and transversality of both slices (A7).

## What it does not establish

- **U itself.** The universal lemma is a paper proof in theorem.md. Its step U2 uses the Cauchy-Binet formula
  for Pfaffians, which gororoba-math states as `Matrix.pfaffianAux_mul_mul_eq_sum`
  (`lean/GororobaMath/LinearAlgebra/PfaffianMinorSum.lean`, commit c490cb756); the class forms of U2 and U3,
  `pfaffianFourClass_mul_fromBlocks_mul` and `pfaffianFourClass_mul_fromBlocks_mul_congr`
  (`lean/GororobaMath/LinearAlgebra/PfaffianSchurClasses.lean`, sha256 4396a2c808dc64c3594290d9000625574f3c3a981a3f4824c0c01d381cc54481 at gororoba-math 56fdbf22d), are
  machine-checked there; their instantiation on the two retained frames is the paper step.
- **L itself.** The inverse-function step, the chart comparison psi, the transport of the analytic Rees algebra
  and the descent of the fiber cone to the algebraic local ring remain a deduction in theorem.md. They are not machine-checked.
- **An induced map computed independently of G.** A3 compares two retained presentations of one matrix. That the
  geometric map is this matrix rests on U and L.
- **The origin dependence of U3.** E_0 = I on this instance (K6 is vacuous).
- **The scaling part of A8.** C is linear in z, so the 15 scaling checks hold for every basis; the 210 checks of the
  G_2 derivations carry A8.

The germ hypothesis (G0) is proved separately as A5-744 ([the germ record](../iso-nm-germ-equality/README.md)).

The identification cell of Iso -> N- stays partial and now cites this row. It needs:

- U and L as checked proofs. gororoba-math holds the Schur identities (`schur_pfaffian_six` and
  `schur_cleared_of_mul`). A search of its LinearAlgebra directory found no Pfaffian Cauchy-Binet or congruence
  lemma, which U2 uses, so that lemma is a dependency of the formal module.

## Cost

Measured: 9.2 s wall and 98 MB on the compute workstation (python-flint 0.9.0, sympy 1.14). Predicted: under
5 minutes and 2 GB.

## Reproduce

From the repository root:

    "$PYTHON" -B -W error docs/evidence/a5-exceptional-fibers/working/runs/iso-nm-induced-map/iso_nm_induced_map.py --check
    "$PYTHON" -B -W error docs/evidence/a5-exceptional-fibers/working/runs/iso-nm-induced-map/iso_nm_induced_map.py --self-test
