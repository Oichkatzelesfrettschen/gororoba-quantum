# The real span of zero tensors under Cayley–Dickson doubling

Let d = 2^n, h = d/2, n ≥ 4. Work over R with the doubling
(a,b)(c,f) = (ac − f* b, fa + b c*) of
[cd_core](../../../gororoba_quantum/cd_core.py). Put W = ⟨1,e_h⟩⊥.
Let Z be the linear span of x ⊗ y with xy = 0. The dimension is

    dim Z = (d−2)² − d − 2 [n = 4].

The [scalar mutation record](../a5-scalar-mutation/README.md) obtains
868 at level five by sampling. The argument below gives the entire
tower from level four, including two extra equations at level four.
It concerns the real linear span. It does not identify the ideal of
the zero-product variety or classify maps with the same zero set.

## Upper bounds

A nontrivial real zero pair has both factors in W. Here is a direct
check. Conjugation reverses products, and L_xᵀ = L_(x*) and R_xᵀ = R_(x*)
by induction. For a lower pure basis unit i, L_(i,0) has diagonal
blocks L_i and R_i. For any lower basis unit j, L_(0,j) sends
(c,f) to (−f* j,j c*), so its square sends (c,f) to
(−(c j*)j,−j(j* f)). The lower induction gives −I in each case,
starting with complex multiplication. Conjugation exchanges left
and right up to conjugating the multiplier. These signed permutations
therefore have transpose equal to their negative. Thus xy = 0 implies Re x = Re y = 0
by pairing with y and x. For pure a,b, left multiplication by (a,b)
anticommutes with L_(0,1), as substitution of (c,f) gives opposite
pairs under the two compositions. Squaring the skew operator for
(a,b) + s(0,1) therefore adds s² I to its Gram operator. A kernel
forces s = 0. Conjugating xy = 0 gives the same conclusion for y.

Write U for the indices other than 0,h. In W ⊗ W, put the column (i,j)
in block t = i XOR j. Its product has the single coordinate t with sign
s(i,j) = cd_sign(d,i,j). Each block contributes one independent equation

    Σ_i s(i,i XOR t) X[i,i XOR t] = 0.

Each block contains d−4 columns except 0,h, which contain d−2.
At d = 16 take a quaternion subalgebra H of the octonions containing
a,b (two imaginary octonions lie in one, by alternativity, extending a
dependent pair by an orthogonal imaginary unit, or choosing any
quaternion copy if both vanish). Multiplication by H on either side preserves H⊥ by
adjointness. Projecting xy onto H ⊕ H gives the product of x with the
projected y in the division octonions. Thus c,f lie in H⊥. In blocks
0 and h this forces the lower and upper sums to vanish separately:
⟨a,c⟩ = ⟨b,f⟩ = ⟨a,f⟩ = ⟨b,c⟩ = 0. In block 0 both signs are −1.
In block h the sign is −1 below h and +1 above h. Each split
therefore adds one equation.

## Projection and ordinary blocks

The maps e_i ↦ χ(i)e_i for sign characters of the XOR group are algebra
automorphisms. Average their tensor squares weighted by χ(t) over all d
characters. Orthogonality projects onto block t, so each projection
of a zero tensor belongs to Z. Also, for pure halves, xy = 0 reads
ac + fb = fa − bc = 0. Conjugate these equations to see that
x J(y) = 0 for J(c,f) = (−f,c). Thus I ⊗ J interchanges the blocks t
and t XOR h bijectively. It suffices to generate t < h.

Fix 0 < t < h. The vertices are two copies of 1,…,h−1 excluding t.
Use indices i,j in that list with k = i XOR t, l = j XOR t and
j outside {i,k}. Write A,B,C,D for the lower-algebra signs at
(i,k), (j,l), (j,k), (i,l). Join vertices if a projected zero tensor
gives their two-coordinate difference after scaling columns by their
product signs.

- In the lower copy, (e_i + e_j)(e_k + ε e_l) has coefficients
  A + ε B and C + ε D. A sign ε cancels both exactly when ABCD = 1.
  In the upper copy the product reverses order on these distinct pure
  units, giving the same condition.
- Between copies, (e_i,e_j)(e_k,ε e_l) has coefficients A − ε B
  and −ε D − C. The condition is ABCD = −1. Interchanging i,j
  gives the other edge between copies.

Every two basis units in the lower algebra lie in a coordinate
octonion copy. Indeed, drop its highest bit on both indices, take a
coordinate quaternion copy containing those two reduced units and
double it. Two distinct pure basis units generate the quaternion
table by skewness and anticommutation. For instance, ij = k implies
⟨jk,i⟩ = −⟨k,ji⟩ = 1 and likewise for the other cyclic product. Extend a smaller set by extra
basis units as needed. The algebra before doubling has dimension ≥ 4.

Choose such an octonion copy containing t. Its six remaining pure
vertices form three pairs under XOR with t. For vertices in different
pairs the division property forbids ABCD = 1. Between the copies all
three groups therefore join across opposite sheets. The triangle
through the three groups switches sheets in three steps, and vertices
in the same group have common neighbors. Every outside vertex joins
this connected graph by one of the two sign cases. A spanning tree
therefore supplies d−5 independent differences in each ordinary block.

## The two exceptional blocks

For distinct lower pure indices i,k take a coordinate octonion copy
containing them. Set t = i XOR k and choose another pair j,l under
XOR with t in this copy. The mixed edges above give orthogonal,
equal-norm zero pairs x,y. Purity implies yx = 0, so
(x+y)(x−y) = 0. Its diagonal projection is

    E_i − E_k + E_(h+j) − E_(h+l),   E_i = e_i ⊗ e_i.

Exchanging j,l reverses only the upper difference. The half sum
isolates E_i − E_k. Exchanging the roles of the two copies isolates
the corresponding upper differences. Together these give d−4
dimensions, one zero sum in each half.

For h ≥ 16 the lower algebra contains a sedenion copy. Take a pure
zero pair u,v there of equal nonzero norm, for example a mixed edge
in its octonion doubling. Then (u,v)(u,−v) = (u²−v²,−2vu) = 0.
The diagonal projection has half sums ‖u‖² and −‖v‖². This adds
exactly one dimension. Applying I ⊗ J supplies the same rank in block h.
The total is (d−2)(d−5) + 2(d−3−[n=4]), as claimed.

## Finite checks

[Predictions](predictions.md) precede the rotated-pair test.
[The producer](../../../scripts/cd_zero_tensors.py) constructs integer
pairs, checks their products and projected equations, and computes
the [ranks](ranks.json) modulo 32009. A nonzero minor gives a lower
bound over Q and R. The real upper bound comes from the argument above.

| d | Ordinary total | Each exceptional block | Total |
|---|---:|---:|---:|
| 16 | 154 | 12 | 178 |
| 32 | 810 | 29 | 868 |
| 64 | 3658 | 61 | 3780 |

The first run fails the prediction. Its generator exchanged the order of two terms within one
support instead of exchanging the halves. It gives 174, 856 and 3752. The table records the corrected replay.
[The tests](../../../tests/scripts/test_cd_zero_tensors.py) check a
dense character average, the separate half sums on the signed corpus,
a missing bridge, an altered rank, a flipped sign and the octonion
control. The finite checks share the basis convention with the proof.

```sh
"$PYTHON" -B -W error scripts/cd_zero_tensors.py --check docs/evidence/cd-zero-tensors/ranks.json
"$PYTHON" -B -W error -O scripts/cd_zero_tensors.py --self-test
```
