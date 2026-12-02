# Predictions for the Iso lift-column certificate pilot

Written before `export_column.sing` and `check_column.py` exist or run. Owner's scope (2026-11-30): one exact
column of the merged Iso -> N- map (ledger row A5-727), checked independently over Q(i), with explicit unit evidence and
controls that must fail; stop after the pilot and report the cost.

Setting, from `../iso-induced-slice-map/map-im-qi.sing`: R = Q(i)[s1..s9, v]; J0 the four retained germ equations;
J_g the intersection of the components of J0 through the origin (minAssGTZ); u0 the product of the two pivot
Pfaffians on the s2 axis, inverted by v u0 - 1; PF_q = pf4(W, q) the raw 4-Pfaffians of the weight-slice Schur form W;
H_j = pf4(N_H, q_j) the raw header Pfaffians; Lm the constant lift with H_j = sum_k Lm[k, j] PF_(sel k) modulo
J + m PF, and the retained map G = inverse(transpose(Lm)).

- C1 (column identity): for column j = 1, D_1 = H_1 - sum_k Lm[k, 1] PF_(sel k) equals
  sum_l a_l J_g[l] + a_v (v u0 - 1) + sum_(r, q) b_(r, q) s_r PF_q in R, with every cofactor exported by Singular and
  the identity checked by a separate exact program that recomputes W, N_H, every PF_q, H_1 and u0 from the frames C,
  F, FH of the retained script and takes Lm[., 1] from the retained map G alone.
- C2 (unit evidence): u0(0) != 0, and one w in Q(i)[s] with w(0) != 0 and w J_g[l] in J0 for every l, each with
  exported cofactors; so J_g and J0 agree in the local ring at the origin, and the identity of C1 holds there modulo
  J0 + m PF after clearing only the certified units w and u0.
- C3 (controls): the checker rejects the certificate after (a) one nonzero entry of Lm[., 1] changes sign, (b) the
  generator v u0 - 1 is removed, (c) the unit witness w is replaced by one that vanishes at the origin.
- C4 (cost, measured): one column exports and checks in under 10 minutes on the build host, with peak memory under
  8 GiB; the record states both.

Falsifiers: a nonzero residual in C1 or C2; a control that the checker accepts; a cost above the bound, which ends the
pilot with a cost report in place of a scale-up.
