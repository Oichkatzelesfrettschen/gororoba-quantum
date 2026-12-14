# Conditional arithmetic and composition

The expression `1 + 1 = 3` has a valid typed interpretation in a nontrivial
three-state counting semiring. A different operation can also combine two
ordinary unit inputs into three. Both constructions keep ordinary integer
addition unchanged.

## The cancellation boundary

In a unital semiring with additive cancellation, `1+1=3` implies
`(1+1)+0=(1+1)+1`, hence `0=1`. Multiplication then gives `x=x*1=x*0=0`
for every element. A nontrivial cancellative semiring, and therefore any
nontrivial ring, rejects the equation. Associativity of multiplication is
not needed for this argument. Zero divisors and nonassociative multiplication
in a real Cayley-Dickson algebra do not change its additive arithmetic.

## A literal three-state semiring

Let the carrier be `{zero, one, many}`, where `many` means at least two.
Represent these states by `0, 1, 2` and set

```text
q(n) = min(n, 2)
a +_S b = min(a+b, 2)
a *_S b = min(a*b, 2)
```

| +_S | zero | one | many |
|---|---|---|---|
| zero | zero | one | many |
| one | one | many | many |
| many | many | many | many |

| *_S | zero | one | many |
|---|---|---|---|
| zero | zero | zero | zero |
| one | zero | one | many |
| many | zero | many | many |

The tables satisfy the commutative semiring laws. The map q preserves both
operations: `q(m+n)=q(m)+_S q(n)` and `q(m*n)=q(m)*_S q(n)`. Its exact
information loss is

```text
q(m)=q(n) iff m=n or (m>=2 and n>=2).
```

Canonical semiring numerals therefore give `1+_S 1=q(2)=q(3)=3_S`.
The three states remain distinct. Cancellation fails: `many+_S zero`
and `many+_S one` agree although zero and one differ.

This is a quotient of natural counting, not reduction modulo three. It
cannot distinguish two from three, and it supports no subtraction that
would recover that distinction.

The runtime table checker tests every semiring law on all 27 triples.
One calibration replaces the table with another lawful semiring whose
addition is maximum. Its canonical positive numerals all equal one. That
model demonstrates why semiring laws alone do not certify the intended q:
the carrier representatives and the natural-number map must agree too.

## Composition with an explicit interaction

Keep ordinary numbers and define a separate operation

```text
x diamond_k y = x+y+k*x*y.
```

For unit inputs over the reals, `1 diamond_k 1=3` if and only if `k=1`.
At that coupling, `1+(x diamond y)=(1+x)*(1+y)`.

For two independently selectable families with a and b nonempty options,
the combined nonempty choices are the a first-family options, the b
second-family options and the a*b paired options. Two singleton families
therefore yield first only, second only and both. The count is `1+1+1=3`.
The short composition notation leaves this interaction term inside its
definition.

The operation is associative when its underlying multiplication is
associative, and commutative when that multiplication is commutative.
Ordinary multiplication does not distribute over it on the naturals:
`2*(1 diamond 1)=6`, while `(2*1) diamond (2*1)=8`. This pair of
operations is not a replacement semiring.

## Cayley-Dickson connection

For any bilinear algebra over the reals, direct expansion gives

```text
(x diamond_k y) diamond_k z - x diamond_k (y diamond_k z)
  = k^2 * ((x*y)*z - x*(y*z))

x diamond_k y - y diamond_k x = k*(x*y-y*x).
```

The deformed operation preserves the full associator at k=1. A nonzero
coupling therefore preserves every nonzero associator over the reals.
The computation checks the associator identity, using the signed XOR
convention of [cd_core.py](../../../gororoba_quantum/cd_core.py). A sparse
integer product is first compared with that module's exact product on
every ordered basis pair. The composition is then evaluated on all basis
triples and compared with the canonical associator signs.

Measured with CPython 3.14.7, integer coefficients, coupling one:

| Dimension | Ordered basis pairs bound | Ordered triples | Zero associators | Positive | Negative |
|---:|---:|---:|---:|---:|---:|
| 4 | 16 | 64 | 64 | 0 | 0 |
| 8 | 64 | 512 | 344 | 84 | 84 |
| 16 | 256 | 4,096 | 2,248 | 924 | 924 |
| 32 | 1,024 | 32,768 | 16,808 | 7,980 | 7,980 |

The census contains 1,360 bound basis products and 37,440 ordered triples.
Every comparison agrees. In dimensions 8, 16 and 32 the first nonzero
ordered triple is `(e1,e2,e4)`, whose associator is `2*e7`.
The tests also check coupling zero and negative coupling, reject a
single sign flip and erased product signs, and reject omission of the
interaction term. The commutator identity above is a written algebraic
deduction; this census enumerates associators.

## A squared norm of three

Take the exact rational vectors `u=(1,0,0,0)` and
`v=(1/2,1/2,1/2,1/2)`. Both squared norms are one. Their inner product is
one half, so

```text
||u+v||^2 = ||u||^2 + ||v||^2 + 2<u,v> = 1+1+1 = 3.
```

The result measures an unnormalized squared norm. After normalization,
the four coordinate probabilities are `3/4, 1/12, 1/12, 1/12`, summing
exactly to one. The cross term follows from the inner product; it does
not identify a Cayley-Dickson-specific effect or energy production.

The observation control uses exact inputs `7/5, 7/5` and
`R(x)=floor(x+1/2)`. Each display is one, the combined display is three,
and the sum of the two displays is two. This is failure of additivity
of the observation function, not failure of ordinary arithmetic.

## Computation and precision

[conditional_arithmetic.py](../../../gororoba_quantum/conditional_arithmetic.py)
produces the exact witnesses and basis census.
[The tests](../../../tests/test_conditional_arithmetic.py) carry their
negative controls. Neither command accesses a provider or uses randomness.

The four-file focused suite listed in [tensor arithmetic](tensor-arithmetic.md#verification-boundary-and-dependency-order)
passes 46 tests on CPython 3.14.7: 13 conditional-arithmetic cases, 10 additional
Gram-boundary cases and 23 existing tensor-arithmetic and recovery cases.

```sh
GLIBC_TUNABLES=glibc.rtld.optional_static_tls=4096 GOROROBA_WORKERS=2 \
  "$PYTHON" -B -W error gororoba_quantum/conditional_arithmetic.py \
  --dimensions 4 8 16 32
"$PYTHON" -B -W error -m pytest -q tests/test_conditional_arithmetic.py
```

The [tensor arithmetic](tensor-arithmetic.md) inverse addresses a different
question: how much signed Gram data finite precision retains. Saturating
two and three together would discard information needed by that inverse.
The inverse's coordinate convention and additional trace bit remain
explicit; none of these composition examples changes them.

## Formal counterpart

The [Lean module in gororoba-math](https://github.com/Oichkatzelesfrettschen/gororoba-math/blob/9652eeed4850a5ebc3f3a6f7451274f2ea977b85/lean/GororobaMath/Algebra/ConditionalArithmetic.lean)
proves the cancellation obstruction, the complete saturated-count semiring,
its exact quotient relation, and the composition's commutator and associator
identities at coupling one. It also checks the exact rational norm witness.
The generic real-coupling formula above follows by expansion; the Lean
composition uses coupling one.

The [cross-repository comparison](https://github.com/Oichkatzelesfrettschen/gororoba-math/blob/9652eeed4850a5ebc3f3a6f7451274f2ea977b85/ci/compare_conditional_arithmetic.py)
checks 126 Python outputs against those Lean definitions. Four altered
references are rejected, with a false comparison from each separately
refuted in the kernel. Finite conformance tests do not establish an
all-input refinement theorem for the Python implementation.

The [validation record](../../archive/reviews/conditional-arithmetic/record.md)
retains the exact census, reviewed commits, commands and remaining scope.
