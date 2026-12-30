# Review record: citing the Lean proofs of the norm-multiplicative bound

Pull request 1354, branch `crosswalk/norm-multiplicative-proof`, tier T1. Two readers read one brief at fc0cb8283: `agy` on gemini-4-neon-low, and the free `opencode-go/subq-savant-1.4-free` reader, which could not open the Lean files.

1. agy 1 and Savant 2, the Lean sets hold n + 5 units with e_0 and are the sets of largest size, while step 7 counts n + 4 imaginary units: fixed. The text names the map between them and says "largest" where it said "maximal".
2. agy 2, the two-term criterion is stated without distinct nonzero indices: fixed, "distinct imaginary units".
3. Both, no sentence still calls the results open: holds.
4. agy, both digests and each cited theorem name against the files: hold. The file proves Moreno's Theorem 3.3 as `NormMul.exists_eq`.
