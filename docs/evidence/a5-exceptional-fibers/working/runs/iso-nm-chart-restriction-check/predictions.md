# Predictions for the column-one restriction comparison (PR 1172, Iso -> N-)

Written before any check ran. Head under test: gororoba-quantum 0af57834a (read-only). Host for computation:
ALIENWARE (WSL), Singular 4.4.1, python-flint 0.9.0, sympy 1.14.0, Python 3.14.9, venv gq-max, OMP_NUM_THREADS=1,
OPENBLAS_NUM_THREADS=1. Exact arithmetic over Q(i) only. Scope: column 1 (header quadruple q_1 = (1,2,4,6)).

## Inputs (sha256, identical on the PR worktree and on ALIENWARE)

```
96b945c5497377e80adcd2664907ae1a655d063181cfa0c1393b6a012ab5d561  docs/evidence/a5-exceptional-fibers/working/runs/iso-nm-induced-map/fiber-cone-chart-route.md
551db59de595e9cc3a9ae2988d329b36f38caab920b657bf1e2f8c73e4e49e06  docs/evidence/a5-exceptional-fibers/working/runs/iso-nm-induced-map/theorem.md
de331260575d5d9a68185f6a3a19e830e51be8dc0a19c7043a08583c08fcfb34  docs/evidence/a5-exceptional-fibers/working/runs/iso-nm-induced-map/iso_nm_induced_map.py
03635c4f42851385e6412c26b1ff66a012f8514062c1623d3b9a492809266c96  docs/evidence/a5-exceptional-fibers/working/runs/iso-nm-induced-map/result.json
a6a586164e71e000fe8a3d17418b1f48960147c9e1c533550a7d59e0c4df395f  docs/evidence/a5-exceptional-fibers/working/runs/iso-induced-slice-map/map-im-qi.sing
1d77a20dc51974670b7b7989344acc5cbfdee1f4d1c5b2177fc9996fa8a38218  docs/evidence/a5-exceptional-fibers/working/runs/iso-induced-slice-map/induced-im.json
ab28e5b3fddd1e61154bcb4553f9dc19eed39eec69abe6f4eeae79945f27a08c  docs/evidence/a5-exceptional-fibers/working/runs/iso-lift-column-certificate/export_column.sing
3d343b251cd0adb492093dd23d42ff484f4ea1389db7658eb9e96a3d632c7bb2  docs/evidence/a5-exceptional-fibers/working/runs/iso-lift-column-certificate/check_column.py
5b78ab597e09a082a26a6bd29c4f99eaaf9e1dd4c363514dfef71a3f89490e52  docs/evidence/a5-exceptional-fibers/working/runs/iso-lift-column-certificate/column-1.txt
d542a090fd085824ce6b80efbcb36b8524bd5ab21cb5223376b3a332cf4ede7f  docs/evidence/a5-exceptional-fibers/working/runs/iso-nm-real-limits/result.json
0e5f50c334a0ea631bb672b68c987616cd8d3b0328820693c2db75a99b90625c  docs/evidence/a5-exceptional-fibers/working/runs/iso-nm-polynomial-chart/iso_nm_polynomial_chart.py
7806c8bcd0a04590f55ef5ca185c9c6a0f1637e279e813ba418666265dfd892e  docs/evidence/a5-kernel-attachments/weight_slice_fiber_relations.py
7d02631cb5ac5538a6841b6097184983bc6a04ad742d61032e157b65ac67eb07  docs/evidence/a5-kernel-attachments/nullity16_basepoints.py
de8de7adb1de971c5b3abb4bad5edb94093bac4e28691e7e6f67cf63ade8ee3b  docs/evidence/a5-kernel-attachments/incidence-census-result.json
87b7ec3ff3b941d4b8edb5dfa0fde0b7f62593186e48efbd2bd14d55d3eeeba4  docs/evidence/a5-kernel-attachments/nullity16-rees-fibers-result.json
```

## Definitions used

- g_1(z) = pf4(N_H(z), q_1), N_H = Pf(B_H) D_H + X_H^T pfAdj(B_H) X_H of T_H = FH^T C(z) FH (6 + 9 blocks), C(z) = sum_k z_k C_k
  from weight_slice_fiber_relations (c_basis). The ambient builder takes C only from c_basis, never from the C block of
  the Singular script.
- z_W(s) = z0 + sum_k s_k n_k of build_slice("N-"); z_H(t) = phase * boundary_point + sum_i t_i phase[:, c_i] with the
  slice columns of the header producer (nullity16_basepoints._schur_coordinates).
- Raw certificate expression HR[1] = pf4(NHm,1,2,4,6) of export_column.sing (unreduced). Stored class form
  HP[1] = reduce(HR[1], J), J = std(J0 + (v u0 - 1)) after the component intersection. check_column.column_problems
  uses pf4(forms["NH"], q_j), the unreduced form.
- "The retained arc" is not named verbatim in the tree. Reading used here: arc iso-line of A5-750
  (iso-nm-real-limits/result.json), s(r) = r (1, 2, 3, 0, 5, 7, 0, 0, -109/4), the arc on which the 17 selected
  Pfaffians have order 2 in r (its parameter is r; the brief writes t). Alternative if the test is vacuous: arc iso-c (order 4).

## Predictions

C0 (binding prerequisite, not one of the four). The ambient C(z_W(s)) from c_basis equals the Singular script's C block on
all 225 entries; the ambient C(z_H(t)) equals the producer's C(t). Prediction: 0 entries differ (A7 retained 0 of 105).

C1. Residual g_1(z_W(s)) - HR[1](s), ambient python versus raw Singular, is literally the zero polynomial (0 terms).
Reason: both are pf4 of the same N_H expression of the same C(s); A7 binds the C block. C1 is therefore a binding check,
not a deep identity. Against: any nonzero term (a frame, phase, transpose or conjugation mismatch).
Sign control: g_1(z_W) + HR[1] = 2 HR[1] is nonzero, with a nonzero value of the functional lambda below.

C2. (a) C1 residual reduced modulo J0 in the localized quotient: zero (vacuous, since the residual is zero).
(b) Informative, labelled separately: g_1(z_W) - HP[1] against the stored reduced form. Predicted nonzero as a raw
polynomial (HR[1] is not J-normal) and zero after reduction modulo std(J0 + (v u0 - 1)) and modulo std(J0). J0 is prime and
inside the maximal ideal at the origin, so membership in J0 equals zero in the localized quotient. Against (b): a nonzero
normal form, or a raw-equal pair (then the stored form is already the raw form; report that).

C3. lambda(P) = [r^2] P(s(r)) along the arc is a linear functional that kills J0 (the four germ generators vanish
identically on the arc) and m I_W (order >= 3). Predictions:
 (i) g_1 and PF_33 (selected weight index 6 of 17, quadruple index 33 of 126) have order exactly 2: lambda_0 = lambda_1 = 0;
 (ii) lambda(PF_33) != 0 (position 6 is not among zero_positions17 = 1, 2, 3, 16, 17); if it is 0 the test is vacuous and
      is reported as such;
 (iii) lambda(g_1) = +(i/524288) lambda(PF_33), where Lm[6,1] = i/524288 is recomputed from the retained map G
      (and equals column-1.txt);
 (iv) lambda(g_1) != -(i/524288) lambda(PF_33): the flipped sign is rejected.
Against: ratio -i/524288, any other ratio, lambda(PF_33) = 0, or an arc that leaves V(J0).
Scope: one coefficient of one column on one arc.

C4. Residual g_1(z_H(t)) - h_1(t), ambient python versus the header producer's Schur coordinate for q_1, is literally zero.
Retained A6c found 0 of 126 coordinates differ; C4 repeats it for q_1 with a C built from c_basis. Against: a nonzero term.

## What none of these establish

C1, C3 and C4 concern column 1 only. C3 is one scalar coefficient. None proves equality of the full classes in all 17
columns, the isomorphism of fiber cones, or the geometric map (the local product, the etale and flat base-change steps
stay paper deductions).

## Cost

Predicted under 60 s per check and under 1 GB. If one column runs under 60 s, the same four checks for all 17 columns run
afterwards as a separate extra.
