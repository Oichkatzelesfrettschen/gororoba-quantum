# Phi at every level and the single-pair invariant J of the definite twists

`result.json` is the output of [`scripts/a5_twist_invariants.py`](../../../scripts/a5_twist_invariants.py) `--out`;
[predictions.md](predictions.md) holds R1 to R3 and J1 to J6, written before the first run, with the outcome; the
[review record](../../archive/reviews/a5-twist-invariants/README.md) holds the review findings. It answers pool row
MATH-306, the two leads of the red team of [the twist-moment record](../a5-twist-moments/README.md) ("Leads" of its
[review record](../../archive/reviews/a5-twist-moments/README.md)). Notation follows that record: n = 2^k, m = n - 1
pure units, a definite twist is a symmetric definite map Q of the pure subspace, x <>_Q y = (xy + yx)/2 + Q((xy - yx)/2),
Q = t I is B_t, and A_u v is the pure part of uv.

## Findings-ledger rows

- A5-735: Phi has full rank at every level k >= 2 (lead 1).
- A5-736: J(e_1, e_2) vanishes exactly at B_t among the definite twists, at every level k >= 2 (lead 2).

## Lead 1: Phi has full rank at every level

Phi sends a symmetric H on the pure space to the coefficients of u -> Tr(H A_u A_u^T); row (c, d) holds
sum over w of s(c, w) s(d, w) H[d XOR w, c XOR w] (`a5_twist_moments.phi_row`).

- **Block form.** A diagonal row (c = d) reaches only diagonal columns, and an off-diagonal row only off-diagonal
  columns. The diagonal block is J - I: as w runs over the pure units other than c, c XOR w runs over the pure units
  other than c, each with s(c, w)^2 = 1.
- **Parity.** In an off-diagonal row (c, d), the indices w and w XOR c XOR d reach the same column, so each column
  receives two terms +-1 and is even, except the column of w = c XOR d, whose partner w = 0 is excluded: that column
  is (c, d) itself and its entry is odd. The off-diagonal block X is therefore the identity modulo 2, and det X is odd.
- **Rank.** det(J - I) = (-1)^(m-1) (m - 1), nonzero for m >= 2, so Phi is invertible at every level k >= 2. The argument
  uses only e_p e_q = +-e_(p XOR q). At k = 1, J - I = 0 and Phi has rank 0.
- **Record.** At k = 1 to 6 the record checks the block form (zero cross entries), the diagonal block J - I, the parity of
  X, det(J - I) (0, 2, 6, 14, 30, 62) and the rank over Q (0, 6, 28, 120, 496, 2016, fmpz_mat). The kernel mutant of
  A5-729 breaks the parity at k = 2 to 6, with ranks 0, 9, 64, 303 and 1294.

## Lead 2: the invariant J

For a pure unit u, with L_u = L^Q_u on the n coordinates:

- S(u) = Tr(L_u^T L_u) + Tr(L_u^2);
- V(u) = (Tr((L_u^T L_u)^2) - 2)/(n - 2) - ((Tr(L_u^T L_u) - 2)/(n - 2))^2;
- J = S(e_1) + S(e_2) + V(e_1)^2 + V(e_2)^2.

What the record checks, exactly (fmpq_mat), at k = 2 to 6:

- **J1.** A_(e_i)^2 = -P on the complement of e_i, for every pure basis unit e_i.
- **J2.** S(u) = (1/2) ||[Q, A_u]||_F^2 for u = e_1, e_2 on every twist of the test set.
- **J3.** J = 0 at B_t for ten values of t from -3 to 3. J at B_t is a polynomial of degree at most 8 in t, so it is
  identically zero.
- **J4.** J > 0 on the non-scalar definite twists of the test set: 3 I + T (T the tridiagonal matrix of ones) and
  diag(1 below n/2, 2 above) at each level, and Q1, Q2, Q3 and Q4 of the twist-moment record at k = 5 (Q4 =
  diag(11/10) on e_2 gives J = 10002019241/10^12).
- **J5.** J = 0 on 2 I and (1/2) I. At k = 3 to 6, J = 0 on the indefinite diag(+1 below n/2, -1 above), so definiteness
  is needed there, and the V-free J_S = S(e_1) + S(e_2) vanishes on the definite two-value twist, so V is needed. At
  k = 2 both half twists fail to commute with A_(e_2) (the top bit is the bit e_2 flips), and J is positive on them
  (the deviation recorded in predictions.md).
- **J6.** At the two-value twist, which commutes with A_(e_1) and A_(e_2) for k >= 3, L_u^T L_u is the identity on
  span(1, u) and Q^2 on the complement of u.

**Proof that J vanishes only at B_t among the definite twists (every k >= 2).** J >= 0, so J = 0 forces S(e_1) =
S(e_2) = 0 and V(e_1) = V(e_2) = 0. By J2, S(u) = 0 gives [Q, A_u] = 0. Then A_u Q u = Q A_u u = 0, and by J1 the kernel
of A_u on the pure space is R u, so Q u is a multiple of u and Q preserves the complement of u. On that complement
L_u v = Q A_u v and L_u^T L_u = -A_u Q^2 A_u = Q^2 (J6 is this block form), so Tr(L_u^T L_u) = 2 + sum of the n - 2
eigenvalues lambda of Q^2 there and Tr((L_u^T L_u)^2) = 2 + sum of lambda^2. V(u) is then the variance of those
eigenvalues; it vanishes only when Q^2 = c_u I on the complement of u, and a definite Q then equals t_u I there. The
complements of e_1 and e_2 meet in a space of dimension n - 3 >= 1, so t_1 = t_2 = t, and Q e_1 = t e_1 because e_1 lies
in the complement of e_2. So Q = t I. Conversely every B_t gives J = 0 (J3). The deduction is prose; the record checks
J1, J2 and J6, the identities it uses.

## Scope

- J needs e_1, e_2 and the single-unit moments Tr(L_u^T L_u), Tr(L_u^2) and Tr((L_u^T L_u)^2); it is not the pair
  moments M0 to M6 of A5-730. The scratch probes disclosed in predictions.md found, in float arithmetic, non-diagonal
  definite twists whose seven pair moments of (e_1, e_2) match some B_t (residual 1e-15), and an AM-GM argument that
  rules this out for diagonal definite twists; neither is a claim of this record.
- The moments are exact operator traces, not circuit readings, as in the twist-moment record.

## Reproduce

On a compute host (not the build host), from the repository root:

```sh
GLIBC_TUNABLES=glibc.rtld.optional_static_tls=4096 "$PYTHON" -B -W error scripts/a5_twist_invariants.py --check docs/evidence/a5-twist-invariants/result.json
"$PYTHON" -B -W error scripts/a5_twist_invariants.py --self-test
"$PYTHON" -B -W error -O scripts/a5_twist_invariants.py --self-test
```

The first run took 18.7 s of wall time and 73 CPU seconds at 173 MB resident on the compute workstation.
