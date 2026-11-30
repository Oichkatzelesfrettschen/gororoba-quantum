# Predictions for the sign-parity law of the induced slice maps

Written before `slice_map_sign_parity.py` exists or runs. The claims come from the red-team report on pull request
1102 (agy gemini-4-neon-high, 2026-11-30), which computed them in scratch; this run tests them from the retained
records alone.

Material: the retained Q(i) records `induced-*.json` of the four induced slice maps (E8-bar, A5-598; same-sign X,
A5-644; W8, A5-724; Iso, A5-727). Each record holds the lift G (rows: weight-slice generators, columns: header
generators, as `transport_identity` of the W8 and Iso modules reads them) and the two selections, each an index into
`itertools.combinations(range(1, 10), 4)`, one-based. For a quadruple q write p_S(q) = (-1)^|q cap S|.

- Q1 (transport): for each fiber, G at N+ equals diag(r) G at N- diag(c) for sign vectors r (rows) and c (columns),
  unique up to the pair (-r, -c). Known for W8 (A5-724) and Iso (A5-727); predicted for X and E8-bar.
- Q2 (subset parity): with that normalization, c_j = e p_{1,2,3}(header quadruple j) and
  r_i = e p_{1,3,7}(weight quadruple i) for one sign e per fiber, on all 77 header and 77 weight generators.
- Q3 (conjugation, hypothesis): on each N- cell, conj(G) = diag(r) G diag(b) with r of Q1 and
  b_j = p_{4,8,9}(header quadruple j) up to one global sign; the red team computed it on Iso only.
- Q4 (control): the parity sets are not forced by the selections: for each fiber, at most a small number of the 2^9
  subsets S reproduces c (and r) as p_S up to a global sign; the run reports the count.

Falsifiers: an entry of G at N+ that is not plus or minus the corresponding entry of G at N- times r_i c_j (Q1); one
generator whose sign differs from the parity of its quadruple (Q2); an entry of G at N- that is neither real nor
imaginary or whose conjugation ratio differs from r_i b_j (Q3).
