# Result: T6 statements mapped to the gororoba-math proofs

Evidence classes: the Lean theorems are machine-checked proofs, read at gororoba-math HEAD 6b1982f569ba. Each file was searched for sorry, native_decide and axiom, and none was found; this note does not restate the build verdict. The bridges B1 and B2 are short proofs given here, plus finite exact checks to dim 512. The proof agent's checks are in the ignored review directory: twoterm_checks.py, with a transposed-sign control that fails as intended.

The Lean count N(i, j) = alignedPairCount, the nullity of left multiplication by e_i + e_j, is the object every T6 statement reduces to.

Bridges from the shuffle-null quantities to N:
- B1, d = 2N (proof). Row a of C = L_i L_j^T + L_j L_i^T has at most one nonzero entry, at column a XOR i XOR j. Its value is s(i, a^i) s(j, a^i) + s(j, a^j) s(i, a^j), which is nonzero exactly when position a is aligned in the sense of gororoba-math lean/GororobaMath/CayleyDickson/TwoTermRecursion.lean (sha256 74ba80832628..., commit 12e22fcde). So d = alignedCount, which alignedCount_eq_two_mul gives as 2N. Finite check: all pairs at dims 8 to 512.
- B2, m = N (proof). The two-term partners e_k + s e_l of x exist exactly at the aligned pairs {k, k XOR i XOR j}. The pair {0, i XOR j} is never aligned, so k = 0 drops out. The partner sign is s = -t s(i,k) s(j,l), the same set for both t. t6d_perpair.py checks m = nullity = d/2 per pair at dims 16 to 128.

T6 statements and their proofs:

| T6 statement | Lean theorem | File |
|---|---|---|
| Straddle pairs (i < H <= j) fail exactly when j = H or j = i + H, for N >= 4 | alignedPairCount_cons_mixed_eq_zero_iff (hypothesis 3 <= k) | gororoba-math lean/GororobaMath/CayleyDickson/AlignedPairEndpoints.lean (sha256 3028677d7a91..., commit 7a46082d0) |
| Both-low and both-high blocks each contribute Z(N-1) | alignedPairCount_succ_of_msb_eq (N doubles on equal top bits) | gororoba-math lean/GororobaMath/CayleyDickson/TwoTermRecursion.lean (sha256 74ba80832628..., commit 12e22fcde) |
| Z(N) = 2 Z(N-1) + (H-1)(H-2) | zeroCount_succ: the ordered count of N = 0 pairs, zeroCount(k+1) = 2 zeroCount(k) + 6(2^k - 1), with Z = all pairs - zero pairs | gororoba-math lean/GororobaMath/CayleyDickson/AlignedPairEndpoints.lean (sha256 3028677d7a91..., commit 7a46082d0) |
| Kernel dimension of L_x equals N (equal to d/2 by B1) | finrank_ker_mulLeft_e_add_e (2 left-regular) and its CharZero form | gororoba-math lean/GororobaMath/CayleyDickson/TwoTermNullity.lean (sha256 1883dbac014e..., commit 2e99ee543) |
| Palindrome n(d) = n(D-8-d), top class unpaired | alignedPairCount_add_flip (N + N' + 4 = H under the flip of the top bit of j), multiplicity_mirror, alignedPairCountMultiplicity_succ_top | gororoba-math lean/GororobaMath/CayleyDickson/AlignedPairSpectrum.lean (sha256 56c1ec2b04ed..., commit bf282603b), gororoba-math lean/GororobaMath/CayleyDickson/AlignedPairEndpoints.lean (sha256 3028677d7a91..., commit 7a46082d0) |
| Sum of nullities, 336, 5040, 52080 and T(k+1) = 2 (2^k-1)(2^k-2)(2^k-4) | alignedPairTotal_succ and _four, _five, _six | gororoba-math lean/GororobaMath/CayleyDickson/AlignedPairTotal.lean (sha256 ce3c77b91d59..., commit f68ce1c6a) |

Closed form: Z(N) = 2^(2N-1) - (6N-3) 2^(N-2) - 2. It follows from the recursion with Z(3) = 0, gives 42 to 124542 for N = 4 to 9, and equals the longer form in RESULT-T6.md.

Defect formula (finite exact check, N = 4 to 9; a fit on dims 16 to 128, then held out at 256 and 512, with the prediction written before those runs):
- d(i, j) depends only on N, x = i XOR j and V = max(v2(i), v2(j)), where v2 is the 2-adic valuation.
- Equivalent recursion: same-half pairs give 2 d_{N-1}, and straddle pairs (i, H + j') with j' outside {0, i} give D - 8 - 2 d_{N-1}(i, j'). This is the content of alignedPairCount_add_flip read through B1.
- de Marrais's strut constant S alone does not fix d (constant in 12 of 255 classes at dim 512); (S, V) does.

What T6 adds beyond the proofs:
- B1 links the proved nullity N to the orthogonality defect of a two-term shuffle-null realization.
- So the count of invalid realizations at each level is a proved theorem, and a realization's loss of directions is d/2 = N.
- The T6 scripts replay the proved counts as finite checks; they add no new count.

Exploratory, unproved: the number of x in A_(N-1) with (e_a e_x) e_b = e_a (e_x e_b) is 4 + d_(N-1)(a, b), at N = 5 to 9 (0 mismatches, no prior prediction). gororoba-math AnticommutingAssociator.lean is the place to look for an existing proof.
