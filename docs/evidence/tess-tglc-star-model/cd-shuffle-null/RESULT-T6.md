# Result: T6 (prediction: PREDICTION-T6.md; script t6_levels.py)

The check is exact. It runs cd_core.cd_sign at dims 8 to 256, over every pair i < j among 1 to dim - 1:

```
dim 8:   0 of 21 pairs with C != 0;      two-term annihilator 0;      sets equal
dim 16:  42 of 105;   straddle 42;                                defect {8: 42}
dim 32:  294 of 465;  low 42, straddle 210, high 42;             defect {8: 84, 16: 84, 24: 126}
dim 64:  1518 of 1953; low 294, straddle 930, high 294
dim 128: 6942 of 8001; low 1518, straddle 3906, high 1518
dim 256: 29886 of 32385; low 6942, straddle 16002, high 6942
```

Verdicts:
- T6-1 holds: C = 0 for all 21 octonion pairs.
- T6-2 holds: 42 sedenion pairs.
- T6-3 holds at every dim: (L_i + t L_j)/sqrt 2 fails to be orthogonal exactly when e_i + t e_j has a two-term annihilator e_k + s e_l. The script reads that from the closed condition s(i,k) s(j,l) = s(i,l) s(j,k) with l = k XOR i XOR j.
- T6-4 holds: every entry of C lies in {-2, 0, 2} at every dim. Direct eigenvalues of A A^T lie within 4.4e-16 of {0, 1, 2} up to dim 32, with 0 and 2 each of multiplicity d/2.
- T6-5: H-a fails. The straddling pairs alone equal its numbers (210, 930, 3906, 16002), but the total also holds two copies of the level below. H-b predicted only the inherited lower copy ("both low"). The "both high" block equals the lower level too, which H-b did not state.

Measured law (finite exact check, N = 4 to 8): Z(N) = 2 Z(N-1) + (2^(N-1) - 1)(2^(N-1) - 2), with Z(3) = 0, in closed form
Z(N) = 2^(2N-1) - 2^(N+2) - 3 (N - 3) 2^(N-1) + 2^(N-2) - 2.
Recursion, closed form and the complement count (orthogonal pairs) printed by the check: {3: 0, 4: 42, 5: 294, 6: 1518, 7: 6942, 8: 29886} {4: 42, 5: 294, 6: 1518, 7: 6942, 8: 29886} {4: 63, 5: 171, 6: 435, 7: 1059, 8: 2499} {4: 63.0, 5: 171.0, 6: 435.0, 7: 1059.0, 8: 2499.0}.
The orthogonal two-term pairs number O(N) = 2^(N-1) (3N - 9/2) + 3 (63, 171, 435, 1059 and 2499), so they grow like N 2^N while the zero-divisor pairs grow like 4^N. At the time-bin level (dim 256), 7.7 percent of the two-term combinations are valid null realizations.

Defect spectrum (computed, every dim 32 to 256): d takes the values 8, 16, ..., dim - 8. The counts are palindromic under d -> dim - 8 - d, and the top value dim - 8 stands unpaired as the largest class (dim 256: 1740 at both 8 and 240, 2118 at 248). A realization of top defect loses (dim - 8)/2 directions: 124 of 256 at the time-bin level.

Open, with falsifiers:
- The recursion is proved here only for N <= 8. The block mechanism (low and high copies) is a hypothesis; one more level (dim 512) or a proof would settle it. Settled: dim 512 holds (RESULT-T6b-T6c.md), and gororoba-math proves the recursion, the block mechanism and the palindrome (RESULT-T6e-proof-map.md).
- The mechanism behind the palindrome is unstated. Against it: any level where the counts break the symmetry.
