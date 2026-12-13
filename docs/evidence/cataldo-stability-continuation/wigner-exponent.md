# The Wigner logarithm for the full exterior equation

## Prediction and controls

The [truncated-tail extraction](kappa2-log-extraction.md) discriminates
between two quadratic coefficients. The full rational equation supplies
an independent test. Expand the potential from [impedance.py](impedance.py)
at infinity and solve the exponent recurrence before and after a translation
that cancels the inverse cube. Both routes predict the numerator 3 for
the squared inverse-cube term and a total exponent correction between
0.513 and 0.515 on the neutral bracket. A mismatch, a failed enclosure
or acceptance of the competing numerator 1 + 2μ² refutes the check.
Run `python3 wigner_exponent.py --check` from this directory.
The analytic transfer predicts the relative coefficient −γ/3 for
the physical width divided by the running power of frequency.

## Observable and result

Use the [even determinant](impedance.md) with $z=s^2=3\kappa^2$.
Take the upper zero as $C$ decreases to the [neutral point](threshold-wronskian.json).
Write $k=\sqrt{-\Re z}$, $Y=\Im z$, $R=Y/k^{2\mu(C)}$ and $R_0=\lim R$.
The full rational potential gives
$$
 R/R_0=1+\frac{a\pi}{2\sqrt3} k -\frac{\gamma_*}{3} k^2\log k + O(k^2),
 \qquad a=4/3,
$$
where the star evaluates at neutrality and
$$
 \gamma=-\frac{c}{2\mu(\mu^2-1)}
 -\frac{2ab}{\mu(4\mu^2-1)}
 +\frac{3b^2}{2\mu(\mu^2-1)(4\mu^2-1)}.
$$
Here $b,c$ multiply the inverse cube and quartic. The coefficient refers to
the unsubtracted physical width. The [fixed-radius Coulomb projection](outer-connection-limits.md)
also contains an additive analytic background. Its raw logarithm is a different observable.
The expansion is local and gives no error bar at the largest tracked frequency.

## Remove the inverse cube

The [rational equation](outer-potential-exact.md) reads
$u''=[\kappa^2(1+a/x)+V(x)]u$. The expansion of $x^2 V$ starts with
$B+b/x+c/x^2$, where
$$
 B=\mu^2-1/4,\quad \mu^2=6+(C-4)^2/64,\quad
 b=-121/9+2C/9-C^2/32,\quad c=2014/81-43C/216+3C^2/64.
$$
Set $x=r+h$ on the exterior. The next two coefficients of $r^2 V(r+h)$
are $b-2Bh$ and $c-3bh+3Bh^2$. Choose $h=b/(2B)$.
The remaining quartic is $D=c-3bh/2$. The energy term also changes.
Put $t=1/r$, $y=\kappa r$, $u=\sqrt r\,v$. With
$L=y\partial_y-t\partial_t$ the equation along $ty=\kappa$ becomes
$$
 v_{\log r,\log r}=(\mu^2+U)v,\qquad
 U=D t^2+O(t^3)+y^2(1+a t-a h t^2+O(t^3)).
$$
Both remainders are convergent series in $t$ since the coefficients are rational
and regular at $t=0$ after scaling. The shift acts only at large radius.
Continue back to the original throat in $x$.

## Convergent columns

Seek $v=r^{\nu_0+\delta}P(t,y)$ for each $\nu_0=\pm\mu$.
Normalize $P=1+H$ by deleting every diagonal coefficient of $H$.
The diagonal projection $J$ keeps $t^i y^i$ and $\delta$ belongs to its range.
Thus $L\delta=0$. Work in the complex Banach algebra of absolutely summable
coefficients on the unit bidisk after replacing $(t,y)$ by $(\epsilon T,\epsilon Y)$.
Multiplication has norm at most the product of norms by convolution.
On off-diagonal terms of weight $n=j-i$ put $A_n=1/[n(n+2\nu_0)]$
and set $A_0=0$. Both $A$ and $AL$ are bounded multipliers since
$4.90<2\mu<4.91$ near neutrality. The bounds persist for nearby complex $C$.
Solve
$$
 H=A(U(1+H))-2\delta (AL)H-(2\nu_0\delta+\delta^2)AH,
 \qquad 2\nu_0\delta+\delta^2=J(U(1+H)).
$$
Diagonal multiplication commutes with each multiplier. At $\epsilon=0$
the derivative of left minus right at zero is $\operatorname{diag}(I,2\nu_0 I)$.
The analytic implicit function theorem gives convergent series for small
fixed positive $\epsilon$, locally analytic in $C$. Termwise differentiation
on smaller bidisks recovers the differential equation. Uniqueness under
$y\mapsto-y$ makes both series even in $y$, hence the exponent is analytic
in $\kappa^2$.

The logarithmic Wronskian is $r^{\nu_++\nu_-}W(t,y)$ with $W(0,0)=-2\mu$
in plus, minus order. Differentiation gives
$LW+(\nu_++\nu_-)W=0$. Diagonal projection kills $LW$ and $JW$ is a unit.
Hence the exponents are opposite. Write the positive one as
$\nu=\mu+\nu_2\kappa^2+O(\kappa^4)$.

For the positive column the two off-diagonal terms are
$P_{20}=D/[4(1-\mu)]$ and $P_{02}=1/[4(1+\mu)]$.
At bidegree $(2,2)$ the diagonal equation gives
$$
 2\mu\nu_2=-a h+P_{20}+D P_{02}=-a h-D/[2(\mu^2-1)].
$$
Thus $2\nu_2=\gamma$. Higher static powers have degree at least three in
$t$ and cannot enter. In the original coordinate $P_{10}=b/(1-2\mu)$
and $(1+2\mu)P_{12}=a+P_{10}+bP_{02}$. The diagonal receives
$bP_{12}$ as well as $aP_{10}+P_{20}+cP_{02}$. This mixed term matters
even when the energy has a constant coefficient.

## Outgoing matching

First take positive real $\kappa$. Fix $0<y_0<\epsilon$ and use $y\ge y_0$.
Divide the scaled radial equation by the carrier
$w=e^{-y}y^{-a\kappa/2}$. For $u=w f$ one has
$(w^2 f')'=w^2 S f$, with
$$
 S=1+a\kappa/(y+h\kappa)+V(y/\kappa+h)/\kappa^2-w''/w.
$$
Here $w''/w=1+a\kappa/y+(a\kappa/2+a^2\kappa^2/4)/y^2$.
Consequently $S$ is analytic at zero in $\kappa$, uniformly $O(y^{-2})$,
and differs from the pure Coulomb expression by
$O(|\kappa|^2(y^{-2}+y^{-4}))$. The shift cancels the static linear term.
Integrating twice with $f(\infty)=1$ gives the kernel multiplying $S(s)f(s)$
as $\int_y^s w(s)^2/w(v)^2\,dv$. Its absolute value is bounded by
$\int_0^\infty e^{-2u}(1+u/y_0)^{|a\kappa|}du$.
The ordered iterates are bounded by the exponential series in a constant
times $\int_{y_0}^\infty s^{-2}ds$. One differentiation uses the same
integrable majorant at $y_0$. Thus both outgoing data are analytic and
agree through linear order with Coulomb data.

The scaled columns $y^{1/2\pm\nu}P_\pm(\kappa/y,y)$ have the same
property relative to their Coulomb counterparts. Indeed the recurrences
at $t$-degrees zero and one see exactly $y^2(1+a t)$, and the diagonal
normalization fixes the leading coefficient. At zero these are the two
Frobenius columns of the modified Bessel equation after removing $\sqrt y$.
Their determinant is nonzero. The decaying solution has a nonzero minus
coefficient by the small-argument expansion of $\sqrt y K_\mu(y)$.
The ratio of plus to minus coefficients is therefore analytic, say $g$.
The [Whittaker ratio](outer-tail-coulomb.md) gives
$$
 g(0)=2^{-2\mu}\Gamma(-\mu)/\Gamma(\mu),\qquad
 g'(0)/g(0)=a[\psi(1/2+\mu)-\psi(1/2-\mu)]/2
 =a\pi\tan(\pi\mu)/2
$$
by digamma reflection. The scaled and unscaled columns differ by
$\kappa^{1/2\pm\nu}$. Thus at a fixed large $r$ the exact ratio is
$T=\kappa^{2\nu}g$. A common normalization of the outgoing column cancels.
The unscaled columns are analytic in $z$ there. Continuation on a compact
radial interval and expansion in the nonresonant throat basis preserve
analyticity. Equality of the resulting projective data extends from positive
$\kappa$ into the first quadrant by uniqueness of analytic continuation
of the decaying solution, with the [rotated limit](impedance.md) on its boundary.

## Transfer to the physical zero

Write the regular throat coefficient as $Q(z,C)+P(z,C)T$, with real analytic
$Q,P$ supplied by the minus and plus columns. At neutrality $Q=0$ and
$P\ne0$ by the Wronskian. The singular coefficient of the minus column
is nonzero there. Dividing by it and multiplying by $3/2$ gives the
normalized mismatch to first order since $T=o(z)$ on the positive ray.
The [strict secant bounds](finite-part-comparison.md) give $Q_z Q_C\ne0$.
The [Newton disks](impedance.md) imply $|z|\asymp k^2$ and $C-C_*=O(k^2)$.

Taking imaginary parts gives $Y=O(k^{2\mu(C)})$ since
$\Im Q=Y(Q_z(0,C_*)+O(k^2))$. Replacing $z$ by $-k^2+i0$ in $T$
costs relative $O(Y/k^2)=o(k^2)$ by differentiating its logarithm on
the short segment. With $q=k/\sqrt3$ one obtains
$$
 T=(iq)^{2\mu}g(0,C)
 [1+iq\,a\pi\tan(\pi\mu)/2-\gamma q^2\log q+O(q^2)].
$$
The phase $i\pi/2$ in $\log(iq)$ enters only the bounded quadratic term.
The leading width constant is
$R_0=-P(0,C_*)g(0,C_*)3^{-\mu_*}\sin(\pi\mu_*)/Q_z(0,C_*)$.
It is nonzero and positive by the upper branch. The linear term picks up
$\cot(\pi\mu)$ on taking imaginary parts. All analytic factors vary by
$O(k^2)$, which proves the stated expansion. Holding the exponent fixed
at $\mu_*$ instead adds $2\mu'_*(Q_z/Q_C)_*$ to the relative log
coefficient by the real part of the same equation.

## Replay and limits

[The exact recurrence](wigner_exponent.py) checks arbitrary translations
and rejects the competing numerator. Arb at 160 bits on the retained
bracket gives $\gamma_*=0.5135528364720$ within $10^{-13}$ and
$-\gamma_*/3=-0.1711842788240$ within $4\times10^{-14}$.
Run `z3 wigner-exponent.smt2` for the [real polynomial check](wigner-exponent.smt2).
Z3 4.16.0 returns `unsat` for a counterexample and `sat` after replacing
`(* 3 b b)` with `(* 4 b b)`. Both checks address the coefficient algebra.
The convergence, matching and transfer arguments use analytic estimates.
