# Finite-part comparison and the even spectral problem

## Predictions for the coefficient check

The inputs are the [rational potential](outer-potential-exact.json) and the corrected
[zero-energy record](threshold-wronskian.json). An exploratory polynomial expansion
suggests the following comparison. The independent check works with the recorded
rational expression, the spectral weight and the exact bracket. It does not solve a
discretized eigenvalue problem.

| Prediction | Falsifier |
|---|---|
| For $16/5\le C\le10$, the trial function $t=x^{-1/4}/(1+x)$ has $t''/t<V$ on $x>0$. | A coefficient of the cleared difference fails its positive lower bound. The sign at $C=0$ must fail near zero as a control. |
| On the same range $\partial_C V<1/(16x)$. | A nonpositive coefficient after clearing denominators and removing $x^2$, or the same strict coefficient test passing at $C=11$. |
| The finite part of the trial norm is $-\pi/2$ with weight $A=(3x+4)/(9x)$. The upper bound for its stiffness integral is $-3\pi/32$. | An exact primitive with a different subtraction or constant term. |
| The recorded opposite signs and exact bracket place the unique crossing below $105/32$. | A failed sign check, a bracket outside the stiffness interval or a right endpoint at or above $105/32$. |

The operator argument must also exclude spurious eigenvectors in the completion,
prove surjectivity for a conjugate pair of resolvent points and distinguish the
whole open right half-plane from a truncated count rectangle. A failed step
leaves that conclusion open even when every coefficient check passes.

## Equation and count

Fix $16/5\le C\le10$. Write $x=y^2=r-1$ in terms of the areal radius $r$, $A=(3x+4)/(9x)$ and let $V$ be the
[exact areal potential](outer-potential-exact.md). The spectral variable is
$z=s^2$. The equation is
$$
 \tau u=A^{-1}(u''-Vu)=zu .
$$
The [review record](../../archive/reviews/cataldo-finite-part-operator/README.md)
checks the domain and the independent objections.
The [finite-part form](finite-part-form-index.md) uses an integrating factor
$p\sim y^{-2}$ and weight $4y^2 A$. Substitution of $u=\sqrt{yp}\,X$ gives
this equation and $p(4y^2 A)|X|^2dy=2A|u|^2dx$. Below we use half the old form.
For leading coefficient one the subtraction at $x=\epsilon$ is $8/(9\sqrt\epsilon)$.
The throat solutions have powers $-1/4,5/4$ times analytic series. Smooth even data for
$X$ exclude the second solution. After undoing the transformation its
even extension starts with $|y|^3$, which fails to be three times
differentiable at zero.

**Claim.** For the given differential equation and the neutral crossing in the
[corrected Wronskian enclosure](threshold-wronskian.md), the following table counts
distinct decaying even modes in the entire open half-plane $\Re s>0$.

| Stiffness | Positive real $s$ | Non-real conjugate pairs of $s$ |
|---|---:|---:|
| $C<C_*$ | 1 | 0 |
| $C=C_*$ | 0 | 0 |
| $C>C_*$ | 0 | 1 |

The threshold state at $s=0$ lies on the boundary. Each non-real pair in the table
comes from one conjugate pair in $z$, taking the square root with positive real
part. The count does not place modes inside any particular finite rectangle.

## The reference operator on the positive space

Use $H=L^2(A\,dx)$ with the scalar product linear in the first argument.
Let $T$ be the closure of $\tau$ on smooth functions supported compactly
inside the open interval. The coefficient calculation under
[Sign and orientation](#sign-and-orientation-on-the-real-axis) gives
$V>t''/t=5/(16x^2)+1/(2x(1+x))+2/(1+x)^2>0$ independently of the operator.
Both endpoints are limit point by the Weyl alternative.
At zero the $x^{-1/4}$ solution fails square integrability. At infinity the
zero-energy growing solution has leading power $1/2+\mu$, where
$\mu^2=6+(C-4)^2/64$. Equivalently, a positive solution with positive slope
at one point grows at least linearly thereafter because $V>0$.
Thus $T$ is self-adjoint on the maximal domain. Integration by parts on the
core gives $T\le0$. Positivity of $V$ also follows from the comparison below.

At infinity for $z<0$ there is no nonzero square-integrable solution. In
$\xi=\int_1^x\sqrt A\,dt$, $F=A^{1/4}u$ satisfies
$F_{\xi\xi}=(z+U)F$ with
$U=V/A+A''/(4A^2)-5(A')^2/(16A^3)=O(x^{-2})$.
This change preserves the tail norm. For $z=-k^2$, $k>0$, the sine-kernel
integral from infinity constructs $e^{ik\xi}+o(1)$ and its conjugate with
differentiated asymptotics. Indeed the kernel is bounded by $1/k$ and the
ordered iterates by $(\int_\xi^\infty |U|/k)^j/j!$. Their Wronskian is
nonzero, and each nontrivial combination has positive limiting mean square.
Off the nonpositive real axis the analogous decaying solution follows by
factoring out $e^{-\sqrt z\,\xi}$ and using the kernel
$(1-e^{-2\sqrt z\,t})/(2\sqrt z)$ for a positive separation $t$.
At zero energy the decaying solution at infinity has leading power $1/2-\mu$ by the regular
singular equation in $1/x$.

## Completion and domain

Take a real smooth cutoff of the even zero-energy solution with unit singular
coefficient, equal to the solution near zero and zero for $x\ge1/2$.
Call it $e$. Let $h$ be the same cutoff applied to the derivative at $z=0$
of the normalized even local solution. Frobenius recursion gives
$h\sim-8x^{3/4}/9$, since the coefficient of $x$ after factoring out
$x^{-1/4}$ is $-2(C/16+43/96+4z/9)$. Hence $h\in H$ but $h\notin D(T)$,
because $\tau h=e$ near zero. Put
$$
 v=\tau e,\quad j=\tau h-e,\quad m=\operatorname{FP}\int A e^2,\quad
 d=\int A v e.
$$
Both $v,j$ vanish outside a compact subinterval of $(0,\infty)$.
The second scalar coordinate below retains the cross term with $e$. For
$g$ smooth and compactly supported away from zero write $F(g)=\int A g e$.
The same integral converges for $h$. On $D(T)$ use the graph-continuous extension
$$
 F(u)=(Tu,h)-(u,j),
$$
which agrees on the core by integration by parts. Extend linearly to
$D(T)\dotplus\mathbb C h$. This definition needs no pointwise expansion for general maximal-domain
vectors. For example a cutoff of $x^{11/10}$ belongs to $D(T)$ because
its image is $O(x^{1/10})$ and it is square integrable in the weighted
space. It need not be $O(x^{5/4})$. For any such function with convergent integral
and vanishing endpoint bracket against $h$, integration by parts on the
$D(T)$ component gives that integral.

Embed $ae+g$ as $(a,g,F(g))$ in $\mathcal P=\mathbb C\oplus H\oplus\mathbb C$
with the ordinary direct-sum topology and form
$$
 [(a,g,b),(q,k,l)]=(g,k)+m a\bar q+a\bar l+b\bar q.
$$
On compact regular even data this is the original polarized finite part in
the stated normalization. Indeed after removing $ae$ the remainder is
$O(x^{3/4})$ and the cross integral converges. The scalar block has determinant
$-1$, so this completion is a Pontryagin space of index one. The image of
$e$ and the interior test functions already spans a dense subspace.
Otherwise a nonzero continuous functional annihilating it would either
annihilate a dense set in $H$ or represent $F$ by an element of $H$ on
interior tests, forcing that element to equal $e$ almost everywhere.
The latter contradicts $e\notin H$. In particular the extra coordinate
cannot be dropped by completing only the zero-trace hyperplane in $H$.

Define the operator $S$ by the following graph, with $a,c\in\mathbb C$,
$u\in D(T)$ and $g=u+ch$:
$$
 X=(a,g,F(g)),\qquad
 SX=(c,Tu+av+cj,(g,v)+ad-mc).
$$
The first two coordinates represent $\tau(ae+g)$. The third enforces the
even boundary condition. For compact regular even inputs take $a$ and $c$
to be the leading coefficients of the input and its image under $\tau$.
Then $u=O(x^{7/4})$, so $u\in D(T)$ and its endpoint bracket against $e$
vanishes. Integration by parts gives the displayed third coordinate,
since $F(j)=(h,v)-m$ by the same identity with finite-part subtraction.
Here the bracket of $h$ with $e$ has only an inverse-square-root divergence
and no constant. Moreover the interior core approximates $u$ in graph norm,
and $F$ is graph-continuous there. Thus the displayed graph is generated
by these regular data once its closedness is proved.

## Self-adjointness and eigenvectors

The graph is symmetric for the displayed indefinite form. In detail use
the generators $(1,0,0)$, $(0,h,F(h))$ and $(0,u,F(u))$. Pairing the first
against the third gives $(v,u)$ on both sides, and against the second gives
$(v,h)$. Pairing the third against the second gives
$(Tu,h)=(u,j)+F(u)$. Two third generators pair by self-adjointness of $T$,
and the first two diagonal pairings are real.

For maximality suppose $Y=(q,k,l)$ and $Z=(b,w,n)$ satisfy
$[SX,Y]=[X,Z]$ for every generator. Testing the third gives
$$
 (Tu,k-bh)=(u,w-qv-bj).
$$
Thus $k-bh\in D(T)$ and $w=T(k-bh)+qv+bj$. Testing the first gives
$n=(k,v)+qd-mb$. Testing the second gives
$$
 l=(w,h)-(k,j)+bF(h)-q(v,h)=F(k).
$$
The last equality uses reality of $(j,h)$ and the formula for $w$.
Thus $Z=SY$. This proves self-adjointness and closedness.

For an eigenvector $c=za$ and the represented function solves the ordinary
equation. A vector with $a=0$ would give an eigenfunction of $T$. At zero energy
a kernel vector would be $O(x^{5/4})$ at zero and $O(x^{1/2-\mu})$
at infinity, with the corresponding differentiated asymptotics. Thus
the endpoint products vanish, and integrating the equation gives
$\int (|u'|^2+V|u|^2)=0$. At negative energy the tail excludes
square integrability, and elsewhere $T\le0$ excludes it. Normalize $a=1$.
The remainder $g$ has a convergent cross integral equal to $F(g)$ by its
Frobenius expansion. Green's formula for the represented function against
$e$ gives
$$
 z(m+F(g))-(d+(g,v))=-3B/2,
$$
where $B$ multiplies $x^{5/4}$ in the second throat solution. In fact the
lower bracket $u_{\rm full}'e-u_{\rm full}e'$ has divergent term
$-8z/(9\sqrt x)$ and constant $3B/2$. On the cutoff annulus
the derivative of this bracket equals $A u_{\rm full}(ze-v)$ with all
cutoff derivatives included in $v$. The upper bracket vanishes outside
the support. The third equation of the graph
therefore gives precisely $B=0$. Conversely for a decaying even solution
$u_{\rm full}-e-zh$ belongs to the maximal domain, and the same identity
gives the third equation. The completion introduces no extra eigenvectors.

## Existence of a nonpositive eigenline

Non-real eigenvectors are neutral by symmetry. Distinct eigenvalues in the
open upper half-plane have orthogonal eigenvectors by the same identity.
A nonpositive subspace has dimension at most one by projection onto the
one-dimensional negative coordinate. Indeed a vector in the kernel of
that projection has squared form equal to its positive Hilbert norm squared
and hence vanishes on a nonpositive subspace. Thus at least one of $i,2i$ is not
an eigenvalue. Denote it by $\zeta$. Reality excludes its conjugate too.

Both points belong to the resolvent. For right side $(b,w,n)$ in
$(S-\zeta)X=(b,w,n)$, first set $c=b+\zeta a$, then
$$
 u=(T-\zeta)^{-1}(w-av-cj+\zeta ch).
$$
The last scalar equation is affine in $a$ and has nonzero linear coefficient,
since otherwise the homogeneous problem would have a solution with $a=1$.
This inverse is bounded by graph continuity of $F$ and the graph-norm
resolvent bound of $T$. Conjugation gives the other point.

The Cayley transform $U=(S-\bar\zeta)(S-\zeta)^{-1}$ is bounded,
invertible and preserves the form by symmetry. Diagonalize the scalar block
and rescale to write the form as $\|p_+\|^2-|p_-|^2$. The nonpositive
lines have unique representatives $(p_+,1)$ with $\|p_+\|\le1$.
Apply $U$ and divide by the last coordinate, which cannot vanish because
the image is nonzero and nonpositive. This maps the weakly compact convex
unit ball continuously into itself in its weak topology, since pairing
the positive numerator against any fixed vector gives a weakly continuous
functional plus a constant. The scalar divisor is weakly continuous and
never vanishes. The
Schauder-Tychonoff theorem gives a fixed line. Its multiplier cannot be
one since $U-I=(\zeta-\bar\zeta)(S-\zeta)^{-1}$ is injective.
The line therefore lies in $D(S)$ and is an eigenline of $S$.

## Sign and orientation on the real axis

For real $z\ge0$ let $u_{z,C}$ decay at infinity and have unit leading
coefficient at zero. The solution can be chosen positive on the tail.
It stays positive all the way in by convexity and decay, and its leading
coefficient cannot vanish since $T$ has no nonnegative eigenvalue.
Write $M(z,C)=3B/2$ for its regular coefficient with the Wronskian factor.
This is the zero-energy Wronskian at $z=0$ up to a positive normalization.
The [producer](threshold_wronskian.py) starts each local series with
coefficient one, transports the even data with determinant one, and
evaluates $u_eu_d'-u_e'u_d$. At zero energy write its infinity solution
as $u_d=\alpha u_{0,C}$. Its positive tail and positive singular
coefficient give $\alpha>0$, so the recorded Wronskian is $\alpha M$.
The winding disk is in complex $C$ at fixed $z=0$. In particular
$M(0,C_*)=0$.

For $D=576x^2(1+x)^2(3x+4)^2$ the coefficients of
$D(V-t''/t)/x$ in ascending order are
$$
 576C-480,\quad144C^2-912C+12844,\quad
 216C^2-1872C+30744,\quad81C^2-648C+16524 .
$$
The quadratics have negative discriminants and positive leading terms.
The linear term is positive throughout the stiffness interval.
The coefficients of $D(1/(16x)-\partial_C V)/x^2$ are
$2928-288C,4500-432C,2160-162C,324$, all positive.
The trial $t$ is positive and strictly convex. Thus $V>0$ and
$(u_{z,C}'t-u_{z,C}t')'=(V+zA-t''/t)u_{z,C}t>0$.
The bracket vanishes at infinity, so $u_{z,C}/t$ decreases from one.
This proves the strict bound $0<u_{z,C}<t$ at every positive radius.

For two such solutions $u_1,u_2$, integration of the derivative of
$u_1u_2'-u_1'u_2$ gives
$$
 M_2-M_1=-\operatorname{FP}\int_0^\infty
 ((z_2-z_1)A+V_2-V_1)u_1u_2\,dx.
$$
The divergent coefficient cancels by the first Frobenius coefficient above.
For fixed $C$ and increasing $z$ the divided integrand is bounded above by
$At^2$. For fixed $z$ and increasing $C$ it is bounded above by $t^2/(16x)$,
also when the potential difference is negative. The corresponding singular
terms at zero coincide with those of their majorants. Substituting $x=r^2$
gives
$$
 \operatorname{FP}\int At^2=-\pi/2,\qquad
 \operatorname{FP}\int t^2/(16x)=-3\pi/32 .
$$
Indeed the respective integrands in $r$ are
$2(3r^2+4)/(9r^2(1+r^2)^2)$ and $1/(8r^2(1+r^2)^2)$.
The [exact check](finite_part_comparison.py) verifies both primitives, the
coefficient signs, both negative controls and the bracket inputs.
Consequently the two increasing secant slopes of $M$ exceed $\pi/2$
and $3\pi/32$ respectively. The threshold finite-part norm is strictly
below $-\pi/2$ in this normalization, proving the negative sign in H4.

These inequalities extend to one-sided derivative bounds at zero.
For clarity, fix $R>0$ and normalize at $R$ first. For $z\ge0$ the
normalized tail is positive, decreasing and bounded by one on $[R,\infty)$.
Its slope at $R$ is locally bounded by integrating the equation twice on
$[R,R+1]$ and using the value bounds there. Every convergent subsequence
of slopes gives a bounded limiting solution, unique by the growing second
solution at infinity. The normalized data are therefore continuous, jointly
in the two real parameters. The two local Frobenius bases are continuous
by the nonresonant recursion and ordinary continuation to $R$. Dividing
by the nonvanishing singular coefficient gives continuous $M$.
In the divided integrals the singularity after subtraction is uniformly
$O(x^{-1/2})$ by these series. At infinity $t^2$ times the bounded
weights is integrable. Dominated convergence gives the derivative identities
and strict signs. In particular the real energy derivative of this normalized
mismatch is nonzero. Identifying it with a derivative in another matching
convention requires a nonvanishing differentiable change of normalization.
A change of spectral variable also requires a nonzero Jacobian for
simplicity to transfer. The map $s\mapsto s^2$ fails that test at zero.

## Classification and continuity

The real monotonicity gives exactly one positive $z$ below $C_*$ by
continuity and unbounded growth, only zero at $C_*$, and neither above it.
Every such eigenvector has strictly negative norm by the trial bound.
Its orthogonal complement is positive, excluding any non-real pair.
Above $C_*$ the nonpositive eigenline must instead be non-real, since
negative energies were excluded at infinity. Reality supplies its conjugate
and index one excludes a second pair. This proves the table.

The branch cannot disappear at a nonzero continuum point or escape through
infinity as $C$ varies. To see this, choose the same cutoff locally in $C$.
The change in $V/A$ is bounded and continuous in supremum norm by its
rational formula, including both endpoint limits. Thus $T$ has fixed domain
and varies by a norm-continuous bounded perturbation. The compact cutoff
data $h,v,j,m,d,F(h)$ vary continuously by Frobenius expansion with its
leading singular term subtracted. For the homogeneous first two rows with $a=1$, set
$u_1=(T-\zeta)^{-1}(-v-\zeta j+\zeta^2h)$ and $g_1=u_1+\zeta h$.
The last scalar coefficient is
$(g_1,v)+d-m\zeta-\zeta F(g_1)$. It varies continuously because
$T(T-\zeta)^{-1}=I+\zeta(T-\zeta)^{-1}$ and the resolvent identity
give norm continuity into the common graph domain. The same estimates
apply to the terms involving the right side. The nonzero scalar
coefficient stays nonzero locally. The displayed resolvent construction
therefore works locally at the same $\zeta$ and varies in operator norm.
Identify the forms continuously by replacing the last coordinate by
$b+ma/2$ before diagonalizing the fixed scalar block.

Along any converging sequence of stiffnesses choose the nonpositive eigenline
with $\Im z\ge0$ and take a weakly convergent subsequence of its normalized
representatives $(p_+,1)$. The multipliers are bounded by the operator norms.
Pass to a further subsequence with convergent multipliers. Norm continuity
of the Cayley transforms gives the eigenline equation at the limit by weak
convergence. The last coordinate stays one, so the limit is nonzero.
Injectivity of $U-I$ excludes multiplier one.
Inverting the scalar Cayley map gives a finite limiting eigenvalue with
nonnegative imaginary part and a nonpositive eigenvector. The classification
leaves just one such eigenvalue at each stiffness. This proves continuity,
in particular convergence to zero from above and continuation to $105/32$.

## Scope of the certificate

The coefficient checks use exact arithmetic. The location of $C_*$ uses the
retained ball enclosure. The operator and fixed-point arguments are analytic.
They establish existence and uniqueness globally without a contour grid.
They do not certify a numerical tracker's residuals, a Newton radius, a Wigner
expansion, or the points where the pair crosses a vertical edge of a rectangle.
