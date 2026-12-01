# Gram form and mixed moments of the definite twists against the scalar mutations B_t

`result.json` is the output of [`scripts/a5_twist_moments.py`](../../../scripts/a5_twist_moments.py) `--out`;
[predictions.md](predictions.md) holds T1 to T5, written before the first run; the
[review record](../../archive/reviews/a5-twist-moments/README.md) holds the review findings. It answers pool rows MATH-301 and
MATH-302, which [the identifiability record](../a5-scalar-mutation-identifiability/README.md) opened ("Successor
design"). Notation follows statement 5 of [the scalar-mutation record](../a5-scalar-mutation/README.md):

- A definite twist is a symmetric definite map Q of the pure subspace P, and x <>_Q y = (xy + yx)/2 + Q((xy - yx)/2).
- Q = t I is B_t.
- A_u v is the pure part of uv for pure u, v, and h_Q(u) = Tr((L^Q_u)^T L^Q_u).
- Q1 and Q2 are diag(7/5, 1/5) on (e_2, e_3) and on (e_4, e_5); Q3 = I + (1/5)(E_23 + E_32).

## Findings-ledger rows

- A5-729 states that an isotropic Gram form forces B_t among the definite twists (T1 to T4).
- A5-730 states which mixed moments separate a twist from every B_t (T5).

## What the record establishes

Exact (Python int and Fraction, python-flint fmpz_mat ranks and fmpq_poly gcds, SymPy's exact real-root count):

- **T1.** h_Q(u) = 2 B(u, u) + Tr(Q^2 A_u A_u^T) coefficient by coefficient, for Q1, Q2, Q3, 2 I, (1/2) I and the
  indefinite qind = -1 on e_10 (added after review). Each h_Q is
  computed from the 32 x 32 matrices of the twisted product. For each of these five maps the forms with Q in place of
  Q^2, or without 2 B, differ from the computed one. The two scalar maps and qind give an isotropic form, qind because
  Q^2 = I. The record also names, for each non-isotropic map, a pair of units whose Gram coefficients fit no B_t.
- **T2.** The map Phi from a symmetric H on P (496 coordinates) to the coefficients of u -> Tr(H A_u A_u^T) has rank 496
  over Q. The kernel mutant zeroes every structure constant that involves e_31. That makes the 31 coordinates H(31, b)
  invisible, which bounds its rank by 465, and it also deletes other constants; its computed rank is 303.
- **T3.** Phi(I) is 30 times the coefficients of B. Phi is injective, so the preimage of the line of B is the line of
  I. An isotropic Gram form h_Q = c B therefore forces Q^2 = ((c - 2)/30) I, and a definite Q with Q^2 = lambda I is
  +-sqrt(lambda) I.
- **Consequence.** Among the definite twists, an isotropic Gram form holds exactly for the scalar mutations B_t with
  t != 0. Definiteness is needed: an indefinite involution such as diag(1, -1, ...) has Q^2 = I and an isotropic form.
  The Gram form alone identifies the family up to the sign of t, which conjugation already relates (B_t onto B_(-t)).
- **Corollary (proved from T2 and T3).** For every non-scalar definite twist, some pair of imaginary units separates it
  from every B_t through Gram coefficients alone. Phi(Q^2) leaves the line of B, so either two diagonal coefficients
  differ (h(e_i) != h(e_j), and no single t fits both) or one cross coefficient Tr(L_i^T L_j) is nonzero, where every
  B_t gives 0. For Q1 the pair (e_2, e_3) does it: 776/25 and 824/25.
- **T4.** The same map has full rank one level down: 6, 28 and 120 at dimensions 4, 8 and 16, the symmetric dimension
  each time.

Mixed moments (T5), for the 465 pairs of distinct imaginary units u = e_i, v = e_j. Each left multiplication by a unit is
a weighted signed permutation k -> i XOR k, so each moment is an exact polynomial in t at B_t and a number at a diagonal
twist:

| Moment | Value at B_t | Separates Q1 and Q2 | Pairs that separate alone |
|---|---|---|---|
| M0 = Tr(L_u^T L_u), on the 31 units | 2 + 30 t^2 | yes | 0 |
| M1 = Tr(L_u^T L_v) | 0 | no | 0 |
| M2 = Tr(L_u L_v) | 0 | no | 0 |
| M3 = Tr(L_u^T L_u L_v^T L_v) | 1 + 2 t^2 + 29 t^4 | yes | 0 |
| M4 = Tr(L_u L_v L_u L_v) | -4 t^2 + c t^4, c in {-12, -28, 20, 4} by pair | yes | 48 |
| M5 = Tr(L_u L_u L_v L_v) | 1 + 2 t^2 + 29 t^4 | yes | 0 |
| M6 = Tr(L_u^T L_v L_u^T L_v) | -4 t^2 + c t^4, c in {-12, -28, 20, 4} by pair | yes | 24 |

- **Separation.** A moment separates a twist when the gcd over pairs of M_(B_t) - M_twist has no real root, so no real t
  matches every pair.
- **Single pairs.** A pair separates alone when its own difference has no real root.
- **Trace-free moments.** M1 and M2 vanish for every pair at B_t and at every diagonal twist, because the trace of a
  product of two different unit permutations has no fixed point.
- **What separates.** M0, M3 and M5 separate only through the comparison of many values. M4 and M6 also separate Q1
  and Q2 through single pairs: for 48 pairs (M4) and 24 pairs (M6) of the 465, the twist's value lies outside the
  half-line that -4 t^2 + c t^4 covers. That is a property of these two twists, not of the twists in general.
- **Small-anisotropy twist Q4 = diag(11/10) on e_2 (added after review, outcome recorded).** Every moment except M1 and
  M2 separates Q4 jointly, and no single pair separates it, M4 and M6 included. The corollary's Gram pair (e_2, e_k)
  separates it.
- **Operator invariants, not circuit observables.** M0 to M6 are traces of exact operators. A circuit could estimate
  one only through a block encoding of L^Q_u, whose normalization rescales the trace, and a trace-estimation protocol
  with its sampling error.

Scope and limits:

- The twists of T5 are diagonal, so their left multiplications stay weighted permutations; a non-diagonal twist such as Q3
  enters T1 only.
- The record compares ideal operator moments. No circuit encodes a twist, and a hardware reading of M4 would need its own
  case (the [Hardware probes](../../notes/algebra_circuit_rules.md#hardware-probes) rules).

## Commands

    "$PYTHON" -B -W error scripts/a5_twist_moments.py --out docs/evidence/a5-twist-moments/result.json
    "$PYTHON" -B -W error scripts/a5_twist_moments.py --check docs/evidence/a5-twist-moments/result.json
    "$PYTHON" -B -W error scripts/a5_twist_moments.py --self-test
    "$PYTHON" -B -W error -O scripts/a5_twist_moments.py --self-test

The record takes about 17 s and 80 MB on the compute workstation. The self-test runs 8 controls, each passing on the
record input and failing on its mutant or known-bad input:

- the dimension-8 rank against its kernel mutant;
- the unit Gram trace against Tr(L L);
- M2 against Tr(L L^T);
- the twist weight on the output coordinate against the input coordinate (M3 at e_2, e_3 under Q1);
- the Gram coefficient at t = 2 against Q in place of Q^2;
- the coefficient at A_5 against the form without 2 B;
- the separation test on a synthetic pair of polynomials against one with a common root;
- validate against a tampered rank.

`tests/gororoba_quantum/test_a5_twist_moments.py` holds the bounded checks.
