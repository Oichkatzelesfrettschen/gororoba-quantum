# The sharp quartic Gram bound in dimension 32

For every real pathion x, let L be left multiplication by x in the basis of
`cd_core.cd_sign`, and put M=LᵀL. The degree-four inequality is

    tr(M²) ≤ 88 |x|⁴.

On the unit sphere, the maximum of tr(M²)/32 − 1 is therefore 7/4.
Equality occurs on two copies of the space of orthonormal two-frames
in seven dimensions. The integer polynomial certificate below establishes
the bound for every real input in dimension 32. In dimension d = 2ⁿ, n ≥ 3,
the maximum of tr(M²) is (d² + 32)/12, by the written proof of the
[majorization note](../cd-gram-majorization/README.md).

## An exact certificate and its equality cases

Write the four successive octonion coordinates of x as
(α+u, β+v, γ+w, δ+y), with Greek letters real and u,v,w,y in the
seven-dimensional imaginary subspace. Set

    A = u+y,  B = v−w,  C = u−y,  D = v+w,
    P = |A|²+|B|²,  Q = |C|²+|D|²,
    X = |u|²+|v|²+|w|²+|y|²,  S = β²+δ²,  R = α²+γ².

The certificate expresses (88|x|⁴−tr(M²))/8 as the sum of the following
three nonnegative polynomials.

1. The two pairs of vectors contribute
   (|A|²−|B|²)² + 4(A·B)² + (|C|²−|D|²)² + 4(C·D)²
   + (A·C+B·D)² + (A·D−B·C)².
2. The mixed terms contribute 2PQ, twice the sum of the four squares
   (A·C)², (B·D)², (A·D)² and (B·C)², and 84 squares of differences or
   sums of two exterior coordinates. To construct the latter, define the
   alternating four-form ψ on the increasing indices 1247, 1256, 1346,
   1357, 2345, 2367 and 4567 with respective signs +, −, −, −, +, −, −
   and zero elsewhere. For each ordered pair of increasing index pairs
   (ij,kl) with ε=ψᵢⱼₖₗ nonzero, take the squares of
   (A∧C)ᵢⱼ + ε(B∧D)ₖₗ and (A∧D)ᵢⱼ − ε(B∧C)ₖₗ.
   Each of the seven four-sets offers six choices for its first pair.
   This gives 42 ordered pairings and two squares for each pairing.
   Each row and each column occurs twice.
   Expanding these squares and applying the two-vector Lagrange identity
   gives 4(PQ−ψ(A,B,C,D)) for the entire mixed contribution.
3. The scalar coordinates contribute
   2SX + 7S² + 7R(2X+2S+R) + 12|βu+δw|² + 12|δy+βv|².

The left matrix entry in row r and column j is the coordinate x indexed
by r XOR j, times the scalar sign of that coordinate times the jth basis
unit. The independent polynomial reconstruction forms the Gram entries by
column dot products and sums their squares. FLINT over the integer polynomial
ring gives zero residual for both the four-form identity and the nonnegative
decomposition. Degree four in 32 variables has 52,360 possible monomials.
The deficit has 969 nonzero coefficients. Reversing the 1247 sign produces
24 nonzero mismatches. [Exact checker](quartic_identity.py) · [Output](identity.json)

On the unit sphere, a zero deficit forces R=S=0, and the term 2PQ forces
P or Q to vanish. In the Q=0 branch, y=u and w=−v. The pair squares then
force |u|=|v| and u·v=0. Normalization gives |u|=|v|=1/2. In the P=0
branch the signs reverse. Conversely either family makes every term zero.
Thus the two components consist of (u,v,−v,u) and (u,v,v,−u), with
(2u,2v) an orthonormal pair in seven dimensions.

Biss, Dugger and Isaksen identify these two frame spaces with the unit
pathions whose left multiplication has the maximum nullity 16
(Corollary 14.7, p. 23). In the multiplication convention of `cd_core`,
the sedenion unit i₄=(0,1) sends an imaginary pair (u,v) to (v,−u)
by left multiplication. The two displayed components therefore have the
form (a,±i₄a) for a=(u,v). Biss, Christensen, Dugger and Isaksen give
the Gram eigenvalues 0, 1, 2 and 4 on this locus with multiplicities
16, 8, 4 and 4 (Theorem 8.2, p. 15). Their spectrum gives
tr(M²)=8+4·4+4·16=88 there. The deficit certificate proves that every
unit pathion outside this locus has strictly smaller tr(M²).
[Large annihilators in Cayley-Dickson algebras](https://arxiv.org/abs/math/0511691) ·
[Eigentheory of Cayley-Dickson algebras](https://arxiv.org/abs/0905.2987)

## Stationary search and tangent check

For an independent numerical search the 256 original dimension-32 random
sphere vectors from the [Gram spectrum study](../cd-left-gram-spectrum/README.md)
supply the initial conditions. Their initial mean tr(M²)/32 is 1.5665784841.
Four orthogonal imaginary octonion blocks, each of norm 1/2, give a second
start from each original sample. These are 256 paired inputs per family.

L-BFGS-B maximizes the quotient tr(M²)/|x|⁴ with its analytic gradient.
In the pinned environment, all 512 endpoints fall between
87.99999999999994 and 88.00000000000006
when recomputed using the scalar product specification. The largest unit
tangent gradient norm is 5.27 × 10⁻⁶ or less. Five starts (sphere indices
68, 71, 175 and mixed indices 119, 183) return SciPy status 2, an abnormal
line-search termination, and their endpoints satisfy those same residual
bounds. The remaining 507 return success. A central finite difference
checks the gradient to relative error 2.1 × 10⁻¹⁰.
The endpoint range, counts and indices describe this run. Library builds
can change L-BFGS-B termination on the eleven-dimensional set of maxima.

The exact witness (e₁−e₁₀+e₁₈+e₂₅)/2 gives tr(M²)=88. Its sphere Hessian
has eigenvalues −320, −256, −224, −192, −128, 0 with multiplicities
6, 6, 2, 4, 2, 11. The eleven explicitly differentiated two-frame
directions are independent and span the kernel. The unit basis in
dimension 32 gives 32, the sedenion witness in dimension 16 gives 24,
and the uniform vector with every product sign replaced by +1 gives 1024.
[Numerical and exact controls](quartic_maximum.py) · [Output](search.json)

## Distance from each endpoint to the two equality components

For sign s=±1, the orthogonal Procrustes problem for the 7-by-2 matrix
with columns u+sy and v−sw gives the nearest orthonormal two-frame.
If UΣVᵀ is its thin singular value decomposition, the columns of
UVᵀ/2 give the nearest half-frame (f,g). Expanding the squared distance
to (f,g,−sg,sf) leaves a constant minus twice the dot products of this
half-frame with the two columns. This gives the Euclidean distance to
each entire equality component, including all four real coordinates.

| Starting family | Near P=0 | Near Q=0 | Largest distance to the nearer component |
|---|---:|---:|---:|
| Sphere | 125 | 131 | 2.286 × 10⁻⁸ or less |
| Four imaginary orthogonal blocks | 114 | 142 | 1.597 × 10⁻⁸ or less |

The pinned replay records 256 endpoints in each family. All 512
objectives round to 88.000000, while both components receive endpoints.
A second replay on Python 3.14.10, NumPy 2.5.5 and SciPy 1.18.1 gives
ten status-2 exits and the same component counts. Its largest chord
distance is 2.662 × 10⁻⁸ or less.
The replay checks a chord distance below 10⁻⁶ and a lower objective
of 88−10⁻⁷. A measured objective above 88+10⁻⁷ triggers a rational
evaluation of the binary64 endpoint. Each coordinate becomes an
integer divided by the common power-of-two denominator. Homogeneity
cancels the denominator from the quotient. A true rational overshoot
reports the complete direction and fails the replay.

A planted high score for the witness with real component 2⁻⁶⁰ gives an
exact rational below 88. The untouched witness breaches the calibration
bound 87. Sign reversal of the second sedenion conjugates the two
integer witness Hessians, so both witnesses have the spectrum above.
Each of the seven independent four-form sign reversals gives 24
coefficient mismatches in each polynomial decomposition.
[Endpoint checker](quartic_endpoints.py) · [Endpoint summary](endpoints.json)

## Relation to the four-block proof

The [four-block record](../cd-alternativity-four-block/README.md) proves
the same maximum 88 by a different route: it reduces to the complement of
span(e₀, e₁₆), bounds the pair terms elementwise and bounds the four-block
term by a matrix norm. The certificate above is an independent second proof
of the inequality. It also gives the equality locus, which the matrix-norm
route leaves unstated: exactly the two eleven-dimensional frame families.
The four-block witness e₁+e₁₀+e₁₈−e₂₅ and the witness of this record both
lie on that locus after normalization, and the 168 equal-weight four-blades
that reach 88 in the [moment-maximum census](../cd-alternativity-moment-max/README.md)
give a finite check of the same statement.

## Replay

The pinned CI environment uses Python 3.14.7, NumPy 2.5.4, SciPy 1.18.1,
SymPy 1.14.0 and python-flint 0.9.0. From the repository root run

```sh
export GLIBC_TUNABLES=glibc.rtld.optional_static_tls=4096
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 MALLOC_ARENA_MAX=2
export GOROROBA_WORKERS=2
PYTHON=${PYTHON:-python3}
dir=docs/evidence/a5-quartic-maximum
"$PYTHON" "$dir/quartic_identity.py"
"$PYTHON" "$dir/quartic_maximum.py"
"$PYTHON" "$dir/quartic_endpoints.py" --check
```

The search and the coefficient identity each have a [prediction recorded
before their respective runs](PREDICTIONS.md). The upper bound uses the
coefficient identity and nonnegativity. Search endpoints provide a
separate numerical measurement.

The endpoint check replays the 512 starts and verifies the retained
summary's exact controls and numerical tolerances. Solver status counts
and component counts describe the numerical library build. Add `--rows`
to print both component distances, the tangent gradient norm, the
objective and the solver status for each start. The original identity
and search producers and their receipts are pinned at
`868b091ff15976c1e6fd84e5453000cac87ad589`.

### Endpoint regeneration receipt

Revision `5f73eec9a70d996b529cd28d07942a8ef05203aa` produces
`endpoints.json` with `quartic_endpoints.py` under the pinned replay
environment (Python 3.14.7, NumPy 2.5.4, SciPy 1.18.1, python-flint
0.9.0 and SymPy 1.14.0, Linux x86-64 on a Ryzen 5 5600X3D with
scipy-openblas 0.3.34.106.0).
The replay has at least four available CPUs. With `GOROROBA_WORKERS=4`,
`parallel.workers()` returns four. The seven sign mutations request
a pool threshold of one.
The 528 Gram pairs and 512 endpoints exceed the 64-item pool threshold.
OpenBLAS, MKL and OpenMP each use one thread per worker.

    cd docs/evidence/a5-quartic-maximum
    export GOROROBA_WORKERS=4 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1
    fresh=$(mktemp)
    "$PYTHON" -B -W error quartic_endpoints.py > "$fresh"
    cmp "$fresh" endpoints.json
    "$PYTHON" -B -W error quartic_endpoints.py --check

The fresh and retained SHA-256 digests both equal
`4e5dacbcd8a0a2c4018a3cf814835de4f1e4d07ecb12d2c8684820d797705884`.
The runner-image exemption in `ci/runner_image_records.json` still
applies. The gate compares exact controls and bounds endpoint errors.
Optimizer rounding can vary across environments.
