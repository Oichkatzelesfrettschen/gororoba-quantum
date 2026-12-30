# A genus-one section of the quartic

In the [original coordinates](../a5-zero-divisor-strata/README.md) put
u=(x,h,0,…), μ=h and v=(0,y,h,0,…). Then W=hy and

    G = (x²−y²)² + 2x²h² + 6y²h² + 5h⁴.

At h=1 put a=x−y, b=x+y, t=a²+2. The equation is
t b²−2ab+2a²+5=0. For w=tb−a we have
w²+2(a⁴+4a²+5)=tG, with inverse b=(w+a)/t off t=0,
x=(b+a)/2 and y=(b−a)/2. There is no line component at h=0
or at either root of t. The double cover is geometrically irreducible
and branched simply at four roots in characteristic different from
2 and 5. Indeed the derivative is −8a(a²+2), and only a=0 in
characteristic 5 gives a common root in odd characteristic.
In characteristic two the polynomial vanishes identically. No replay
tests the failure at 2 or 5; it rests on this derivative and on the even
coefficients.

Riemann–Hurwitz gives genus one on normalization. For each root of t,
the plane chart has one b whereas the cover has w=±a. In addition
the cover has as many points over infinity as roots of s²=−2.
Thus add 2(1+χ(−2)) to the affine plane count. Counting the two
singular plane points at infinity instead would give a different answer.
The cover has no real point, including at infinity, hence no rational
point. The following curve is its Jacobian.

## Identification over the rationals

For coefficients (−2,0,−8,0,−10), [Fisher, §2, equations (1) and (2)](https://link.springer.com/article/10.1007/s40993-022-00376-z)
gives I=12ae+c²=304 and J=72ace−2c³=−10496 (letters here denote
quartic coefficients), discriminant (4I³−J²)/27=81920=2^14·5. In the Jacobian equation
Y₀²=X₀³−27IX₀−27J put X₀=4X, Y₀=8Y to obtain
Y²=X³−513X+4428. Then X=9x+3 and Y=27y give

    E: y²=x³+x²−6x+4.

These changes invert 3, so they identify E over Q and not at p=3. The
even-quartic form Y²=X(X²−2cX+c²−4ae)=X³+16X²−16X reaches E by
X=4(x−1), Y=8y, which inverts 2 alone. Reduction at 3 rests on the
integral models. The double cover w²=−2(a⁴+4a²+5), glued at infinity,
is smooth and proper over Z[1/10], so its relative Jacobian is an
elliptic curve there. The cubic E is one too, with discriminant 2^6·5.
The two agree over Q. An abelian scheme is the Néron model of its
generic fiber, so they agree over Z[1/10]. A genus-one curve over a
finite field has a rational point (Lang), so the cover and E have equal
counts at q=3 and q=9.
The equation of E has discriminant 320, c₄=304 and j=438976/5.
This is the known non-CM curve [160.a1](https://www.lmfdb.org/EllipticCurve/Q/160/a/1)
of conductor 160 with [newform 160.2.a.a](https://www.lmfdb.org/ModularForm/GL2/Q/holomorphic/160/2/a/a/).
The traces at 3, 7, 11, 13, 17 and 19 are −2, −2, −4, −6, 2 and 8
as in its expansion. The H¹ of the normalized curve agrees with that
of E since identification over an algebraic closure differs by translations,
which act trivially on H¹. Its good local zeta numerator is 1−a_p T+pT².
The trace at p² is a_p²−2p, distinct from the Hecke coefficient a_p²−p.

## Persistence and its limit

Use the [cofactor restriction](../stiefel-pfaffian-higher/README.md)
with all new coordinates zero. The next cofactor is ±Q times the square
of the preceding one. Starting at f₅=QG, induction gives

    f_(5+k) restricted = ±Q^(2^(k+1)−1) G^(2^k).

The reduced quartic component and its normalization therefore persist on
this embedded plane in characteristic zero. This identifies no summand
of the ambient cohomology and implies no automorphy for the tower.
The [ambient point counts](gram.md) have zero residual after subtraction.

## The A_6 cofactor beside the embedded A_5 space

In this section x in C^15 is the whole vector of original coordinates,
s the coordinate 16 and Q6=Q+s². Then, with the other new coordinates zero,

    f_6(x,s,0) = ±Q6³ (Q6²−4Δ)².

This is proved from
[A5-358](../a5-exceptional-fibers/ledger_resolved.tsv), which gives the
characteristic polynomial χ(l)=l(l²+Q)³(l⁴+2Ql²+G)² of the 15 by 15
block C=C_x. Write an imaginary vector of A_5 as (c,d₀,d) with c and d
imaginary in A_4. The doubling sends it under z=(x,s) to

    (Cc+sd, −x·d, −sc−Cd+d₀x),

listed in the same order. Deleting the row and column of coordinate 16,
the d₀ slot, leaves M=[[C,sI],[−sI,−C]]. The lower blocks commute, so
det M=det(s²I−C²)=det(sI−C) det(sI+C). C is skew of odd size 15, so both
factors equal χ(s). The maximal Pfaffian of M is ±s f_6
([cofactor polynomial](../stiefel-pfaffian-higher/README.md#statement-2-the-cofactor-polynomial-f_n-and-the-determinant-identity)),
hence

    s² f_6² = s² (Q+s²)^6 (G+2Qs²+s⁴)^4.

Cancel s² in the polynomial ring and note G+2Qs²+s⁴=Q6²−4Δ. Both sides
lie in Z[x,s], so the identity also holds modulo every prime. At s=0 the
formula is ±Q³G², as in the restriction above. The falsifier is a point
(x,s) where det M differs from s²Q6⁶(Q6²−4Δ)⁴. This block compares the
two at 60 random points modulo 1000003, with the full matrix taken from
the signs of `cd_core`. The seed is value 48456, index 510 of the
retained draw `docs/evidence/anu_qrng/draw-2026-12-28T194132Z.json`:

```sh
PYTHONPATH=gororoba_quantum "$PYTHON" -B - <<'PY'
import random
from cd_core import cd_sign
from flint import nmod_mat
p=1000003
random.seed(48456)
keep=[i for i in range(1,32) if i!=16]
for _ in range(60):
    x=[random.randrange(p) for _ in range(15)]
    s=random.randrange(1,p)
    z=dict(enumerate(x+[s],1))
    M=[[cd_sign(32,r^c,c)*z.get(r^c,0) for c in keep] for r in keep]
    u,m,v=x[:7],x[7],x[8:]
    dot=lambda a,b:sum(i*j for i,j in zip(a,b))
    D=dot(u,u)*dot(v,v)-dot(u,v)**2
    q=dot(u,u)+m*m+dot(v,v)+s*s
    if int(nmod_mat([[a%p for a in row] for row in M],p).det())!=s*s*q**6*(q*q-4*D)**4%p:
        raise ValueError((x,s))
print("60 points agree")
PY
```

On G=0 and s=1 the cofactor is ±(Q+1)³(2Q+1)². The eligible points that
stay zeros after padding and setting z₁₆=1 are therefore those with
(Q+1)(2Q+1)=0. The plane replay asserts rank 30 exactly off that set at
every eligible point.

## Exact replay

Run `node gram.mjs plane | diff -u plane.txt -` here. The
[table](plane.txt) tests the [predictions](plane-predictions.md).
Each pair checks the completed square. The cover and minimal cubic are
counted directly, including infinity. Quadratic extensions use roots
of 2 at 3, 11 and 13, and of 3 at 7 and 17. All 18 counts agree,
including the five square traces. Node 24.24.0 took 0.95 seconds locally.

At h=1, xQ≠0 on G, rank below maximal in the skew block detects a
vanishing cofactor since the maximal Pfaffians are ±z_j f_n and x≠0.
The replay uses the [doubling signs](../../../gororoba_quantum/cd_core.py)
on all 15 or 31 imaginary indices. Every eligible point has rank below
14 then below 30 on padding. Setting z₁₆=1 restores rank 30 at 12/18,
28/28, 36/40 and 44/48 points respectively at 13, 29, 43 and 47.
A dash means no transverse test. Universal transverse persistence fails.
