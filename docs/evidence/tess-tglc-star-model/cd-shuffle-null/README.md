# Cayley-Dickson shuffle null for the shift-and-stack search

A CCD-level test compares the largest of the 64 forward core maxima with the largest of M null core maxima. When
all 64 + M maxima are exchangeable, the forward maximum is the largest with chance 64/(64 + M): 0.5 at M = 64, the
reversed pass alone. A program-wide chance of 0.05 over 8 tests sets 64/(64 + M) = 0.05/8, so M = 10,176 null core
maxima per test. The reversed pass supplies one realization. This directory tests a family of realizations built from the
Cayley-Dickson sign table: left multiplication by a basis unit, read as an operation on time bins.

## Mechanism

- Left multiplication by e_p maps component q to index p XOR q with sign cd_sign(2^k, p, q)
  ([cd_core.py](../../../../gororoba_quantum/cd_core.py)). The mode cdP of
  [blind_search_ccd.py](../blind_search_ccd.py) search3 gives bin q the score images of bin p XOR q; cdsP also
  multiplies them by the sign. The shuffle acts after the background, on (u, f, w): the background estimate is the
  forward one, and bin q carries the background-subtracted images of bin p XOR q.
- For 2^k bins, time reversal t -> 2^k - 1 - t is XOR with 2^k - 1: the reversed pass is the unsigned top unit.
- e_p (e_p e_q) = -e_q for basis units at every level, so cd_sign(p, q) = -cd_sign(p, p XOR q): each pair of bins
  {q, p XOR q} carries opposite signs, and a signed realization sums a static residual to exactly zero, the
  pairwise cancellation of a two-term zero divisor (e_i + e_j)(e_k + s e_l) = 0 acting on bins.
- The sign matrix is Hadamard at every level from 2 to 256 (T1), so the rows are balanced and mutually orthogonal.
- At 140 bins only units p < 128 keep at least half the bins (128 or more); cd_shuffle refuses the rest. One family that
  proves exchangeable supplies 127 realizations, 8,128 null core maxima per CCD-level test: 1/128 per test and 0.0625
  over 8 tests, short of the 0.05 budget; both families together reach 0.031 only if they are also exchangeable with
  each other.

## Records

| Test | Record | State |
|---|---|---|
| T1 sign matrix Hadamard, T3 constant-source leakage | [prediction](PREDICTION-T1-T3.md), [result](RESULT-T1-T3.md), [script](t1_t3_sign_table.py) | T1 holds; T3 leakage exactly 0 (mechanism above) |
| T4 shuffle maxima against the reversed pass, CCD 3 V4 | [prediction](PREDICTION-T4.md), [pilot amendment](AMENDMENT-T4-pilot.md), [pilot result](RESULT-T4-pilot.md), [script](t4_analyze.py), [full-set amendment](AMENDMENT-T4-full.md), [erratum](ERRATUM-T4-full.md), [2-adic prediction](PREDICTION-T4-full-2adic.md), [full result](RESULT-T4-full.md), [full script](t4_full_analyze.py) | pilot: signed prediction (runs lower) fails at 0.562; unsigned 0.656 inconclusive. The 8 diagonal cores cannot decide exchangeability (sd 0.10 of the pooled mean); full set on the 56 off-diagonal cores: unsigned 0.714 and signed 0.723, both fail high (+4.5 and +4.7 sd), with core rows 4 to 7 above rows 0 to 3 by 0.8 sd (cd) and 2.3 sd (cds) in an exploratory split ([cross-card control](CONTROL-T4-cross-card.md)); the 2-adic prediction holds; neither family serves as a larger null |
| T6 two-term realizations at every level, dims 8 to 512, and partner sums against Levratti ZD(n) (exact) | [prediction](PREDICTION-T6.md), [result](RESULT-T6.md), [dim 512 and Levratti](RESULT-T6b-T6c.md), [scripts](t6_levels.py), [partners](t6c_partners.py), [per pair](t6d_perpair.py) | holds: C != 0 exactly on the two-term zero divisors; Z(N) = 2 Z(N-1) + (2^(N-1)-1)(2^(N-1)-2) for N = 4 to 9 (finite checks; the recursion, the palindrome and nullity = d/2 are gororoba-math theorems, mapped in [the proof map](RESULT-T6e-proof-map.md)); per pair at dims 16 to 128, nullity of L_x = partner count = d/2, and the partner sums equal ZD(4) to ZD(7) |
| T7 associator count (theorem) | [prediction](PREDICTION-T7-associator.md), [control amendment](AMENDMENT-T7-control.md), [result](RESULT-T7-associator-theorem.md), [closed form](RESULT-T6f-closed-form-and-associator.md), [script](t7_associator.py) | proved: #{x : (e_a e_x) e_b = e_a (e_x e_b)} = 4 + d(a, b) is gororoba-math `card_associates`; the M = 16 to 1024 runs (0 mismatches; flip35 and QRNG-seeded random-table controls 29 and 191) replay it on the cd_core table; the count does not identify the sign convention, since a transposed or basis-twisted table (`--twist`) also gives 0 mismatches |
| T5 two-term realizations against the zero-divisor corpus (exact) | [prediction](PREDICTION-T5.md), [result](RESULT-T5.md), [script](t5_two_term.py) | holds: the 42 zero-divisor pairs fail, the 63 others are orthogonal |

Each prediction and amendment was written outside the repository before the run it governs, and the commit history
shows only part of that order: PREDICTION-T4.md and AMENDMENT-T4-pilot.md precede RESULT-T4-pilot.md by 35 minutes,
while T1 to T3 and T5 entered with their results; PREDICTION-T5.md gives its write time in its first line.

## Two-term realizations (T5 settled the structure; data use open)

A sedenion zero divisor (e_i + t e_j) gives the realization (L_ei + t L_ej) u / sqrt 2, which mixes each output bin
from two input bins and annihilates the bin-pair pattern e_k + s e_l of its partner. Falsifier: the operator has a
kernel, so it is not orthogonal and does not preserve white-noise variance in every direction; its null maxima then
run low against the reversed pass. Cheapest test: the variance of the realization of white noise per output bin, then
a T4-style comparison on the same cores.
