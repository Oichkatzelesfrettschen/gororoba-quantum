# Prediction: per-pair kernel identity (written 2026-12-22T03:34:12.568Z, before the run)
For every index pair 0 < i < j < D and each t = +-1, at D = 16, 32, 64 and 128, with x = e_i + t e_j:
- the nullity of the left-multiplication matrix L_x equals m(i, j), the number of two-term annihilators e_k + s e_l (k < l), and equals d(i, j)/2, where d is the defect of t6_levels.defect_rows;
- each of the m annihilators, with s = -t s(j,k) s(i,l), lies in ker L_x;
- 2 x the sum of m over pairs equals the "counted" value in gororoba-quantum docs/evidence/cd-zero-divisor-count/zd_count.json, read by the script.
Nullity is the floating matrix rank of an integer matrix with entries 0, +-1, +-2 (numpy SVD at default tolerance).
Against: any pair or sign where the three numbers differ, or an annihilator outside the kernel.
