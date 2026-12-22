# Prediction: T6 partner sums against the workspace's exact zero-divisor totals (written 2026-12-22T03:24:45.360Z, before the run)

Reference values:
- gororoba-quantum docs/evidence/cd-zero-divisor-count/zd_count.json: ZD(4) = 336, ZD(5) = 5040, ZD(6) = 52080 and ZD(7) = 468720 (Levratti Def. 2.3, ordered pairs).
- gororoba-math lean/GororobaMath/CayleyDickson/AlignedPairTotal.lean proves the first three.

Claim: summing the T6 two-term annihilators over first factors (e_i + t e_j), i < j, t = +-1, and their partners (e_k + s e_l), k < l, gives ZD(n) at dims 16, 32, 64 and 128. Equivalently, the sum over pairs (i, j) of 2 x #{k < l : l = k XOR i XOR j, s(i,k) s(j,l) = s(i,l) s(j,k)} equals ZD(n).
At dim 16, every one of the 42 pairs has 4 partner index pairs, from C015_FourPartners.v (4 x 42 x 2 = 336).
Against: any level where the sum differs. A difference would mean either that T6's annihilator set differs from Levratti's Definition 2.3, or that the two counts differ by an ordering or sign convention, which the computation would then name.
