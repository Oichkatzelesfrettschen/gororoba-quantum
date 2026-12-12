# The limiting Gram law of random Cayley-Dickson multiplication

For a uniform real unit vector a in dimension d = 2ⁿ, let μₙ give weight
1/d to each eigenvalue of M = LₐᵀLₐ, with multiplicity. The following
argument gives a deterministic probability measure μ on [0,∞) with
μₙ converging weakly to μ almost surely under any joint coupling across
levels. The moments specify μ uniquely. The finite moment at d=8 equals one at every order by norm composition.
The argument uses the
[Gaussian trace expansion](../cd-gram-wick-transfer/README.md) and
the real basis convention of [cd_core](../../../gororoba_quantum/cd_core.py).
It is a mathematical derivation with finite computer checks.

## Fixed orders and a smaller state space

Fix k ≥ 1. Pair the 2k positions of the alternating trace by Wick's
formula. Each pair receives one independent uniform n-bit label. A further
independent n-bit variable starts the trace. Coincidences are allowed.
Each step XORs its label into the current vertex, so the walk closes.
An ordinary edge has sign σ(a,b) with label a and input vertex b.
A transposed edge uses its output vertex as b. Here a denotes an edge
label locally. Averaging the product of signs over all k+1 indices
and summing over pairings gives the sphere moment after multiplication
by dᵏ / ∏_{j=0}^{k−1}(d+2j). This factor tends to one. Every word
contributes at most one in absolute value before the factor.

Regard labels and vertices as binary linear forms on k+1 bits. Each
vertex contains the starting variable. Each label is a basis vector.
Thus every form is nonzero as a formal expression. Keep just the set S
of distinct label and vertex forms still zero on all rows read so far.
Start with every such form. A uniform new row h sends S to
Sₕ = {u in S with h·u = 0}. The doubling table needs only the zero
tests of a, b and a+b, all among these forms. Call its product sign ε(S,h).
For high bits p,q the flip bit is p AND q when low b vanishes
(including the all-zero case). If b is nonzero but either a or a+b
vanishes, the flip bit is p AND NOT q. Otherwise the three forms
are nonzero and the flip bit is p OR q. Two vanishing forms force
the third to vanish by linearity. The projected process therefore sums exactly the same signs as the full
kernel process. Two states with the same projection have identical future
signs for each sequence of new rows.

At the empty state the sign exponent for an edge is p OR q, with
p = h·a and q = h·b. As integers, 2(p OR q) = p + q + (p XOR q).
Each label occurs twice and the endpoints count each walk vertex twice,
including visits with multiplicity. Sum the integer identity over all
edges and divide by two before taking parity. The total exponent is
the sum of the k label bits plus the sum of the 2k vertex bits.
Number positions from zero along the walk. The starting bit appears 2k
times and cancels. Between the two flips at positions i < j exactly
j−i vertices contain that label. Add the label term. The pair contributes its
bit with coefficient 1+j−i modulo two. The empty-state average is one
exactly when every pair joins opposite parities. Otherwise a nonzero
linear character has average zero. This leaves k! possible bijections.

For N = 2^(k+1), put w(S,T) = Σ_{h:Sₕ=T} ε(S,h). The expected sign
after r more rows starts at F₀(S)=1 and satisfies
Fᵣ₊₁(S)=Σ_T w(S,T) Fᵣ(T)/N. At the empty state its limit is the
character average just calculated. Every nonempty S has at most N/2
self rows, since even one of its forms cuts the row space in half.
Induct on the size of S. The proper-child term converges and the
self coefficient has modulus at most 1/2, so the geometric series gives

    F(S) = Σ_{T proper} w(S,T) F(T) / (N − w(S,S)).

In particular a zero terminal value gives zero at every state.
Summing F at the initial states gives a rational limit mₖ at every
fixed order, bounded above by k!. Cyclic rotation and reversal preserve
each word average. An odd rotation toggles every transpose, which
preserves the product because every nonzero basis label is skew and
occurs twice, and the zero label acts by the identity. Reversal follows
by transposing the trace. Relabeling pairs permutes independent variables.

## A second calculation

[The character calculation](characters.py) visits the walk from the other
end. Adjacent equal labels cancel by orthogonality of each basis matrix,
including across the trace boundary. Removing that label sums out an
independent uniform variable. The remaining opposite-parity pairs still
have trivial terminal character. For each edge divide the actual doubling
sign by its generic sign. The corrective exponent is zero for three
nonzero low forms, p XOR q for zero low b, and q otherwise. These
identities follow by XORing p OR q with itself, p AND q, and p AND NOT q
respectively. Thus one binary form encodes the whole row sign.
The second implementation groups the 5040 order-seven bijections by
adjacent cancellations and exact relabeling, leaving 676 words. It uses
neither a dihedral quotient nor the first implementation's transition
masks. Both calculations share the parity argument and doubling rule.

## From moments to almost sure weak convergence

The mean measures are tight by m₁(d)=1. For each k the finite-dimensional
bound mₖ₊₁(d) ≤ (2k+1)!! bounds the kth moment tail beyond R by
(2k+1)!!/R. Every subsequential weak limit thus has the computed moments.
Since m₂ₖ ≤ (2k)!, the Carleman sum dominates Σ 1/(2k), which diverges.
Moment determinacy gives the same limit for every subsequence.

For unit vectors a,b, each column of Lₐ−L_b is a signed permutation of
a−b. The Frobenius distance is √d times the Euclidean distance.
The singular-value perturbation inequality bounds the Euclidean distance
of the ordered singular-value lists by that Frobenius distance.
Cauchy-Schwarz and the two lists' norms √d give

    (1/d) Σᵢ |sᵢ(a)² − sᵢ(b)²| ≤ 2 ‖a−b‖.

Thus integrating a bounded Lipschitz test f against μₙ has Lipschitz
constant at most 2 Lip(f) on the sphere. The chord length never exceeds geodesic distance, so the same bound
applies to the tangential gradient almost everywhere. The sphere Poincaré inequality
bounds its variance by 4 Lip(f)²/(d−1). These bounds sum over n ≥ 1.
Chebyshev and the first Borel-Cantelli lemma give agreement with the
mean in the limit simultaneously for the countable family of compactly
supported piecewise linear tests with rational knots and values.
These tests approximate continuous compactly supported functions
uniformly. The deterministic first moment supplies tightness for every
sample. This proves the stated convergence without independence across n.

## A positive spectral fraction beyond four

The [record](record.json) gives m₁ through m₇ as

    1, 2, 5, 2216/155, 87970/1953, 63332348/413385, 5019681961/9035415.

The first five agree with the full-kernel calculation. The sixth moment
leaves the determinant of the degree-two moment matrix weighted by
x(4−x) positive. At order seven take q(x)=x(x−1)(x−2). Direct expansion
gives

    ∫ (x−4) q(x)² dμ = m₇ − 10m₆ + 37m₅ − 64m₄ + 52m₃ − 16m₂
                      = 197991253/63247905 > 0.

Thus μ((4,∞)) > 0. Even μ((4.18,∞)) > 0 because
∫ xq² dμ / ∫ q² dμ = 4448554021/1062640692 > 4.18.
Portmanteau gives a strictly positive almost sure lower limit for
the empirical fraction above four. A possible atom at four still
matters for convergence of that fraction. The argument gives neither
the edge of the support nor the numerical value of the tail mass.
It strengthens the [fourth-moment exclusion](../cd-gram-wick-transfer/README.md)
and resolves the vanishing-fraction question in the
[finite spectra study](../cd-left-gram-spectrum/README.md).
The earlier estimate near 0.6 percent remains a finite sample.

The best weighted average over squares of nonzero cubics or lower degree
polynomials is the largest generalized eigenvalue of A v = λ H v,
where Aᵢⱼ=mᵢ₊ⱼ₊₁ and Hᵢⱼ=mᵢ₊ⱼ for indices 0 through 3.
Indeed the quotient is vᵀA v / vᵀH v. The checker verifies that H is
positive definite and counts real roots of det(λH−A) over the rationals.
Exactly one lies between 4.393300 and 4.393301 and none lie above.
Thus μ((4.393300,∞)) > 0. Finite lower bounds cannot prove unbounded
support. Even a compactly supported continuous law can have strictly
increasing lower bounds.

## A finite-dimensional comparison

Write T(x) = tr((LₓᵀLₓ)²)/|x|⁴. For two signed imaginary basis terms
with equal magnitude, the [two-term spectrum](../../notes/singular_sector_dynamics.md)
after normalization is 0,1,2 with multiplicities r,32−2r,r.
Hence T=32+2r. The 930 choices i<j with either relative sign in
dimension 32 give counts 342,168,168,252 at r=0,4,8,12 respectively.

The [transition paths](../a5-nullity-transitions/README.md) extend
this comparison beyond two terms. The record gives all three rational
functions T in path order. On the third path,
x = e₃ + e₂₀ + s(e₁₂ − e₂₇), the exact deficit from the
[sharp upper bound](../a5-quartic-maximum/README.md) is

    88 − T(x) = 32 (s²−1)² / (1+s²)².

Both jumps from nullity 12 to 16 attain equality. The deficit varies
even at constant nullity 12. The replay checks the polynomial identity
and ranks at selected parameters. The linked transition study, statement 1, supplies the
all-parameter nullity statement. These fixed directions do not imply
anything about the probability of a random operand lying on the paths.

The third path also has an interval certificate. In det(zI−LₓᵀLₓ)
the coefficients below degree 12 in z vanish, and the coefficient
of z¹² is 2³²(s²−1)⁸(s²+1)¹². Each coefficient has degree at most
64 in s by determinant expansion. The regression checks the 65
integers from −32 to 32, proving the identities by interpolation.
Positive semidefiniteness identifies the multiplicity at zero with
nullity. At the two exceptional points the exact ranks give nullity 16.

At e₁ + e₁₀ the self-test compresses all 31 imaginary generators.
It checks pencil, commutant and Lie closure dimensions 7, 4 and 10.
Two endomorphisms I and J commute with the pencil and anticommute with
each other and square to −1. Together with 1 and IJ they span the
commutant. For the frame metric G, each of GI, GJ and GIJ is skew,
invertible and preserved infinitesimally by every generator. The
metric-skew closure therefore lies in the compact symplectic algebra
on two quaternionic coordinates. Its dimension 10 fills that algebra.
This identifies the junction alone. The three trace formulas also agree
with direct integer Gram calculations at five distinct arguments each.
Clearing the squared norm denominator leaves degree at most four.

## Distributional alternatives

The squared unit-variance q-Gaussian has second moment 2+q by the
three pairings of four positions. Agreement forces q=0, where the even
moments are Catalan and the fourth Gram moment fails. This tests the
crossing-weight family of [Erdős and Schröder, Theorem 3](https://arxiv.org/abs/1407.1552)
and the [Q-Hermite approximation](https://arxiv.org/abs/1701.06593).
The [SYK corrections](https://arxiv.org/abs/1801.02696) depend on chord
intersection triangles. The comparison does not exclude every spin
or Clifford ensemble.

For the mean-normalized free Bessel law with finite positive parameters
s,t in its domain, [Banica et al., Theorem 5.2](https://arxiv.org/abs/0710.5931)
give the second moment s+1/t and third moment
1/t²+3s/t+s(3s−1)/2. Requiring 2 and 5 gives
(s−1)(s−2)=0 with s<2. Only s=t=1 survives and its fourth moment
is 14. This also excludes mean-one Marchenko-Pastur at every ratio.

## Prior work and reproducibility

[Biss et al.](https://arxiv.org/abs/0905.2987) study the same operator
for fixed elements. [Koebisu](https://arxiv.org/abs/2608.08232)
already uses seven trace powers for determinant factorization in
dimension 32. [Bales](https://arxiv.org/abs/1107.1375) and
[Ren and Zhao](https://arxiv.org/abs/2205.07986) give twisted binary
multiplication. The distinction here is the average over a real
sphere, with the algebra dimension growing, and the signed walk
recurrence for its moments.

[Meckes, Theorems 4.1–4.4](https://arxiv.org/abs/1109.5675) and
[Adamczak, Theorem 1.5](https://arxiv.org/abs/1712.04772) study group convolution.
Our signs depend on the column as well as the XOR label. The signed
basis translations need not compose as a group representation.
[Bose and Mukherjee, Theorems 4.1–4.4](https://arxiv.org/abs/1402.3683) analyze paired
words for skew patterned matrices with other link and sign rules.
[Nieminen](https://doi.org/10.1063/1.3377924) studies octonionic
two-by-two spacing statistics. [Burda and Świech](https://arxiv.org/abs/1505.03089)
use quaternionic transforms for non-Hermitian ensembles.
[Chapman and Levin](https://arxiv.org/abs/2603.20495) count commutators
in loops. These comparisons leave priority open, especially for general
theorems on patterned matrices. The fourth moment excludes the ratio-one
Marchenko-Pastur law. The moment characterization does not establish
that the law lacks another known description.

Run from this directory with the pinned replay interpreter.

    "$PYTHON" -B -W error certificate.py --self-test
    "$PYTHON" -B -W error certificate.py --check record.json
    "$PYTHON" -B -W error characters.py

The byte comparison checks reproducibility. The self-test also compares
the finite transfer of 01230123 at dimension 16 against all 16⁵ signed
assignments evaluated from cd_core. Their sum is −57344.

The seventh-order test is exploratory. The lower five moments serve as
controls. The code uses rational arithmetic through order seven.
The proof for arbitrary fixed orders does not require running it at
higher orders.
The [review record](../../archive/reviews/cd-gram-limit/record.md) separates the finite controls from the written proof.
