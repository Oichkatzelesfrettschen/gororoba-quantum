# Revision of K5 after the first run

The first complete run of `scripts/a5_kernel_branching.py` (2026-12-23 UTC, commit 7cb8f5403 holds K1 to K8) passed
K1 to K4 and stopped at K5: control (c), L_(w1) compressed to the coordinate frame e_0 to e_7, has the characteristic
polynomial q(x)^4 for one quadratic q, a square. K5 as written fails. The prediction keeps its bytes in
[predictions.md](predictions.md).

Mechanism. e_0 to e_7 span the octonion subalgebra A_3 inside A_5: the entry <e_i, w e_j> for i, j < 8 involves only
w_u with u = i xor j < 8, and cd_sign restricted to indices below 8 is the octonion table. The compression is therefore
L_v on A_3 for v the octonion part of w1, which is pure, and alternativity gives L_v^2 = -|v|^2 I. The control sat on
a subalgebra, where even multiplicity has this second cause.

Revised statements, written before the code that tests them:

- **K5c' (dense frame).** L_(w1) compressed to the frame F with F_ij = ((i + 1)(j + 3) mod 7) - 3, i < 32, j < 8, has a
  characteristic polynomial that is no square. Falsifier: a square.
- **K5c'' (octonion frame).** The characteristic polynomial of control (c) equals (x^2 + 666)^4, where 666 is the sum
  of the squares of the first seven primes, |v|^2 for v the octonion part of w1. Falsifier: any other polynomial.

## Second revision, before any K5c' result

K5c' cannot be tested as written: F_ij = ((i + 1)(j + 3) mod 7) - 3 depends on i only through i + 1 mod 7, so F has
at most seven distinct rows, rank below 8, and the Gram matrix F^T F of the compression is singular (flint raised
ZeroDivisionError on its inverse). No characteristic polynomial of that frame was computed. The replacement:

- **K5c' (Vandermonde frame).** L_(w1) compressed to the frame V_ij = (i + 1)^j, i < 32, j < 8, which has rank 8
  because its nodes 1 to 32 are distinct, has a characteristic polynomial that is no square. Falsifier: a square.

## Third revision: a mechanism, written before its test

The Advisor's reading of the review (record `docs/archive/reviews/a5-kernel-branching/`) proposes a mechanism from
statement 10 of the [nullity transitions](../a5-nullity-transitions/README.md): with J = L_(e_h) for the doubling unit
h = 2^(n-1), L_a J + J L_a = 0 for every imaginary unit a != h. Let J_K and C_u be the compressions to ker L_y in a
rational frame, w' = w minus its e_h term and w_h its coefficient.

- **K9 (doubling unit).** At the seven named points of A_5 (h = 16) and at e_1 + e_10 and e_3 + e_20 of A_6 (h = 32):
  (a) J_K^2 = -I; (b) J_K C_u + C_u J_K = 0 for every imaginary unit u != h; (c) M_w^2 = M_(w')^2 - w_h^2 I for w1
  and w2; (d) the common anticommutant of the compressions of the units other than h has dimension at least 1.
  Falsifier: any of (a) to (d) failing at one of these nine points.
- If K9 holds, the argument reads: on each eigenspace of C_(w')^2 with eigenvalue -alpha^2 != 0, C_(w')/alpha and J_K
  are anticommuting complex structures, so the eigenspace is a quaternionic space of dimension divisible by 4, and
  C_w^2 = -(alpha^2 + w_h^2) there; on ker C_(w') the operator C_w = w_h J_K. Then every eigenvalue of C_w has even
  multiplicity whenever k is divisible by 4 and ker L_y is J-stable, for every w. The first-point A_6 cases of K4 are
  read without a prediction.
