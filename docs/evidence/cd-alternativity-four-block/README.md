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

1. **Reduction to the complement of C_5 = span(e_0, e_16).** Cited: BCDI Lemma 3.5 with Proposition 3.10.
   - For unit alpha in the complement and beta in C_5, M_(alpha cos t + beta sin t) = I sin^2 t + M_alpha cos^2 t.
   - So R - 32 = cos^4 t (R(alpha) - 32).
   - tr M^2 >= (tr M)^2 / d = 32, so R(alpha) - 32 >= 0, and it suffices to prove R <= 88 on the complement.
   - Exact cross-check: F = tr M_a^2 - 32 |a|^4 has no monomial in a_0 or a_16 (Q1).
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
   - Set A = |x|^2, B = |Y|^2, C = |z|^2 and D = |W|^2, with A + B + C + D = 1.
   - Bound each pair term:
     - |p|^2 |q|^2 - <p,q>^2 <= |p|^2 |q|^2;
     - 32 |x|^2 |w|^2 + 64 <x,w>^2 + 96 v^2 |x|^2 <= 96 A D, and the Y-z term likewise gives at most 96 B C.
   - So the pair part P <= 64 A B + 96 A C + 96 A D + 96 B C + 96 B D + 64 C D.
   - With s = A + B and t = C + D, that is 96 s t + 64 (A B + C D) <= 96 s t + 16 (s^2 + t^2) = 16 + 64 s t <= 32.
4. **Four-block bound.** G is linear in each block. Write it as Y^T B(x, z) W, with B(x, z) an 8 x 8 matrix bilinear in
   x and z. The claim is that its largest singular value is at most 384 |x| |z|.
   - **Symmetry.** G2 = Aut(O) acts transitively on orthonormal pairs of imaginary octonions. G is built from the
     associator and inner products, so it is G2-invariant, with u and v fixed. It suffices to take x = e_1 and
     z = cos t e_1 + sin t e_2.
   - **Exact check (E2).** B / 64 = cos t D + sin t N, with integer D and N that split into blocks on the indices
     {0}, {3}, {1, 2}, {4, 7} and {5, 6} of Y and W.
   - **The small blocks.** {0} and {3} give at most 3 and 1. {4, 7} and {5, 6} give sqrt(cos^2 t + 4 sin^2 t) <= 2.
   - **The block {1, 2}.** It is [[-3c, 2s], [-6s, c]]. With t = s^2, its Frobenius square is 10 + 30 t and its
     determinant is 15 t - 3. So sigma_max^2 <= 36 is equivalent to 1296 - 36 (10 + 30 t) + (15 t - 3)^2 =
     45 (5 t - 21)(t - 1) >= 0. That holds on [0, 1], with equality only at t = 1.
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
| Q4 (maxima 24, 32, 56) | holds: of 25,958 starts, none exceeds a bound by more than 9e-14; the best points, rounded to a 2^-24 grid, sit at or below each bound in exact arithmetic |

E1 and E2 are exploratory exact checks added after Q3 failed. They establish the replacement form and the reduced bound.

## Reading

- **Proved.** The maximum of R on the unit sphere of A_5 is 88. The proof uses three things:
  - two cited BCDI results;
  - the transitivity of G2 on orthonormal pairs;
  - two exact identities this record checks.
- **Not machine-checked.** The proof has not been formalized in Lean. PROOF-186 in the work pool carries that.
- **Open.** The analogue at d = 64 (344) and above. The block form there has more blocks, and no record tests it.

## Replay

From `gororoba_quantum/`:

```sh
"$PYTHON" -W error ../scripts/cd_alternativity_four_block.py --self-test
"$PYTHON" -W error ../scripts/cd_alternativity_four_block.py --check
"$PYTHON" -W error ../scripts/cd_alternativity_four_block.py --replay-full
```

`--check` recomputes the exact part (Q1 to Q3, E1, E2) in seconds. `--replay-full` adds the three searches, about
five minutes on eight workers. Gate `core-cd-alternativity-four-block` runs the full replay.
