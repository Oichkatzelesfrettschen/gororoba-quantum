# Predictions for the orientation degree and the seed sweep of the right-multiplication map

Written before `scripts/right_map_orientation_degree.py` exists or runs. Source: the red-team report on pull request
1103 (agy gemini-4-neon-high, 2026-11-30), which computed the degree statement at n = 4 and 5 and a 10-seed sweep.

The minus-arm orientation diagonal of the fused kernel map for a = e_i + t e_j (t = +-1) at level n is a sign vector
on 2^n points; write deg for the F_2 degree of its indicator of -1.

- O1 (proved, stated before the run): R_a = -C L_a C gives K_R = C K_L C. The orientation reads K at the entries
  (k XOR m, k) with k < k XOR m, m = i XOR j; C changes the sign of exactly the entry with k = 0, so the right
  orientation differs from the left one at the single point x = m. A one-point change flips the parity of the
  truth-table weight, which is the coefficient of the top monomial, so deg R = n exactly when deg L < n.
- O2 (computed claim of the red team, n = 4 and 5): for every pair 0 < i < j < 2^n and t = +-1, the left orientation
  has odd weight (degree n) and the right one degree at most n - 1. Predicted to hold at n = 4 to 7.
- S1 (seed sweep): over the 20 transpiler seeds 56793 to 56812 on the retained Kingston patch at level 3, the right map
  routes in fewer CZ than the fused left map on every seed for e1 + e17, e1 + e10 and e1 + e18; on e2 + e27 it routes
  in at least as many CZ on every seed (the red team: 100 against 99 on 10 of 10); the median right count is lower for
  e1 + e26 and e1 + e24.

Falsifiers: a pair whose two orientations differ at other than one point (O1); a pair with even left weight or right
degree n (O2); a seed on which the stated ordering of an operand reverses (S1).
