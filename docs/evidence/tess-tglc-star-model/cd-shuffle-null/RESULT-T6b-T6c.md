# Result: T6b (dim 512) and T6c (partner sums against Levratti ZD(n))

Predictions: PREDICTION-T6b-dim512.md and PREDICTION-T6c-levratti.md, both written before their runs. Scripts: t6_levels.py at dim 512, and t6c_partners.py. Evidence class: finite exact check.

T6b holds at dim 512:
- 124542 of 130305 pairs have C != 0, and they equal the two-term annihilator set.
- The blocks are low 29886, straddle 64770 and high 29886.
- Every entry of C lies in {-2, 0, 2}.
- The defect spectrum is palindromic under d -> 504 - d: 4236 at both 8 and 496, 3480 at both 16 and 488. The top class, 4998 at d = 504, stands unpaired.
The recursion Z(N) = 2 Z(N-1) + (2^(N-1) - 1)(2^(N-1) - 2) now holds at N = 4 to 9.

T6c and T6d hold at dims 16 to 128 (PREDICTION-T6c-levratti.md, PREDICTION-T6d-perpair.md; scripts t6c_partners.py and t6d_perpair.py):
- Per pair (t6d_perpair.py, every pair and both signs t, finite exact check with floating rank of an integer matrix): nullity(L_x) for x = e_i + t e_j equals the two-term partner count m(i, j) and equals d(i, j)/2. Each partner e_k + s e_l with s = -t s(j,k) s(i,l) lies in ker L_x. 0 mismatches.
- The partners have pairwise disjoint supports, since the pairs {k, k XOR i XOR j} partition the indices. So they are independent, and with the nullity equality they span ker L_x: the kernel of left multiplication by a two-term element is spanned by its two-term annihilators.
- Summed: 2 x the sum of m equals 336, 5040, 52080 and 468720. t6d_perpair.py reads the "counted" values of gororoba-quantum docs/evidence/cd-zero-divisor-count/zd_count.json (sha256 4258b7af...) and compares them; Levratti Def. 2.3 and Thm 7.16 give the same values.

The partners per pair are:

```
dim 16:  {4: 42}
dim 32:  {4: 84, 8: 84, 12: 126}
dim 64:  {4: 252, 8: 168, 12: 168, 16: 168, 20: 168, 24: 252, 28: 342}
dim 128: {4: 684, 8: 504, ..., 56: 684, 60: 870}
```

The Lean proof covers the totals at every level, through the nullity reading.
- gororoba-math lean/GororobaMath/CayleyDickson/AlignedPairTotal.lean (sha256 ce3c77b9..., last changed in gororoba-math commit f68ce1c6a961, read at gororoba-math HEAD 6b1982f569ba) defines alignedPairTotal k as the sum, over ordered nonzero distinct index pairs, of the nullity alignedPairCount of left multiplication by e_i + e_j.
- It proves alignedPairTotal_succ, T(k+1) = 2 (2^k - 1)(2^k - 2)(2^k - 4), at every k. alignedPairTotal_four, _five and _six give the values 336, 5040 and 52080.
- Its header states that reading the total as a count of zero-divisor pairs is not proved there.
- The per-pair identity above supplies that reading at dims 16 to 128: the ordered sum of nullities equals 2 x the sum of m. The Lean total then equals the two-term annihilator count, and t6d checks this at those dims only.
- The same header records the doubling recursion of the per-pair nullity, alignedPairCount_succ_cases: 2 N(a, b) in the same-half cases, and 2^k - 4 - 2 N(a, b) in the different-half cases for nonzero distinct low parts. That recursion is the candidate route to a proof of Z(N) and of the palindrome.

Agreement with published counts (de Marrais, read through the arXiv texts):
- 42 assessors at dim 16 (math/0011260, abstract).
- 294 at dim 32: 252 new plus 42 inherited (math/0207003, section 2, p. 13).
- No published total was found for dims 64 and up.
- gororoba-math rocq/open/verified/C468_EmanationTable.v (sha256 784179fe...) proves zd_planes_are_assessors: 42 of the 105 sedenion planes.

Consequences:
- For the shuffle null: a two-term realization at the time-bin level (dim 256) loses exactly as many directions as its element has two-term annihilators. The 2499 pairs with none are the valid two-term realizations.

Proof status: the per-pair identity, the recursion Z(N) = 2 Z(N-1) + (2^(N-1)-1)(2^(N-1)-2) (equivalently Z(N) = 2^(2N-1) - (6N-3) 2^(N-2) - 2) and the palindrome are theorems of gororoba-math, read through the bridges d = 2N and m = N. RESULT-T6e-proof-map.md gives the theorem names, file digests and commits.
