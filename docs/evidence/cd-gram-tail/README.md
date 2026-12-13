# The strict Gram tail at four

The series in **An exact number** evaluates the probability.

Let μ be the limiting eigenvalue law of real Cayley–Dickson left Gram
matrices for unit sphere operands in dimensions 2ⁿ. Put s = √x for x
of law μ and let ν be the law of s. The moment calculation in
[the limiting Gram law](https://github.com/Oichkatzelesfrettschen/gororoba-quantum/blob/2939eb241/docs/evidence/cd-gram-limit/README.md)
gives almost sure weak convergence, a finite rational recurrence for
mₖ = E s²ᵏ and mₖ ≤ k!. The proof below uses those results. The new
step is a uniform bound on the mass near s = 2.

## A bound near the threshold

For 0 < δ ≤ 1/2 the following estimate holds.

    ν([2−δ,2+δ]) ≤ 16 δ^(2/3).

Work first at dimension d = mh, with m and h powers of two at least 2.
Use independent real N(0,1/d) coordinates g instead of a unit operand.
The radius tends to one in probability, so the mean singular-value
measures still converge weakly to ν. Almost sure weak convergence on
the sphere passes to expectations by bounded convergence. Bounded
Lipschitz tests suffice. Scaling the operand scales the multiplication
matrix linearly. Every column is a signed permutation of the operand,
so ‖L_g‖²_F = d‖g‖². Hence normalizing the operand
changes the integral of a 1-Lipschitz test by at most the absolute
radius error, since the mean squared singular value at unit radius is one.

Write indices as (a,u) with low part a < m and high part u < h.
Write ⊕ for XOR and w for Hamming weight. Compress the multiplication
matrix by deleting low index zero on both sides. Denote the result
by A+B, where A uses all labels a ≠ 0 and B uses only a = 0.
Each remaining column of B contains h signed Gaussian coordinates.
Thus E‖B‖²_F / [h(m−1)] = 1/m. The two matrices are independent.

For a, b, a⊕b all nonzero the doubling sign on label (a,u) and
input (b,v) is

    σₘ(a,b) i^[w(u)+w(v)+w(u⊕v)].

Use (a,b)(c,d)=(ac−conj(d)b,da+b conj(c)).
At every subsequent doubling the low indices stay nonzero and distinct.
Each new bit pair p,q contributes the sign (−1)^(p OR q) by the
doubling rule. The identity 2(p OR q)=p+q+(p XOR q) gives the formula.

Remove the row and column phases by unitary multiplication, then apply
the normalized Walsh transform on both high indices. Each high-index
convolution becomes diagonal. The h blocks of A have size m−1, and
their entries use σₘ(a,b) times

    z(a,t) = Σᵤ (−1)^(t·u) i^w(u) g(a,u).

The normalized transform acts on both sides, so the eigenvalue sum
above has no normalization factor. For fixed a, E z(t) conjugate(z(r))
is 1/m for t=r and zero otherwise. E z(t) z(r) is 1/m precisely for
r=t⊕(h−1) and zero otherwise. This follows from i^(2w(u))=(−1)^w(u).
Complementary blocks are conjugates. Each pair uses its own independent
vector of 2(m−1) standard real normals scaled by 1/√(2m).
The A blocks have zero diagonal, since label zero in the low bits
was removed. For m=2 they vanish entirely, and the estimates are vacuous.
The transformed B can couple blocks, but stays independent of them.

Use the Hermitian dilation H of A+B, with zero diagonal blocks and
off-diagonal blocks A+B and its adjoint, in the transformed coordinates.
Its eigenvalues are the signed singular values. Write D for the dilation
of B, N = 2h(m−1), and H = D + Σⱼ Hⱼ for the independent frequency
pairs. Each Hⱼ is linear in its Gaussian vector Gⱼ and has rank at most
4(m−1). The sum of these rank bounds is N.

Take a smooth function φ between zero and one supported in
(2−δ,2+δ). Write f(y)=sign(y)φ(|y|), let F be its primitive and set
P = E tr φ(|H|)/N. The total variation of F is at most 4δ. Gaussian
integration by parts on each real coordinate gives

    E tr f(H) Hⱼ
      = E [(‖Gⱼ‖²−2(m−1)) (tr F(H) − tr F(H−Hⱼ))].

Indeed the radial derivative of tr F(H) in that vector is tr f(H) Hⱼ.
The subtracted trace is independent of Gⱼ. The bounded derivative and
Gaussian moments justify integration. Eigenvalue interlacing bounds
the absolute trace difference by 4δ rank(Hⱼ), by integrating the
counting-function difference against F′. The centered squared radius
has standard deviation 2√(m−1). After summing and dividing by N,
the pair terms cost at most 8δ√m. Cauchy–Schwarz gives
|E tr f(H) D|/N ≤ √(P/m), since f² ≤ φ(|·|). Consequently

    (2−δ)P ≤ 8δ√m + √(P/m) ≤ 8δ√m + P/2 + 1/(2m).

Thus P ≤ 8δ√m + 1/(2m). Approximate the open interval from inside.
The original dilation lost 2h coordinates by principal compression.
Interlacing bounds its positive interval count by the compressed
count plus 2h. Divide by d to obtain the full singular-value fraction
bound 8δ√m + 5/(2m). Send h to infinity at fixed m. Portmanteau
transfers the open-interval bound to ν. Choose the least power of two
m ≥ δ^(−2/3). The constant is at most 8√2 + 5/2 < 16. For δ < 1/2 enlarge the open
interval slightly and pass down to a closed interval using the same
uniform constant. For δ ≥ 1/2 the asserted
bound follows from total mass one.

In particular μ({4})=0. The empirical fraction strictly above four
therefore converges almost surely to μ((4,∞)), also in mean.

## An exact number

For each integer n ≥ 0 let T=8ⁿ, K=8T². Define the rational number

    Aₙ = 2 Σ_{j=0}^{K−1} (−1)^j T^q / [q! q(q+1)]
                    × Σ_{k=0}^j binom(q,2k) 2^(q−2k) mₖ,   q=2j+1.

Define p = μ((4,∞)) = ν((2,∞)). Since ν({2})=0, p = 1−Pr(s<2).
The exact value is the absolutely convergent series

    p = 1 − [A₀ + Σ_{n≥0} (Aₙ₊₁ − Aₙ)] / π,
    |p − (1 − Aₙ/π)| ≤ 50 · 4^(−n).

Every coefficient is a finite rational calculation. The bound gives
a stopping index for any prescribed absolute error. This algorithm is
computable in principle and gives no practical decimal digits. Even the
first index with error bound below one requires 2,097,152 moments. The first coefficient uses moments through seven and
the second through 511. The first coefficient is

    A₀ = 79254773915775719813311 / 47308783921369850880000.

The error bound at n = 0 is vacuous. The finite enclosure below
uses separate positive polynomials.

To prove the formula put

    J_T(y) = ∫₀ᵀ (1−u/T) sin(uy) du/u.

Its derivative in y is (1−cos(Ty))/(Ty²), with the continuous value T/2
at zero. The function J_T is odd and tends to π/2 at positive infinity by the
Dirichlet integral. For y nonzero the difference from (π/2) sign(y)
has magnitude at most min(π/2, 2/(T|y|)), by integrating the derivative.
Consequently [J_T(2+s)+J_T(2−s)]/π approximates the indicator s<2.
Its mean absolute error is at most

    1/(2T) + E min(1,1/(T|2−s|))
    ≤ 1/(2T) + ∫₀¹ 16 (Tu)^(−2/3) du
    = 1/(2T) + 48 T^(−2/3).

Expand each sine through degree 2K−1. Odd powers of s cancel in the
sum and integration gives Aₙ. Taylor's theorem bounds the error before
division by π by

    T^(2K) E[|2+s|^(2K)+|2−s|^(2K)] / [(2K)! 2K(2K+1)]
    ≤ 3 (4T²/K)^K / [2K(2K+1)] ≤ 2^(−K).

Here convexity bounds the expected numerator without the T factor by
4^K (4^K + K!), 4^K ≤ 2 K! for K ≥ 8, and (2K)! ≥ K! K^K.
Combining the estimates proves the error bound and summability of the
successive differences. The expression does not assume a density.

## Rational inputs to the series

Here is the finite rule from the linked Gram study in notation suitable
for evaluating the answer. It eliminates any need to know μ first.

Take m₀ = 1. For k ≥ 1 pair each even position in 0,…,2k−1 with an
odd one in all k! ways. For a pairing, give its k pairs distinct unit
vectors a in the first k coordinates of the binary vector space of
dimension k+1. Start a walk at the last unit vector. At each position
toggle the pair's vector a by XOR. Denote by b the vertex before that
step for even positions and the vertex after it for odd positions.
Keep the triples (a,b,c) where c=a⊕b, with repetitions.

Start with the set S of all forms occurring in these triples. For each
binary row r of length k+1 put Sᵣ = {v ∈ S : r·v = 0}. Give r sign
εᵣ equal to the product of the following factors over triples, using
binary dot products.

- If b ∈ S use (−1)^(r·c).
- Otherwise if a ∈ S or c ∈ S use (−1)^(r·b).
- Otherwise use 1.

Set V(∅)=1 and recursively evaluate

    V(S) = [Σ_{r : Sᵣ ≠ S} εᵣ V(Sᵣ)] / [2^(k+1) − Σ_{r : Sᵣ = S} εᵣ].

Nonempty S contains a nonzero form, so at most half the rows fix it.
Sum the initial V(S) over pairings to obtain mₖ. The factors divide
out the generic doubling sign. For opposite-parity pairs its product
is one, as shown by the binary-character argument in the linked study.
The supplied checker uses the equivalent implementation that first
cancels adjacent pairs.

## A finite enclosure

The recurrence gives the following inputs, starting at order zero.

    1, 1, 2, 5, 2216/155, 87970/1953, 63332348/413385, 5019681961/9035415.

For the polynomial

    Q(x)=8589885241455 x³−25645328554860 x²+13991143394370 x−12118769228,

Q(4+y) has positive coefficients. Therefore Q(x)²/Q(4)² majorizes the
strict-tail indicator on the nonnegative axis. Exact integration gives
E Q(x)² = 5637793722697 Q(4), hence p ≤ 5637793722697/195379853383612.
For the lower bound, E[(x−4)x²(x−1)²(x−2)²] = 197991253/63247905.
The integrand is nonpositive through four and bounded by x⁷ above four.
Hölder bounds the expectation above by (23!)^(7/23) p^(16/23).
The seventh-order witness and the
23rd moment bound in the
[majorization study](https://github.com/Oichkatzelesfrettschen/gororoba-quantum/blob/358e34b83/docs/evidence/cd-gram-majorization/README.md)
give p > 8 × 10⁻¹⁰. These bounds do not determine useful decimal digits.
The eight-operand finite estimate at dimension 8192 remains a separate statistic.

## Recursive witnesses

[The integer transfer](witness.py) computes the whole quartic trace
without storing a matrix. The [results](witness.json) cover every power
of two from 8 to 1,048,576. In particular the normalized quartic at 512
is 21,848 and at 1,048,576 it is 91,625,968,984. All values satisfy
12 S(d) = d² + 32, the upper bound from the majorization study.
The [prediction](PREDICTIONS.md) stops at 131,072 for this test.
Larger witness checks are exploratory.

Start at e₁ in dimension eight and double x to (x,ix), where i is the
newest unit of the current algebra. The coordinates of x have low bits
01 on their support. Write w for the weight of the remaining bits.
Exactly the even w occur with coefficient (−1)^(w/2). Indeed the two
halves (a,b) have zero real part, so i(a,b)=(b,−a). In the new upper
half the previous top bit toggles. A target bit one there gains a
minus sign and weight two. A target bit zero preserves sign and weight.
This proves the rule by induction. The squared norm is d/8.

For an input column u sum over three labels a,b,c and put
e=a⊕b⊕c and v=u⊕a⊕b. The trace of the squared Gram matrix sums

    xₐ x_b x_c x_e σ(a,u) σ(b,v) σ(c,v) σ(e,u).

The common outputs are u⊕a and u⊕e. All four initial signs cancel
on the low two bits. Record which of (u,v,u⊕a,u⊕e) have already
become nonzero. The four choices of low u give masks 12,3,15,15.
Read higher bits in increasing order. Each row chooses four bits for
a,b,c,u. At each multiplication, for label and input bits p,q the
sign exponent is pq when the lower input vanishes, p(1−q) when
the lower output vanishes and p OR q otherwise. This follows by
doubling, since each lower label is nonzero. A second mask tracks
the four label weight parities. A new bit one adds the previous
parity to the sign exponent, accumulating binom(w,2) modulo two.
At the end select zero parity, where this gives exactly w/2 modulo
two. Divide the sum by (d/8)². The independent dense control builds
the recursive operand and checks the unnormalized trace through 512.

## Two finite thresholds for the limiting tail

The Walsh decomposition gives a second algorithm with a deterministic
error term. Its inputs are finite Gaussian expectations. It avoids
the moment recurrence. The block size m still controls the cost.

For a power of two m ≥ 2 take independent complex normals zₐ with
real and imaginary parts of variance 1/(2m) for 0 < a < m. Set z₀=0.
Let Cₘ(t) be the expected number of singular values above t of
the complex left matrix with row and column zero removed, divided
by m. Use complex linear extension of the real sign table.
For integer k ≥ 1 and 0 < η < 2 put

    e = (2k−1)!! / (m η²)^k.

Then the following enclosure holds.

    Cₘ(2+η) − e ≤ p ≤ Cₘ(2−η) + e + 2/m.

Indeed the expected count for A divided by d equals Cₘ at every
threshold since its h blocks have that marginal law. Before the
unitary transformations, B is a sum of h independent N(0,1/d)
coefficients times signed permutations on the retained coordinates.
A label with zero low part preserves the low input index, so
restriction leaves each permutation orthogonal. Expand the trace
of (B*B)^k. Each Gaussian pairing leaves h^k choices of labels.
Every product of the matrices is orthogonal and its absolute trace
is at most h(m−1). Thus the expected count above η for B, divided
by d, is at most e by Markov's inequality. The singular-value count
above t+η of a sum is at most the count above t of the first
summand plus the count above η of the second. Intersect the two
right singular subspaces below or at their respective thresholds
and apply the triangle inequality. Apply this rule to A+B and
to A=(A+B)−B. Restoring the removed rows and columns can only
increase the count and adds at most 2h. Pass to the mean limit at
the continuity point 2 to obtain the enclosure.

The width vanishes, for example at η=m^(−1/4), k=2. To see this,
apply the same count inequalities at 2−2η and 2+2η. The difference
Cₘ(2−η)−Cₘ(2+η) is bounded by the expected full fraction in
[2−2η,2+2η] plus 2e+2/m. Portmanteau bounds the upper limit of
that fraction by the mass of this closed interval. Thus the whole
width is at most 16(2η)^(2/3)+4e+4/m for m ≥ 256. This a priori width decreases only as m^(−1/6).

[The complex block test](block.py) uses m=2048, η=1/8 and k=16.
The exact error e is below 0.000001. The [eight samples](block.json)
give means 37/2048, 3/512 and 3/2048 at 15/8, 2 and 17/8 respectively.
Their spread 34/2048 meets the prediction. These are floating-point
sample averages on reused coordinates. The enclosure requires
expectations. Substitution of the sample averages would ignore both
sampling error and numerical uncertainty.

## Matrix-free spectral estimates

[Walsh multiplication](walsh.py) uses O(d log d) operations per
application and O(d log d) cached space. For nonzero distinct labels
a,b and output c=a⊕b, exactly two indices tie for the least position
of a set bit. The third has its first set bit at some j strictly higher.
Group these terms by u=2ʲ. The exceptional index equals u modulo 2u.
The other two share the same nonzero residue modulo u.

Factor out i^[w(a)+w(b)+w(c)]. Above j the generic sign formula applies.
At the first occupied bit the sign exponent differs from the generic
one by the output bit. At each subsequent bit through j the difference
is the output bit if b is exceptional and the input bit otherwise.
This is the same three-case doubling rule used by the integer transfer.
Thus the remaining sign is the parity sign of b modulo 2u when a is
exceptional, of c modulo 2u when b is exceptional, and the negative
parity sign of b modulo 2u when c is exceptional. The sums over higher
bits are XOR convolutions. Descending butterflies transform these bits,
adding the contributions at each cut before transforming the next bit.
Undo the butterflies once and divide by d/2 since bit zero stays
untransformed. Terms with a zero index contribute x₀y+y₀x−⟨x,y⟩e₀.

[Skew Lanczos quadrature](quadrature.py) uses the real skew matrix
K of left multiplication by the imaginary part of x. The Gram matrix
is x₀²I−K². Starting from a uniform unit probe, normalize
K vⱼ + βⱼ vⱼ₋₁ to obtain vⱼ₊₁ with norm factor βⱼ₊₁.
Multiplying successive basis vectors by powers of i gives the real
symmetric tridiagonal representation of iK with zero diagonal and
off-diagonal β. For Ritz value t and normalized eigenvector z, sum
z₀² when t²+x₀² > 4. The control checks seven probe moments against
the dense Gram matrix and tests the strict boundary directly.

Each row averages eight independent operand and probe pairs. SE is
the sample standard deviation divided by √8. Drift subtracts the
512-step mean from the nested 256-step mean. The 8192 calibration
reuses the operands with retained mean count fraction 0.00677490234375.
The other operands use new streams. The Linux CPU measurements use
two workers, one numerical thread each. GNU time reports elapsed
seconds and peak process resident memory in KiB.

| Dimension | Mean | SE | Drift | Seconds | KiB |
|---:|---:|---:|---:|---:|---:|
| [8192](edge-8192.json) | 0.0069663 | 0.0009071 | +0.0000014 | 7.46 | 69964 |
| [16384](edge-16384.json) | 0.0055898 | 0.0004991 | −0.0000351 | 12.69 | 72328 |
| [32768](edge-32768.json) | 0.0067211 | 0.0003063 | −0.0000553 | 20.85 | 79036 |
| [65536](edge-65536.json) | 0.0061217 | 0.0001552 | −0.0000468 | 42.46 | 92600 |
| [131072](edge-131072.json) | 0.0059118 | 0.0001279 | +0.0000591 | 125.07 | 119392 |
| [262144](edge-262144.json) | 0.0061931 | 0.0001229 | −0.0000257 | 372.86 | 176044 |
| [524288](edge-524288.json) | 0.0063736 | 0.0001133 | −0.0001894 | 869.81 | 300900 |

At dimension 1,048,576 the spectral run reached the 1,800-second limit
with 1 GiB peak memory and produced no count. The spectral prediction
remains untested there. The integer witness uses a separate recurrence.

Quadrature bypasses the calculation of moment 511 for a finite estimate.
A probe estimates a trace fraction. The algorithm omits reorthogonalization,
so repeated Ritz values can occur. The drift diagnostic bounds neither
roundoff nor quadrature bias for a discontinuous indicator. The reported
SE excludes those errors and the finite-dimension error.

## Controls and interpretation

The [dense checks](gram_projector.py) compare the compressed real
singular values with the complex blocks at m=16 and h=2,4,8.
They restore the discarded part, check its squared norm and test
the two count inequalities at twelve pairs of thresholds and shifts.
These examples do not measure an expectation. The [projector record](projector.json)
also gives the raw quartic 1,431,699,456 from the Walsh basis columns
at 1024. At 2048 the probe's dense tail is 0.0019698466716848067.
The 512-step estimate differs by 2.04 × 10⁻¹⁷. Its nearest Gram value
is about 0.02648 from four. A different probe or smaller gap can change
the error. In the dimension 512 single-label test, a=256 and b=1,3
give residual signs −1,+1 after phase removal, ruling out a constant.

The fields largest_ritz and nearest_ritz describe the largest squared
Ritz value plus x₀² and the nearest distance of such a value from four.
The field held reports a prediction. A failed prediction must remain
available for replay. The calibration tolerance applies to the pooled
mean only. For example the eighth probe at 8192 differs from its
operand's dense fraction by more than 0.002. The observed spread of
the complex block means gives no bound on the width for expectations.
The a priori mass bound at m=2048 and η=1/8 exceeds one. The test
reuses normal draws so the two sets of observations cannot serve as
independent replications.

The initial predictions precede the observations in c88fdc71d.
The larger-dimension extension in ec43c62c1 records the earlier
calibration. The complex block comparison in 865e170bb follows those
pilots. The dense cross-checks in f2881ebd2 follow the block test.
The [timing extract](timing.tsv) retains the GNU time measurements.
The degree 1023 control uses the point mass at s=2. Its second sine
argument vanishes and the first equals four, giving an independent
single sum at T=8. This control does not use the unknown Gram moments
through order 511.

## Reproduction

The replay environment uses Python 3.14.7, NumPy 2.5.4, SciPy 1.18.1 and SymPy 1.14.0. Set
`OMP_NUM_THREADS`, `OPENBLAS_NUM_THREADS` and `MKL_NUM_THREADS`
to 1 and `GOROROBA_WORKERS` to 2. From the repository root run

```sh
D=docs/evidence/cd-gram-tail
"$PYTHON" -B -W error "$D/gram_tail_bounds.py"
"$PYTHON" -B -W error "$D/block.py" --check "$D/block.json"
"$PYTHON" -B -W error "$D/gram_projector.py" --check "$D/projector.json"
"$PYTHON" -B -W error "$D/witness.py" --check "$D/witness.json"
"$PYTHON" -B -W error "$D/quadrature.py" --dimension 8192 --check "$D/edge-8192.json"
"$PYTHON" -m pytest -q tests/test_cd_gram_tail.py
```

Substitute the same dimension in both arguments for another row.
Byte replay of floating-point values depends on the numerical libraries
and platform. Use `--out` with a fresh path for a new measurement.
The [exact checker](gram_tail_bounds.py) uses [the sign rule](../../../gororoba_quantum/cd_core.py)
and [the recurrence](../cd-gram-limit/characters.py). It checks 381,696
basis and split combinations through dimension 256. Removing the output phase changes
286,008. It checks complementary Walsh covariance, recomputes moments
through seven, integrates the first polynomial symbolically and checks
the two bounds. The uniform estimate above remains a written proof.
