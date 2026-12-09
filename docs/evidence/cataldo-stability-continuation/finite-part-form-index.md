# Negative index of the finite-part form, and the threshold neighborhood

Status: exact derivation over the symbolic record [throat-structure.json](throat-structure.json) (producer
[throat_structure.py](throat_structure.py), SymPy). No numerical run tests a prediction here. Item 6 of the successor
row closes with a lemma that bounds the count of non-real even pairs; item 5 closes with a stop report.

## The form

An even mode X(y) of c2 X'' + c1 X' + c0 X = lambda (-d) X, lambda = s^2, satisfies the Sturm-Liouville equation
(p X')' + p (c0/c2) X = lambda p rho X with p = exp(int c1/c2) and rho = -d/c2. `regularized_norm` in
`scripts/cataldo_stability_continuation.py` evaluates the finite part

N_fin[X] = lim_{y0 -> 0} [ int_{y0}^inf p rho |X|^2 dy - A / y0 ],  A = lim y^2 p rho |X|^2,

with p normalized as y^-2 exp(int_0^y (c1/c2 + 2/t) dt). N_fin[X, Z] is its polarization.

## Exact facts (the record, at the 14 counted C and C*)

1. rho = 4 y^2/3 + 16/9 at every closure, so rho >= 16/9 > 0.
2. c1/c2 = -2/y + R(y) with R odd and regular (R/y -> -479/60 at C = 16/5), and c2 has no zero for y > 0, so
   p = y^-2 (1 + O(y^2)) > 0.
3. c0/c2 is finite at the throat (7/5 at C = 16/5).

The record also finds c2 and d free of C, and c1 and c0 affine in C through all 15 closures. An affine expression that
has a property linear in it (a zero even part, a fixed 1/y coefficient, a finite throat value) at two values of C has it
at every C, so facts 1 to 3 hold for every real stiffness C.

## Lemma 1: the two-mode Lagrange identity

For decaying even modes X and Z, regular at the throat, with eigenvalues lambda and mu: (lambda - conj(mu)) N_fin[X, Z]
= 0.

The throat is a regular singular point with indices 0 and 3. A regular even mode is X = X0 (1 + x2 y^2 + O(y^4)), and
the y^2 order of the equation gives x2 = (q0 - lambda rho0)/2 with q0 = c0/c2 (0) and rho0 = 16/9. Then
p (X' conj(Z) - X conj(Z')) = -(lambda - conj(mu)) rho0 X0 conj(Z0) / y + O(y), and its 1/y part cancels the A/y0
subtraction of the polarized finite part exactly. The outer boundary term vanishes for decaying modes. With Z = X the
identity is the one `regularized_norm` states: a non-real eigenvalue has N_fin = 0.

## Lemma 2: at most one negative square

On the hyperplane X(0) = 0, a regular even X is O(y^2) at the throat, so A = 0 and N_fin[X] = int p rho |X|^2 dy > 0
for X != 0 by facts 1 and 2. A subspace on which N_fin <= 0 meets that hyperplane only in 0, so its dimension is at most
one.

## Consequence for the even modes

Let S(C) collect the eigenvalues of decaying even modes regular at the throat that are non-real with Im(lambda) > 0, or
real with N_fin <= 0. Each eigenspace is one-dimensional, since the throat admits one regular even solution (indices 0 and 3; the index-3
solution is odd). For two distinct
elements lambda and mu of S(C), lambda - conj(mu) != 0, so Lemma 1 makes N_fin[X, Z] = 0; each diagonal entry is 0
(non-real, Lemma 1) or <= 0 (real, by membership). N_fin is then <= 0 on a two-dimensional span, against Lemma 2.
Therefore S(C) has at most one element:

- at most one non-real pair of even s^2 exists at each such C;
- a non-real pair and a real growing mode with N_fin <= 0 never coexist at one C. H4 measures N_fin = -4.083 for the
  threshold mode at C*, and `continuation.json` retains -4.1064 for the real growing mode at C = 16/5 (both double
  precision; [threshold-hypotheses.md](threshold-hypotheses.md)), so no non-real even pair exists at those C. The norm
  at C = 13/4 is not retained, and the exclusion there rests on its sign;
- real growing modes with N_fin > 0 are outside the bound; [even-root-count.md](even-root-count.md) counts none in its
  rectangle at its 14 sampled C.

Reach: the lemma uses only eigenvectors, so the Pontryagin-space completion and the self-adjointness of a closed operator
in the original item-6 wording are not needed for the count, and both stay unproved. The argument is the standard
indefinite-inner-product lemma (a nonpositive subspace has dimension at most the negative index), made concrete by the
exact positivity of rho and p; its novelty is the throat bookkeeping, not the lemma.

## Item 5, the implicit-function neighborhood at C*: stop report

Attempt: an implicit-function radius for the matching function F(kappa, C) at (0, C*), kappa the outer momentum
proportional to s, large enough to reach C = 105/32 (105/32 - C* = 0.0042).

Obstruction:
- The matching bracket is Q - P c_mu kappa^(2 mu) g(kappa) with Q and P analytic in (s^2, C)
  ([threshold-expansion.md](threshold-expansion.md), "Matching"). The kappa^2 ln kappa term of ln(B/A), gamma = +0.514
  at C* ([kappa2-log-extraction.md](kappa2-log-extraction.md)), enters it only at order kappa^(2 mu + 2) ln kappa. The
  half-sheet continuation F+ is C^2 on a neighborhood of (0, C*), since mu = 2.451 > 2, and under H1 and H2 the
  implicit function theorem gives one local root curve (threshold-expansion.md, "Continuation"). A Newton-Kantorovich
  radius is therefore available in principle.
- Its size needs enclosed values of Q, P and their first and second derivatives on a neighborhood that reaches
  C - C* = 0.0042 and abs(s^2) = 1.1e-3, and a bound on the remainder of g beyond first order. The inner problem runs in
  double precision only, and the outer remainder is the open part of item 2
  ([outer-tail-remainder-bound.md](outer-tail-remainder-bound.md)), so the radius cannot be bounded yet.
- Reduction by the consequence above, where facts 1 to 3 hold at each C used: the non-real pair is then unique if it
  exists. W(s, C) is analytic in s and continuous in C, so by Hurwitz's theorem on a compact region the tracked pair at
  105/32 continues toward C* unless it (a) reaches the real s^2 axis as a double real root, (b) leaves Re(s) > 0
  through the continuum edge Re(s) = 0 at a nonzero point, (c) escapes to infinity, or (d) converges as C -> C*+ to a
  point other than s = 0, such as a real growing mode of positive finite-part norm, which lies outside S(C*). A family
  with one pair at every parameter can lose it through infinity (t^2 s^4 + 1 = 0 at t -> 0, review example), so (c)
  needs a uniform bound on |s|. Branch identity therefore needs an enclosed Im(s^2) != 0 on (C*, 105/32), a uniform
  root bound, and the limit s -> 0 at C*; facts 1 to 3 hold at every C. The double-precision tracker resolves Im(s^2) only above about 1e-10 (the C = 82/25 endpoint
  check), so the reduction stays open.

Next discriminating step: a validated (interval or Arb) inner integration for Q, P and their derivatives at C*, with
item 2's remainder bound, for a Newton-Kantorovich radius; or an enclosed Im(s^2) on a cover of (C*, 105/32) with a
uniform root bound.
