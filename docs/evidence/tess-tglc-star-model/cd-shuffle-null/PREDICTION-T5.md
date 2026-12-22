# Prediction: two-term realizations and the zero-divisor corpus (T5, exact)

Written 2026-12-22T01:58:52.615Z before the computation. A = (L_ei + t L_ej) / sqrt 2 on the sedenions (dim 16), i < j in 1 to 15, t = +1 or -1; C = L_ei L_ej^T + L_ej L_ei^T.
Claim: A is orthogonal (white-noise variance and independence preserved, a valid realization) exactly when C = 0, and C = 0 exactly when e_i + t e_j lies in no zero-divisor pair of cd_core.sedenion_zero_divisor_corpus().
Prediction: the set of (i, j) with C != 0 equals the set of (i, j) that appear as a first factor (with either t) in the corpus. Against: any pair in one set and not the other.
