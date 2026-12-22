# Prediction: Cayley-Dickson sign table as a null family for the shift-and-stack search (T1, T3)

Written 2026-12-22T01:46:48.024Z before the runs. Owner direction 2026-12-22: cross-sector claims only; build a larger null where it applies, mapping the parameter space with the zero-divisor Cayley-Dickson tower.

Mechanism under test: left multiplication by a unit e_p acts on a vector indexed by time bins as the signed permutation q -> p XOR q with sign cd_sign(dim, p, q) (gororoba_quantum/cd_core.py). For n = 2^k bins, time reversal t -> n-1-t equals XOR with n-1, so the reversed-pass null is the unsigned top unit. Signed realizations u'_q = cd_sign(p, q) u_{p XOR q} cancel a constant-amplitude source when row p of the sign matrix is balanced.

T1 (exact): M_k[p][q] = cd_sign(2^k, p, q). Prediction: M_k M_k^T = 2^k I for k = 1 to 8 (Hadamard at every level), so every row p != 0 is balanced and distinct rows are orthogonal. Against: any k with a nonzero off-diagonal entry; the strongest alternative is a failure from the octonions (k = 3) on, where non-associativity enters. Second check: whether M_k equals the Sylvester matrix (-1)^popcount(p & q) up to per-row and per-column signs.

T3 (synthetic): the bin set of the search is 140 bins (V4 stamps.tsv, bins column), embedded in 256. Leakage of realization p = |sum over q with q < 140 and p XOR q < 140 of cd_sign(256, p, q)| / (that count): the surviving fraction of a constant source. Prediction: median leakage over p != 0 below 0.10 and at most a quarter of units above 0.30 (coarse rows unbalanced on the 140-bin prefix); with the bins cut to 128 every p != 0 leaks exactly 0 if T1 holds. Against: median above 0.20.
