# Amendment: the T7 control (written 2026-12-22T03:50:20.958Z, after the first runs)

Observed: the transposed-table control of PREDICTION-T7-associator.md gave 0 mismatches at M = 16, so it failed to fail. The fresh-level runs gave 0 mismatches at M = 256 (64770 pairs), 512 (260610) and 1024 (1045506).

Reading (exact): the transposed table is the opposite algebra, e_a * e_b = e_b e_a. Its associating count for (a, b) is the original count for (b, a), and d is symmetric, so the identity is invariant under transposition. The control was a poor known-bad input; this does not count against the claim.

Revised controls, predicted before they run: each must give mismatches at M = 16.
- C1: flip the single sign s[3][5].
- C2: replace s by a +-1 table with the same first row and column and other entries drawn from a seeded generator. The seed is the next QRNG allocation if one is used in a tracked record; this run is scratch, seed 0, labeled exploratory.
Until C1 or C2 fails, the T7 checks stand as finite checks of a tool that has not been shown able to fail.

Results of the revised controls (M = 16, 210 pairs):
- C1, the flip of s[3][5] (t7_associator.py --flip35): 29 mismatches. It fails, as predicted.
- C2, the random table, run as a scratch copy so no tracked file carries a non-QRNG seed: 182 mismatches. It fails, as predicted.

Verdict: the check can fail. The claim holds as a finite exact check at M = 16 to 1024, with 0 mismatches at every level. It is unproved, and the fresh levels 512 and 1024 were predicted before they ran.
