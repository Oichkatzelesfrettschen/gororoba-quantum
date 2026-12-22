# Review record: exact checks of maps on a sedenion annihilator

Pull request 1355, branch `archive/annihilator-differential`, tier T3 by size after the first commits. Two readers read one brief at 40bbfd25f: `agy` on gemini-4-neon-low, which ran exact computations of its own, and the free `opencode-go/subq-savant-1.4-free` reader, which could not run code.

| Claim | agy | Savant | Disposition |
|---|---|---|---|
| 1. Each [E] sentence is checked with the same normalization | false for the complex family | false in part | fixed |
| 2. Ten identities prove the real family | holds, with proof | holds, with proof | holds |
| 3. The complex family covers every orthogonal pair | false, counterexamples | unproven | fixed, see 1 |
| 4. The transport checks | holds; all 14 derivations checked on the sedenions | holds | holds |
| 5. No private detail | holds | holds | holds |

## Findings and dispositions

1. agy 1 and Savant 3, the spectrum 3 +- sqrt(1 + 8 s^2) belongs to some orthogonal pairs only; for the first and fourth basis vectors it is 4(1 +- s), 2(1 +- s): valid. The script now proves the law for every orthonormal pair, x^2 - (6 +- 2 u s) x + 8 (1 - s^2) with u = w03 - w12, by reduction modulo the norm and Pluecker relations. Both readers' pairs are the cases u = 0 and u = 1, and a test separates them.
2. agy 2 and Savant 4, the Laplacian is computed at one b: fixed in the text. The real family carries it to every real b of the same length, since d_b has square 0 and d_b^T d_b and d_b d_b^T share their nonzero eigenvalues; the image is K for each b.
3. Savant 1, the anticommutator check compares 16 entries with 8: refuted. The two associators are lists of 8 and their sum is a list of 16; the check runs over 784 cases, and a test shows that the opposite sign fails.
4. agy and Savant 2, the 72 cells of the overflow tables and the isotropy of K are recorded: fixed, both are cited.

5. The Advisor: the coordinates w_ij carried a factor 1/2 that the test did not use: fixed. The selection of the batch and its exploratory status were not stated: fixed.

6. grok, high effort, on 0059ced05: the reduction, the ideal and the coordinates of u hold, with controls of its own off the quadric and on split and generic pairs. One word fixed: at |s| = 1 two of the roots are 0, so the text no longer calls all of them nonzero. It places K in two further notes and finds the maps d_b in none.

7. The hosted Codex round, two loops over independent items ran serially: fixed in the merge commit 8b7a8d038, both run through `parallel.py`. Their serial times were 199 ms and 179 ms on the build host, above the 100 ms floor. `real_family` and `transport` also loop over independent items and stay serial under the floor, at 5 ms and 45 ms.

## Measured

The script exits 0 in 3 s. Eight tests pass. ruff and mypy: clean.
