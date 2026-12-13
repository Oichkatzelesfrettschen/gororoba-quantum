# Cataldo impedance and finite counts

## Acceptance plan

1. Trace the radial equation through the throat basis, outer normalization and determinant. Check that each change of variable carries its weight and branch.
2. Locate each missing estimate in the earlier reports. Separate the threshold, connection convention and contour claims.
3. Link the successor from the evidence index. Check each proposed output against the original observable.
4. Compare the rational coefficients with the original Liouville reduction and check the count against the fourteen published samples. Preserve discrepancies.
5. Record dependencies and a rejection test for every certificate below.
6. Give the common differential equation and error transport one implementation. Keep historical inputs and their replay identities intact. Check the new verifier on deliberately damaged inputs.

## Predictions before verification

The exact potential in [the rational reduction](outer-potential-exact.md) controls the logarithmic equation.
On the negative imaginary radius the real part of its static coefficient stays above 1/10 for stiffness from 16/5 through 10.
A nonpositive margin after exact subdivision rejects this certificate.
At 105/32 a Newton disk in squared frequency lies within 0.0002 of -0.0011182 and separates from zero.
A derivative disk containing zero or failure of strict self-mapping rejects the radius.
The [sampled counts](even-root-count.md) predict seven counts of two, five of zero and two of one in decreasing stiffness order.
An enclosure that touches an edge fails to certify that count.
The real root and the upper member of the pair each cross the left edge once.
An additional crossing refutes this prediction.
A uniform subtracted estimate must state its normalization, domain and error function.
A divergent constant at zero rejects uniformity there.

## Walkthrough and scope

The [shooting reduction](outer-tail-coulomb.md) takes $x=r-1=y^2$.
Removing the first derivative adds $P'/2+P^2/4$ to $-B$.
Write $z=s^2$, $x=dt$ with $|d|=1$, $l=\log t$, and $v=u/\sqrt{x}$ on the principal branch.
Then $v_{ll}=Qv$ with
$$
 Q=Q_0+zF,\qquad Q_0=1/4+x^2 V,\qquad F=x^2/3+4x/9.
$$
The quarter comes from differentiating the square root twice.
The two terms of $F$ carry the constant and Coulomb parts of the energy.
The [exact coefficients](outer-potential-exact.json) give $Q_0(0)=9/16$ and
$Q_0(\infty)=6+(C-4)^2/64=\mu^2$.
The exponents in $l$ are $\pm3/4$ at the throat.
The first singular correction divides $C/16+43/96+4z/9$ by
$(1-3/4)^2-9/16=-1/2$.
The two leading coefficients one give Wronskian $3/2$ in $l$.
Thus a decaying solution with leading singular coefficient one has
regular coefficient $2M/3$ in the [operator convention](finite-part-comparison.md).
Its zero tests the even boundary condition.

The [threshold enclosure](threshold-wronskian.md) fixes the sign change at zero.
It gives neither complex derivative bounds nor a disk through the cut.
The [inward estimate](outer-connection-limits.md) controls both wave components.
It supersedes the cost obstruction for that transfer alone.
Its fixed-radius relative projection has a pole even at positive frequency.
The [rectangle report](even-count-stop-report.md) samples a different observable.
The real root leaves at positive energy $0.0007^2$, before the neutral point.
At a boundary zero the ordinary winding is undefined.

## Coefficient check and roadmap

Partial fractions of the recorded $V$ give $5/(16x^2)+(6C+43)/(96x)$ at zero.
At $C=4,9/2$ the measured imaginary parts of $z$ are 0.00033867 and 0.00151761.
The left edge in this variable satisfies $\Im z=2a\sqrt{a^2-\Re z}$ with $a=7/10000$.
The measured values straddle it. They supply seeds alone.

1. Clear the rational denominators in the rotated energy inequality. Reject a negative coefficient after subdivision.
2. Use the energy margin to subtract the constant and linear throat response. Test a contraction on disks that shrink before the cut endpoint.
3. Subtract the first outer scattering iterate in scaled coordinates. Bound both the change of amplitude and the transverse connection. Retain the pole restriction on any relative claim.
4. Transport the regular and even columns with explicit tails. Require separation of the regular column from every admissible exterior datum.
5. Use analytic simplicity and the global count to convert local enclosures to windings. Check the left edge separately and distinguish point counts from a continuum certificate.
6. Check scalar implications in the proof repository. Keep the differential equation hypotheses visible at each use.

## Rotated boundary condition

Take $d=(3-4i)/5$. The static coefficient satisfies
$$
 \Re Q_0\ge 1/2,\qquad
 \Re Q_0\ge H_{ll}/H=(3/4+3b/2)^2-3b(1-b)/2,
 \quad H=t^{-3/4}(1+t/4)^{-3/2},\quad b=t/(4+t).
$$
For each inequality multiply the difference by
$|576(1+x)^2(3x+4)^2|^2(t+4)^2$.
Each coefficient in $t$ is quadratic or lower in $C$.
On $[k,k+3]$ for $k=3,6,9$, its values at both ends and
its value plus $3/2$ times its derivative at the left end are nonnegative.
These are its three Bernstein coefficients.

For $\Re(zd^2)>0$ choose the square root with $\Re(sd)>0$.
The sector between the physical and rotated rays for first-quadrant $s$
has no coefficient pole. The same decaying line continues between them.
Indeed put $k=s/\sqrt3$, $w=e^{-kx}x^{-2k/3}$ and divide the equation by this trial wave.
The residual potential is $O(x^{-2})$ locally uniformly away from $k=0$.
The integral kernel from $x$ to $y$ is $w(y)^2\int_x^y w(r)^{-2}dr$.
On closed subsectors of strict decay the exponential bounds this kernel uniformly at large radius.
Equivalently integrate to infinity along a fixed interior direction from each starting point in the sector.
The iterated integrals converge normally by the exponential bound and the integrable residual.
The resulting analytic solution has ratio to $w$ tending to one on both rays.
Uniqueness follows from the Wronskian. At the imaginary boundary use that same interior direction.
Differentiating the integral gives a ratio derivative tending to zero there.
At zero frequency the regular singular expansion at infinity gives decay $t^{-\mu}$ for $v$.

Completing the square gives
$$
 \Re Q\ge 1/2-4\Re(zd)^2/(27\Re(zd^2)).
$$
For a positive lower bound $q$, integration against the conjugate on a tail gives
$-\Re(\bar v v_l)=\int(|v_l|^2+\Re Q |v|^2)dl>0$ at its left end.
Thus $f=-v_l/v$ lies in the right half-plane. A regular solution has the opposite sign
by integrating from the throat. The singular normalization therefore exists and depends
holomorphically on the parameters where the estimates are strict.


### Detail of the analytic estimates

To see normal convergence of the continued wave, write $y=x+bd$ along
the integration path with $b\ge0$. On a closed angular range with
$\Re(kd)>0$, $|x+bd|$ is comparable to $|x|+b$.
For $0\le a\le b$, the power factor in $|w(x+bd)/w(x+ad)|^2$
is bounded by a constant times $(1+b-a)^{4|k|/3}$ for $|x|\ge1$.
The exponential contributes $e^{-2\Re(kd)(b-a)}$.
Integration in $a$ gives a constant. Iterating the remaining
$O((|x|+b)^{-2})$ tail bounds term $n$ by $(K/|x|)^n/n!$.
Differentiation of the original kernel, whose lower-end value is zero,
bounds the ratio derivative by $O(|x|^{-2})$.
These estimates are local in frequency. They justify the choice of line
for each nonzero frequency. The energy inequality supplies the uniform bound.

The finite-part identity uses the bilinear product. The energy inequality
uses the Hermitian product. In particular a term $G=g_1x+O(x^2)$
contributes $2g_1 x^{-1/2}$ to the divergent integral from $x$.
The derivative of the linear throat correction contributes its negative
in the bracket at $x$. The remaining constant is the regular coefficient
times $3/2$. This calculation also applies when $C$ varies on an ellipse.

More precisely the entire rotated half-plane $\Re(zd^2)>0$ carries the
holomorphic function $s=\sqrt{zd^2}/d$ with the principal square root on the right.
The Volterra iterates use that function throughout. On compact parameter
sets its rotated decay rate has a positive minimum, so normal convergence
gives a holomorphic wave and derivative at a fixed sufficiently large point.
Continuation by the regular equation gives holomorphic data at each finite point.
The tail energy excludes a zero there and the full-line energy excludes a vanishing
singular coefficient wherever the positive margin holds.
Consequently $f$ and $M$ are holomorphic there, including on the whole Newton disk.
In its upper part $s$ has positive real and imaginary parts. In its lower
part the continuation has negative real part. Replacing that value by
the other square root would produce the incoming physical solution and
invalidate the Cauchy estimate. The disk never contains the branch point.
The same construction applies on the two nested ellipses below.

Only the zero profile rotates in the finite-part linear coefficient.
Near the throat $Fv_0^2=(4/9)x^{-1/2}+O(|x|^{1/2})$ in logarithmic measure.
Subtract the primitive of the leading power on the small arc.
The rest is $O(\epsilon^{1/2})$ after integration.
At infinity the integral on the large arc is $O(R^{2-2\mu})$.
The regular singular expansion there is uniform in angle on the closed sector
for fixed real stiffness. The maximum principle needs only the chosen ray.
The real ray uses the same profile with length 4.

## Subtraction at the throat

The zero solution satisfies $|v_0|\le H$. Indeed
$(|v_0|)_{ll}\ge\Re Q_0 |v_0|$ away from zeros and the difference
$|v_0|-H$ tends to zero at both ends. A positive interior maximum contradicts the inequality.
The difference $w=v_z-v_0$ and its derivative decay at both ends, including
$O(t^{1/4})$ at zero. Its equation gives $\|w\|_2\le |z|\|Fv_0\|_2/q$ in $dl$.
The Wronskian identity of the real comparison applies on this ray after subtracting
the leading divergence at zero. The finite part of $\int Fv_0^2 dl$ rotates to
the real axis because its next throat power is integrable and its outer arc vanishes.
Thus for $M_j$ the constant and linear coefficients in $z$,
$$
 M-M_0-zM_1=-z\int Fv_0 w\,dl,\qquad
 |M-M_0-zM_1|\le I |z|^2/q.
$$
Here $I=\int(t^2/3+4t/9)^2 H^2 dl<5.6$.
The powers $1/2,3/2,5/2$ in the beta integrals give respectively
$2(16/81)3\pi/8$, $8(8/27)\pi/8$ and $32(1/9)3\pi/8$.
The same estimate on the positive real ray identifies $M_1$ with the right derivative.

## Newton disks up to 105/32

For $C_*<C\le105/32$ set $m=M_0/M_1$.
The real comparison gives $M_1>\pi/2$.
The lower trial $h=x^{-1/4}(1+x)^{-2}$ has $h''/h>V$ on this stiffness range.
Indeed the four ascending coefficients after clearing the same denominator as the
[upper trial](finite-part-comparison.md) and removing $x$ are
$5088-576C,35540+912C-144C^2,34056+1872C-216C^2,6804+648C-81C^2$.
The reversed Wronskian comparison gives $h<u_0$.
Also $V_C\ge1/(16x)-1/4$ by clearing denominators.
Use the lower trial for the positive term and the upper trial for the negative term in the finite-part secant.
This gives $M_0\le(35\pi/256+\pi/8)(C-C_*)$, hence $0<m<0.00223$.

On $|z+m|\le0.27m$ the real part of $zd^2$ is at least $0.01m$.
Since $|\Re(zd)|\le0.87m$, one may take $q=0.47$.
The remainder is bounded by $13(1.27m)^2$.
Cauchy's inequalities at the center give $|M'(-m)|>1.39$.
On the inner disk of radius $0.025m$ they give $|M''|<730$.
Consequently the Newton correction is at most $13m^2/1.39<0.021m$.
The scalar Kantorovich majorant $0.021m-r+(730/1.39)r^2/2$ is negative at $r=0.025m$.
Its smaller root bounds the convergent Newton iteration from $-m$.
The same derivative estimate gives $|M'-M_1|<0.20$ throughout the inner disk.
On the negative real diameter the flux $\Im(\bar u u')=\Im M$ is strictly negative
by the outgoing asymptotic $e^{-kx}x^{-2k/3}$ with positive imaginary $k$.
Since $\partial_{\Im z}\Im M=\Re M'>0$, the zero lies above the diameter.
This selects the physical solution. The disks shrink to zero at the neutral point.
Their square roots satisfy $\Re s\le0.025\sqrt m/(2\sqrt{0.975})<0.0007$.

The [retained bracket](threshold-wronskian.json) puts the neutral point between
3.27702239954320 and 3.27702239954408. In particular $105/32-C_*<0.004228$.
Multiplication by $67/128$ gives $m<0.002214$, inside the bound used above.
The minimum energy margin using 0.00223 exceeds 0.474.
The center derivative lower bound exceeds 1.396 and the second derivative
bound $26(1.27/0.245)^2$ is below 699. The positive-energy edge test
uses a different stiffness from the neutral zero.

## Outer connection with explicit subtraction

Use the [Volterra iterates](outer-connection-limits.md) $h_n$ of the full rational residual,
with $h_0=1$, at $X=1/r$, $r=|\kappa|\in(0,0.75]$ in the closed first quadrant.
Subtract the data of $W\sum_{n=1}^N h_n$ from the full wave and its derivative
before projecting onto the Coulomb basis. The subtraction includes the derivative of the product.
This prescription fixes both the scale and the finite part. It depends on $r$ and serves an estimate on rays.
The Newton proof uses the holomorphic throat normalization separately.

Put $a=\sqrt{1+4r/3}(1033/72)r<16$ and
$T_N=\sum_{n>N}n a^n/(n!(n+1)!)$.
The retained wave is $W(1+e)$ with $|e|,X|e'|\le T_N$.
Choose the first $N\ge1$ whose geometric tail bound is below $10^{-6}$, replacing the square root in $a$ by 1.415.
The ratio of successive summands is $a/[n(n+2)]$, so $N=15$ already suffices.
Near zero the choice is one and $T_1=O(r^2)$.

For $K=\kappa X$ the integral representation of the confluent hypergeometric $U$
in the decaying Whittaker wave gives
$$
 X^{\mu-1/2}W/A_0=\frac{e^{-K}}{\Gamma(2\mu)}
 \int_0^\infty e^{-v}v^{\mu-1/2+2\kappa/3}
 (v+2K)^{\mu-1/2-2\kappa/3}dv.
$$
Substitute $v=2K t$ and rotate to the positive axis, then take the boundary limit by domination.
Both real exponents are positive and sum to $2\mu-1<5$.
The phase costs at most $e^{\pi/4}$.
Since $\Gamma(2\mu)>1$, integrating $e^{-v}(v+2)^5$ gives a bound below 10000 including the phase.
The regular wave satisfies $|f_+|X^{-1/2-\mu}\le e^3<21$ by the Kummer series,
since $|1/2+\mu+2\kappa/3+j|\le1+2\mu+j$ for $j\ge0$.

The [projection determinants](outer-connection-limits.md) with $e$ in place of $h$
now give $|A/A_0|\ge1-52501T_N>0.94$ and
$$
 \left|\frac{B/A-B_0/A_0}{\kappa^{2\mu}}\right|
 \le \frac{10^8 T_N}{2\mu(1-52501T_N)}.
$$
This absolute scaled remainder extends by zero at the origin.
At exponent resonance use the regular wave and the difference of ratios defined by
$W^2 e'/(2\mu A A_0)$, invariant under a common shear of the singular wave by the regular one.
Away from resonance and gamma zeros, division by the modulus of the
[scaled gamma quotient](outer-tail-coulomb.md) gives a relative bound.
The relative bound at the comparison zero remains impossible.
The finite subtractions must be added back to recover the original data.
This result assigns no coefficient to a logarithm in the unsubtracted Wigner observable.

## Transport and multiplicity

The real sign probes use positive real energy and $d=1$.
The cover requires the entire real part of each sampled energy and its
forward shift to be negative, selecting the second rotated ray.
Only the ellipse estimates use complex stiffness. The point solver accepts real stiffness.
The [verifier](impedance.py) starts both $u$ columns at $x=d/32$.
For $u=x^a\sum c_k$ at this point the Euler recurrence divides by $D_0 k(k+2a-1)$.
For $k>n\ge38$ each prior Euler multiplier divided by $k(k+2a-1)$ has modulus below two.
The checked weighted coefficient sum below one propagates $|c_{n+j}|\le T3^{-j}$
from the last six terms with $T=\sum_{i=0}^5|c_{n-i}|3^{-i}$.
Summing the geometric series and its derivative bounds both tails by $(n+5)T$.

On a step $x=x_0(1+hw)$ the equation is $D u_{ww}=Nu$ after including
$(1+hw)^2$ in the denominator and $h^2$ in the numerator.
Every denominator factor increases in modulus on $0\le w\le1$.
A polynomial with exact initial data has defect bounded by the coefficient sum of
$D p''-Np$ divided by $|D(0)|$.
In the max norm on $(S u,u_w)$ with $S^2=1+\sum|N_j/D(0)|$ the evolution norm is at most $S$.
Variation of constants bounds the final error by the defect times $e^S$.
Midpoint rounding of the polynomial enters this defect.

At the last point put $J(U)=xU'-U/2$.
The exact match is $-3(J(E)+fE)/(2(J(R)+fR))$.
For $\Re f>0$ its distance from the value at zero is at most
$9|x|/(4\Re(J(R)\bar R))$ by the Wronskian and $\Re(1/f)>0$.
The choice of final radius affects precision alone.

At a nonreal zero a vanishing $M_z$ gives a second vector by differentiating the normalized solution.
Its singular and independent regular coefficients vanish, the derivative of the forced linear throat term
satisfies the differentiated domain relation, and exponential decay persists locally.
In the [linearization](finite-part-comparison.md) this is a Jordan chain of length two
because only the regular coefficient violates the eigenvector equation away from a zero.
Self-adjointness makes its span totally isotropic by applying the bracket identity successively
to the eigenvector and generalized vector, using $z-\bar z\ne0$.
Index one excludes that span. Positive real zeros are simple by the real derivative bound.
The Jacobian $2s$ is nonzero inside the rectangle.
The regular coefficient and the pole-free physical matching determinant differ locally by an analytic unit.
The argument principle therefore counts the localized simple modes with multiplicity.

## Continuum certificate

For positive real $z$ the upper and lower trials and strict monotonicity apply.
[Sign checks](impedance_bounds.py) at $z=49/10^8$ give opposite signs at
3.277020 and 3.277021. At $C=16/5,z=4$ the sign is positive.
Thus the real mode stays below the right edge and leaves the rectangle once.
The shrinking disks handle the next interval through $105/32$.

The [cover verifier](winding.py) uses a second ray $d=(8-15i)/17$.
The same static tests hold with 8 in place of 4 in $H,b$ and $I<27$.
The [coefficient checks](impedance_bounds.py) multiply a Bernstein control polynomial
by positive factors $1+t$ until its coefficients certify the sign.
They also check the exploratory negative imaginary ray with margin $1/10$.
For complex stiffness with real part between 3 and 11 and imaginary part of modulus below one,
$|\partial_C Q_0|\le\min(t,1)/2$ on the second ray.
Indeed the numerator derivative has absolute coefficients bounded in ascending positive degrees
by 576, 2300, 3000 and 1200.
The denominator modulus is at least $(25/34)^2$ times its positive-axis value.
Compare coefficients both with that polynomial and with its product by $t$.

Each row of the [witness](impedance-cover.txt) gives exact decimal endpoints and
the real and imaginary coefficients of a trial polynomial $p$ in the Chebyshev basis
on the rescaled interval $-1\le y\le1$. The norm $L$ of its constant coefficient sets the scale.
The exploratory construction interpolates ten approximate roots per interval.
The starting values use local polynomial interpolation of six nearby tracker rows.
Two secant updates after a forward difference and a final correction supply trial values.
Every coefficient may change if the independent inequalities still hold.

On the Bernstein ellipse of radius 3.5 take $z=p(y)+w$ with $|w|\le L/10^8$.
On the ellipse of radius 1.02 allow $|w|\le L/10$.
The verifier covers each boundary in 256 angular intervals.
It requires $\Re(zd^2)>0$ and
$$
 27(0.4-|\Im C|/2)\Re(zd^2)>4\Re(zd)^2 .
$$
The energy margin therefore exceeds 0.1. For fixed $t,w$ the real part of $Q$
is harmonic in $y$, so the margin extends inside. The same principle bounds
the parameters there. These checks give a single analytic decaying line
on the continuation of the upper sheet even when the trial point lies across the cut.

For any fixed real reference stiffness $C_0$ on the interval, subtract the zero solution at $C_0$.
With $G=Q(C,z)-Q_0(C_0)$ the same Wronskian and energy calculation gives
$$
 |M-M(0,C_0)+\operatorname{FP}\int Gv_0^2 dl|
 \le10\|Gv_0\|_2^2,\qquad
 \|Gv_0\|_2\le\sqrt{27}|z|+|C-C_0|.
$$
For the second term integrate $\min(t,1)^2t^{-3/2}/4$ in $dl$.
The subtracted expression differs from $M$ by a polynomial of degree at most nine in $y$
and at most one in $w$. Interpolation reproduces that polynomial exactly.
On the larger ellipse the error function is bounded by $10^6$ using $|z|<3$.
On the smaller ellipse choose $C_0=\Re C$ for the estimate in $w$ at fixed $y$.
Here the static comparison holds throughout $[3,12]$.
The bounds $|\Im C|<L$ and $|z|<2L$ give $1400L^2$ for the error function.

At 42 first-kind Chebyshev nodes the verifier encloses $M(C,p)$ and its forward secant
of step $h=L/10^8$. For either value before differencing the interpolation error is at most
$E=8\cdot10^6(1.02/3.5)^{42}$ on the smaller ellipse.
Indeed the Laurent series in the ellipse variable gives coefficient bounds
$2\cdot10^6/3.5^j$. Each higher cosine aliases to zero or a signed lower cosine at the nodes.
Sum both tails using $|T_j|\le1.02^j$.
The discrete cosine coefficient sums bound the residual by $r/2$ for $r=L/10^{10}$
and the distance of the secant from 2 by one, including $2E/h$.
By Cauchy at radius $L/10$, each divided difference of step $|w|\le h$
deviates from the derivative by at most
$1400L^2 h/((L/10)^2(1-10h/L))<0.003$.
On $|w|=r$ the discrepancy from $2w$ is therefore below $1.506r$.
Rouché gives exactly one simple zero analytic in $y$ on the smaller ellipse.
Its difference from $p$ has derivative at most $10000r$ on the interval
since the distance to that ellipse exceeds $0.0001$.

For the true $z$ the verifier requires $\Im z>0$, $\Re z<0$ and $|z|<3$.
The principal square root therefore misses the upper and right edges.
The sign of
$$
 D=(\Im z)^2-4a^2(a^2-\Re z)
$$
is the sign of $\Re s-a$ by factoring out $4(a^2+(\Im s)^2)$.
On each of 128 subintervals either the sign is strict or the derivative
$2\Im z\Im z'+4a^2\Re z'$ must be positive.
A crossing interval needs opposite strict endpoint signs.
Every zero on it is simple and increasing, hence unique.
The conjugate meets the edge simultaneously.

## Formal scope

The scalar real inequalities live in gororoba-math at
`lean/GororobaMath/Analysis/CataldoImpedance.lean`, commit `02b57b4d47b99df87351fec10cecf56b90c0b441`,
SHA256 `766fa7aace529e2ef3c3c50e7a7eb74b32fb021de7b64db4f5c016f7e268ed1b`.
The four theorems check the Newton constants, the transverse division,
the exterior energy denominator and the vertical comparison.
The analytic inputs, complex arithmetic and interval evaluation remain separate.

## Results and replay

The pinned runner image at 05e6f8410 checks 34 closed intervals with 192-bit
Arb arithmetic and five workers. The first fourteen place the upper root to
the left. The next contains a unique contact. The last nineteen place it
to the right. Direct interval substitution on the contact slice gives
opposite signs at 4.21044 and 4.21045.
At $105/32$ the disk lies within $10^{-12}$ of
$-0.00111833070853+6.27441\times10^{-10}i$.
The stored real component differs by more than $1.57\times10^{-7}$.
The two values describe different accuracy levels. The older trajectory
remains an exploratory seed.

Write $C_r$ for the unique real contact in $(3.277020,3.277021)$ and
$C_p$ for the upper contact in $(4.21044,4.21045)$.
The counterclockwise winding of the pole-free determinant on
$[0.0007,2]+i[-3,3]$ follows from the argument principle.

| Stiffness | Winding | Published samples in the interval |
|---|---|---|
| $16/5\le C<C_r$ | 1 | 16/5, 13/4 |
| $C_r<C<C_p$ | 0 | 33/10, 17/5, 7/2, 15/4, 4 |
| $C_p<C\le10$ | 2 | 9/2, 5, 6, 281/40, 321/40, 361/40, 10 |

At either contact the contour contains a zero.
All fourteen [sampled counts](even-root-count.md) agree.
The proof uses the retained neutral enclosure and the finite-part classification.
It supplies a count without unwrapping any sampled phases.

From the repository root run the on-demand gate
`sh ci/pr_checks.sh gates --gates core-cataldo-impedance`.
Its two commands check the static inputs and real signs, then the entire cover.
The [calibration tests](../../../tests/scripts/test_cataldo_impedance.py) check the
Wronskian, transport determinant, damaged residual and slope samples, an invalid
domain and a gap. The [review record](../../archive/reviews/cataldo-impedance/record.md)
distinguishes the analytic assumptions from the checks.

The shared [equation](impedance.py) supplies the rational coefficients to both
checks. The earlier Riccati, threshold and sampled producers retain their own
normalizations and identities. The new verifier consumes only the exact potential
identity and the trial polynomials. Its coverage check supersedes the sampled
inference about the finite rectangle. A claim about the unsubtracted logarithm
still requires a matching theorem that restores the removed iterates at fixed radius.
