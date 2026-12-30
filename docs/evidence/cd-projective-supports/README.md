# Projective points on two through four coordinates

Run from the repository root with Python 3.11 or newer.

```sh
d=docs/evidence/cd-projective-supports
PYTHONPATH=gororoba_quantum python "$d/replay.py" > /tmp/cd-projective-replay.txt
diff -u "$d/result.txt" /tmp/cd-projective-replay.txt
```

Each [row](result.txt) gives dimension, exact support size, prime, number of
distinct sorted block lists, then (left nullity, projective point count).
The least support coefficient is one. All others are nonzero. Index zero is
the unit. No lower supports are counted twice. Row totals are binomial(n,w)
times (p-1)^(w-1). The 30 rows cover 14,244,688 points across separate fields.

## Proof of the reduction

Write L_a for left multiplication by basis unit a. By the [sign
convention](../../../gororoba_quantum/cd_core.py), column j has its
only entry at j XOR a, with value s(a,j) in {1,-1}. Multiply the
pencil on the left by the inverse of its first signed permutation L_i.
The first term becomes identity. Each remaining unit a sends j to k =
j XOR a XOR i with weight s(a,j)s(i,k). Thus each coset of the binary
span of the differences a XOR i is invariant. L_i is a signed
permutation, so it is invertible over every field, with inverse its
transpose. Multiplication by that inverse therefore preserves nullity.
Transposing a square block preserves nullity too. One or two distinct
nonzero differences are independent over the binary field. The blocks
therefore have size two or four. Nullities add, so sorting the blocks
and sharing identical block ranks across supports preserves the
census. [Replay](replay.py) uses transposed blocks and compares with
full matrices at all-one coefficients for every block list and prime.
At p=5 alone it also compares at all twos after the leading one, and
for triples at the mixed tail (2,3). Both paths share elimination and cd_core.

For pairs each cycle with weight product s contributes determinant
1-s t^2 after normalization. At a root its unit diagonal gives nullity
one. Over odd fields the two signs have disjoint root sets. Over the
reals only positive cycles contribute. This explains why counts change
when -1 becomes a square.

## Boundary

In dimension 16 over F_5, 1 + e_1 + e_10 has rank 14, which the
[control](control.py) checks by full matrix elimination. The 2016
exact support-three points with nullity two in this row preclude
extending divisibility by four to all odd fields. The pair and triple
census says nothing about higher supports or a limiting spectral law.
The reduction is a written argument, with no Lean or Rocq verification
claimed.

## Four coordinates

The [four-coordinate replay](four.py) uses NumPy. From the repository root:

```sh
d=docs/evidence/cd-projective-supports
export PYTHONPATH=gororoba_quantum
out=$(mktemp)
python -B -W error "$d/four.py" > "$out" && diff -u "$d/four.txt" "$out"
python -B -W error "$d/control.py"
```

For sorted distinct indices i,a,b,c the differences a XOR i and b XOR i
are independent. The third difference is their sum precisely when
i XOR a XOR b XOR c is zero. The translation span has size four then
and eight otherwise. Each triple determines a unique fourth index
in the dependent case and each resulting set is counted four times.
Thus there are binomial(n,3)/4 dependent supports. Each coset is a
block by the same normalization as above.

Within a block, conjugating by a diagonal sign matrix multiplies each
edge by the product of its endpoint signs. Set the root sign to one
and choose each child sign to make its edge from its parent positive.
Positions in a block are the local binary indices 0 through size-1.
The parent of an index k at least 1 clears its lowest set bit h, so
parent is less than k and the two differ by the independent generator
`1 << h`. The signs are therefore set once each in increasing k. The
matrix D of these signs is diagonal and equals its inverse. This
preserves rank and allows identical signed blocks to share an
elimination. Separately, conjugation by a binary character of the
translation span flips the coefficient of each shift by the character
on that shift. Every such character extends to the whole index group,
so one diagonal sign matrix acts on all blocks alike. The translation
span has as many characters as elements, which is the block size. The signs on
independent generators can be chosen freely. In the dependent case the
third sign is the product of the first two, so the third coefficient
must still range over all nonzero residues after restricting the first
two to 1 through (p-1)/2. All coefficients are nonzero and c differs
from -c in odd characteristic, so the characters act freely and each
orbit has exactly the block size. F_p^* is the disjoint union of 1
through (p-1)/2 and its negative, so the restricted coefficients meet
each orbit exactly once. The weighted counts use integers below 2^53
even in the intermediate floating-point histogram sums.

In [four.txt](four.txt), each header gives dimension, block size, unique
signed blocks after conjugation, distinct block multisets and support count.
Each following row gives dimension, block size, prime and (nullity,count)
pairs. Summing both sizes gives binomial(n,4) times (p-1)^3 per field.
There are 2,030,238,496 points across all rows, counted by orbit weights.

The two columns after the dimension count supports, and the others count singular projective points over the named field.

| Dimension | Four-block supports | Eight-block supports | Singular F3 | Singular F5 | Singular F7 | Singular F11 | Singular F13 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 16 | 140 | 1680 | 3444 | 59220 | 90412 | 264740 | 551460 |
| 32 | 1240 | 34720 | 127764 | 1533108 | 2434492 | 7333828 | 16163684 |
| 64 | 10416 | 624960 | 3153444 | 31562628 | 55000428 | 169811028 | 352083444 |

The [control](control.py) enumerates full 16D matrices without sign
reduction or block grouping: all 14,560 points over F3 and the 8,960
points on dependent supports over F5. It compares each stratum separately,
takes its signs from its own Cayley-Dickson doubling and uses its own
elimination. It imports neither cd_core nor the replays. The pair and
triple table has no such independent control. Neither have the orbit
weights in dimensions 32 and 64.
The four-coordinate replay compares full matrices on the first, middle and
last sorted block patterns of both sizes per dimension, with coefficients
(1,1,1,2) at p=3 and (1,1,2,3) at larger primes. Both sides use cd_core.
The full matrices take the scalar elimination of the pair replay, and
the blocks take their own batched one. The histograms are computed examples,
with no inference to larger supports.

## Open questions

Over F3 every exact support-three point is singular: x times its conjugate
is the norm 1+1+1 = 0, and the conjugate is nonzero. That argument gives
nullity at least one, and the computed F3 rows show at least four in
dimensions 16, 32 and 64. Dimension 4 has nullity two there
(`run(4, 3, (3,))`). At
dimension 16 and p in {19, 23, 31}, every nullity on supports of two and
three coordinates and on dependent supports of four is divisible by four,
and so even. The same holds at dimension 8 for p in {3, 7, 11, 19, 23, 31}
and in each retained row of dimensions 32 and 64 with p in {3, 7, 11} and
blocks of size at most four.
From the repository root:

```sh
d=docs/evidence/cd-projective-supports
PYTHONPATH="gororoba_quantum:$d" python -c '
from replay import run; from four import run as four
for n, primes in ((8, (3, 7, 11, 19, 23, 31)), (16, (19, 23, 31))):
    for line in run(n, 2, primes) + run(n, 3, primes) + four(n, True, primes): print(line)
'
```

The hypothesis is that block size at most four and p = 3 mod 4 force
nullity divisible by four in dimension 8 and above. One support with nonzero
coefficients and a left nullity that four does not divide falsifies it. A second hypothesis is that
left nullity over an odd prime field is even in dimension four and above,
although single blocks take odd nullities. One element with an odd left
nullity falsifies it.
