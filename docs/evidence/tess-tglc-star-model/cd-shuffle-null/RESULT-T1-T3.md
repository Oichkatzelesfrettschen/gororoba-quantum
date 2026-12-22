# Result: T1 and T3 (prediction: PREDICTION-T1-T3.md, same directory)

The searched cube holds 189 time bins, where the T3 leakage is also exactly 0 ([erratum](ERRATUM-T4-bin-count.md)).

T1 (exact, cd_core.cd_sign, k = 1 to 8): M_k M_k^T = 2^k I at every level; every row p != 0 sums to 0. Prediction holds. Sylvester by row and column signings alone: true at k = 1, false from k = 2 (a test of signings only; equivalence with permutations is not settled by it, and order 4 has one Hadamard class).

T3: leakage of a constant source is exactly 0 for every unit p != 0, for 140 bins inside 256 and for 128 bins. Prediction (median below 0.10) holds; the deviation, exact zero, is the finding.
Mechanism: e_p (e_p e_q) = -e_q for basis units at every level, so cd_sign(p, q) = -cd_sign(p, p XOR q): each pair {q, p XOR q} carries opposite signs, and any bin set closed under q -> p XOR q (the valid set {q < n, p XOR q < n} always is) sums to 0. This is the pairwise cancellation of a two-term zero divisor (e_i + e_j)(e_k + s e_l) = 0, acting on time bins.

Consequences for a null family (inference, untested on data):
- Signed realizations u'_q = cd_sign(p, q) u_{p XOR q} annihilate any static residual exactly and any slowly varying source in mild shuffles (adjacent pairs cancel), for all 255 units: a source-free family of 255 realizations at 256 bins, and C(signs) more from the zero-divisor two-term combinations.
- They also remove the one-sided static contamination the forward search sees, so they model Gaussian noise, not the forward false-alarm process. Unsigned XOR shuffles keep static residuals (time-permutation invariant) like the reversed pass, but leak a mover when p moves bins little.
- For 2^k bins, reversal is XOR with 2^k - 1: the reversed pass is the unsigned top unit of the family.

T4 (next, real data): compare the core maxima of the signed and unsigned families with the 64 reversed maxima of CCD 3 V4 (prediction record first).
