# Projective points on two and three coordinates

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

Write L_a for left multiplication by basis unit a. By the
[sign convention](../../../gororoba_quantum/cd_core.py), column j has its
only entry at j XOR a, with value s(a,j) in {1,-1}. Multiply the pencil
on the left by the inverse of its first signed permutation L_i.
The first term becomes identity. Each remaining unit a sends j to
k = j XOR a XOR i with weight s(a,j)s(i,k). Thus each coset of the
binary span of the differences a XOR i is invariant. One or two distinct
nonzero differences are independent over the binary field. The blocks
therefore have size two or four. Nullities add, so sorting the blocks
and sharing identical block ranks across supports preserves the census.
[Replay](replay.py) uses transposed blocks and compares with full matrices
at all-one coefficients for every block list and prime, also at all twos
after the leading one for p=5. Both paths share elimination and cd_core.

For pairs each cycle with weight product s contributes determinant
1-s t^2 after normalization. At a root its unit diagonal gives nullity
one. Over odd fields the two signs have disjoint root sets. Over the
reals only positive cycles contribute. This explains why counts change
when -1 becomes a square.

## Boundary

In dimension 16 over F_5, 1 + e_1 + e_10 has rank 14. Direct full matrix
elimination with SymPy over GF(5) also gave 14. The 2016 exact support-three
points with nullity two in this row preclude extending divisibility by four
to all odd fields. The census says nothing about higher supports or a
limiting spectral law. The reduction is a written argument, with no Lean
or Rocq verification claimed.
