# Common corpus of A_5 and A_6 for independent reproductions: predictions

Written before the producer `scripts/a5_common_corpus.py` exists. The corpus is a small exact record that a second
implementation (another language, a proof assistant) reproduces: the sign tables, a few signed products, kernel
ranks, and one control pair. Convention: `gororoba_quantum/cd_core.py`, e_p e_q = cd_sign(dim, p, q) e_(p XOR q).

- **C1.** The sign table of A_5 has 496 entries equal to -1 among 1,024 (31 squares and half of the 930 ordered pairs
  of distinct imaginary units), and that of A_6 has 2,016 among 4,096. Row 0 and column 0 hold +1 only.
  Falsifier: another count, or a -1 in row 0 or column 0.
- **C2.** Left and right nullities over Q: e_1 and 1 + e_1 have 0; e_1 + e_26 has 4; e_1 + e_10 has 8; e_3 + e_20
  has 12; e_1 - e_10 + e_18 + e_25 has 16; e_1 + e_10 + 2 (e_20 + e_31) has 8. Source of the expectation: ledger rows
  A5-684 and A5-720. Falsifier: another nullity, or a left nullity that differs from the right one.
- **C3.** Every vector of the reduced kernel basis of each operand gives the zero product in A_5, and the same
  operand and vector embedded in the lower half of A_6 give the zero product there. Falsifier: a nonzero product.
- **C4, twin control.** For t = 1/2 and t = 2 the scalar mutation x *_t y = (xy + yx)/2 + t (xy - yx)/2 has the left
  kernel of A_5 at each of the five pure zero divisors of C2 (one kernel graph), while the Gram traces
  Tr(L^T L) at e_1 + e_10 are 19 and 244 against 64 at t = 1, and 19/2 and 122 against 32 at e_1 (A5-684, A5-688).
  Falsifier: a kernel that moves, or equal traces.
- **C5, rejecting control.** The indefinite twist with Q = -1 on e_10 and the identity elsewhere moves the left kernel
  of e_1 + e_10 (A5-690). Falsifier: the same kernel.
- **C6, mutant.** With the single sign of e_1 e_10 negated, the left nullity of e_1 + e_10 is no longer 8.
  hypothesis: it drops; the value is recorded, not predicted.
