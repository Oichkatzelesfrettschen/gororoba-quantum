# Signed XOR tensors and arithmetic error

[The multiplication convention](../../../gororoba_quantum/cd_core.py) fixes a signed permutation
in each row and column. [The Gram computation](../../../scripts/a5_twist_moments.py) uses those
signs twice. [The arithmetic module](../../../gororoba_quantum/tensor_arithmetic.py) exposes the
resulting coefficients and two restrictions. [Behavioral tests](../../../tests/test_tensor_arithmetic.py)
compare them with the original rows. The [A5 record](../../evidence/a5-twist-moments/README.md)
retains the finite computations, including the deleted-unit mutant. The proofs below stand separately.

## One phase controls two computations

Write + for XOR on labels, D = 2^n, and s for cd_sign. Multiplication sends (i,j) to i+j with
coefficient s(i,j). The two parenthesizations of (i,j,k) give signs L and R at the same output.
Their difference a = L-R lies in {-2,0,2}. Their product is the box-kite phase. In particular

    (a/2) mod 2 = (1-LR)/2,      a = L(1-LR).

Divide in the integers. Raw parity always vanishes, since reduction gives the associative XOR
group algebra. Modulo four detects support, and modulo eight distinguishes 6 from 2. Erasing
signs and reversing orientation at (1,2,4) test the two losses separately. A linear combination
can exceed the three-value range. A sign twist here is a cochain. A multiplicative 2-cocycle
would force LR = 1 everywhere.

Use ordinary symmetric entries on nonzero labels. For each pure c,d the row reads

    Phi(H)[c,d] = sum over w outside {0,c,d} of s(c,w)s(d,w) H[d+w,c+w].

The XOR t = c+d is constant across the row. For c distinct from d, translation by t exchanges
c,d and exchanges 0,t. The sole surviving singleton w=t gives a unit coefficient at H[c,d].
All other orbits have two terms on one unordered coordinate. This proves off-diagonal identity
modulo two for arbitrary signs.

The actual signs decide more. For w outside {0,c,d,t} put w' = w+t and write A,B for s(c,w),
s(d,w) and C,E for s(c,w'),s(d,w'). Left multiplication by each pure unit squares to -I.
Thus s(d,c+w) = -E and s(c,d+w) = -C. Anticommutation gives the association signs of (c,w,d)
as L = AE and R = BC. Consequently

    AB + CE = AB(1+LR).

A nonzero associator cancels the paired entry. An associating triple doubles it. The singleton
coefficient is -1 by the same unit laws. These stronger statements use the Cayley-Dickson signs.

Let N count nonassociating ordered triples. Triples involving zero, repeated labels or a line
k=i+j associate by the unit, left and right square laws and anticommutation (the two distinct
pure generators and their product form a quaternion table). There are
T = (D-1)(D-2)(D-4) eligible ordered triples. Each paired matrix position has four
representatives, from exchanging c,d and exchanging w,w'. Hence (T-N)/4 entries have magnitude
two. At D=32 the census N=15960 predicts 2520 such entries. The squared Frobenius norm in this
coordinate basis is 930 diagonal-block ones plus 465 singletons plus 4 times 2520, or 11475.
This invariant can reject a rank-preserving change.

## Recovery and its exceptional direction

For c=d the signs square away. The diagonal block J-I sends each entry to the trace minus that
entry. Its eigenvalues are D-2 once and -1 with multiplicity D-2. Thus Phi(I)=(D-2)I and
tr(Phi(H))=(D-2)tr(H). Each nonzero t block has D/2-1 coordinates and odd determinant by
pairing. For D at least four the full determinant is (D-2) times an odd integer. Exactly one
factor of two divides it. In M=D(D-1)/2 coordinates the rational rank is M. The binary map

    H -> H + tr(H) I

projects onto trace zero since tr(I)=1 in characteristic two. The kernel is the identity line.
Equivalently a rational kernel element clears to integral entries. Trace zero forces all entries
even. Halving preserves the equations, so infinite descent forces zero. D=2 gives a zero map.
Doubling mixed entries for expanded monomials reduces binary rank to D-2 (30 versus 495 at D=32).
At D=8 the determinant is -6 and rank modulo three is 27. Real conditioning remains a separate question.

There is a constructive refinement. Given an integral candidate output K, recover the diagonal
by H_cc = tr(K)/(D-2) - K_cc. Over the 2-adic integers this succeeds exactly when tr(K) is even.
Each other block B is I modulo two. From Bx=y modulo 2^r correct x by adding 2^r times
((y-Bx)/2^r mod 2). The residual then vanishes modulo 2^(r+1). The aggregate output trace
needs one extra binary digit; each individual matrix entry needs zero extra digits.
Odd denominators can still obstruct integral recovery over Z.

For the twist in the A5 record, A_u sends pure v to the pure part of uv. Multiplication by
the scalar unit contributes ||u||^2 and the scalar row on pure inputs contributes another
||u||^2. The remaining block QA_u contributes tr(Q^2 A_u A_u^T) for symmetric real Q.
Hence the Gram matrix is 2I+Phi(Q^2). Invertibility over the reals gives
Q^2=(c-2)I/(D-2) for Gram matrix cI. Definite Q has a common eigenvalue sign and is scalar.
An indefinite diagonal reflection has the same square as I. The calculation uses basis
multiplication alone and requires neither norm composition nor a physical observable.

## Two-error restrictions of the signed product

[Arithmetic tensor geometry](https://github.com/openai/math/blob/0a7d702ba75db81ba09de7600adeefcd637588c1/preprints/Arithmetic-tensor-geometry-December-11-2026/paper.pdf)
(PDF SHA-256 532b755b3da3966c6bcca40d8fc0ecbace19c87170c0ee0eb41456185f763a68)
charges a shared label of size r its log2 size times half the convex hull perimeter, Delta.
A wire costs its length times log2 r. Restrictions act linearly at each location after grouping
coincident legs. Theorem 1.1 concerns shared targets. Shared support alone does not put a signed
product in that class. For unsigned XOR, applying Walsh characters on all legs factors each
coefficient into two character sums, D^2 on the shared diagonal and zero elsewhere. Scaling
two maps by 1/D gives an integral output. The inverse fails in characteristic two.

Write the signed tensor as M=Z+G+L in the fixed basis. Z has entries in 2^(-b) Z, G in 2^q Z
(b>=0, q>=1 integers), and ||L||_F <= epsilon D since M has D^2 unit entries. The following
maps only select and negate coordinates. They preserve both arithmetic budgets.

1. Freeze the first index at a. Keep second index j and output a+j with sign s(a,j).
   This gives I_D. The D slices partition all entries, so some slice has squared error at
   most epsilon^2 D. Freeze either other leg by solving the same XOR equation. Choose a
   slice for the total error and apply it to all summands together.
2. For a genuinely three-party diagonal put m=2^floor(n/2). Independently translate the inputs
   by a,b. Select a+i, b+(mj) and a+b+k+(mk) at the three legs for i,j,k below m
   (multiplication by m shifts bits). Correct the last sign with s(a+k,b+(mk)).
   Disjoint bit ranges force i=j=k. A fixed ambient entry (x,y,z) is selected m times among
   D^2 translations if x+y+z < m^2 and zero times otherwise. Indeed each k fixes i,j by
   splitting the syndrome into low and high bits, then x,y fix a,b. The mean squared error
   divided by m is at most epsilon^2. Equal shifts alone can miss this bound.
   A constant residual of entry size u gives relative errors |u| sqrt(D) before selection
   and |u| m afterwards. Thus m <= sqrt(D) is necessary for uniform preservation by signed
   coordinate selection. Concatenating labels across copies before splitting saves rounding.

For any single-leg flattening freeze a different leg. The restricted rank cannot increase.
Theorem 2.1 therefore bounds each rank of Z below by D times

    f = (1-epsilon^2) [q-log2(1+epsilon/sqrt(1-epsilon^2))] / (q+b)

for epsilon below one. A nonpositive factor gives only the trivial bound. The selected
identity minus its error has rank s >= (1-epsilon^2)D by testing an orthonormal kernel basis.
A nonzero s-minor uses at most R approximation rows in its multilinear expansion for rank R.
It has magnitude at least 2^(q(s-R)-bR) by divisibility. Its Frobenius norm is at most
sqrt(s)+epsilon sqrt(D), giving determinant at most (1+epsilon sqrt(D/s))^s by AM-GM.
Compare logs, using the trivial bound when the numerator is negative.

For **one** wire product on exactly three distinct sites write l_ij for distances and
p_i=(l_ij+l_ik-l_jk)/2. These weights are nonnegative, p_i+p_j=l_ij, and sum to Delta.
Each cut capacity is the sum of incident log sizes. Weight the three cut inequalities by p_i.
The cost is at least Delta log2(D f) when f>0. On N copies substitute D^N for D.
The same bound allows intermediate sites. Center an open disk of radius p_i at each terminal.
The interiors are disjoint since the radii sum pairwise to the distances. Every concentric
cut at radius between 0 and p_i isolates terminal i. Integrate crossing capacities over
these radii and sum over i. A straight wire pays for at least the radial difference of its
endpoints clipped at p_i inside each disk, since distance varies at speed at most one.
Disjoint interiors charge each piece of wire at most once. This also covers a zero radius.
For a **sum** different summands can witness different cuts. Freezing the opposite leg
of the longest edge instead gives one supplied product of cost at least
diameter times log2(D^N f / number of summands) for f>0. Indeed after freezing, the
approximation is a matrix. Rank subadditivity picks one summand with at least that share of
the required rank. Every cut separating the two endpoints bounds this same matrix rank from
above by the product of crossing wire sizes. Project all sites, including any intermediate
ones, onto the endpoint line. Integrate the cut log capacities over thresholds between the
endpoints. Each wire contributes at most its length times its log size. This argument uses
only the elementary rank theorem. For b/q and epsilon tending to zero and subexponentially
many summands, the resulting leading rate is diameter times log2 D. The three-party
restriction gives a different target and its cost alone is weaker.

## Verification boundary and dependency order

- Theorem 1.1 takes alpha=log2(1+3 epsilon), beta=b/(b+q), alpha+beta<1. It bounds
  (1-alpha-beta) times the spectral cost gap by (alpha+beta) times diameter times
  log2 of the full entry count, plus Delta log2 3. Eight-by-eight Z_ij=16^(i-j)
  has rank one. Cancel its lower triangle by multiples of 16 and its upper triangle
  by a small residual. The output requires b=28 at q=4. Keep map heights separate.
- [Constructive recovery](../../../gororoba_quantum/gram_recovery.py) accepts the complete
  upper triangle of K=Phi(H) with coordinates="symmetric-entry". For k requested bits,
  provide k bits per entry and trace_residue = tr(K) modulo 2^(k+1). The extra bit is necessary
  only on the aggregate trace. At D=8, H=16I maps to 96I, indistinguishable from
  zero modulo 32. Halve the even trace before inverting the odd part of D-2.
  For each mixed block B, add bit j of y-Bx to x at position j. Since B reduces
  to identity, the new residual vanishes modulo 2^(j+1). Check it at every step.
  A doubled operator fails the parity check. Doubled values alone can describe
  valid input, so callers must declare the convention and precision honestly.
- [Recovery tests](../../../tests/test_gram_recovery.py) compare every symmetric
  unit and one dense signed input per dimension at D=4,8,16 with the unpaired
  rows modulo 32. A dense D=32 input also checks the A5 case. All seven sedenion kites have the same class counts.
  Each has 480 zeros, 420 positive and 420 negative coefficients. Aggregate
  counts survive global sign reversal. The test checks each ordered triple
  against both parenthesizations using independent recursive doubling.
- The independent proof target combines the minor expansion over integers after clearing 2^b with the
  orthonormal kernel and AM-GM arguments. Check zero error, R>s, a negative numerator
  and the rank-one construction. Keep simultaneous cut claims scoped to one product.
- For a subgroup code C, rows with the same neighbors form all-ones rectangles on
  disjoint columns. The row stabilizer has size |C|/|projection to columns|, giving
  rank |row projection| times |column projection| divided by |C| over every field.
  Check (a,b,a,a+b) over binary labels at prefix cuts (2,4,2). The line value 4
  uses Appendix A's Gaussian cut formula. Arbitrary direct sums need the spectral law.
- Audit the paper's modular flat induction separately. The TeX theorem labelled
  modular:thm:flat assumes a first missing dimension for contradiction, uses the
  available flat for modular comparison, then cube exclusion and permutation routing.
  Verify the imported ordinary spectrum, each dimension transition and the declaration
  and axiom inventory before accepting the full result. Section 16 additionally needs
  trace multipliers, heights and uniform polynomial bounds. Appendix B's matroid
  limit needs an independent finite-size estimate. Neither supplies a matrix exponent.
- Theorem 8.3 uses squared absolute normalized overlap F>0 and charges Delta log2(1/F).
  A successful local branch has separate success probability and circuit cost.
  A Cataldo source would still require a prepared state, renormalized stress including
  the apparatus, a coupled solution, conservation and stability. Auxiliary lengths
  measure neither energy nor spacetime curvature.

[Additional recovery controls](../../../tests/test_gram_recovery_boundaries.py) exercise
the inverse already introduced by [PR 1294](https://github.com/Oichkatzelesfrettschen/gororoba-quantum/pull/1294). They compare
154 individual symmetric entries with a direct exact left-action contraction, cover
1, 2, 8 and 17 bits at dimensions 4, 8, 16 and 32, and retain the 336 signed
zero-product rows as a separate oriented slice. They show that the extra trace bit
changes the recovered diagonal while leaving mixed entries fixed. An even trace can
still require an odd denominator in the rational inverse; finite modular recovery
does not assert integer solvability, positivity or a unique rational input. A canonical
input representative modulo 2^k need only reproduce the output at that precision;
its residual can remain nonzero modulo 2^(k+1).

[Conditional arithmetic and composition](conditional-arithmetic.md) states the explicit
conditions under which unit inputs yield three. Its count quotient, interaction term
and squared-norm observable leave the ordinary signed Gram coordinates unchanged.

Run the bounded checks with PYTHON set to the project interpreter.

```sh
"$PYTHON" -B -W error -m pytest -q tests/test_tensor_arithmetic.py tests/test_gram_recovery.py \
  tests/test_gram_recovery_boundaries.py tests/test_conditional_arithmetic.py
```
