# The fourth Gram moment from binary index kernels

Let a be uniform on the real unit sphere in dimension d = 2ⁿ of the
Cayley-Dickson tower. Put L = Lₐ and M = LᵀL. The binary transfer gives
E tr(M⁴)/d = 142618933/12263680 at d = 128. The 91 crossing Wick
pairings contribute −41905249/36791040. The 14 noncrossing pairings
contribute 1835008/143715. Both predicted intervals hold.

| d | E tr(M⁴)/d | Crossing contribution |
|---:|---:|---:|
| 128 | 11.629375 | −1.139007 |
| 256 | 12.891350 | −0.473177 |
| 512 | 13.575113 | −0.102028 |
| 1024 | 13.931072 | +0.093809 |
| 2048 | 14.112688 | +0.194387 |
| 4096 | 14.204420 | +0.245353 |

The [record](record.json) gives exact integers and fractions for n = 0
through 32. A fourth moment alone does not determine the spectral law or
the fraction of eigenvalues above four.

## The exact fourth moment in every dimension

For d = 2ⁿ with n ≥ 1, the unnormalized Gaussian numerator is

    G(d) = (8/155)(277d⁵ − 4030d⁴ + 25730d³ − 70060d² + 113088d − 81280).

At d = 1 the polynomial gives −840. The direct Gaussian numerator is
105, a correction of +945. In every dimension the normalized fourth
moment is the Gaussian numerator divided by d²(d+2)(d+4)(d+6).

The kernel transitions below stay in the current subspace or move into
a proper subspace. Within each fixed dimension the transfer therefore
acts diagonally modulo lower dimensions. The exhaustive diagonal sets
for kernel dimensions 0 through 5 are {0,32}, {0,16}, {0,8}, {4},
{2}, and {1}. Multiplying all the linear factors at one dimension maps
that dimension and the lower ones into the lower dimensions. Multiplying
over all six dimensions annihilates each word transfer T. The common
polynomial is

    P(X) = X³(X−1)(X−2)(X−4)(X−8)(X−16)(X−32).

The checker also evaluates P(T) on the initial vector separately for
all 105 words and verifies every coordinate is zero. The Gaussian
numerator sequence therefore obeys P applied to the forward shift.
Starting at n = 3, it obeys the degree-six recurrence with roots 1,
2, 4, 8, 16, and 32. The displayed polynomial in d = 2ⁿ obeys the same
recurrence, and the checker verifies six consecutive equality cases at
n = 3 through 8. This proves equality for all n ≥ 3. The direct
checks at n = 1 and 2 extend the formula down to d = 2.

## Consequence for the mean empirical spectrum

The fourth moment tends to 2216/155, which exceeds the Marchenko–Pastur
fourth moment at ratio one by 46/155. Let μ denote the empirical
eigenvalue probability measure of M. Its expected fifth moment is
at most 945 uniformly in d. Each of the 9!! = 945 fifth-order Wick
pairings sums over d⁵ label assignments. Its matrix word is a product
of signed permutations and has absolute trace at most d. The sphere
normalization divides the result by d²(d+2)(d+4)(d+6)(d+8) ≥ d⁶.

Since the eigenvalues are nonnegative, the fourth-moment integral
over λ > R is at most 945/R for the mean measure. Uniform integrability
then forces fourth-moment convergence under weak convergence of these
mean measures to the compactly supported Marchenko–Pastur law. The
different exact fourth-moment limit excludes that weak convergence.
Convergence in probability of the empirical measures to that deterministic
law would force convergence of the mean measures on each bounded
continuous test function, so it too is excluded. The
[limiting law](../cd-gram-limit/README.md) exists, is unique and has
positive mass above four; the value of that mass remains open.

## Why the transfer sums every assignment

The Wick expansion of the Gaussian trace has 105 pairings of eight
positions. A pairing fixes the four operand labels but allows their values
to coincide. A fifth index gives the starting basis coordinate of the
trace. Reading a word from right to left replaces the current coordinate
c by i XOR c. Ordinary multiplication contributes the sign of (i,c).
Transposed multiplication contributes the sign of (i,i XOR c). Every
label occurs twice, so the final coordinate equals the starting coordinate.

These indices and their XOR sums are linear forms on five binary
variables. After n coordinate bits, an assignment gives a linear map
from the five-dimensional binary space to the n-bit strings. Its kernel
K records exactly which forms vanish. In particular, the old low-bit
operands a and b are nonzero and different precisely when a, b and a+b
all lie outside K. Write s for −1 in that case and +1 otherwise.
Swapping the operands multiplies their product sign by s. The
Cayley-Dickson basis anticommutation theorem establishes the distinct
nonzero case. Its formal source is `gororoba-math`,
`rocq/quantum/CdTowerBasisSign.v`, theorem `sigma_anticommute`, at commit
`f69cf7506504e9433ef9057f526e45831743c1a5`, sha256
`eca061c1bb96cfc4c11fe76c9098448a35be271aeece219196b8181f865b2d07`.

The [multiplication rule](../../../gororoba_quantum/cd_core.py) gives
the following factor for appending one high bit to each low operand.

| High bits of a,b | New sign divided by old sign |
|---|---|
| 00 | +1 |
| 01 | s |
| 10 | +1 when b = 0, otherwise −1 |
| 11 | −1 when b = 0, otherwise s |

A new row h specifies all five high bits and changes the kernel to
K ∩ h⊥. The product of the eight sign factors depends only on K and h.
The transfer starts at the whole five-dimensional space with weight one.
At every step it sends each weight down its 32 row choices with the
corresponding sign. Induction counts each five-index assignment once
with its exact trace sign. The sum of all state weights after n steps
therefore equals the Gaussian numerator of that word at d = 2ⁿ.
The sphere moment divides the total numerator by d²(d+2)(d+4)(d+6).

An innermost chord of a noncrossing perfect matching has adjacent
endpoints. Deleting the pair multiplies the word by an identity matrix,
since the alternating factors are LᵢᵀLᵢ or LᵢLᵢᵀ and Lᵢ permutes
basis vectors with signs. Deletion preserves alternation and
noncrossing. Each noncrossing word thus contributes d⁵, the trace d
for each of its d⁴ assignments. The normalized sum of these words is
14d³/((d+2)(d+4)(d+6)).

## Controls and replay

The [checker](wick_transfer.py), which the gate `core-cd-gram-wick-transfer`
replays, compares all 105 signed word totals at d = 4 with the
[original direct index enumerator](../../../scripts/cd_left_gram_spectrum.py).
All seven stored totals and both pairing classes agree through d = 64
with the [earlier record](../cd-left-gram-spectrum/record.json). The
doubling test agrees with direct multiplication in 5,460 cases.
Omitting the swap sign in the 01 branch changes 1,188 of them.

The 374 kernels include all subspaces of the five-dimensional binary
space. The record gives the diagonal transition sums grouped by kernel
dimension. Each proper kernel transition strictly decreases the dimension.

Run the pinned repository Python with two workers and one thread per
numerical library. The replay compares the generated JSON with the record.

```sh
export GLIBC_TUNABLES=glibc.rtld.optional_static_tls=4096
export GOROROBA_WORKERS=2 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
PYTHON=${PYTHON:-python3}
dir=docs/evidence/cd-gram-wick-transfer
export PYTHON dir
"$PYTHON" -B -W error ci/replay_check.py "$dir/record.json" -- \
  sh -c 'exec "$PYTHON" -B -W error "$dir/wick_transfer.py" > "$1"' sh '{out}'
```

The [predictions](PREDICTIONS.md) precede the first execution.

## The limiting fifth moment

The [exact record](fifth.json) gives 87970/1953. This lies below
5520797/120125 by 6926461/7567875. The fifth moment therefore does
not force mass beyond four by this test.

For a law on [0,4], the Gram matrix of 1, x, x² against (4−x) times
the law is positive semidefinite. With moments 1, 1, 2, 5, t, u
starting at order zero, its rows are (3,2,3), (2,3,20−t) and
(3,20−t,4t−u). The leading block has determinant 5. Its Schur
complement gives u ≤ 4t − (27 − 12(20−t) + 3(20−t)²)/5.
Substituting t = 2216/155 gives the cap.

For each of the 945 pairings, divide the signed sum by d⁶.
The five labels and trace index then have independent uniform bits.
The remaining sphere factor d⁴/((d+2)(d+4)(d+6)(d+8)) tends to one.
Even cyclic shifts preserve the alternating trace. Transposition
reverses the word and toggles every transpose, restoring the same
alternation. Relabeling summed indices preserves the sum.

Each new bit row h cuts the kernel K to J = K ∩ h⊥. Let w(K,J)
sum the doubling signs over the rows giving that child. The sign
rules above apply to six variables because they use only membership
of a, b and a XOR b in K. Write F_n(K) for the expected product of
the next n signs. F_0 = 1 and F_(n+1)(K) = Σ_J w(K,J) F_n(J)/64.
At the zero subspace the diagonal sum is 64 or 0, checked for every
representative. Its limit is therefore 1 or 0 respectively.
For nonzero K at most 32 rows preserve K. Induct on dimension.
The proper-child terms converge by induction and the self coefficient
has absolute value at most 1/2. Iterating the scalar recurrence gives
a convergent geometric convolution, hence

    F(K) = Σ_(J proper) w(K,J) F(J) / (64 − w(K,K)).

At orders one through three the same recurrence uses 4, 8 and 16 rows
and sums 1, 3 and 15 pairings. It gives 1, 2 and 5, independently of
the fitted finite-dimensional third moment polynomial.
For order six each of 11!! = 10395 Wick words has absolute normalized
contribution at most one by the signed-permutation trace bound above.
The fifth moment tail above R is therefore at most 10395/R. Any weak
limit of the mean measures inherits all five moments.

The initial kernel contains every form. Summing its limits counts
each pairing once. The same calculation with 32 rows and 105 pairings
recovers 2216/155. The fifth comparison was exploratory. A second
sum without symmetry reduction gave the same fraction and zero
disagreements across the 945 words. Replay from the repository root
with the pinned replay interpreter.

    cd docs/evidence/cd-gram-wick-transfer
    "$PYTHON" -B -W error fifth_moment.py --self-test
    "$PYTHON" -B -W error fifth_moment.py --check fifth.json
