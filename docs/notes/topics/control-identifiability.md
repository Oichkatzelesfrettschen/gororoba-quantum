# Control-conditioned Cayley-Dickson identifiability

Extends [relative coefficients](coefficient-identifiability.md) from static
and modular observations to exact real, labeled coefficient intensities after
allowed controls. No assumption identifies a Cayley-Dickson product with a
native physical interaction. A quantum encoding below uses ordinary complex
Hilbert spaces. The normalized multiplication Gram is a separate algebraic
observable; the two observation models must not be conflated.

## 0. General identifiability and minimax criterion

On a declared admissible population X, an observation O:X->Y determines
a target F:X->Z iff F is constant on every fiber of O: this is precisely
when F factors through O(X). No algebra-homomorphism assumption on O is
needed or implicit. For a scalar target and deterministic observation
error <=epsilon in a norm, the feasible fiber at a report z consists
of all x with ||O(x)-z||<=epsilon. Its sharp pointwise minimax absolute
error is half the diameter of the feasible target values, attained by
the midpoint of their infimum and supremum when bounded. This follows
from the triangle inequality for the lower bound and the midpoint for
the upper bound. In particular, two inputs whose observations are
within 2*epsilon can share their midpoint report, giving at least half
their target separation as worst-case error. For classification, uniform
zero-error reconstruction requires and suffices that observation-error
sets for distinct classes be disjoint. This is the governing criterion
for the explicit bounds below, rather than a novelty claim about
abstract factorization or minimax theory.

## 1. Exact observation fibers

Let A_n be the standard real algebra, n>=3, D=2^n, r=n-3. Use the
canonical basis and write x in 2^r octonion blocks (binary block label b).
Measure O_g(x)_i=(gx)_i^2 with the control g known and each coordinate
labeled; the absolute gain is known. Normalizing the data instead recovers
the corresponding rays rather than their absolute scale.

By Schafer's theorem (McCrimmon, theorem 4.1) the connected group acts by
the same G2 on all octonion blocks. The orbit of any unit imaginary
octonion is the unit sphere in R^7. Thus observing every connected control
recovers each scalar square and all directional squares of each imaginary
block, hence its rank-one Gram by polarization. Conversely independent
signs of every scalar and every imaginary block preserve the observations.
This gives exactly 29*2^r linear quadratic-observable directions. At A5
the dimension is 116, not a count of pure-state parameters or shots.

Include the nested discrete automorphisms of Brown: at each new doubling
apply the sign reflection and the rotation of order three, fixing the two
real coordinates of that doubling and rotating the two copies of the
imaginary lower algebra; extend each earlier operation to later doublings.
Let H_n be the resulting group together with G2. Brown's theorem 1
identifies H_n with the full real automorphism group for n=4,5,6 (n=3
is the octonion case). Beyond this range only the generated subgroup is
needed or claimed here.

**Sector decomposition.** Group the basis by:
- all nonzero imaginary octonion coordinates, V=R^7 tensor (R^2)^tensor r;
- for each ell=0,...,r-1, scalar octonion slots whose block label has
  least significant set bit ell, W_ell=(R^2)^tensor (r-ell-1);
- e0 alone.

For the first sector each doubling rotation and reflection acts on its
own two-dimensional label factor. For W_ell the rotation at each bit
above ell acts on that bit, earlier rotations fix the sector, and the
reflection at ell multiplies the sector by -1. This follows directly
from Brown's formula: on imaginary lower components (u,v) it maps to
((-u+sqrt(3)v)/2,(-v-sqrt(3)u)/2); on the two real lower components
it is the identity. A scalar slot first becomes imaginary when its first
nonzero doubling bit is introduced. All controls preserve the sectors.
For A5 the sectors have dimensions 28, 2, 1, 1: the scalar sectors are
(e8,e24), e16 and e0.

**Theorem (exact fibers).** For x,y in A_n the H_n magnitude histories
coincide iff y restricted to each sector is independently +/- x on
that sector. A zero sector has no sign choice.

Proof: at each active label factor, the coordinate lines and the line
obtained by Brown's nontrivial rotation give three rank-one quadratic
forms spanning Sym(R^2). At the imaginary factor, G2 transitivity gives
every real directional square, spanning Sym(R^7). The controls on
different factors commute and all combinations are permitted. Consequently
the measured quadratic function on a sector is exactly the square of the
multilinear polynomial

    f_x(w_1,...,w_k) = <x, w_1 tensor ... tensor w_k>.

The observations determine f_x^2 by tensor-product interpolation in
the quadratic forms. Equality of histories implies equality of these
polynomials. Since the real polynomial ring is an integral domain,
(f_x-f_y)(f_x+f_y)=0 implies f_x=f_y or f_x=-f_y, and the coefficients
are exactly the sector vector. The converse follows because each control
preserves every sector and measurements are squares. This proof is for
real pure vectors, not arbitrary mixed states or complex coefficients.

There are 28*3^r + (3^r-1)/2 + 1 = (57*3^r+1)/2 linear observable
directions (unnormalized). For A5 this is 257; the entire symmetric
Gram coordinate space is 528. Injectivity on a rank-one sector does NOT
require linear completeness on arbitrary symmetric matrices. The
maximum number of compatible signed rays at fixed scale is 2^(r+1);
on a population with t nonzero sectors it is exactly 2^(t-1).
In A5 on the doubly pure subspace (x0=x16=0), at most two rays remain.
On the all-imaginary-octonion-block subspace H_n identifies the whole
vector up to global sign; all projective algebraic invariants survive.

**Finite design and exact decoder.** In each label factor use the
coordinate basis and one rotated basis, choosing all 2^r combinations.
For the imaginary factor use 28 directional readings (unit coordinate
vectors and normalized pair sums) obtained by G2 transitivity. Reading
all labeled coordinates at each such control yields an upper bound of
28*2^r control settings (112 in A5), not a claim of minimality. Recover
each homogeneous quadratic polynomial by interpolation. Dehomogenizing
each label factor (setting its first coordinate to 1) retains the
multilinear coefficients. Recover a rational polynomial square root
with positive leading coefficient: its leading exponent is half the
leading squared exponent, and its leading coefficient is the positive
square root. After subtracting the square of the reconstructed partial
root, the leading remaining term is twice the product of the root's
leading term and the next unknown term. Iterate in lexicographic order.
This is exact on valid data, and reject non-square inputs. The
[implementation](../../../gororoba_quantum/control_observability.py) takes
these interpolated polynomial coefficients, not raw floating-point shots.
It enumerates the remaining sign rays. For any specified invariant F,
evaluate F on these finite candidates: all equal is necessary and
sufficient for identifiability at that observation. In particular this
decides algebraic rank on each exact rational observation, without claiming
rank is globally constant on every fiber.

## 2. What survives after full discrete controls

In A5 the earlier connected-control comparison
a=e1+e9+e17+e25 versus b=e1+e9+e17-e25 has ranks 32 and 20.
All imaginary blocks are the same up to signs; connected controls
do not detect the change. The full H_5 distinguishes them (they
lie in one sector and are not global negatives). The ranks are a
direct application of Biss–Dugger–Isaksen theorems 10.1–10.2;
they are not a new annihilator classification. Recursively, starting
with identical a4=b4=(q,q), let a_n=(a_{n-1},a_{n-1}) and
b_n=(b_{n-1},i_{n-1}b_{n-1}); connected observations coincide,
Ann(a_n)=0 and dim Ann(b_n)=2^n-4n for n>=5.

**Full-group spectral impossibility.** Set

    x=e1+e2+e8+e11+e17+e28,
    y=e1+e2-e8+e11+e17+e28.

They differ by the sign of W_0, so all H_5 observations coincide.
Both multiplication matrices are nonsingular. With B_x=L_x^T L_x
and B_y=L_y^T L_y, exact integer matrix evaluation gives

    tr(B_x^4)=253568, tr(B_y^4)=255616.
    tr((B_y/6)^4)-tr((B_x/6)^4)=128/81.

The normalized multiplication spectra therefore differ; no estimator
of this fourth spectral moment from all available H_5 histories can
have worst-case absolute error below 64/81, even with noiseless readings.
The moment lower bound is a two-point information bound, not a claimed
global optimal error. The multiplication convention and integer
certificates are checked in
[the tests](../../../tests/test_control_observability.py).

**Full-group annihilator-subspace impossibility.** Take
x=e8+e17, y=-e8+e17 and v=e11+e18. These lie in the same H_5 intensity
fiber, but xv=0 and yv=-2e3-2e26. Thus their right-annihilator subspaces
are different, even though the dimension need not differ. This is
not a proof that full H_5 controls lose annihilator DIMENSION.
Two exploratory searches through sparse zero-divisor kernels did not
find a rank-changing full-H_5 pair; no universality follows from
those searches. Global rank constancy on all full-control fibers
remains unsettled. The finite candidate decision above is exact.

## 3. Minimal pairwise interference side information

Given the H_n data with t nonzero sectors, choose one nonzero
coordinate in each as an anchor. Each is known up to its sector sign.
An additional normalized coherent pair-sum observation of anchors i,j,
(y_i+y_j)^2/2, minus the known (y_i^2+y_j^2)/2, gives y_i*y_j.
For a graph of such probes the compatible sector signs have exactly
2^(c-1) rays, where c is its number of connected components (on the
active sectors). This follows by sign propagation along edges; flipping
all signs in any one component preserves every edge product.
Consequently t-1 pair probes, a spanning tree, are necessary and
sufficient for all rays in this model; an adaptive tree ignores zero
sectors. A fixed nonadaptive graph must induce a connected graph on
every admissible active support; if every two-sector support is allowed,
it must contain every pair. This lower bound is restricted to individual
pairwise probes/binary side information, not arbitrary real-valued
global observations, which can encode several signs at once.

If anchor magnitudes are a,b>0, the two pair-sum intensities differ by
2ab. With exact anchor magnitudes and an adversarial absolute reading
error <=epsilon, sign is uniformly identifiable iff epsilon<ab. At
equality the midpoint is common to both error intervals. Thus for a
spanning tree a sufficient and sharp uniform edgewise margin is the
minimum product on its edges. Choosing the largest-magnitude anchor
as a star center maximizes this bottleneck for fixed anchors: every tree
must connect the smallest anchor with an edge of product at most its
magnitude times the maximum. Zero or arbitrarily small anchors preclude
a uniform positive error tolerance without a lower bound.

## 4. Robust sector reconstruction

The following explicit stability constant does not claim optimality.
In the sector tensor product let d_j be each factor dimension (2 or 7),
and K=product_j d_j(d_j+2), i.e. 8^k for k label factors and an extra
factor 63 for the imaginary octonion factor. The empty product is 1.

For unit-independent uniformly distributed real sphere vectors w_j,
and real sector vectors a,b, repeated integration gives

    E[<a, tensor w_j>^2 <b, tensor w_j>^2] >= ||a||^2 ||b||^2/K.

Proof: for vectors A,B in R^d the spherical fourth moment is
(||A||^2||B||^2+2<A,B>^2)/(d(d+2)). Discard the nonnegative term.
Condition on the remaining factors; sum the squared contractions
over coordinates of the integrated factor. Apply the same lower bound
to each pair of the resulting slices of a,b, and induct. This bound
also holds for finite per-factor fourth-moment designs: the three
equally spaced unoriented lines of the discrete rotation in R^2;
in R^7 use coordinate axes with total weight 2/9 (uniform among
axes), and normalized sign vectors with total weight 7/9 (uniform
among sign vectors). Their fourth moments agree with the sphere by
sign symmetry and the diagonal and mixed entries 3/(7*9),1/(7*9).
These directions are available by G2 transitivity. The design is
for a stability proof, not the smallest interpolation design.

Let Delta be the maximum absolute intensity discrepancy on this
product design, d_pm=min(||x-y||,||x+y||) for one sector. Apply the
bound to a=x-y,b=x+y, using f_x^2-f_y^2=f_a*f_b:

    Delta >= ||x-y|| ||x+y||/sqrt(K).
    d_pm <= K^(1/4)*sqrt(Delta).
    d_pm <= sqrt(K)*Delta/sqrt(||x||^2+||y||^2) (nonzero denominator).

The first follows since max >= RMS; the second since the product
is >=d_pm^2; the third since the larger norm is at least
sqrt(||x||^2+||y||^2) by parallelogram. A feasible fit within epsilon
of every noisy reading differs from the true readings by <=2epsilon.
This proves a sectorwise Holder-1/2 bound everywhere and a Lipschitz
bound away from zero sector norm. The Holder exponent cannot be
uniformly improved near zero: compare x=0 with y=t*v for unit v;
intensities are O(t^2), projective-sign distance t. This is NOT a
numerically stable polynomial factorization algorithm; stiffness in
small leading coefficients requires a different noisy fitting method.

### General rank barrier and a sufficient gapped guarantee

Even with complete sector resolution, unrestricted exact rank cannot
be robust to positive adversarial intensity error. For n>=4 the
determinant of L_x is a nonzero polynomial (it is 1 at x=1), so its
nonvanishing set is dense. For any nonzero zero divisor on the unit
sphere, nonsingular unit vectors converge to it (normalize a sequence
of nonsingular approximants). Every orthogonal control g and labeled
coordinate satisfies |(gx)_i^2-(gy)_i^2|<=||x-y||*||x+y||. Therefore the
entire observed histories converge uniformly, giving intersecting error
balls for distinct ranks at every positive error tolerance. This is not
an assertion that the exact noiseless full-control fibers always lose
rank. On a restricted subspace the density argument applies only if
the determinant polynomial is not identically zero there: for example,
on V a basis unit supplies a nonsingular witness and, at A5, the
aligned family supplies a singular one.

Conversely, on the unit all-imaginary-sector population, suppose the
rank decision is promised to distinguish sigma_min(L_x)=0 from
sigma_min(L_x)>=g>0. Let y be any unit fit in the same sector to the
finite fourth-moment design within epsilon of every measured reading.
Because each basis left multiplication is orthogonal,
||L_x-L_y||_2<=||x-y||_1<=sqrt(D)*||x-y||_2. Singular values are unchanged
by a common sign, and Weyl's singular-value bound together with the
sector stability bound gives

    |sigma_min(L_x)-sigma_min(L_y)| <= sqrt(2*D*K)*epsilon.

Hence threshold g/2 succeeds uniformly if
epsilon<g/(2*sqrt(2*D*K)). This is a sufficient bound, not a sharp
constant or a polynomial-time noisy reconstruction algorithm. A
separate feasible fit or certified optimizer is required; a real
physical error model must justify epsilon and the control family.

## 5. Aligned two-qubit concurrence and rank

For unit imaginary octonion q take x=(r q,s q,t q,u q) in A5 and
N=r^2+s^2+t^2+u^2>0. Encode its real coefficients as an ordinary
two-label-qubit pure state, with the internal octonion register fixed.
Wootters concurrence C=2|ru-st|/N. Biss et al. eigentheory (Prop. 6.2,
Cor. 6.4–6.5, Prop. 6.6, Prop. 7.1) gives the normalized multiplication
Gram spectrum: 1-C (12), 1 (8), 1+C (12), coalescing at C=0.
For (r,s) nonzero the lower pair a=(rq,sq) is alternative, and
(tq,uq)=(alpha+beta*i4)*a where alpha=(rt+su)/(r^2+s^2) and
beta=(st-ru)/(r^2+s^2). The spectral factor 2|beta|/(1+alpha^2+beta^2)
equals C; the zero first row is the elementary alternative case.
Thus rank is 20 iff C=1, else 32. This is a restricted cross-disciplinary
corollary, not a general zero-divisor/entanglement equivalence.
An independent integer certificate in the tests expands all six mixed
Gram terms for each of the seven imaginary basis units: B=N*I+2(ru-st)*K,
where K is symmetric, K^3=K, tr K=0, tr K^2=24. Thus the multiplicities
are (12,8,12), and transitivity of G2 extends the certificate to any
unit imaginary octonion q. This is a coefficient identity, not an
empirical fit to selected spectra.
The exact spectrum is also recoverable from C=|<Y tensor Y>| for these
real-coefficient pure states. For four known nonzero magnitudes, one
bit sign(rstu) determines C; the two possible values are
2*||ru|-|st||/N and 2*(|ru|+|st|)/N, which are distinct.

**Adversarial error.** For a signed expectation eta in [-1,1] with
|eta|=C, and observation eta+e with |e|<=epsilon, a worst-case sharp
absolute concurrence error is min(epsilon,1/2). Upper bound: clip the
possible range of |eta| to [0,1] and use its midpoint. Lower bound:
choose two nonnegative eta separated by min(2epsilon,1) whose
error intervals intersect. For rank classification assume the promise
C=1 or C<=1-gamma, 0<gamma<=1. Exact uniform classification is possible
iff epsilon<gamma/2, by threshold 1-gamma/2 on absolute observation.
Necessity follows from the two positive expectations at the boundary
and their common midpoint at equality. Without a gap no positive
uniform error tolerance exists.

**Ideal shot complexity.** Measure Y tensor Y on independent preparations.
At C=1 every outcome is the same sign. For C<=1-gamma, the probability
all m outcomes are identical is at most

    (1-gamma/2)^m + (gamma/2)^m <= 2*(1-gamma/2)^m.

The test "declare C=1 iff all signs agree" has zero false negative
probability in the ideal model and false positive bounded by this
expression. No claim of hardware-level zero errors is made.
For any quantum procedure on m copies, even collective measurements,
take a Bell state and the state cos(theta)|00>+sin(theta)|11> with
sin(2theta)=1-gamma and 0<=theta<=pi/4. Their squared overlap is
1-gamma/2. The equal-prior Helstrom lower bound is
(1-sqrt(1-(1-gamma/2)^m))/2. Thus maximum conditional error <=delta
(0<delta<1/2) needs

    m >= log(1/(4*delta*(1-delta))) / -log(1-gamma/2).

Combined with the preceding upper bound this gives the optimal order
Theta(log(1/delta)/gamma) for small gamma and delta (bounded away
from 1/2). No fixed finite number of copies solves uniform ungapped
exact-rank discrimination.

**Calibrated bit errors.** Independent symmetric measurement-bit errors
with known probability p in (0,1/2) shrink eta by h=1-2p. A sample mean
threshold on its absolute value has error <=2*exp(-m*h^2*gamma^2/8)
by Hoeffding; m>=8*log(2/delta)/(h^2*gamma^2) suffices.
For this fixed noisy Y-tensor-Y measurement, a lower bound follows
by considering the known-sign alternatives with error probabilities
p and p+h*gamma/2. The Bernoulli relative entropy is <=
h^2*gamma^2/(4*p*(1-p)) by the chi-squared bound. Binary testing with
both errors <=delta requires relative entropy >=
(1-2delta)*log((1-delta)/delta) by data processing. Therefore
m>=4*p*(1-p)*(1-2delta)*log((1-delta)/delta)/(h^2*gamma^2).
At fixed nonzero p the noisy measurement has optimal order gamma^-2
rather than gamma^-1. This lower bound is for the named noisy
measurement; it is not a lower bound for every possible noise channel,
measurement strategy or error-correction scheme.

## 6. Prior work and boundaries

- [Brown (1967)](https://msp.org/pjm/1967/20-3/pjm-v20-n3-p03-p.pdf),
  theorem 1 and automorphism formulas; [McCrimmon (1985)](https://msp.org/pjm/1985/117-1/pjm-v117-n1-p10-s.pdf),
  theorem 4.1, derivations; [Baez, The Octonions](https://arxiv.org/pdf/math/0105155),
  G2 geometry.
- [Biss–Dugger–Isaksen (2005/2008)](https://arxiv.org/pdf/math/0511691),
  theorems 10.1–10.2; [Large Annihilators II](https://arxiv.org/pdf/math/0702075);
  [Eigentheory (2009)](https://arxiv.org/pdf/0905.2987), section 6–7.
- [Wootters (1998)](https://arxiv.org/pdf/quant-ph/9709029);
  graph-state preparation [Hein et al. (2004)](https://doi.org/10.1103/PhysRevA.69.062311);
  earlier hypercomplex entanglement [Pinilla–Luthra (2009)](https://arxiv.org/pdf/0904.4925).
- [D'Alessandro (2003)](https://arxiv.org/pdf/quant-ph/0307127),
  [D'Alessandro–Romano (2005)](https://arxiv.org/pdf/quant-ph/0509054),
  [Burgarth–Yuasa (2011)](https://arxiv.org/pdf/1104.0583),
  [Aldroubi–Krishtal–Tang (2017/2020)](https://arxiv.org/pdf/1706.05360),
  [Peruzzo–Grigoletto–Ticozzi (2025/2026)](https://arxiv.org/pdf/2509.24636)
  develop the general observability/phase-retrieval framework.
- [Hoeffding (1963)](https://doi.org/10.1080/01621459.1963.10500830)
  for the bounded-sample tail inequality. Helstrom's bound is standard
  quantum binary discrimination; see [Watrous, The Theory of Quantum Information](https://cs.uwaterloo.ca/~watrous/TQI/).

The sector calculation, exact counterexamples and restricted sharp error
bounds are explicit results in this model, not a global novelty claim.
The mathematical argument for fibers is a proof by polynomial
factorization; the tests check the canonical multiplication conventions,
decoder replay, and witnesses, not a Lean kernel proof of the entire
analysis. No physical device or QPU run is claimed. Modular reduction,
complex coefficients, unknown controls, and general mixed states are
outside these theorems. Prior art by citation graph, arbitrary A5 rank
fibers, optimal finite control-setting counts, and stable noisy decoding
remain follow-up questions.
