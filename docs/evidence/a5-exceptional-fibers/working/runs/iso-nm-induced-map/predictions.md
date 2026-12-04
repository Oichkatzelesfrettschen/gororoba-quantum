# Predictions for the Iso -> N- induced-map acceptance test

Written before `iso_nm_induced_map.py` existed. The program reads only retained files and needs no Singular run:

- `../iso-induced-slice-map/map-im-qi.sing` for C, F, FH, J0 and the header quadruples;
- `../iso-induced-slice-map/induced-im.json` for G;
- `../iso-lift-column-certificate/span.txt` and `independence.json`;
- the header producer `nullity16_basepoints.py` with its retained `nullity16-rees-fibers-result.json`;
- the A5-415 record `kernel-equivariance-result.json`;
- the weight slice of `weight_slice_fiber_relations.py`.

Notation is that of [theorem.md](theorem.md). Each item names its predicted outcome.

| Item | Check | Prediction |
|---|---|---|
| A1 | F and FH have constant entries and nonzero determinants; Pf(B)(0) and Pf(B_H)(0) are nonzero; rank C(z_0) = 6; S_F(0) = 0 and S_FH(0) = 0 | all hold |
| A1x | X(0) and D(0) in both frames | X(0) = 0 and D(0) = 0 in both frames: the last nine columns of each frame span ker C(z_0) |
| A2 | PF_q = Pf(B)^3 Pf(T_F[B u q]) for the 126 q, and H_j = Pf(B_H) Pf(T_FH[B u q_j]) for the 17 q_j, as polynomials over Q(i) | 0 of 143 differ |
| A3 | Lm = c SC^T M on all 17 x 17 entries, with Lm = G^-T from induced-im.json | 0 of 289 differ |
| A4 | SC restricted to the 17 selected rows | the identity matrix |
| A5 | the retained independence record | 12, 15, 17, 17 independent classes at K = 1 to 4; 17 at K = 3 |
| A6a | FH against the pivot frame that the header producer builds at z_0(N-) | equal entry by entry |
| A6b | the 17 header quadruples q_j against `chosen_coordinate_indices_one_based` of Iso->N- | equal, in order |
| A6c | on the header slice, pf4(N_H(z_H(t)), q) from the retained FH against the header producer's 126 Schur coordinates | 0 of 126 differ; the producer's coordinates hash to the retained `schur_coordinate_sha256` |
| A7 | the C block of map-im-qi.sing against C(z_0 + sum s_k n_k) of the N- weight slice; orbit tangent rank and joint rank with the weight directions; the A5-415 row of Iso->N- for the header directions | 105 entries, 0 differ, tangent 6, joint 15; header row tangent 6, joint 15 |
| A8 | C(xi e_k) + xi^T C_k + C_k xi = 0 for the 14 G_2 derivations, and the scaling with R = -I/2, on all 15 basis vectors | 0 failures of 225 |

The scalar c, Pf(B)(0) and Pf(B_H)(0) are recorded and not predicted.

## Controls, each predicted to fail A3

| Control | Change |
|---|---|
| K1 | G in place of Lm |
| K2 | the complex conjugate of Q |
| K3 | c with Pf(B)(0)^2 in place of Pf(B)(0)^3; vacuous if Pf(B)(0) = 1, and the record says so |
| K4 | FH with its kernel columns 7 and 8 exchanged |
| K5 | one entry of SC negated |
| K6 | E_0 replaced by the identity; vacuous if X(0) = 0 (A1x), and the record says so |

`--self-test` must reject tampered records, each for its named reason, in normal and -O modes.

## Cost

Predicted: under 5 minutes and 2 GB on the compute workstation. A2 and A6c dominate: 143 Pfaffians of order 10 with
entries linear in s, and 252 Pfaffians of order 4 of a 9 x 9 form whose entries are polynomials of degree 4.
