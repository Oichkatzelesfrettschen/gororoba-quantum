# Result: the defect formula is a proved closed form; the associator count is an open lemma

Addendum to RESULT-T6e-proof-map.md.

Defect formula, settled by an existing proof:
- The fitted formula says d(i, j) depends only on N, x = i XOR j and V = max(v2(i), v2(j)), with d = sum over k < K of (-1)^k (2^N - 2^(N+2-p_k)).
- gororoba-math lean/GororobaMath/CayleyDickson/AlignedPairClosedForm.lean (sha256 869d420898d9..., commit bf282603b) defines closedForm k i j = 4 * sum over t in [3, k) of 2^(k-1-t) * clearedXorParity i j t.
- It proves alignedPairCount_eq_closedForm: alignedPairCount k i j = closedForm k i j, for all k, i and j.
- A transcription of closedForm agrees with the fitted formula through d = 2 alignedPairCount on all 349,440 ordered pairs at N = 4 to 9 (finite check by a lookup agent, on its transcription rather than the Lean kernel).
- So the fitted formula is a restatement of a proved theorem, and the held-out confirmation at dims 256 and 512 confirms the transcription, not a new law.

Associator count, open:
- Exploratory finite check, N = 5 to 9, 0 mismatches, no prior prediction. For nonzero distinct a, b in level N-1, the number of basis units x with (e_a e_x) e_b = e_a (e_x e_b) equals 4 + 2 alignedPairCount(N-1, a, b).
- alignedPairCount_cons_mixed_add (AlignedPairEndpoints.lean, sha256 3028677d7a91..., commit 7a46082d0) proves alignedPairCount(k+1, cons I a, cons J b) + 2 alignedPairCount(k, a, b) + 4 = 2^k for I != J.
- Together they make the conjecture equivalent to this: the straddle nullity alignedPairCount(k+1, cons I a, cons J b) equals the number of x in level k with (e_a e_x) e_b != e_a (e_x e_b).
- A Lean lookup of AnticommutingAssociator.lean (sha256 b5f8ffb2c8a3...) finds the associator sum identity associator_e_add_associator_e_swap and no count. Its search for further associator files did not complete.
- Status: conjecture. Falsifier: one pair at any level where the counts differ. Next step: a prediction record, then a check at N = 10 and 11, then a Lean statement beside alignedPairCount_cons_mixed_add.
- Physical reading, a hypothesis only: the straddle nullity would measure how far left multiplication by a doubled pair fails to factor through the lower level, as a count of non-associating basis triples.
