# Predictions for the zero-divisor clock of A_5

Written before the producer exists. The [spectral-clock record](../a5-spectral-clock/README.md) rejects the clock of
e_1 as a test of the multiplication and names the operand e_1 + e_10 as the successor. Convention:
`gororoba_quantum/cd_core.py`; x *_t y = (xy + yx)/2 + t (xy - yx)/2; A = L^(t)_(e_1), B = L^(t)_(e_b) with b = 10
(a zero divisor e_1 + e_10) or b = 9 (an invertible control), G = A + B; survival of a basis input e_j is
<e_j, exp(theta G) e_j>^2. Parameters t in {1, 2, -1, -2, 1/2}; the delay of the numerical statements is theta = 1/4.

Closed forms below were evaluated in ball arithmetic before this file was committed; no matrix was built.

## Algebra (exact, rational arithmetic)

- **Z1, blocks.** For b = 9 and b = 10 the eight sets {j, j xor 1, j xor b, j xor 1 xor b} are invariant under A and
  B at every t. Falsifier: a nonzero entry of A or B between two blocks.
- **Z2, commutation.** For b = 10, A and B commute on the four blocks with the bit of value 4 set and anticommute on
  the three others that do not contain e_0. For b = 9 they anticommute on the seven blocks that do not contain e_0.
  On the block of e_0 they anticommute for t = +-1 and neither commute nor anticommute for t^2 != 1, where
  {A, B} e_b = (t^2 - 1) e_1. On every block without e_0, A^2 = B^2 = -t^2. Falsifier: another pattern.
- **Z3, survival laws.** At the input e_4: G^2 (G^2 + 4 t^2) e_4 = 0 with spectral weights 1/2 and 1/2 for b = 10,
  so the survival is cos^4(t theta); (G^2 + 2 t^2) e_4 = 0 for b = 9, so the survival is cos^2(sqrt 2 t theta). At
  the reference input e_0: (G^2 + 2) e_0 = 0 for both operands and every t, so the survival is cos^2(sqrt 2 theta).
  Falsifier: a nonzero vector in one of the three identities, or another weight.
- **Z4, series.** Both survivals at e_4 are 1 - 2 t^2 theta^2 + c t^4 theta^4 + ..., with c = 5/3 for b = 10 and
  c = 4/3 for b = 9: the difference of the quartic coefficients is 1/3 at t = 1 and 16/3 at t = 2.
- **Z5, sign of t.** The identities of Z3 and the block matrices of G^2 agree at t and -t, so survival cannot
  separate t from -t.

## Product formula (exact identities, then simulated values)

S_n(theta) = (exp(theta A / 2n) exp(theta B / n) exp(theta A / 2n))^n, built from A and B alone.

- **Z6, commuting block.** For b = 10 on the block of e_4, S_n(theta) = exp(theta G) at every n, since A and B
  commute there. Checked at a rational rotation.
- **Z7, anticommuting block.** On a block without e_0 where A and B anticommute, with alpha = t theta / n one step
  is cos^2(alpha) + sin(alpha) cos(alpha) A/t + sin(alpha) B/t (a polynomial identity in cos and sin, checked at a
  rational rotation), so the n-step survival of a basis input is cos^2(n arccos(cos^2(t theta / n))).
- **Z8, one step returns no contrast.** At n = 1 the b = 9 arm at e_4 has survival cos^4(t theta), the law of the
  b = 10 arm: the one-step contrast is exactly zero at every t and theta, and the whole contrast is an effect of
  the product-formula order. Falsifier: a nonzero one-step contrast.
- **Z9, contrast at theta = 1/4.** The ideal contrast cos^4(t theta) - cos^2(sqrt 2 t theta) is 0.0012068 at t = 1
  and 0.0151610 at t = 2. The contrast of S_n is cos^4(t theta) - cos^2(n arccos(cos^2(t theta / n))), and its
  error is that of the b = 9 arm alone.
- **Z10, budget.** The absolute error of the contrast is strictly below 0.00030 from n = 2 on at t = 1 (error
  0.00029972 at n = 2, a margin of 2.8e-7) and from n = 7 on at t = 2 (0.00029721 at n = 7, a margin of 2.8e-6), and
  above it at n = 1 (t = 1) and n = 6 (t = 2). The operating step count is n = 8 for both t, fixed here: errors
  0.0000187 and 0.0002275. The inequalities are decided by enclosures at 256 bits. Falsifier: an enclosure on the
  other side of the budget, or one that straddles it.
- **Z11, reference under the product formula.** The block of e_0 is the mutated quaternion algebra on
  1, e_1, e_b, e_1 e_b for both operands, so the n-step survival of e_0 is the same for b = 9 and b = 10 at every n
  and t. No closed form is claimed for it. Hypothesis from the first-order correction of the symmetric formula: its
  error is near 3.0e-4 (1 + 3 t^2) / n^2 at theta = 1/4 (1.9e-5 at t = 1 and 6.1e-5 at t = 2 for n = 8), to be read
  within a factor of two. The budget of Z10 binds the contrast and not the reference.

## Controls

The reading of "single-plane echo mutation" as a two-sided orientation flip of one plane of L_(e_1) is this
record's interpretation. A one-sided flip makes L_(e_1) non-skew, so it defines no evolution.

- **Z12, plane of e_4.** Reversing e_1 e_4, e_4 e_1, e_1 e_5 and e_5 e_1 keeps A skew and exchanges commutation
  with anticommutation on the block of e_4 for both operands: the b = 10 arm reads cos^2(sqrt 2 t theta), the b = 9
  arm cos^4(t theta), and the contrast changes sign exactly. The reference at e_0 is unchanged.
- **Z13, plane of e_2.** Reversing e_1 e_2, e_2 e_1, e_1 e_3 and e_3 e_1 leaves the survival at e_4 and e_0
  unchanged for both operands. At t = 1 the echo L_(e_1) L_(e_b) L_(e_1)^T L_(e_b)^T changes sign on the four
  inputs of the block of e_2 and nowhere else.
- **Z14, a product away from the operands.** Reversing e_2 e_4 and e_4 e_2 changes neither A nor B.
- **Z15, the echo away from t = 1.** At t = 2 the word A B A^T B^T is not orthogonal: on a block without e_0 it is
  +-t^4 times the identity.

## What the record can and cannot claim, stated before the run

- The b = 10 arm at e_4 is two commuting rotations by t theta. The contrast is commutation against anticommutation
  on one block, the sign the echo reads there. Any pair of anticommuting quaternion units gives the law of Z7;
  what belongs to A_5 is which blocks commute.
- t enters A and B. The record can show that the composed operator has the predicted spectrum of a supplied B_t;
  it recovers no unknown t. That test needs a multiplication operation supplied separately, with its setting
  hidden from the readout.
- Exact algebra and simulation only; no circuit and no hardware.
