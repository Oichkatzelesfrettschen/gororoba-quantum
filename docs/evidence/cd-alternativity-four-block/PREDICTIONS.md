# Predictions: the four-block proof sketch that R <= 88 on A_5

Committed before the first run of `scripts/cd_alternativity_four_block.py`.

## Question

The review of the alternativity maximum recorded a proof sketch that R(a) = tr M_a^2 / |a|^4 <= 88 on the unit sphere of
A_5 (d = 32, cd_core.cd_sign). It is in [the review record](../../archive/reviews/cd-alternativity-moment-max/record.md),
"The proof sketch of finding 8". The sketch has three steps:

- reduce to the orthogonal complement of C_5 = span(e_0, e_16) by BCDI Proposition 3.10;
- split F(a) = tr M_a^2 - 32 |a|^4 there into six pair terms and one four-block associator term;
- bound the pair terms by 32 and the four-block term by 384 |x| |Y| |z| |W| <= 24.

The record holds no check of any step. The present run checks each step that a finite computation can decide.

## Coordinates

a = (p, q) with sedenion halves p = (x, Y) and q = (z, W), each block an octonion of eight coordinates:

- x on indices 0 to 7;
- Y = u + y on 8 to 15, with u = a_8 real and y on 9 to 15;
- z on 16 to 23;
- W = v + w on 24 to 31, with v = a_24 real and w on 25 to 31.

On the complement of C_5, a_0 = a_16 = 0. Then x and z are imaginary.

## Method

1. Expand tr M_a^2 as an integer quartic form in the 32 coordinates: the coefficient tensor
   tr(L_m^T L_n L_p^T L_r) from the basis left matrices, summed over orderings into monomials.
2. Classify each monomial of F by the blocks x, Y, z, W it touches.
3. Compare the part of degree one in each of the four blocks with the octonion associator form
   <(e_i e_j) e_k - e_i (e_j e_k), e_l>, for each of the 24 orders of the four arguments and each signed scale.
4. Maximize the remaining part P and F itself on the unit sphere of the complement with L-BFGS. The starts are
   deterministic: every two-blade and every equal-weight four-blade of the complement, perturbed by a fixed
   cosine pattern of amplitude 1e-3, with no random generator.

## Predictions

- **Q1 (reduction, exact).** F has no monomial with a_0 or a_16. Every R(alpha + beta) - 32 equals
  q^4 (R(alpha / |alpha|) - 32) for beta in C_5, which is BCDI Lemma 3.5 with Proposition 3.10.
  Falsifier: one such monomial.
- **Q2 (block form, exact).** On the complement, every monomial of F touches at most two blocks or exactly all four,
  with degree one in each. Falsifier: a monomial that touches three blocks, or four blocks with a repeated block.
- **Q3 (four-block term, exact).** The four-block part equals c <[x, y, z], w> under one order of the arguments, with
  |c| = 192, and contains neither u nor v. Falsifier: a nonzero residual under every order and scale, a u or v
  monomial, or |c| != 192.
- **Q4 (bounds, numerical).** On the unit sphere of the complement:
  - the four-block part is at most 24;
  - the pair part P is at most 32 + 1e-9;
  - F is at most 56 + 1e-9, which is R <= 88;
  - each maximum is reached within 1e-6.

  Falsifier: an end point above any bound, confirmed in exact rationals.

## Reading of outcomes

- **Q1 to Q3 hold.** The decomposition of the sketch is exact. The four-block bound then follows from
  |[x, y, z]| <= |(xy)z| + |x(yz)| = 2 |x| |y| |z| and |x| |Y| |z| |W| <= 1/16 on the unit sphere, so the bound rests
  on the pair-part bound alone.
- **Q4 holds for P.** The pair-part bound is the open step. It goes to its own proof and to a Lean statement.
- **Q2 or Q3 fails.** The sketch's decomposition is wrong as written. The record gives the exact form that replaces it.
- **Q4 fails for F with an exact point.** The maximum on A_5 exceeds 88, and the hypothesis of the record
  docs/evidence/cd-alternativity-moment-max is refuted.

## Edit after the run (2026-12-10)

The paragraph "Q4 holds for P" named two work-pool rows. A workspace rule keeps pool ids out of tracked files of this
repository, so the names were removed. No prediction, threshold or falsifier changed. Commit 9f48ecee9 keeps the text
as first committed.
