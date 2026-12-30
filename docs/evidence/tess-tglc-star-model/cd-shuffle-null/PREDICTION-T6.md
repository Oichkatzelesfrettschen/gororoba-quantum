# Prediction: two-term realizations at every Cayley-Dickson level, dims 8 to 256 (T6, exact)

Written 2026-12-22T03:20:07.980Z, before the computation. Notation: s(p, q) = cd_core.cd_sign(2^N, p, q); L_p maps q to p XOR q with sign s(p, q); for i < j and t = +-1, A = (L_i + t L_j)/sqrt 2 and C = L_i L_j^T + L_j L_i^T.

Derivation (exact, before any run): (L_i L_j^T)[a, b] is nonzero only at b = a XOR i XOR j, with value s(i, a XOR i) s(j, a XOR i). So C lives on the involution a <-> a XOR i XOR j, with entries in {-2, 0, 2}. It splits into 2 x 2 blocks [[0, c], [c, 0]], so A A^T = I + (t/2) C has eigenvalues 1 +- c/2 in {0, 1, 2}. The defect d(i, j), the number of rows a with C[a, a XOR i XOR j] != 0, is even. Eigenvalues 0 and 2 each have multiplicity d/2.

Predictions:
- T6-1 (control, dim 8): C = 0 for all 21 pairs. The octonions are a composition algebra.
- T6-2 (control, dim 16): 42 pairs with C != 0, reproducing T5.
- T6-3 (structure, dims 16 to 256): the set of pairs with C != 0 equals the set of pairs (i, j) for which (e_i + t e_j)(e_k + s e_l) = 0 has a solution in t, k, l and s, with every term a basis unit. Against: any pair in one set and not the other.
- T6-4 (spectrum): every pair at every dim has A A^T eigenvalues in {0, 1, 2}, with 0 and 2 each of multiplicity d/2. Against: any other eigenvalue, or unequal multiplicities.
- T6-5 (count; two hypotheses, both recorded before the run): H-a counts only pairs that straddle the top level (i < 2^(N-1) <= j, with j != i + 2^(N-1)): (2^(N-1) - 1)(2^(N-1) - 2), giving 210, 930, 3906 and 16002 at dims 32 to 256. H-b also counts the copies of every lower level inside the algebra: H-a at the top level plus the zero-divisor pairs of each lower subalgebra, inherited. Against both: a count that matches neither.
