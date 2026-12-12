# The uniform Whittaker amplitude bound

[The Whittaker comparison](whittaker-tail-comparison.md) fixes the equation and normalization.
This analytic argument takes the residual potential to be zero. The recorded samples
serve as finite checks only. The argument is independent of the two enclosure replays.
The [review record](../../archive/reviews/whittaker-amplitude/README.md) traces the contour,
normalization and convergence estimates to the findings that prompted them.

## Claim

Put $a=4/3$, $B=23/4+(C-4)^2/64$, $\mu=\sqrt{B+1/4}$ and
$W(\rho)=W_{-a\kappa/2,\mu}(2\kappa\rho)$. For $t\ge\sigma>0$ and
$\Re\kappa\ge0$,
$$
 |W(t)/W(\sigma)|^2\le
 \sqrt{(1+a/\sigma)/(1+a/t)}.
$$
At zero take the limiting ratio. Here $C$ is real and lies in $[16/5,10]$. On the entire first quadrant, with unbounded
frequency, the supremum $c_1$ of the squared ratio for $\sigma\ge b$ equals $\sqrt{1+a/b}$.
On a truncated sector this number remains an upper bound.

## Change of variable

Set $r=\rho/a$, $p=a\kappa$, $n=\sqrt{1+1/r}$, $w=1/n$,
$x=\sqrt{r(r+1)}+\operatorname{arsinh}\sqrt r$, and $D=-\partial_x$.
Then $dx/dr=n$. The equation $W_{rr}=(p^2 n^2+B/r^2)W$ gives
$f_{xx}=(p^2+V)f$ for $f=\sqrt n W$, up to a constant normalization. With primes in $r$,
$$
 V=\frac{B}{r^2 n^2}+\frac{n''}{2n^3}-\frac{3(n')^2}{4n^4}
 =DH,\qquad H=2[(B+3/16)n-w/8+5w^3/48].
$$
Indeed $2Dn=(n^2-1)(1-w^2)$ and $2Dw=-(1-w^2)^2$.
The key property is complete monotonicity, $D^j V\ge0$ for every integer $j\ge0$.

## A positive Laplace density

Write $r=\sinh^2 z$, so $x=z+\sinh(2z)/2$, $n=\coth z$, $w=\tanh z$.
The inverse branch on $\Re x>0$ has $z=u+iv$, $u>0$ and
$|v|<\tfrac12\arccos(-2u/\sinh(2u))$. To see bijectivity, fix $\Re x=X>0$.
For $v\ge0$, $u$ increases from the solution of $u+\sinh(2u)/2=X$
to infinity, and $\cos(2v)=2(X-u)/\sinh(2u)$ determines a unique $v$ in $[0,\pi/2)$ by principal arccosine.
Along this curve $d\Im x/du=|dx/dz|^2/(\sinh(2u)\sin(2v))>0$
in the interior, with continuity at $v=0$, and $\Im x$ tends to infinity. Reflection covers the lower half.
The derivative $2\cosh^2 z$ never vanishes inside.
The map is proper on the closed branch. Bounded $x$ forces bounded $u$ since
$|v|\le\pi/2$ and the exponential dominates $z$ as $u$ grows. Thus boundary
limits have convergent subsequences, and uniqueness below identifies every limit.
For fixed $y$ the boundary values follow by taking $X$ down to zero. On $u=0$,
$y=v+\sin(2v)/2$ increases from zero to $L=\pi/2$. The curved boundary
starts at that endpoint and its imaginary part increases to infinity by the same derivative formula.

On $x=iy$ for $0<y<L$ all three functions $n,w,w^3$
are purely imaginary. For $y>L$, put $h=2u$, $S=\sinh h$, $T=\cosh h$.
Here $\cos(2v)=-h/S$. Thus
$$
 0<\Re n=S/(T+h/S)<1,\qquad R=\Re w=S^2/(ST-h)>1.
$$
The last inequality uses $S(T-S)=(1-e^{-2h})/2<h$.
With $d=\Im w/R$, $d^2=(S^2-h^2)/S^4$ and
$$
 R^2(1-3d^2)-1=2(hST+h^2-2S^2)/(ST-h)^2\ge0.
$$
In the numerator inside parentheses the coefficients of degrees two and four vanish.
For $h^{2j}$, $j\ge3$, they equal $(j/2-1)2^{2j}/(2j)!$.
Hence $\Re w^3=R^3(1-3d^2)\ge1$.

For $F=n,w,w^3$ let $g_F(y)=\Re F(iy+0)-1$ away from the singularities.
Subtract from $F-1$ the pole terms $P_F$ below. The last column gives the
coefficient of $1/x$ in $F-1$ at infinity.

| $F$ | $P_F$ | coefficient |
|---|---|---|
| $n$ | $2/x$ | $1/2$ |
| $w$ | $0$ | $-1/2$ |
| $w^3$ | $-2[(x-iL)^{-1}+(x+iL)^{-1}]/3$ | $-3/2$ |

At zero $x=2z+O(z^3)$. At $z=iL+\eta$, $x-iL=-2\eta^3/3+O(\eta^5)$
and $w=\coth\eta$. Both $w^3$ and its pole term are odd in $\eta$ and start
with $\eta^{-3}$. Their difference is uniformly $O(|\eta|^{-1})$, hence
$O(|x-iL|^{-1/3})$ in the closed branch.
Conjugation gives the other endpoint. At infinity $x=e^{2z}/4+O(1+|z|)$
uniformly in the branch, giving errors $O(\log|x|/|x|^2)$ after the leading term.
Indeed $|v|\le\pi/2$ forces $u\to\infty$ with $|x|$, so $|x|\sim e^{2u}/4$,
$|z|=O(\log|x|)$ and $e^{-2z}=1/(4x)+O(\log|x|/|x|^2)$.
Substitution into $(1+e^{-2z})/(1-e^{-2z})$ and its reciprocal gives the table.
The leading term on the imaginary axis is imaginary, so $g_F$ is integrable. For real $x>0$,
$$
 F(x)-1=P_F(x)+\frac2\pi\int_0^\infty g_F(y)\frac{x}{x^2+y^2}\,dy.
$$
Indeed apply the right half-plane Cauchy formula to $F-1-P_F$ with kernel
$1/(\zeta-x)-1/(\zeta+x)$, pairing conjugate boundary values.
The remainder respects conjugation. It is $O(1/R)$ on the radius $R$ arc,
where the paired kernel is $O(R^{-2})$. At each singular boundary point the
kernel stays bounded for fixed $x>0$ and the radius $\epsilon$ indentations
contribute $O(\epsilon^{2/3})$ at most. The imaginary-axis integral with this
kernel converges absolutely. The pole terms have zero real boundary value
away from the indentations.

Multiplication by $x$ and dominated convergence give the signed masses
$(2/\pi)\int g_F$ as $-3/2,-1/2,-1/6$, respectively.
The first function is nonpositive. The other two equal $-1$ below $L$
and are nonnegative above, so the absolute masses are $3/2,3/2,11/6$.
Since $x/(x^2+y^2)$ is the Laplace transform of $\cos(sy)$ in $s$,
the densities of $F-1$ are the pole densities $2,0,-(4/3)\cos(Ls)$
plus the corresponding cosine integrals. The density for $n-1$ is at least $1/2$.
Those for $w-1,w^3-1$ have absolute values at most $3/2,19/6$.
Thus the density of $(H-H(\infty))/2$ is bounded below by
$$
 (B+3/16)/2-3/16-5\cdot19/288\ge353/144>0.
$$
The cosine exchange costs at most the absolute mass divided by $x$.
The densities are bounded, and $s^j e^{-sx/2}$ is integrable for each $x>0$.
Differentiation by $D$ multiplies the density by $s$, proving the key property.

## Outgoing solution

Fix $x_1>0$, $\Re p\ge0$, $p\ne0$. Construct $f=e^{-px}m$ by iteration from $m=1$.
The Jost normalization $m=e^{px}f$ satisfies
$$
 m(x)=1+\int_x^\infty\frac{1-e^{-2p(t-x)}}{2p}V(t)m(t)\,dt.
$$
The Volterra series gives analyticity inside, continuity up to either nonzero
imaginary ray, and $|m-1|\le\exp(\int_{x_1}^\infty V(t)\,dt/|p|)-1$ uniformly there
and inside for $x\ge x_1$. Indeed the kernel without $V$ has modulus at most $1/|p|$.
Ordering the $j$ integration variables gives the $j$th power of
$\int_x^\infty V(t)\,dt/|p|$ divided by $j!$. This majorizes the terms
locally uniformly away from zero. Differentiation yields
$m'=-\int_x^\infty e^{-2p(t-x)}V(t)m(t)\,dt=O(x^{-1})$ and $m''=Vm+2pm'$.
Hence $m\to1$ and $f$ solves the required equation. At $p=ik$ the
Wronskian of $f,\bar f$ equals its limit $2ik$.

## The imaginary axis

Normalize the outgoing solution by $f(x)\sim e^{-ikx}$ for $p=ik$, $k>0$.
The square modulus $Y$ solves the product equation
$Y'''+4k^2Y'=4VY'+2V'Y$, now with derivatives in $x$.
Construct its solution tending to one by starting at $g_0=0$ and iterating
$$
 Y_j=1+\int_x^\infty g_j(t)\,dt,\qquad
 g_{j+1}=\int_0^\infty \frac{\sin(2ku)}{2k}
 \bigl(4Vg_j+2(DV)Y_j\bigr)(x+u)\,du.
$$
Each iterate is a Laplace transform of a positive measure. Products convolve the
measures, the tail integral divides by the rate, and the sine integral multiplies
by $1/(s^2+4k^2)$. Absolute integrability before the sine cancellation follows
inductively from $V=O(x^{-2})$, $DV=O(x^{-3})$, $g_j=O(x^{-2})$ at infinity.

In particular each $g_j$ has zero mass at rate zero by decay. The constant in
$Y_j$ contributes a unit atom there. For the source measure, Tonelli bounds
the absolute sine exchange by the source tail integral divided by $2k$.

For convergence on a sufficiently distant tail use the norm $\sup x^2|g|$.
For a difference of norm $M$, the difference of the two sources is $O(Mx^{-4})$,
so the norm of the image difference on $[X,\infty)$ is $O(M/(kX))$.
On any remaining compact interval $[x_0,X]$, $x_0>0$, the linear part restricted
to that interval has a bounded triangular kernel after interchanging the integrals.
Its powers have the factorial bound $K^j(X-x_0)^j/j!$ for kernel bound $K$.
The autonomous tail contracts for fixed $k$ and large $X$. On the compact part
write $g_{j+1}=Tg_j+b_j$ with $T$ the restricted kernel. A tail change of norm
$M$ affects $b_j$ by $O(M)$ uniformly, from the integrated source beyond $X$
and the change at most $M/X$ in the tail integral entering $Y_j$ below $X$.
Thus $b_j\to b$ uniformly. The sums $\sum_{\ell=0}^{j-1}T^\ell b_{j-1-\ell}$
converge uniformly to $\sum_{\ell\ge0}T^\ell b$ by the summable factorial bound
and uniform boundedness of all $b_j$ (extend each finite sum by zeros).
The limit satisfies $g\ge0$, $Y'=-g$, $Y\to1$ and the product equation by
differentiation. The three products $f^2,f\bar f,\bar f^2$ form a basis since
the outgoing and incoming solutions have nonzero Wronskian. Only $f\bar f$
has limit one among their linear combinations, since along $2kx=2\pi j+\theta$
the limiting combination has modes $e^{-i\theta},1,e^{i\theta}$ and must
equal one for every phase $\theta$.
Thus $|f|^2$ decreases weakly.

## Extension and sharpness

For fixed $x_2\ge x_1>0$ consider $f(x_2)/f(x_1)$ in $\Re p>0$.
A denominator zero would give a Dirichlet eigenvalue $-p^2$ of the nonnegative
half-line operator. Both $f$ and $f'$ decay exponentially there. Integrating
against $\bar f$ would give $\int(|f'|^2+V|f|^2)=-p^2\int|f|^2$ over
$[x_1,\infty)$. The left side is real and nonnegative, while $-p^2$ is
negative for real $p>0$ and nonreal otherwise in the open right half-plane.
At nonzero imaginary frequencies the Wronskian excludes zeros.

At zero use $Z=2pr$, $A=\mu+1/2+p/2$. The Tricomi integral, rescaled first for
positive real $p$ and then continued analytically, gives
$$
 W_{-p/2,\mu}(Z)=\frac{e^{-Z/2}Z^{1/2-\mu}}{\Gamma(A)}
 \int_0^\infty e^{-s}s^{A-1}(Z+s)^{\mu-1/2-p/2}\,ds.
$$
Use principal powers. On compact subsets of $\Re p\ge0$ away from zero,
$\Re A>0$ and $\Re(Z+s)>0$ for $s>0$. The exponential dominates all powers
at infinity. Thus the integral is holomorphic inside and continuous on both rays.
For fixed real $p>0$, divide the integral by $Z^{\mu-1/2-p/2}$ and let $r$
increase without bound. The remaining factor $(1+s/Z)^{\mu-1/2-p/2}$ is
polynomially bounded for $Z\ge1$, so the quotient tends to $\Gamma(A)$.
Since $x-r-\tfrac12\log r\to\tfrac12+\log2$, the transformed Whittaker
solution divided by $e^{-px}$ tends to
$e^{p(1/2+\log2)}(2p)^{-p/2}$. It is this multiple of $f$ by uniqueness
of the decaying solution (the second solution $f\int f^{-2}$ grows exponentially
on a sufficiently distant real tail). Analytic continuation and continuity
give the same identity up to both nonzero imaginary rays.

For $|p|\le1/2$ and fixed radii, $|\arg(Z+s)|\le\pi/2$ bounds the phase
factor by $e^{\pi/8}$. The integrand is bounded by a constant times
$e^{-s}s^{\mu-1/2}(1+s)^\mu$ by separating $s\le1$ and $s>1$.
The integral tends uniformly in angle to $\Gamma(2\mu)$ by dominated convergence
(the real exponents stay positive near zero and the exponential controls infinity).
The transformed ratio therefore tends to $\sqrt{n_2/n_1}(r_2/r_1)^{1/2-\mu}\le1$.
On $|p|=R$, the ratio is at most $(1+\delta_R)/(1-\delta_R)$ for large
$R$, where $\delta_R=\exp(\int_{x_1}^\infty V(t)\,dt/R)-1\to0$, since
$|e^{-p(x_2-x_1)}|\le1$.
Apply maximum modulus on right half-annuli, using conjugation on the lower ray,
then send the radii to zero and infinity. This yields $|f(x_2)/f(x_1)|\le1$.
Undoing the transformation gives the claim. At fixed radii the imaginary-frequency
limit $k\to\infty$ gives equality in the limit by the bound on $m$.
Take $\sigma=b$ and then $t\to\infty$ to obtain the stated supremum.

## Consequence and scope

For $\rho\ge b$ the [comparison kernel](whittaker-tail-comparison.md)
$K(\rho,t)=\int_\rho^t(W(t)/W(\sigma))^2\,d\sigma$ has modulus at most
$c_1(t-\rho)$, with derivative in $\rho$ bounded in modulus by $c_1$.
The limiting ratios give both bounds at zero by dominated convergence.
The absolute integration weight $c_1(t-b)14.3586/t^3$ on $[b,\infty)$
has integral $q=c_1\,14.3586/(2b)$. Each ordered $j$-fold integral
is bounded by $q^j/j!$ under the residual hypothesis below. Thus the
relative correction $h$ in $W(1+h)$ satisfies $|h|\le e^q-1$.

At $b=15$ the constant is $\sqrt{49/45}<1.05$.
Conditional on the [residual majorant](outer-potential-exact.md) $14.3586/\rho^3$, the Volterra
norm bound is $\sqrt{49/45}\,14.3586/30<0.5$ and the exponential estimate
gives $|h|<0.648$. The argument does not propagate these data to the match radius,
certify the inner derivatives, count zeros, or construct the finite-part operator.
