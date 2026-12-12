# The mixed quartic coefficient under Cayley–Dickson doubling

Use the [reflection identity and notation](README.md#reflection-across-a-doubling).
In dimension 64 the [sharp lower-level bound](../a5-quartic-maximum/README.md)
gives 4 · 88 − 6 = 346. The known example reaches 344.

## A sharper estimate from the two off-diagonal products

For d ≥ 8 the same reflection gives **S_(2d) ≤ 4 S_d − 6**.
Here all norms of matrices are Frobenius norms. The lower Gram
operators use the unnormalized convention M_u = L_uᵀ L_u.

First reduce the maximization to orthogonal pure halves. For a doubly
pure z (both halves pure), L_z anticommutes with J = L_(0,1) by
substitution in the doubling formula. Thus for x = z + r + s e_d,

    M_x = M_z + (r²+s²) I.

On the unit sphere this is a convex combination of I and the Gram
operator of a doubly pure unit (or I alone). The squared norm is convex
and I is attained by a doubly pure basis unit. Also M_x commutes with J
for every x. The [single-factor conjugation argument](README.md#reflection-across-a-doubling)
gives |xy| = |yx| and hence equal left and right Gram operators.
Rotating x by cos θ I + sin θ J
preserves |xy| for every y by applying the commutation to M_y.
On pure halves J(p,q) = (q,−p). A plane rotation diagonalizes the
two-by-two Gram matrix of p,q, giving x = (au,bv) with u,v orthonormal
and pure, a²+b² = 1. Extend a zero half by any orthogonal unit.

Put U = M_u, V = M_v, t = |uv|², T = L_u R_v + R_v L_u and
Z = L_u L_v + L_v L_u. Cyclicity gives tr(GH) = ‖L_x ρ L_xᵀ‖².
With K conjugation, L_x has block rows (aL_u,−bR_v K) and
(bL_v K,aR_u). Its reflected product has diagonal blocks
±(a²U−b²V) and upper right block ab T K, since left and right
Gram operators agree and pure multipliers are skew. Hence

    tr(GH) = 2‖a²U−b²V‖² + 2a²b²‖T‖².

There is an exact cancellation in the second term. In scalar and
imaginary coordinates write L_u with rows (0,−uᵀ),(u,A), and L_v
similarly with imaginary block C. Right multiplication changes C
to −C. Thus Z kills 1 and has imaginary block −D + AC + CA with
D = uvᵀ + vuᵀ (outer products of coordinate columns). The symmetric
T sends 1 to 2uv (algebra product) and has imaginary block −2D−Z.
Indeed Av + Cu = 0 and Av − Cu = 2uv for orthogonal pure u,v.
The first row and column of T contribute 2|2uv|² = 8t.
Now ‖D‖² = 2 and ⟨v,Zu⟩ = t−1 by skewness and vu = −uv. Therefore

    ‖T‖² = 8t + 8 + 8(t−1) + ‖Z‖² = 16t + ‖Z‖².

Both U−V and Z commute with the lower doubling complex structure.
For Z use Z = U + V − M_(u+v). Each eigenvalue therefore occurs
at least twice over R, since the structure pairs an eigenvector with
an orthogonal one. The Rayleigh quotients of U−V at u,v are 1−t,t−1.
Those of Z at (u±v)/√2 are ±(t−1), since its two diagonal entries on
u,v vanish. Thus each squared norm is at least 4(1−t)², counting
the positive and negative extrema twice (the bound at t = 1 is zero).

Set w = a²b² ≤ 1/4. Expanding the reflection identity gives

    tr(G²) = (2a⁴+6w)‖U‖² + (2b⁴+6w)‖V‖²
             − 2w(3‖U−V‖² + ‖Z‖² + 16t)
           ≤ (2+8w) S_d − 32w((1−t)²+t)
           ≤ (2+8w) S_d − 24w ≤ 4 S_d − 6.

The last two steps use (1−t)²+t = (t−1/2)²+3/4 and S_d ≥ d.
At d = 32 a violation of 344 requires both t strictly between 0
and 1 and w close to 1/4 (specifically w > 168/680). The [integer
tests](../../../tests/scripts/test_cd_alternativity_moment_max.py)
evaluate the expansion before using either inequality. At common
squared length N they use raw product norm squared N²t and multiply
the two squared matrix norms by N² when testing the paired bounds.
The cases include t = 0, 1/2, 1 and 2. Replacing 16 by 15 in the test
formula fails the comparison against the full Gram trace.
