# Equality in the real Gram eigenvalue cap

Use the doubling (p,q)(c,f) = (pc−f* q,fp+q c*), the unnormalized
M_x = L_xᵀ L_x, and J = L_(0,1) at each level. A cap unit in
dimension D = 2^n is a real unit x with nonzero E_x = ker(M_x − D/8 I).
For n ≥ 4 the following statements hold together.

1. A unit attains the cap exactly when dim ker L_x = D−4n+4.
2. For such a unit E_x has real dimension four.
3. Two cap units have the same E exactly when one equals cos θ x + sin θ Jx
   for the other x and some real θ.

The reverse implication in 1 follows from the extremal spectrum in
[BCDI, Theorem 8.2](../../notes/0905.2987.md). The deduction below
uses the linked research notes and the two v1 papers indexed in
[the source catalog](../../SOURCES.json).

## Reduction at every level

The [reflected norm argument](README.md#reflection-across-a-doubling)
gives |xy| = |yx|. As in the [mixed coefficient derivation](reflection.md),
write x = z + r + s e_(D/2) with both halves of z pure (real part zero).
Then L_z and J are skew, J² = −I and L_z J = −J L_z by doubling.
Consequently M_x = −L_z² + (r²+s²) I commutes with J. Applying this
commutation to M_y and exchanging inputs proves circle invariance of M_x.
For a unit, the upper eigenvalue is at most

    (1−r²−s²) D/8 + r²+s²

by [BCDI, Corollary 4.8](../../notes/0905.2987.md) applied to z.
Since D/8 > 1, a cap unit has r = s = 0. Then M_x = −L_x² fixes
1 and x by x² = −1. It fixes J1 by commutation. Thus each member
of E_x has two pure halves and is orthogonal to x. Both J and L_x
preserve E_x and anticommute. Their product is also skew. Hence
c, Jc, xc, J(xc) are mutually orthogonal for c in E_x. For nonzero c
all four are nonzero since |xc|² = (D/8)|c|².

## Base in dimension 16

Write x = (p,q) with pure octonions p,q. Dependent halves rotate to
a single half and give Gram I by octonion norm composition. Otherwise
[BCDI, Corollary 7.3](../../notes/0905.2987.md) gives upper eigenvalue
1 + 2|p||q| sin θ for angle θ. Equality at 2 requires and suffices
that the lengths coincide and the angle is right. Put x = (a,b)/√2
for orthonormal imaginary octonions a,b and H = span(1,a,b,ab).
The multiplicities of 0 and 2 are four each by Proposition 7.4.
[BDI, Corollary 11.2](../../notes/math-0511691.md) gives the kernel
graph f = −(ab)c over H⊥. Reflection sends E_x into that kernel.
Equal dimensions make the map onto, so

    E_x = {(c,(ab)c) : c ∈ H⊥}.

BCDI Definition 5.1 sets a × b = Im(a b*), so a × b = −ab here.
The minus sign in Theorem 7.2(b) therefore gives the positive graph
in Proposition 7.4(c). Direct multiplication checks the convention.
For any unit ℓ in H⊥, BDI Theorem 7.1 transports the standard octonion
doubling to H ⊕ Hℓ using the triple a,b,ℓ. Write c = hℓ
and f = (h(ab))ℓ. Purity and orthogonality give
(ac−f* b,fa+b c*) = (ac−bf,−af−bc).
Here ac = −bf and af = bc since h a = −(h(ab))b and (h(ab))a = hb
inside H. Both sums attain the bound.

Projection recovers H⊥. One nonzero graph vector recovers ab by right
division, ab = (f c*)/|c|². Thus a,b form an oriented orthonormal
frame of the plane in H perpendicular to 1,ab. The product determines
the orientation. The remaining freedom is exactly the circle since
J(a,b) = (b,−a).

## Induction from d = 2^n to 2d, n ≥ 4

Let x = (p,q) be a cap unit and (c,f) a unit in E_x. All four entries
are pure by the reduction. Set A = |p|, B = |q|, C = |c|, F = |f|
and m = d/8. The triangle inequalities for the two output components
and the four lower-level product bounds yield

    2m ≤ m ((AC+BF)² + (AF+BC)²) = m (1 + 4ABCF) ≤ 2m.

Since AB and CF are each at most 1/2, all lengths equal 1/√2.
Every product attains its own bound, since any strict loss decreases
one of the two positive sums. Put u = √2 p and v = √2 q. Purity
gives c* = −c and f* = −f. Exchanging inputs in the norm now shows
that uc, vc, uf and vf all attain the lower cap ratio. The Rayleigh
equality case puts c,f in E_u ∩ E_v. Thus u,v are cap units and
c,f are orthogonal to both. Rotating x by π/4 preserves M_x. The
equal lengths of the rotated halves (u+v)/2 and (v−u)/2 give u ⊥ v.
The two triangle equalities between summands of equal lengths give

    pc = −f* q,    fp = q c*,
    uc = fv = −vf,    uf = −fu = vc.

Now uc belongs to E_u by invariance and to E_v since it equals −vf.
The four orthogonal vectors c, Jc, uc, J(uc) lie in the intersection.
Both spaces have dimension four by induction. They agree, so v is a
circle rotation of u. Orthogonality forces v = ε Ju. The sign ε = ⟨v,Ju⟩ depends only
on x.

Since u is perpendicular to the two scalar axes, [BDI, Theorem 10.2](../../notes/math-0511691.md)
applies to (u,ε Ju) for both signs. Scaling leaves the kernel unchanged.
The new nullity equals d−4 plus the old nullity d−4n+4, exactly
2d−4(n+1)+4. BDI Proposition 9.10 identifies this as the maximum.

Finally for c ∈ E_u, (Ju)c = −J(uc) = u(Jc). Indeed write u = (a,b)
and c = (h,k). All their halves are pure by the reduction. Then
uc = (ah+kb,ka−bh) = (r,s) and (Ju)c = (bh−ka,kb+ah) = (−s,r).
Both r,s are pure because uc ∈ E_u. The second equality uses
anticommutation. Thus uf = vc forces f = ε Jc by injectivity of L_u
on E_u. Conversely that choice gives uf = vc and vf = −uc by the
same identity applied to Jc. It attains both component bounds, hence the global cap 2m by
the Rayleigh equality case. Therefore

    E_x = {(c,ε Jc) : c ∈ E_u}.

Projection recovers E_u and the graph recovers ε. The new eigenspace
has dimension four. Rotating u inside its circle rotates the lift
by angle εθ for a lower rotation through θ since
J_(2d)(u,ε Ju) = (ε Ju,−u).
This closes the induction.

## Consequences and checks

At the cap the top two values counted in blocks of four sum to
3D/16 for n ≥ 5 by the extremal spectrum. At D = 64 that spectrum
gives tr(M_x²) = 8 + 4(4+16+64) = 344. Any larger quartic value
requires an upper eigenvalue strictly below eight. The global
two-block inequality and sharp quartic bound away from the cap
remain open.

The [integer checks](../../../tests/scripts/test_cd_cap_graph.py)
use (e₁,e₂) and both signed lifts through dimension 64. They test
the entire graph, its reflected kernel, the two exact ranks and
rotation by the rational frame (3/5,4/5). A pair with distinct lower
cap spaces tests strict loss. These finite controls supplement the
written proof. Formal verification remains separate.
