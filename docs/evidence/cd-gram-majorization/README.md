# Majorization and the Gram spectrum

For a real unit element a of the Cayley-Dickson algebra of dimension
d = 2ⁿ, write M = LₐᵀLₐ. The largest possible tr(M²) is

    S(d) = (d² + 32)/12,    n ≥ 3.

In particular S(64) = 344 and S(2d) = 4S(d) − 8. The argument
below extends the [dimension 32 result](../a5-quartic-maximum/README.md).
It is a written proof. The [integer checks](bounds.json) test the
attaining family through dimension 256.

## Leading sums under doubling

Use the [multiplication convention](../../../gororoba_quantum/cd_core.py)
and the [Biss, Christensen, Dugger and Isaksen results](../../notes/0905.2987.md).
By Propositions 3.13, 3.17 and 3.20 the eigenvalues include 1,
sum to d and occur in multiples of four. Let μ list one eigenvalue per
quartet in decreasing order, repeating values when needed. Write Fₙ(k)
for the largest sum of the first k entries over unit inputs. Continuity
and compactness give this maximum.

For z = (p,q) of unit length in dimension 2d, left multiplication sends
(x,y) to (px − y* q, yp + q x*). With C denoting conjugation the two
diagonal blocks of its Gram matrix G are

    A = LₚᵀLₚ + CᵀL_qᵀL_q C,
    B = CᵀR_qᵀR_q C + RₚᵀRₚ.

Since Rᵤ = C L_{u*} C and C is orthogonal, either block has trace at
most Fₙ(k) times 4 on any subspace of dimension at most 4k, for
1 ≤ k ≤ d/4. Indeed each summand contributes at most its operand's
squared norm times 4Fₙ(k) by the Ky Fan maximum principle, including
zero operands. The squared norms sum to one.

Take a leading 4k-dimensional subspace E of G. Its coordinate images
U and V each have dimension at most 4k. Since E lies in U ⊕ V,
the difference of the orthogonal projections onto U ⊕ V and E is
positive semidefinite. Its trace pairing with G is nonnegative.
The projection onto U ⊕ V is block diagonal, so

    tr(P_E G) ≤ tr(P_U A) + tr(P_V B) ≤ 8Fₙ(k).

Divide by four and maximize to obtain Fₙ₊₁(k) ≤ 2Fₙ(k).

## The last two entries

At level n the comparison list bₙ starts with the n−3 powers
2^(n−3), …, 2, followed by two ones and enough zeros to reach d/4
entries. By Propositions 3.13 and 3.20 every input has at least one quartet
of value 1. Call any such entry a compulsory one. Its position can vary. The comparison list sums to d/4. Octonion norm composition gives b₃ = (1,1).

Suppose bₙ₋₁ majorizes every list at level n−1. For 1 ≤ k ≤ n−3
the first k entries of bₙ are twice the corresponding entries of
bₙ₋₁. These indices fit because n−3 ≤ 2^(n−3). Doubling therefore
bounds the first k sums at level n by those of bₙ.

At k = n−2 the desired sum is d/4 − 1. If a compulsory one lies
outside this prefix, the trace gives the bound. Otherwise remove one
such entry. The remaining n−3 entries sum to at most the leading
n−3 sum, already bounded by d/4 − 2. For k ≥ n−1 positivity and
the trace suffice. This proves majorization at every level.

In particular μ₁ + μ₂ ≤ 3 · 2^(n−4) for n ≥ 4, including n = 4
where the second entry is 1. By convexity, every convex function
has its spectral sum bounded by its sum on bₙ with fourfold repetition.
For the square this gives 4(2 + Σ_{j=1}^{n−3} 4ʲ) = (d²+32)/12.
By the equality case of Karamata's inequality, strict convexity
requires a permutation of the comparison list. Sorting gives that
list itself. Its
nullity d − 4n + 4 is maximal. Conversely Theorem 8.2 gives precisely
this spectrum on the maximal-annihilator locus for n ≥ 4.
Starting with e₁ in dimension eight and repeatedly taking
(a,ia)/√2 with the newest unit i realizes it by Corollary 6.5.
Indeed the complex coefficients 1/√2 and i/√2 have cross-product
norm 1/2. The starting vector is orthogonal to 1 and i. The real
parts of a and ia vanish since Re(ia) = −⟨a,i⟩. These are the two
distinguished coordinates at the next step. Corollary 6.5 preserves
eight copies of 1 because the spectrum has no 1/2. It contributes
four copies of 2 and doubles the remaining positive values with
multiplicities unchanged. This gives the comparison list recursively.

## Limiting mass

The [seven-moment computation](https://github.com/Oichkatzelesfrettschen/gororoba-quantum/pull/1256)
at commit d8a6dd58dcac56d4b9c6c5edd664e0b4c395540f supplies
`docs/evidence/cd-gram-limit/record.json` (SHA-256
`d89bd318621796c1aea420a9a9dc7518728b7b1ebb4cb6849830da2f9c0e58bc`).
Its first five positive orders agree with the
[Wick transfer](../cd-gram-wick-transfer/README.md).
For any weak limit ν of the mean measures, the uniform Wick bound
m_{k+1}(d) ≤ (2k+1)!! bounds the kth moment tail beyond R by
(2k+1)!!/R. Hence each fixed moment passes to ν. In the limit only
pairings between even and odd positions survive, each contributing
at most one, so m₂₃ ≤ 23!. For a fixed pairing the normalized
contribution is the expectation of a product of signs times
dᵏ/∏_{j=0}^{k−1}(d+2j) ≤ 1. The k labels and the trace starting
coordinate are independent n-bit variables before this prefactor. To see the parity condition, read
independent binary rows of the paired walk. Each edge toggles its
label a between the endpoints b and a XOR b. Thus both b and a XOR b
occur in the vertex list, including on transposed steps. A vertex
form contains the starting coordinate, so even when a walk revisits
a vertex the form is nonzero as a formal expression. Each label
is itself a nonzero coordinate form. Once every label and
vertex form has been nonzero at least once, each sign exponent equals
the OR of the label and input vertex bits. This state persists and is
reached almost surely because each of finitely many nonzero forms
has probability 1/2 to vanish per row. Twice the OR is the sum of
the label bit and both endpoint bits. Summing around the walk and
halving gives coefficient 1+j−i modulo two for a label at positions
i and j. A nonzero character averages to zero on the next row.
For a same-parity pair, condition on the first n−1 rows. If all
forms have already left the zero set, the last row contributes
zero in expectation because that row is uniform independently of
the earlier rows and their accumulated sign. The three forms tested
by `sign_mask` for every edge have then all left the kernel. The remaining event has probability at most
3k/2^(n−1) by the union bound on k labels and 2k vertices. Thus
at most k! pairings contribute in the limit at order k.

For q = x(x−1)(x−2), the recorded moments give
W = ∫ (x−4)q² dν = 197991253/63247905. The integrand is nonpositive
through four and at most x⁷ above four. Hölder gives

    W ≤ (23!)^(7/23) ν((4,∞))^(16/23).

The [rational check](bounds.py) verifies W²³ > (8/10¹⁰)¹⁶ (23!)⁷.
Consequently ν((4,∞)) > 8/10¹⁰. A second polynomial
p = (8x−1)(4x−5)(4x−11) gives
∫ xp² dν / ∫ p² dν = 25632403303537/5834732808609 > 4.393.
The denominator is positive, so ν((4.393,∞)) > 0 as well.
The moment source at 93374158d also gives the sharper support
threshold 4.393300 by a matrix pencil with the same moments.
The polynomial and Hölder order were selected by exploratory optimization.
Neither calculation estimates the tail probability at finite dimension.

## Finite computation and geometry

[The predictions](PREDICTIONS.md) fix the sample and reference before
the first run. [The solver](edge.py) uses a complex Hermitian matrix of
order 4096 to represent the real Gram matrix of order 8192. Write
p = α + p′ and q = β + q′ with real scalars and imaginary remainders.
In coordinates (x,Cy) on the original domain and the same conjugation
on the range, L_z has blocks

    [ αI + P    −βI − Q ]
    [ βI − Q     αI − P ],     P = L_{p′}, Q = R_{q′}.

Both P and Q are skew. Multiplying the transpose by this matrix gives
the real representation on x + i y of

    (α²+β²) I + (P + iQ)ᴴ(P + iQ).

In particular the scalar coordinates enter separately. A direct real
matrix check at dimension 32 detects the cross terms introduced by
leaving them inside the complex product. Each complex eigenvalue
counts twice over the reals. The solver selects values above 4−10⁻⁸
and rejects an ambiguous threshold or unresolved top pair.

For a real orthonormal frame (X,Y) of the four-plane in the original
coordinates let J be left multiplication by the newest unit of the
half algebra. It is orthogonal with Jᵀ = −J. Let H discard the two
coordinates along 1 and that unit. The isometries x ↦ (x,±Jx)/√2
on the range of H give squared projection scores

    ‖H(X ∓ JY)‖²_op / 2.

In code H zeros rows 0 and h/2 in the half-size array.
Take the larger score. This measures the closest direction in the
plane, without selecting any eigenvector inside a repeated eigenspace.
For either sign Corollary 6.5 gives a nontrivial kernel on the graph.
The complex Haar reference preserves the complex structure, while
other algebraic constraints on Gram eigenvectors can still affect
the comparison. The rank criterion measures alignment with these
two families and cannot identify a causal mechanism for outliers.

The bounded self-test checks 4096 entries of the half-size sign table
against the scalar implementation. It detects an exact kernel by equal
or opposite columns for both signs at dimension 32 with x = e₁.
It checks both verdicts on positive and refuting inputs.
The mixed graph control exercises both halves of J and both signs.
The solver requires at least two complex pairs above the guard
to measure the top gap. Fewer leave the joint measurement unresolved.
Only replay mode compares observed counts and scores with the retained
results. The two prediction criteria use the mean and rank counts
specified before sampling.

The [exploratory comparison](blocks.py) repeats the first input and
scores [each quartet above four](blocks.json) in increasing eigenvalue
order. All 14 scores exceed 0.9918. The leading quartet scores highest
on this input. Strong alignment also occurs in the preceding blocks.

## Dimension 8192

The [eight samples](edge.json) have 56, 48, 72, 56, 68, 56, 40 and
48 eigenvalues strictly above four. Their mean fraction is 0.00677490234375
with sample standard error 0.00045616233 across inputs. The mean falls
inside the predicted interval. The eight top scores exceed 0.99983.
Each exceeds all 199 reference scores for its input (rank fraction
1/200). The eight reference means lie between 0.512 and 0.514.
Both preregistered criteria hold. The sampling unit is the operand.
Repeating eigenvalues within a quartet does not increase the sample size.

The measurement uses Linux x86-64, Ryzen 5 5600X3D, CPython 3.14.7,
NumPy 2.5.4 (X86_V3, OpenBLAS Haswell), SciPy 1.18.1, binary64 and two
single-thread workers. The [timing extract](timing.txt) records the initial run, profile and
replays. A 6 GiB scope disables swap with a 1500-second timeout. The full byte check targets the same numerical
stack. Small floating-point differences on another stack may change
the bytes.

From the repository root use the replay interpreter and the record
from the cited commit. The bounds script consumes the moment list.
The separate certificate replay in the source PR computes those moments.

    export GLIBC_TUNABLES=glibc.rtld.optional_static_tls=4096
    export GOROROBA_WORKERS=2 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
    D=docs/evidence/cd-gram-majorization
    mkdir -p docs/local
    git show d8a6dd58dcac56d4b9c6c5edd664e0b4c395540f:docs/evidence/cd-gram-limit/record.json >docs/local/limit.json
    "$PYTHON" -B -W error "$D/bounds.py" docs/local/limit.json --self-test
    "$PYTHON" -B -W error "$D/bounds.py" docs/local/limit.json --check "$D/bounds.json"
    "$PYTHON" -B -W error -m pytest -q tests/test_cd_gram_majorization.py
    "$PYTHON" -B -W error "$D/edge.py" --self-test
    "$PYTHON" -B -W error "$D/edge.py" --check "$D/edge.json"
    "$PYTHON" -B -W error "$D/blocks.py" --check "$D/blocks.json"
