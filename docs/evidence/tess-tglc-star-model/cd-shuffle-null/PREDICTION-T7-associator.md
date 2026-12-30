# Prediction: associator count against the aligned-pair nullity (written 2026-12-22T03:49:23.945Z, before the run)
Claim (conjecture, RESULT-T6f): at level dimension M = 2^(N-1), for every pair of nonzero distinct indices a, b < M, the number of basis x < M with (e_a e_x) e_b = e_a (e_x e_b) equals 4 + d_M(a, b). Here d_M is the defect of t6_levels.defect_rows at dimension M (2 x alignedPairCount).
Fresh levels: M = 512 and M = 1024 (N = 10 and 11). The exploratory check covered M = 16 to 256.
Control: the same count with the sign table transposed must fail at M = 16. That shows the check can fail.
Against: one pair at M = 512 or 1024 where the counts differ.
