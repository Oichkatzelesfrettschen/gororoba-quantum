# Predictions: a cross-block control for the slice compression of the twist invariants

Written 2026-12-04 (PST), after [the first predictions](predictions.md) (22dc8756c, unchanged) and before any value
below is computed. The partition is named before the twist.

**Why a second partition.** The control twist Q_x = I + (E_(2,10) + E_(10,2))/5 has both of its off-diagonal entries
inside lo = span(e_0, ..., e_15), so on the contiguous halves of Part 3 it is a non-scalar block of lo, not a
cross-block perturbation. The partition where it is cross-block is the coset partition by the bit of value 8:

- **P0** = span(e_j : j AND 8 = 0), sixteen indices, e_0 included (the anchor);
- **P1** = span(e_j : j AND 8 = 8), sixteen indices, e_0 excluded.

A_(e_1) and A_(e_2) map each coset to itself, since j XOR 1 and j XOR 2 keep the bit of value 8. Indices 2 and 10
lie in P0 and P1, so both diagonal blocks of Q_x on the cosets are the identity.

Compression as in Part 3: C_u = P L^Q_u P^T for u = e_1, e_2, S_c(u) = Tr(C_u^T C_u) + Tr(C_u^2). The Gram variance
uses the anchored normalization on the slice that holds e_0 and the plain one on the slice that omits it:
on P0, V_c(u) = (Tr((C_u^T C_u)^2) - 2)/14 - ((Tr(C_u^T C_u) - 2)/14)^2; on P1,
V_c(u) = Tr((C_u^T C_u)^2)/16 - (Tr(C_u^T C_u)/16)^2. J_c = S_c(e_1) + S_c(e_2) + V_c(e_1)^2 + V_c(e_2)^2.

## Derivation

Q_x is symmetric with eigenvalues 6/5 and 4/5 on span(e_2 + e_10, e_2 - e_10) and 1 elsewhere, so it is a definite
non-scalar twist and A5-736 gives J(Q_x) > 0 at level 5. On a coset slice, P Q A_u P^T = P Q P^T A_u|slice because
A_u keeps the slice, and P Q P^T is the identity block, so C_u is the compression at Q = I: skew and orthogonal on
the slice, S_c = 0 and V_c = 0.

## Predictions

- **X1.** J(Q_x) > 0 at level 5 (value recorded, not predicted). Falsifier: J = 0.
- **X2.** J_c(Q_x) = 0 on P0 and on P1, with S_c = V_c = 0 at both units. Falsifier: a nonzero value.
- **X3.** On the contiguous halves, J_lo(Q_x) > 0 and J_hi(Q_x) = 0. Falsifier: J_lo = 0 or J_hi != 0.
- **X4 (control that can fail).** Q_y = I + (E_(2,3) + E_(3,2))/5, both entries inside P0, gives J_c > 0 on P0 and
  J_c = 0 on P1. Falsifier: J_c = 0 on P0, which would mean the compression does not see a within-block entry.
- **X5 (normalization control).** At Q = 2 I the plain normalization on P0 gives V_c != 0 at u = e_1 while the
  anchored one gives 0 (C_u^T C_u has eigenvalue 1 twice, on e_0 and e_1, and 4 fourteen times). Falsifier: both
  give 0, which would make the choice immaterial. Amended before any computation: the first wording used Q = I, where
  C_u^T C_u = I and both normalizations give 0.

Scope: X2 shows that the compressed invariants of either partition can vanish at a non-scalar Q; it says nothing about
whether non-scalar compressed blocks determine Q, which they do not in general, since diagonal compression discards the
cross-block entries.
