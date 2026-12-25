# Predictions: counts of the k-potents of the Cayley-Dickson algebras over F_q

Written and committed before the enumeration runs. A_n has dimension D = 2^n over F_q, q odd and n >= 2, with the product of
`gororoba_quantum/cd_core.py`. x^k is the k-fold product x (x (... x)). x is k-potent when x^k = x, k >= 2.

Derivation. A nonscalar x has minimal polynomial t^2 - 2 Re(x) t + N(x), so x^k = x exactly when that quadratic divides
t^k - t. Write x = a + v with v pure and nonzero, so v^2 = d = a^2 - N(x). The pure v with v^2 = d number
I = q^(D-2) + q^(D/2-1) for d a nonzero square, J = q^(D-2) - q^(D/2-1) for d a nonsquare and Z = q^(D-2) - 1 for d = 0, v != 0.
With g = gcd(k-1, q-1), G = gcd(k-1, q^2-1) and p the characteristic, t^k - t has r = g + 1 roots in F_q, s = (G - g)/2
irreducible quadratic factors, and a double root at each of the u = g nonzero roots when p divides k - 1 (u = 0
otherwise).

- P1. The number of k-potents is r + I r (r - 1)/2 + J s + Z u for D = 4 and 8, q = 3, 5, 7 and k = 2, ..., 9 (48 cases).
- P2. At k = 3 it is 3 + 3 I: three times as many nonscalar tripotents as nontrivial idempotents.
- P3. Control: with the entry (1, 2) of the quaternion sign table negated the count at D = 4 differs from the formula for at
  least one k at each q.

Falsifier: one of the 48 counts off the formula. A control that still agrees at every k for some q means that the counts do not
test the table, and P1 is then no evidence for the product.
