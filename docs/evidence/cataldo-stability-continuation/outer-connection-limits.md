# Inward transfer and the limits of the connection coordinates

## Predictions for the retained inputs

An exploratory expansion of the rational potential suggests a global majorant
with its sharp coefficient at infinity. The check uses the recorded rational
expression rather than fitting values at large radius. The comparison
amplitude bound enters as an explicit analytic hypothesis.

| Input | Prediction | Falsifier |
|---|---|---|
| [Exact potential](outer-potential-exact.json) | On the full stiffness range, $0<-x^3\delta V<1033/72$ for $x>0$. | Failure of the coefficient signs after clearing the denominator, or a strictly smaller constant passing at $C=10$ in the limit. |
| Majorized Picard series | The correction disk excludes $-1$ from radius 10 onward. At 5 the same disk contains it. | A series bound at 10 at least one, or a first term at 5 at most one. |
| [Coulomb connection](outer-tail-coulomb.md) at $C=10$ | A simple zero of the comparison ratio occurs on the positive real axis below 0.1. | A gamma cancellation or a zero outside this range. |
| [Continuation](continuation.json) and [neutral enclosure](threshold-wronskian.json) | The quoted scales 0.0042 and 0.0011 are too small as literal radii for the retained endpoint. The endpoint lies left of the count rectangle. | The exact stiffness displacement fits 0.0042, the stored squared root fits 0.0011, or its principal square root has real part at least 0.0007. |

The last row tests stored binary64 data and bracket endpoints. It cannot
certify a root of the differential equation.

## A uniform inward enclosure

The [exact checks](outer_connection.py)
pass the four predictions at commit bbf6c6d14's inputs. Put $x=\rho$,
$D=576(1+x)^2(3x+4)^2$, $N=-Dx^3\delta V$, and $M=1033/72$.
The constant coefficient of $N$ vanishes. Its four higher coefficients
are positive quadratics in $C$ with negative discriminants. In $MD-N$
the constant is positive and every higher coefficient is concave in
$C$ and nonnegative at both endpoints. The leading coefficient vanishes
at $C=10$. Thus $0<-\delta V<M/x^3$ on the whole positive axis and
the supremum of $-x^3\delta V$ equals $M$. This strengthens the
[earlier outer bound](outer-potential-exact.md) and extends it inward.

Apply the [uniform Whittaker bound](whittaker-amplitude.md),
$|W(t)/W(x)|^2\le c_b=\sqrt{1+4/(3b)}$ for $t\ge x\ge b>0$.
The [Volterra equation](whittaker-tail-comparison.md) then propagates the
normalized data $u=W(1+h)$ directly to any positive match radius.
The kernel and its first derivative are bounded by $c_b(t-x)$ and $c_b$.
If the input is bounded by $t^{-n}$ the next term is bounded by
$c_b M x^{-n-1}/((n+1)(n+2))$, by integrating the two powers. The
derivative of the same term is bounded by $c_b M x^{-n-2}/(n+2)$.
Writing $a=c_b M/x$ gives the uniform bounds
$$
 |h|\le H(a)=\sum_{n\ge1}\frac{a^n}{n!(n+1)!},\qquad
 x|h'|\le aH'(a).
$$
The series converge locally uniformly, and the normalized kernel has
the same bounds in the zero-frequency limit. This encloses both components
without dividing by $1+h$. When $H<1$ it also bounds
$|u'/u-W'/W|\le aH'(a)/(x(1-H))$.
At $b=10$ use $c_b<1.0646$. After eight terms the ninth and later terms
sum to at most the ninth divided by $1-a/110$, giving $H<1$ throughout.
At $b=x=5$ the first term already exceeds one. The disk alone cannot
certify a logarithmic derivative there. This does not exhibit an actual zero.

## Stop report for a relative connection error

At a fixed match radius write $W=A_0 f_-+B_0 f_+$ in the Coulomb
Frobenius basis normalized by $x^{1/2\pm\mu}$, in the nonresonant case.
The Wronskian of $f_-,f_+$ is $2\mu$. Project the two components of $u$
onto this same basis, with coefficients $A,B$. Direct determinants give
$$
 A=A_0(1+h)-W h'f_+/(2\mu),\qquad
 B=B_0(1+h)+W h'f_-/(2\mu).
$$
Consequently with $J=aH'(a)/x$ and
$D_A=|A_0|(1-H)-|Wf_+|J/(2\mu)>0$,
$$
 |B/A-B_0/A_0|\le |W|^2J/(2\mu |A_0|D_A).
$$
For $B_0\ne0$ multiply by $|A_0/B_0|$ to bound the relative error.
There is a genuine obstruction to making that last estimate uniform.

At $C=10$, $\mu=\sqrt{105}/4$ and
$\kappa_0=3(\mu-5/2)/2$ lies strictly between zero and 0.1.
The [gamma quotient](outer-tail-coulomb.md) has denominator argument
$1/2-\mu+2\kappa_0/3=-2$ there. The other gamma factors are finite
and nonzero because $2\mu$ is nonintegral. Thus $B_0/A_0$ has a simple
zero **inside** the stated parameter set. The point lies on the positive
real ray, unlike the negative zero near the neutral stiffness.

At this frequency the two real decaying solutions are positive and
strictly decreasing by positivity of their equation coefficients
([potential positivity](even-count-stop-report.md)). Normalize them positive
at infinity. The derivative of $Wu'-W'u$ is $\delta V Wu<0$ and its
limit is zero at infinity. Thus the bracket is strictly positive at every
finite radius. Since $W=A_0 f_-$ there, $B\ne0$. Also $f_+$ starts
positive and increasing and stays so by convexity, hence $A\ne0$.
The fixed-radius relative correction has a pole. A smaller quadrature
error cannot repair it.

The same projection also fails at the neutral stiffness in the limit
$\kappa\downarrow0$. There $2\mu$ lies strictly between four and five.
Normalize both decaying solutions at a fixed positive match radius.
The zero-energy comparison solution is proportional to $x^{1/2-\mu}$.
The full solution has the same leading power at infinity. Their bracket
vanishes there, and the same strict derivative sign gives $B\ne0$
at the match. The positive power solution again gives $A\ne0$.
Along the positive real frequency axis both normalized solutions and
their slopes converge at the match by the bounded-tail argument in
[the real-axis comparison](finite-part-comparison.md#sign-and-orientation-on-the-real-axis).
It applies to the comparison potential too, since it is positive and
the second zero-energy solution grows. The two Coulomb basis solutions
vary continuously by nonresonant Frobenius recursion. Thus $B/A$ tends
to a nonzero limit while the gamma quotient tends to zero as
$\kappa^{2\mu}$. The fixed-radius relative error is unbounded even
locally in this convention. At $C=8$ the integer exponent difference also
requires a resonant basis. Use the absolute determinant or overlapping
projective coordinates, then fix the analytic subtraction convention
before estimating a threshold remainder. This counterexample concerns
the stated common-basis projection. A renormalized matching coefficient
needs its own definition and proof. A basis that absorbs the zero-energy residual can change the limit.

## Stop report for the proposed Newton neighborhood

The [quoted scales](kappa-uniform-stop-report.md) are rounded. Read as
literal radii they exclude the intended endpoint in both coordinates.
The upper rational bracket endpoint gives
$105/32-C_*>0.0042276$. The retained real part of $s^2$ at $105/32$
is $-0.0011181733272290718$. A box ending at 0.0042 and 0.0011 cannot
validate that stored track. The first discrepancy uses an enclosure.
The second tests the tracker only.

There is a further domain issue. The physical decaying data on opposite
sides of the negative energy cut cannot be represented by one analytic
function on a disk centered at zero. At any nonzero imaginary frequency
the outgoing and incoming solutions are conjugates and their Wronskian
is nonzero by their oscillatory normalization. They therefore give
different logarithmic derivatives at a common radius. This argument
uses the full equation after the Liouville change with integrable tail,
as in the [finite-part analysis](finite-part-form-index.md) for the model.
A half-sheet estimate can still work. It needs a specified analytic
normalization for the inner pair and bounds on the divided difference
on that sheet. The two-component enclosure above alone does not provide
those derivative bounds. The Newton radius remains unverified.

The [finite-part comparison](finite-part-comparison.md) supplies an
alternative existence proof up to and beyond $105/32$. It proves the
negative threshold norm and a nonzero right energy derivative for the
normalized mismatch $M$. If $M=D(Q-P c_\mu\kappa^{2\mu}g)$ with $D$
continuous and nonzero at the crossing, $P g$ bounded and $Q$
differentiable there, division by $z=s^2$ gives $Q_z=M_z/D$ at the
crossing since $Q(0,C_*)=0$ and $\mu>1$. The unsubtracted projection
above violates the required small remainder. This conditional implication
does not supply a second derivative estimate for the subtracted convention.

## Stop report for the rectangular count

The [original count](even-count-stop-report.md) uses a vertical edge at
$\Re s=0.0007$. The endpoint at $105/32$ has $s^2=a+ib$ with
$a<0$, $b>0$ and $a^2+b^2<(2(0.0007)^2-a)^2$ on the stored values.
Its principal square root lies strictly to the left of the edge.
Thus a disk test on that rectangle, even if exact, cannot certify inclusion
of this endpoint. A positive fixed edge also misses a whole neighborhood
of any branch converging to zero. Extending the contour to the imaginary
axis instead loses the open-half-plane pole argument at the origin.

The recorded Riccati disks do not retain Taylor coefficients for restriction
to smaller arcs. Subdivision of their inputs without fresh propagation
leaves the same radius. A rectangular localization needs regenerated
per-arc data and a separate threshold patch or crossing brackets.
A global count of distinct eigenlines answers a different question from
a winding with algebraic multiplicities on this rectangle. Neither the
stored track nor the replay comparison certifies that winding.
