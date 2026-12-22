# Review record: exact dimensions of the eigenvalue-one eigenspace on A_5

Pull request 1374, branch `archive/eigenvalue-one-witnesses`, tier T2. Two readers read one brief at 42382a67: `agy` on gemini-4-neon-low, which recomputed the values with its own Cayley-Dickson product in SymPy, and the free `opencode-go/subq-savant-1.4-free` reader, which could not run code.

| Claim | agy | Savant | Disposition |
|---|---|---|---|
| 1. Six characteristic polynomials and dimensions | holds, recomputed by another route | consistent; the element of A_3 proved | holds |
| 2. Trace exclusion of 28 and the two patterns for 20 | holds | holds | holds |
| 3. The two constructions in A_6 | holds, recomputed | hypotheses proved | holds |
| 4. Cause of the failing composition | holds, recomputed | cause proved | holds |
| 5. Counts and scope of the first paragraph | holds | arithmetic holds | false, see Advisor 1 |
| 6. Privacy, novelty and attribution | false on one point | two reservations | fixed |

## Findings and dispositions

1. agy, the exclusion of 2^n - 4 is recorded in claim C-1627 of gororoba-open and was not cited: fixed. The Rocq theorem behind the claim proves the integer step from the two cited facts, and the text says so.
2. Savant, the identity of Eig_1(a) with the alternator is stated without support: fixed, a one-line proof for imaginary a stands in the text.
3. Savant, the reported set of dimensions in A_5 is attributed to the wrong paper: fixed, it is Remark 4.5 of math/0511691.
4. Savant, the head of the note says that every [E] value comes from one script: fixed, each section names its own.
5. Savant, the script compares constants with one construction: boundary for the script; agy's recomputation is the second route.
6. Savant, the 158 verdicts stand in the private export: boundary, the section says so.

## The Advisor

It read the head 5cb55956 with the dispositions above and confirmed 2, 4, 5 and 6.

1. "Three that bear on the repositories, and none" used a criterion narrower than the recorded prediction: fixed. The text gives the counts under the recorded definition, 41 and 6, names the deviation, and marks the narrower criterion as chosen after reading. Batch 3 tests it.
2. "The same paper" pointed at math/0511691 after disposition 3: fixed, Question 9.2 is in 0905.2987.
3. "C-1627 proves" overstates a claim whose theorem holds the integer step alone: fixed, see 1 above.
4. The serial loops need a recorded time: `witnesses` took 119 ms and `level_six` 451 ms on the build host, above the 100 ms floor, so both run through `parallel.py`.

## Measured

The script exits 0 and five tests pass. ruff, mypy, the link check and the spelling check: clean.
