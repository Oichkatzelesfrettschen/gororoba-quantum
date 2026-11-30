# Predictions: mechanism of the reciprocal ratio rule (ledger A5-719, pool row MATH-299)

Written and committed before any run of `offsheet_mechanism.py`. The producer reads this file's labels (P-A1 to P-A3,
P-C1 to P-C4); a deviation from a prediction is recorded as the finding and the prediction stays as written.

## Observation and rule

At an off-sheet VB x VB zero pair (P, Q) of A_5 (two points of the open VB orbit, null directions not proportional),
the record `vb-offsheet-ratio-rank.json` shows rank dmu = 26 exactly when the Gaussian product r_P r_Q of the two boost
ratios equals 1, and rank dmu = 28 at every other pair, product -1 included. The derivative is
dmu = [R_Q | L_P], a 32 x 64 matrix of rational numbers acting on (a, b) as a Q + P b (zpj.dmu_matrix); its
cokernel is coker = { lam in Q^32 : lam dmu = 0 }, of dimension 32 - rank, so 6 at rank 26 and 4 at rank 28.

The split coordinates of zero_product_jets (u in C^7, mu, v in C^7) read the output coordinate pair (y_k, y_(16+k)) as
the Gaussian number z'_k, with u = k in 1..7, mu = k = 8 and v = k in 9..15. The functional lam in coker has the
mu component (lam_8, lam_24), and pi_mu(coker) is the span of these pairs: its Q-dimension is 0, 1 or 2.

## Hypotheses

- H-codex: two pivots of dmu carry the factor 1 - r_P r_Q. Read basis-free: two of the invariant factors of dmu over a
  polynomial ring in one ratio are divisible by 1 - r_P r_Q, each once.
- H-agy: at r_P r_Q = 1 the two extra cokernel directions have nonzero mu component in the split coordinates, while
  at product -1 every cokernel vector has mu = 0.

The two hypotheses answer different questions (where the extra cokernel sits; which algebraic factor makes it appear),
so both can survive. Test A can refute H-agy only, and test C can refute H-codex only.

## Test A: dim pi_mu(coker) at one pair per ratio pair

Pairs: for each ratio pair label of the points of vb_offsheet_ratio_rank.points (axis and off-axis), the first and the
last pair in enumeration order. Exact Fraction arithmetic.

- P-A0 (control): dim coker = 32 - rank dmu at every tested pair, and the ranks agree with the 26/28 rule of the record.
- P-A1: dim pi_mu(coker) = 0 at every rank-28 pair, for every ratio pair, product -1 included.
- P-A2: dim pi_mu(coker) >= 1 at every rank-26 pair.
- P-A3 (strong form of H-agy): dim pi_mu(coker) = 2 at every rank-26 pair.

Falsifiers: one rank-28 pair with pi_mu(coker) != 0 refutes H-agy as stated; one rank-26 pair with pi_mu(coker) = 0
refutes it as well; a rank-26 pair with dimension 1 refutes only P-A3.
Predicted movement: P-A0, P-A1, P-A2 true, P-A3 true.

## Test C: invariant factors of dmu over Q[t]

Families: four VB two-terms x, x~, y, y~ with x, x~ twins (x on the u sheet, split(x~) on v equal to b split(x)),
y, y~ twins (unit b'), the four products x y, x y~, x~ y, x~ y~ zero and the null directions of x and y not
proportional. Then P(t) = x + t x~ and Q(t') = y + t' y~ satisfy P Q = 0 for every t, t', with ratios r_P = t b and
r_Q = t' b', so r_P r_Q = u t t' with u = b b'. A family is real when u = +1 or -1 and complex when u = +i or -i.
For a fixed rational t0 and Q(t0) in place of Q(t'), the matrix dmu(t) = [R_Q(t0) | L_P(t)] is linear in t over Q[t].
Its invariant factors d_1 | d_2 | ... are computed exactly over Q[t] (Smith form by fmpq_poly Euclidean elimination).
The roles of the two points also swap: the Smith form over Q[t'] at fixed t.
Per class of u, up to three families (the first, the middle and the last found in enumeration order) and the values
t0 in {2, 3, -2, 1/2, -1/3, 5}.

- P-C1 (H-codex): in a real family, the generic rank over Q(t) is 28, and the factor 1 - u t t0 divides exactly two
  invariant factors, each exactly once (the 27th and the 28th), for every family and every t0, in both roles.
- P-C2 (control, the refuted P-R2): in a real family, the factor 1 + u t t0 (the locus r_P r_Q = -1) divides no
  invariant factor.
- P-C3 (exploratory): in a complex family the quadratic 1 + t0^2 t^2 (roots t t0 = +-i, the complex roots of
  r_P r_Q = 1 when u = +-i) divides two invariant factors, and no linear factor of the form 1 - u t t0 exists over Q.
  A rank drop at a complex t is a statement about the complexified algebra A (x) Q(i), where the point is no longer a
  real point of A; the quadratic factor records which of the two Gaussian components the rank rule reads.
- P-C4 (rank agreement): at the root t = 1/(u t0) of a real family the rank of dmu is 26 and at every other rational t
  in a fixed test set it is 28, except at roots of other invariant factors, which the record lists.

Falsifiers: a real family or t0 where 1 - u t t0 divides fewer or more than two invariant factors, or divides one
of them twice, refutes H-codex in the form stated; a real family where 1 + u t t0 divides an invariant factor refutes
the control and the rule of A5-719 at that family; an absent quadratic refutes P-C3 only.
Predicted movement: P-C1, P-C2, P-C4 true; P-C3 true where a complex family exists, and recorded as not testable when
the point set holds none.

## Mutant controls (--self-test)

Each mutant must be rejected for its named reason:

1. the cokernel of the matrix with the L_P block dropped, rejected because dim coker != 32 - rank dmu (P-A0);
2. the rank labels 26 and 28 exchanged, rejected because P-A1 and P-A2 turn false;
3. the claimed factor 1 + u t t0 in place of 1 - u t t0 in a real family, rejected because it divides no invariant
   factor (P-C1) and the control P-C2 reads it as present.

## Addendum after the first run (UTC 2026-11-30), written before the run of the extension

First run of `offsheet_mechanism.py` at e91e88107 (ALIENWARE, 1352 pairs of test A, 72 real and 72 complex cases of
test C): P-A0, P-A1, P-A2, P-A3, P-C1, P-C2 and P-C4 held, and P-C3 was refuted: in a complex family the quadratic
1 + t0^2 t^2 divides the 28th invariant factor once and the 27th not at all (read on the first three complex cases
before this addendum). The prediction text above stays as written. The extension tests the reading of that deviation
and widens test A from the first and last pair per label to every pair of the point set.

Reading to test: 1 - r_P r_Q is the product of two conjugate factors 1 - rho_+ and 1 - rho_-, where rho_+ = u t t'
reads the split coordinates (the Gaussian ratios r = t b) and rho_- reads their conjugates (ratios t conj b). At a real
point of A the two coincide, both pivots d_27 and d_28 carry the factor once, and the rank falls by 2. In a complex
family the two roots t t0 = -+i are distinct points of A (x) Q(i), each lies on one pivot (d_28), and the rank falls
by 1 at each.

- P-A4: at every ordered pair of the point set of vb_offsheet_ratio_rank (227136 pairs), P-A0, P-A1, P-A2 and P-A3
  hold; dim pi_mu(coker) is 0 at every rank-28 pair and 2 at every rank-26 pair.
- P-C5: in every complex case, the rank of dmu over Q(i) at each of the two roots t = +-i / t0 is 27 (computed as half
  the real rank of the block matrix [[A, -B], [B, A]] for dmu = A + i B), and 28 minus the number of invariant factors
  divisible by 1 + t0^2 t^2 gives the same 27.
- P-C6: in every complex case, 1 + t0^2 t^2 divides d_28 exactly once and d_27 not at all; in every real case the
  exponent pair of 1 - u t t0 at (d_27, d_28) is (1, 1). The complex half was read on three of the 72 cases, so the
  other 69 cases test it.

Falsifiers: one pair of the point set that breaks P-A0 to P-A3 refutes the widening of test A; one complex root with
rank other than 27 refutes the conjugate-factor reading; one complex case with another exponent pair refutes P-C6.
Predicted movement: P-A4, P-C5 and P-C6 true.

## Outcomes of the extension (UTC 2026-11-30)

Run on ALIENWARE from the pushed head; the predictions above stay as written.

- P-A4 held: 227136 of 227136 pairs obey P-A0 to P-A3; dim pi_mu(coker) is 2 at the 8736 pairs of rank 26 and 0 at
  the 218400 pairs of rank 28 (8736 of product -1, 209664 of other products).
- P-C5 held: all 72 complex cases have rank 27 over Q(i) at both roots t = +-i / t0.
- P-C6 held: all 72 complex cases have the exponent pair (0, 1) of 1 + t0^2 t^2 at (d_27, d_28), and all 72 real cases
  the pair (1, 1) of 1 - u t t0.
- Not predicted, read from the record: the roots of 1 + t0^2 t^2 give u t t0 = +1 and -1 for u = +-i, so the quadratic
  is 1 - (u t t0)^2 and the product -1 is inert only in the real families (P-C2 scope).

Correction after the hosted review of 2026-11-30, appended without editing the text above: the reading to test wrote 1 - r_P r_Q as the product (1 - rho_+)(1 - rho_-). That identity is false, since r_P r_Q = rho_+. The reading the record supports is that 1 - rho_+ and 1 - rho_- each lower the rank by 1, coinciding at real points (rho_- = rho_+) and multiplying to the quadratic 1 - rho_+^2 in the complex families (rho_- = -rho_+). The README states it so.
