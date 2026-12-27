# The maximum of tr M_a^2 on A_5 is 88

[PREDICTIONS.md](PREDICTIONS.md) was committed before the first run. The record is [record.json](record.json), and
`scripts/cd_alternativity_four_block.py` produces it.

## The question

For a in A_5 (d = 32, cd_core.cd_sign), M_a = L_a^T L_a and R(a) = tr M_a^2 / |a|^4. The
[alternativity record](../cd-alternativity-moment-max/README.md) has two results:

- the integer witness e_1 + e_10 + e_18 - e_25 reaches R = 88;
- BCDI's spectral facts give R <= 104.

Its review recorded a proof sketch that R <= 88. The question here is whether that proof stands.

## The theorem

R(a) <= 88 for every nonzero a in A_5, with equality at the four-blade witnesses. So the maximum on the unit sphere is
88, the value of a top-dimensional zero divisor (BCDI Theorem 8.2).

## The proof

Four steps, each labeled with how it is established.

1. **Reduction to the complement of C_5 = span(e_0, e_16).** Exact (Q1).
   - F = tr M_a^2 - 32 |a|^4 has no monomial in a_0 or a_16, so F(a) = F(pi a) for the orthogonal projection pi onto
     the complement.
   - If F <= 56 |b|^4 on the complement, then F(a) = F(pi a) <= 56 |pi a|^4 <= 56 |a|^4. So it suffices to prove
     R <= 88 on the complement.
   - This is the content of BCDI Lemma 3.5 with Propositions 3.10 and 3.17: M_(alpha cos phi + beta sin phi) =
     I sin^2 phi + M_alpha cos^2 phi gives R - 32 = cos^4 phi (R(alpha) - 32). The exact check makes the citation a
     cross-check.
2. **Block form.** Exact identity of integer polynomials, 735 monomials, checked coefficient by coefficient (E1).
   - Coordinates: write a = (x, Y, z, W) in four octonion blocks. Y = u + y and W = v + w, with u, v real and x, y,
     z, w imaginary.
   - F is the sum of six pair terms and one four-block term:

     ```
     F = 64 (|x|^2 |y|^2 - <x,y>^2)
       + 96 (|x|^2 |z|^2 - <x,z>^2)
       + 32 |x|^2 |w|^2 + 64 <x,w>^2 + 96 v^2 |x|^2
       + 32 |y|^2 |z|^2 + 64 <y,z>^2 + 96 u^2 |z|^2
       + 96 |Y ^ W|^2
       + 64 (|z|^2 |w|^2 - <z,w>^2)
       + G
     G = 64 <[x,y,z],w> + 64 <x,z><y,w> - 384 <x,w><y,z> + 128 <x,y><z,w> - 192 u v <x,z>
     ```

   - The Y-W term expands as 96 (|y|^2 |w|^2 - <y,w>^2 + u^2 |w|^2 + v^2 |y|^2 - 2 u v <y,w>), which is
     96 (|Y|^2 |W|^2 - <Y,W>^2).
3. **Pair bound.** Elementary.
   - Set A = |x|^2, B = |Y|^2, C = |z|^2 and D = |W|^2, with A + B + C + D = 1. So |y|^2 <= B and |w|^2 <= D.
   - Drop each subtracted square. By Cauchy-Schwarz, <x,w>^2 <= A |w|^2, so the x-W term is at most
     96 A (|w|^2 + v^2) = 96 A D. The Y-z term likewise gives at most 96 B C.
   - So the pair part P <= 64 A B + 96 A C + 96 A D + 96 B C + 96 B D + 64 C D.
   - With s = A + B and r = C + D, that is 96 s r + 64 (A B + C D) <= 96 s r + 16 (s^2 + r^2) = 16 + 64 s r <= 32.
4. **Four-block bound.** G is linear in each block. Write it as Y^T B(x, z) W, with B(x, z) an 8 x 8 matrix bilinear in
   x and z. The claim is that its largest singular value is at most 384 |x| |z|.
   - **Degenerate cases.** If x = 0 or z = 0, then B = 0, so assume both are nonzero.
   - **Symmetry.** An automorphism g of the octonions is orthogonal and fixes the real axis. G is built from the
     associator and inner products, with u and v fixed, so B(gx, gz) = (1 + g) B(x, z) (1 + g)^T, which has the same
     singular values.
   - **Reduction.** Aut(O) = G2 acts transitively on ordered orthonormal pairs of imaginary octonions: the
     [Moreno result](../../notes/papers/2411.18881.md) identifies the unit sedenion zero divisors, the pairs (x_1, x_2)
     of orthogonal imaginary octonions of equal norm, with one G2 orbit G2/SU(2) = V_2(R^7), and
     [Fulton and Harris](../../notes/papers/fulton-harris-2004-representation-theory.md) Exercise 22.27* (b) gives
     the same through the stabilizer of e_1. By scaling it suffices to take x = e_1 and z = cos theta e_1 + sin theta e_2, and z parallel to x is the case sin theta = 0.
   - **Exact check (E2).** B / 64 = cos theta D + sin theta N, with integer D and N that split into blocks on the
     indices {0}, {3}, {1, 2}, {4, 7} and {5, 6} of Y and W. Write c = cos theta and s = sin theta.
   - **The small blocks.** {0} and {3} give at most 3 and 1. {4, 7} and {5, 6} are c I + 2 s J, with J a quarter
     turn, which gives sqrt(c^2 + 4 s^2) <= 2.
   - **The block {1, 2}.** It is M = [[-3c, 2s], [-6s, c]]. With q = s^2 in [0, 1], |M|_F^2 = 10 + 30 q and
     det M = 15 q - 3. The two squared singular values are the roots of p(L) = L^2 - |M|_F^2 L + det^2.
     - Both are at most 36 exactly when p(36) >= 0 and 36 >= |M|_F^2 / 2.
     - The second condition holds, since |M|_F^2 <= 40.
     - The first is 1296 - 36 (10 + 30 q) + (15 q - 3)^2 = 45 (5 q - 21)(q - 1) >= 0, which holds on [0, 1] with
       equality only at q = 1.
   - **Conclusion.** G <= 384 |x| |Y| |z| |W| <= 384 ((A + B + C + D) / 4)^2 = 24.

So F = P + G <= 32 + 24 = 56 on the unit sphere of the complement, and R <= 88.

The decomposition of the review sketch is wrong in one respect. Its four-block term "with the associator" is a five-part
form, and the associator enters with coefficient 64, not 192. The sketch's two bounds, 32 and 24, both hold.

## Results against the predictions

| Prediction | Outcome |
|---|---|
| Q1 (F free of C_5) | holds: 0 of 735 monomials touch a_0 or a_16 |
| Q2 (pair or four-block monomials only) | holds: 427 pair monomials, 308 four-block monomials, none on three blocks |
| Q3 (four-block term = 192 times the associator) | **fails**: the best order and scale leave a residual, the scale is 64, and 7 monomials carry u v |
| Q4 (maxima 24, 32, 56) | holds: of 25,958 starts, none exceeds a bound by more than 9e-14. The best points, rounded to a 2^-24 grid, sit at or below each bound in exact arithmetic. |

The starts narrow the predicted set. PREDICTIONS.md names every equal-weight four-blade of the complement, 219,240 up to
sign. The run takes the 25,088 four-blades with one unit in each block, plus the 870 two-blades. The searches support
the bounds and carry no part of the proof.

How many starts end within 1e-6 of a bound depends on the platform. A saddle start that converges on one machine can
stall on another: the pair search reached its bound from 23,373 starts on the producing host and 23,368 on a reader's.
The replay checks those counts through the verdicts, which need at least one.

E1 and E2 are exploratory exact checks added after Q3 failed. They establish the replacement form and the reduced bound.

## Reading

- **Proved.** The maximum of R on the unit sphere of A_5 is 88. The proof uses three things:
  - the transitivity of G2 on orthonormal pairs, which is cited;
  - three exact facts this record checks: Q1, E1 and E2.
  BCDI Theorem 8.2 identifies 88 as the value of a top-dimensional zero divisor, and BCDI Lemma 3.5 with
  Propositions 3.10 and 3.17 gives the reduction a second way.
- **Machine-checked.** Lean proves the bound, and that some unit attains 88, without the G2 assumption:
  `CayleyDickson.Tower.trace_gram_mul_gram_le_five` and `CayleyDickson.Tower.exists_trace_gram_mul_gram_eq_five` in
  gororoba-math `lean/GororobaMath/CayleyDickson/GramQuarticLevelFive.lean` (sha256
  23d19f774e49fe73f806f1e3d9a34e8aef3e39741bacff3ede95c13ca3a2a001, commit 53ebc0759), by a sum-of-squares certificate.
  Rocq proves the same bound as `RecursiveGram.recursive_bound` in `gororoba-math:rocq/quantum/A5QuarticOperator.v` at that commit.
  The claim `cd-alternativity-a5-maximum` of `docs/state/research_state_resolved.json` carries the digests of both.
- **The analogue at d = 64 and above.** S(64) = 344 and S(2d) = 4 S(d) - 8, by the written proof of the
  [majorization record](../cd-gram-majorization/README.md), which does not use the block form. No Lean proof covers it.

## Corrections to the alternativity record

The [alternativity record](../cd-alternativity-moment-max/README.md) keeps its bytes, since a results row pins it by
digest. Two of its sentences read more precisely as follows:

- **"Second order."** The README says the tangent Hessian has 11 eigenvalues "at zero". The record counts eigenvalues
  within 1e-6 times the bound of zero, and the largest of the 11 is 1.9e-7, at d = 64. The claim
  `cd-alternativity-moment-max` states it that way.
- **"Reading".** The README lists "the upper bound 88 at d = 32" as open. The proof above settles it, and the bound
  344 at d = 64 stays open.

## Replay

From `gororoba_quantum/`:

```sh
"$PYTHON" -W error ../scripts/cd_alternativity_four_block.py --self-test
"$PYTHON" -W error ../scripts/cd_alternativity_four_block.py --check
"$PYTHON" -W error ../scripts/cd_alternativity_four_block.py --replay-full
```

`--check` recomputes the exact part (Q1 to Q3, E1, E2) in seconds. `--replay-full` adds the three searches, about
five minutes on eight workers. Gate `core-cd-alternativity-four-block` runs the full replay.
