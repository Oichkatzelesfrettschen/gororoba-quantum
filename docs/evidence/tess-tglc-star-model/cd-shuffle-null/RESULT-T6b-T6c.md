# Result: T6b (dim 512) and T6c (partner sums against Levratti ZD(n))

Predictions: PREDICTION-T6b-dim512.md and PREDICTION-T6c-levratti.md, both written before their runs. Scripts: t6_levels.py at dim 512, and t6c_partners.py. Evidence class: finite exact check.

T6b holds at dim 512:
- 124542 of 130305 pairs have C != 0, and they equal the two-term annihilator set.
- The blocks are low 29886, straddle 64770 and high 29886.
- Every entry of C lies in {-2, 0, 2}.
- The defect spectrum is palindromic under d -> 504 - d: 4236 at both 8 and 496, 3480 at both 16 and 488. The top class, 4998 at d = 504, stands unpaired.
The recursion Z(N) = 2 Z(N-1) + (2^(N-1) - 1)(2^(N-1) - 2) now holds at N = 4 to 9.

T6c holds at dims 16 to 128. The sum over first pairs (i, j) and both signs t of the two-term annihilating partners e_k + s e_l (k < l) is 336, 5040, 52080 and 468720. These equal ZD(4) to ZD(7):
- docs/evidence/cd-zero-divisor-count/zd_count.json, Levratti Def. 2.3 and Thm 7.16;
- gororoba-math lean/GororobaMath/CayleyDickson/AlignedPairTotal.lean, which proves the first three.

The partners per pair are:

```
dim 16:  {4: 42}
dim 32:  {4: 84, 8: 84, 12: 126}
dim 64:  {4: 252, 8: 168, 12: 168, 16: 168, 20: 168, 24: 252, 28: 342}
dim 128: {4: 684, 8: 504, ..., 56: 684, 60: 870}
```

Identity (finite exact check at dims 16 to 128):
- The partner count m(i, j) equals d(i, j)/2, where d is the defect of RESULT-T6.
- d/2 is the multiplicity of eigenvalue 0 of A A^T, that is, the kernel dimension of L_x for x = e_i + t e_j.
- The m partners have pairwise disjoint supports: distinct pairs {k, k XOR i XOR j} share no index.
- So the kernel of left multiplication by a two-term element is spanned by its two-term annihilators.
- At dim 16 this is the 0-or-4 kernel of SedenionCriterion.lean (finrank_ker_mulLeft_mk_eq_zero_or_four).

Consequences:
- Levratti's totals are the sum of all defects: ZD(n) = sum over pairs of d(i, j). The defect spectrum of RESULT-T6 is the distribution of kernel dimensions, and its palindrome is a symmetry of the partner counts.
- For the shuffle null: a two-term realization at the time-bin level (dim 256) loses exactly as many directions as its element has two-term annihilators. The 2499 pairs with none are the valid two-term realizations.

Open:
- A proof of m = d/2 at every level. The equality of counts at dims 16 to 128 is a check of the claim, not a proof of it. Candidate route: lift the closed condition s(i,k) s(j,l) = s(i,l) s(j,k) to a statement about L_x in Lean, next to ZeroDivisorPairs.lean.
- A proof of the recursion and of the palindrome.
