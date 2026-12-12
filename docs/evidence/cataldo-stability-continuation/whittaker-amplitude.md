# The uniform Whittaker amplitude bound

[The Whittaker comparison](whittaker-tail-comparison.md) fixes the equation and normalization.
This analytic argument takes the residual potential to be zero. The recorded samples
serve as finite checks only. The argument is independent of the two enclosure replays.

## Claim

Put $a=4/3$, $B=23/4+(C-4)^2/64$, $\mu=\sqrt{B+1/4}$ and
$W(\rho)=W_{-a\kappa/2,\mu}(2\kappa\rho)$. For $t\ge\sigma>0$ and
$\Re\kappa\ge0$,
$$
 |W(t)/W(\sigma)|^2\le
 \sqrt{(1+a/\sigma)/(1+a/t)}.
$$
At zero take the limiting ratio. Here $C$ is real and lies in $[16/5,10]$. On the entire first quadrant, with unbounded
frequency, the supremum for $\sigma\ge b$ equals $\sqrt{1+a/b}$.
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
to infinity, and $\cos(2v)=2(X-u)/\sinh(2u)$ determines a unique $v$.
Along this curve $d\Im x/du=|dx/dz|^2/(\sinh(2u)\sin(2v))>0$
in the interior and $\Im x$ tends to infinity. Reflection covers the lower half.
The derivative $2\cosh^2 z$ never vanishes inside.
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
and $w=\coth\eta$, leaving at worst an integrable inverse cube root after subtraction.
Conjugation gives the other endpoint. At infinity $x=e^{2z}/4+O(1+|z|)$
uniformly in the branch, giving errors $O(\log|x|/|x|^2)$ after the leading term.
Consequently $g_F$ is integrable. For real $x>0$,
$$
 F(x)-1=P_F(x)+\frac2\pi\int_0^\infty g_F(y)\frac{x}{x^2+y^2}\,dy.
$$
Indeed apply the right half-plane Cauchy formula to $F-1-P_F$ with kernel
$1/(\zeta-x)-1/(\zeta+x)$, pairing conjugate boundary values.
The estimates above make the small indentations and large arc vanish.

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
Differentiation by $D$ multiplies the density by $s$, proving the key property.

## The imaginary axis

Normalize the outgoing solution by $f(x)\sim e^{-ikx}$ for $p=ik$, $k>0$.
The square modulus $Y$ solves the product equation
$Y'''+4k^2Y'=4VY'+2V'Y$, now with derivatives in $x$.
Construct its solution tending to one by starting at $g_0=0$ and iterating
$$
 Y_j=1+\int_x^\infty g_j(t)\,dt,\qquad
 g_{j+1}=\int_0^\infty \frac{\sin(2ku)}{2k}
 [4Vg_j+2(DV)Y_j](x+u)\,du.
$$
Each iterate is a Laplace transform of a positive measure. Products convolve the
measures, the tail integral divides by the rate, and the sine integral multiplies
by $1/(s^2+4k^2)$. Absolute integrability before the sine cancellation follows
inductively from $V=O(x^{-2})$, $DV=O(x^{-3})$, $g_j=O(x^{-2})$ at infinity.

For convergence on a sufficiently distant tail use the norm $\sup x^2|g|$.
For a difference of norm $M$, the difference of the two sources is $O(Mx^{-4})$,
so the norm of the image difference on $[X,\infty)$ is $O(M/(kX))$.
On any remaining compact interval $[x_0,X]$, $x_0>0$, the linear part restricted
to that interval has a bounded triangular kernel after interchanging the integrals.
Its powers have the factorial bound $K^j(X-x_0)^j/j!$ for kernel bound $K$.
The tail contributes a converging forcing term, so the iterates converge there too
(by summing the powers against successive forcing terms).
The limit satisfies $g\ge0$, $Y'=-g$, $Y\to1$ and the product equation by
differentiation. The three products $f^2,f\bar f,\bar f^2$ form a basis since
the outgoing and incoming solutions have nonzero Wronskian. Only $f\bar f$
has limit one among their linear combinations, by the oscillatory asymptotics.
Thus $|f|^2$ decreases weakly.

## Extension and sharpness

For fixed $x_2\ge x_1>0$ consider $f(x_2)/f(x_1)$ in $\Re p>0$.
A denominator zero would give a Dirichlet eigenvalue $-p^2$ of the nonnegative
half-line operator, impossible by integration against the conjugate solution.
At nonzero imaginary frequencies the Wronskian excludes zeros.
The Jost normalization $m=e^{px}f$ satisfies
$$
 m(x)=1+\int_x^\infty\frac{1-e^{-2p(t-x)}}{2p}V(t)m(t)\,dt.
$$
The Volterra series gives analyticity inside, continuity up to either nonzero
imaginary ray, and $|m-1|\le\exp(\int_{x_1}^\infty V/|p|)-1$ uniformly there
and inside for $x\ge x_1$. This solution agrees up to scale with the transformed
Whittaker solution by the decaying asymptotic and $x=r+\tfrac12\log r+O(1)$.

At zero use $Z=2pr$, $A=\mu+1/2+p/2$. The Tricomi integral, rescaled first for
positive real $p$ and then continued analytically, gives
$$
 W_{-p/2,\mu}(Z)=\frac{e^{-Z/2}Z^{1/2-\mu}}{\Gamma(A)}
 \int_0^\infty e^{-s}s^{A-1}(Z+s)^{\mu-1/2-p/2}\,ds.
$$
The integral tends uniformly in angle to $\Gamma(2\mu)$ by dominated convergence
(the real exponents stay positive near zero and the exponential controls infinity).
The transformed ratio therefore tends to $\sqrt{n_2/n_1}(r_2/r_1)^{1/2-\mu}\le1$.
Apply maximum modulus on right half-annuli, using conjugation on the lower ray,
then send the radii to zero and infinity. This yields $|f(x_2)/f(x_1)|\le1$.
Undoing the transformation gives the claim. At fixed radii the imaginary-frequency
limit $k\to\infty$ gives equality in the limit by the bound on $m$.
Take $\sigma=b$ and then $t\to\infty$ to obtain the stated supremum.

## Consequence and scope

At $b=15$ the constant is $\sqrt{49/45}<1.05$.
Conditional on the [residual majorant](outer-potential-exact.md) $14.3586/\rho^3$, the Volterra
norm bound is $\sqrt{49/45}\,14.3586/30<0.5$ and the exponential estimate
gives $|h|<0.648$. The argument does not propagate these data to the match radius,
certify the inner derivatives, count zeros, or construct the finite-part operator.
