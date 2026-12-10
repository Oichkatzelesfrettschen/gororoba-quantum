# The sharp quartic Gram bound in dimension 32

For every real pathion x, let L be left multiplication by x in the basis of
`cd_core.cd_sign`, and put M=LᵀL. The degree-four inequality is

    tr(M²) ≤ 88 |x|⁴.

On the unit sphere, the maximum of tr(M²)/32 − 1 is therefore 7/4.
Equality occurs on two copies of the space of orthonormal two-frames
in seven dimensions. The integer polynomial certificate below establishes
the bound for every real input in dimension 32. The proposed extremum in
dimensions 64 and higher stays open.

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
   Each row and each column occurs twice among the 42 pairings.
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

## Stationary search and tangent check

For an independent numerical search the 256 original dimension-32 random
sphere vectors from the [Gram spectrum study](../cd-left-gram-spectrum/README.md)
supply the initial conditions. Their initial mean tr(M²)/32 is 1.5665784841.
Four orthogonal imaginary octonion blocks, each of norm 1/2, give a second
start from each original sample. These are 256 paired inputs per family.

L-BFGS-B maximizes the quotient tr(M²)/|x|⁴ with its analytic gradient.
All 512 endpoints fall between 87.99999999999994 and 88.00000000000006
when recomputed using the scalar product specification. The largest unit
tangent gradient norm is 5.27 × 10⁻⁶ or less. Five starts (sphere indices
68, 71, 175 and mixed indices 119, 183) return SciPy status 2, an abnormal
line-search termination, and their endpoints satisfy those same residual
bounds. The remaining 507 return success. A central finite difference
checks the gradient to relative error 2.1 × 10⁻¹⁰.

The exact witness (e₁−e₁₀+e₁₈+e₂₅)/2 gives tr(M²)=88. Its sphere Hessian
has eigenvalues −320, −256, −224, −192, −128, 0 with multiplicities
6, 6, 2, 4, 2, 11. The eleven explicitly differentiated two-frame
directions are independent and span the kernel. The unit basis in
dimension 32 gives 32, the sedenion witness in dimension 16 gives 24,
and the uniform vector with every product sign replaced by +1 gives 1024.
[Numerical and exact controls](quartic_maximum.py) · [Output](search.json)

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
```

The search and the coefficient identity each have a [prediction recorded
before their respective runs](PREDICTIONS.md). The upper bound uses the
coefficient identity and nonnegativity. Search endpoints provide a
separate numerical measurement.
