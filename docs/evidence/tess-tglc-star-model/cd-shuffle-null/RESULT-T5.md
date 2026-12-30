# Result: T5 (prediction: PREDICTION-T5.md, same directory; script t5_two_term.py)

Exact, on the sedenions (cd_core.cd_sign, dim 16), all 105 pairs i < j in 1 to 15:
- C = L_ei L_ej^T + L_ej L_ei^T is nonzero for 42 pairs, and those 42 pairs are exactly the pairs of cd_core.sedenion_zero_divisor_corpus() (336 signed rows). Prediction holds: the two sets are equal, with no pair in one and not the other.
- For a zero-divisor pair, A = (L_ei + t L_ej)/sqrt 2 has A A^T eigenvalues {0, 1, 2} for t = +1 and -1: a kernel and doubled directions, so the realization correlates bins r and r XOR i XOR j and loses rank. For the 63 other pairs, A is orthogonal: a valid two-term realization.
- Every zero-divisor pair has i XOR j in 9 to 15; the count 42 is the 42 assessors of de Marrais, "The 42 Assessors and the Box-Kites they fly" (arXiv:math/0011260, read 2026-12-22, abstract).

Reading: the zero divisors mark exactly the two-term combinations that fail as null realizations; the complement supplies 63 orthogonal two-term realizations per sedenion block beyond the 15 single units. The structure of a realization is a theorem-level fact here (finite exact check, dim 16); its use as a null on data still rests on T4.
