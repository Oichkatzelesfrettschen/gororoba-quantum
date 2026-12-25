# Proof of statement 12: nullity divisible by 8

This is the complete argument for statement 12 of [README.md](README.md). It replaces no prediction: the outline in the
seventh revision of [predictions-revision.md](predictions-revision.md) keeps the bytes committed before the runs, and
this text adds the steps that outline leaves out. The three values and the divisibility are kernel-checked in gororoba-math,
`lean/GororobaMath/CayleyDickson/HalfSupportNullity.lean`, theorems `finrank_ker_mulLeft_low_low`, `finrank_ker_mulLeft_low_high`,
`finrank_ker_mulLeft_low_unit` and `eight_dvd_finrank_ker_mulLeft_low_e`, for real coefficients at every m >= 0 (commit 4070f5249,
sha256 bfc901468780f08f13a7d88171f6995f89c9f6f1adafc1c38cd68a851d07ee4d). The third
value is stated there by the eigenspace of x -> conj(p) (p x) at 1, that is ker(L_p^2 + 1), which conjugation carries onto the
ker(R_p^2 + 1) of case q = e_h below. That proof follows the plan of this text and shares its author.

## Setting

A_n is the real Cayley-Dickson algebra of dimension 2^n, (a, b)(c, d) = (a c - conj(d) b, d a + b conj(c)), with the
coordinate inner product <,>. L_a and R_a are left and right multiplication and N(a) = dim ker L_a. Let m >= 2, h = 2^m,
A = A_m, A' = A_(m+1) = A x A. Let p be a nonzero pure element of A, q a basis unit of A' other than e_0, up to sign, and
y = (p, q) in A_(m+2). In coordinates (p, e_s) = p + e_(2h + s). The product e_(2h) e_s equals -e_(2h + s), so
p + e_(2h) q names y at -q. The nullity is the same at q and -q: the proof reads it from S^2 with S = L_q R_p, and
S changes sign with q.

Facts used throughout:

1. For pure u, L_u and R_u are skew. For a basis unit q other than e_0, L_q^2 = R_q^2 = -1, so L_q and R_q are orthogonal.
2. For nonzero pure u and every z, u z + z u = 2 Re(z) u - 2 <u, z>. So u z = -z u exactly when z is orthogonal to 1 and u.
3. For pure u, <x u, y u> = |u|^2 <x, y> when x or y lies in span(1, u). R_u is skew, so <x u, y u> = -<(x u) u, y>, and
   (x u) u = -|u|^2 x for x in span(1, u); the identity is symmetric in x and y. Conjugation gives
   <u x, u y> = |u|^2 <x, y> under the same condition. The power identity fails for general x.
4. For n >= 2 and a != 0 in A_n, 4 divides N(a) (Biss, Dugger and Isaksen, arXiv math/0511691, Theorem 9.8). For pure a,
   conjugation carries R_a to -L_a, so R_a has a kernel of the same dimension.
5. For n >= 2 and pure a in A_n, 4 divides the dimension of each eigenspace of L_a^2 = -L_a^T L_a (Biss, Christensen,
   Dugger and Isaksen, arXiv 0905.2987, Proposition 3.20), and of R_a^2, which conjugation carries to L_a^2.

**Reduction.** y (c, d) = 0 reads p c = conj(d) q and d p = -q conj(c). The first equation gives d = -q (conj(c) p). With
x = conj(c) the second becomes (q (x p)) p = q x, which says S^2 x = -x for S = L_q R_p on A'. Hence

    N(y) = dim ker(S^2 + 1).

The same computation one level down gives N((p, r)) = dim ker((L_r R_p)^2 + 1) on A, for a unit r != e_0 of A. Write
b = <p, r>.

**Claim.** If |p| != 1, then 8 divides N(y), with the values below. For q = (r, 0) the value also holds at |p| = 1 when
b != 0.

## Case q = (r, 0): N(y) = 2 N((p, r))

(u, v)(p, 0) = (u p, -v p) and (r, 0)(a, b') = (r a, b' r), so S(u, v) = (S_1 u, -S_2 v) with S_1 = L_r R_p and
S_2 = R_r R_p. Let U_i = ker(S_i^2 + 1). Then N(y) = dim U_1 + dim U_2 and N((p, r)) = dim U_1. By fact 4, 4 divides
dim U_1 and dim U_1 + dim U_2, so 4 divides dim U_2.

On U_1, (S_1 u) p = r u. On U_2, (S_2 u) p = u r. Suppose <u, 1> = <u, r> = <u p, 1> = <u p, r> = 0. By fact 2,
r (u p) = -(u p) r and r u = -u r, so S_1 u = -S_2 u, and each of the two equations implies the other. So the part of U_1
on which the four functionals vanish lies in U_2, and conversely.

One linear relation holds among the four functionals on each side.

- On U_1: <(S_1 u) p, r> = <r u, r> = <u, 1>. Also <(S_1 u) p, r> = -<r (u p), r p> = -<u p, p> = -|p|^2 <u, 1>. So
  <u, 1> = 0.
- On U_2: <(S_2 u) p, r> = <u r, r> = <u, 1>. Also <(S_2 u) p, r> = -<(u p) r, r p>, and r p = -p r - 2 b, so this equals
  <u p, p> + 2 b <(u p) r, 1> = |p|^2 <u, 1> - 2 b <u p, r>. So (1 - |p|^2) <u, 1> = -2 b <u p, r>, a nontrivial relation
  unless |p| = 1 and b = 0.

At most three conditions remain on each side, so dim U_1 and dim U_2 differ by at most 3. Both are divisible by 4, so
they are equal.

## Case q = (0, r), r != e_0: N(y) = 2 (N(p + r) + N(p - r))

(0, r)(a, b') = (-conj(b') r, r conj(a)), conj(u p) = -p conj(u) and conj(-v p) = p conj(v), so
S(u, v) = (-(p conj(v)) r, -r (p conj(u))). S exchanges the two halves, commutes with S^2 and is invertible on
ker(S^2 + 1), so that kernel has two halves of one dimension. The first component of S^2 (u, 0) is (p ((u p) r)) r, so

    N(y) = 2 dim V,   V = {c in A : p z = c r},   z = (c p) r.

By fact 4, 4 divides N(y), so dim V is even. Compare W = {c : z p = -c r}. Applying R_r gives W = ker((R_r R_p)^2 - 1), the
sum of the kernels of R_r R_p - 1 and R_r R_p + 1. These say c (p + r) = 0 and c (p - r) = 0, so
dim W = N(p + r) + N(p - r). Since |p| != 1, p + r and p - r are nonzero, and 4 divides dim W.

By fact 2, a c in V with z orthogonal to 1 and p lies in W, and conversely. On each side z is orthogonal to 1.

- On V: <p z, r> = <c r, r> = <c, 1>, and <p z, r> = -<z, p r> = -<c p, p> = -|p|^2 <c, 1>, so <c, 1> = 0. Next
  <p z, p> = |p|^2 <z, 1>, and <c r, p> = -<c, p r> = 2 b <c, 1> + <c, r p> = 2 b <c, 1> + <z, 1>. So
  (|p|^2 - 1) <z, 1> = 2 b <c, 1> = 0, and |p| != 1 gives <z, 1> = 0.
- On W: <z p, r> = -<c, 1>, and <z p, r> = -<z, r p> = <z, p r> + 2 b <z, 1> = |p|^2 <c, 1> + 2 b <z, 1>. Also
  <z p, p> = |p|^2 <z, 1>, and -<c r, p> = -2 b <c, 1> - <z, 1>. So (1 + |p|^2) <c, 1> = -2 b <z, 1> and
  (1 + |p|^2) <z, 1> = -2 b <c, 1>. Since 2 |b| <= 2 |p| < 1 + |p|^2, both vanish.

One condition, <z, p> = 0, remains on each side, so dim V and dim W differ by at most 1. dim V is even and dim W is
divisible by 4, so they are equal.

## Case q = (0, 1): N(y) = 2 dim ker(R_p^2 + 1)

Here S(u, v) = (-p conj(v), -p conj(u)), and as above N(y) = 2 dim V with V = {c : p z = c}, z = c p. Compare
W = {c : z p = -c} = ker(R_p^2 + 1), whose dimension 4 divides by fact 5. On both sides <z, p> = <c p, p> = |p|^2 <c, 1>
and <z, 1> = -<c, p>.

- On V: <c, 1> = <p z, 1> = -<z, p> = -|p|^2 <c, 1>, so <c, 1> = 0 and <z, p> = 0. Then |p|^2 <z, 1> = <p z, p> = <c, p> =
  -<z, 1>, so <z, 1> = 0.
- On W: -<c, 1> = <z p, 1> = -<z, p> = -|p|^2 <c, 1>, and |p| != 1 gives <c, 1> = 0 and <z, p> = 0. Then
  |p|^2 <z, 1> = <z p, p> = -<c, p> = <z, 1>, and |p| != 1 gives <z, 1> = 0.

So z is orthogonal to 1 and p on both sides, fact 2 gives p z = -z p, and V = W.

In each case N(y) is twice a number divisible by 4.

## Where the condition enters

|p| != 1 removes one linear condition in each case. At |p| = 1 the count fails: over p = e_a, a = 1 to 15, and every unit
q = e_s, s = 1 to 31, the 15 points with s = a keep the value and the other 450 do not (K17 (c)). They have nullity 4, 12,
20 or 28 in A_6.
