# Quotients, observation fibers and reconstruction of Cayley-Dickson invariants

## Scope and disposition of conditional arithmetic

The identity `2=3` in the initial saturated counting semiring is an elementary
example of a noninjective quotient, not a new result in semiring theory. It
identifies all natural numerals at least two. No nontrivial additively
cancellative semiring satisfies it. [Conditional arithmetic](conditional-arithmetic.md)
is retained as a pedagogical boundary case; it motivates the following distinct
problem: given an observation of a structured algebra, exactly which invariants
are identifiable, how much precision suffices, and how can failure be certified?
This note makes no claim that ordinary arithmetic has changed or that any
semiring, Smith method, or group algebra below is new.

The methods are exact and algebraic, not claims about finite floating-point
errors, experimental quantum channels or physical systems. See the
[prior-art audit and downloadable sources](quotient-recovery-prior-art.md).

## 1. Congruences versus observations

For a set map O:X→Y and invariant F:X→Z, a decoder on the realized observation
image exists if and only if O(x)=O(y) implies F(x)=F(y). Define the decoder on
each fiber by the common F-value; this also proves uniqueness on that image.
An arbitrary observation need not be an algebra homomorphism. In particular a
Gram map on a space of symmetric tensors is a linear observation, not a quotient
of the CD product. Semiring congruences require additive and multiplicative
compatibility, not just a condition on one equation.

In a distributive, possibly nonassociative ring A, additive groups permit
subtraction. Congruences correspond exactly to additive subgroups I with
AI⊆I and IA⊆I: the zero class has these properties; conversely
(a+i)(b+j)−ab=aj+ib+ij is in I. Thus a~b iff a−b∈I is compatible with both
operations, without reassociating products. For a k-algebra require I to be
k-linear for a k-algebra quotient.

For the standard real Cayley-Dickson tower, every nonzero a satisfies
a·(conj(a)/||a||²)=1=(conj(a)/||a||²)·a, even at levels with zero divisors.
Any nonzero two-sided ideal then contains 1. Indeed any nonzero one-sided
ideal contains 1 by using the appropriate side. Hence real CD rings are simple:
no proper nonzero ring congruence, and no nontrivial loss by a unital algebra
quotient. A two-sided inverse element is not cancellation in a nonassociative
algebra. This is established prior art (Nystedt–Öinert).
Integral CD orders A_n(Z) instead have the proper ideals mA_n(Z) for m≥2.
Reduction is a quotient of the integral order, not of A_n(R).

## 2. What a genuine algebra quotient preserves

Let A be finite-dimensional over a field, I a two-sided linear ideal,
L_a(b)=ab and bar denote reduction A→A/I. Directly,

- ker L_bar(a) = L_a^(-1)(I)/I.
- The image of the original right annihilator ker L_a is
  (ker L_a+I)/I, which may lose dimensions.
- The map [b]↦[ab] gives the exact sequence

      0 → (ker L_a+I)/I → ker L_bar(a)
        → (im L_a ∩ I)/L_a(I) → 0.

Indeed [ab] is well-defined modulo L_a(I); it is zero iff b can be
adjusted by an element of I into ker L_a, and every element of im L_a∩I
has a preimage. Thus quotient annihilator dimension equals

    dim ker L_a − dim(ker L_a∩I)
      + dim((im L_a∩I)/L_a(I)).

Every observed annihilator vector lifts to an exact original annihilator
iff im L_a∩I=L_a(I). The same formula on the opposite product gives the
left annihilator result. This is a snake-lemma calculation, not new
homological algebra. The finite-dimensional formula is not being applied
as a vector-space formula to Z/mZ.

A genuine homomorphism maps associators and commutators to those of the
images. For any fixed triple an associator survives iff its value is not
in I. A zero product survives as zero but either input might be killed;
a nonzero product in I becomes a spurious zero product. These are distinct
mechanisms, neither reversible in general.

## 3. Reduction of the signed CD lattice

Write D=2^n and G=(Z/2)^n. Integral basis products are signed XOR:
e_i e_j=±e_(i XOR j). Reduction mod 2 forgets all signs and identifies the
entire algebra with F_2[G], which is associative and commutative.
This is also F_2[y_1,...,y_n]/(y_i²), with y_i=1+g_i: the generators square
to zero, generate the algebra, and the two vector spaces have dimension D.

Let ε(x) be the sum of coefficients mod 2. In characteristic two
x²=ε(x)1. Therefore:

- ε(x)=1 implies L_x is invertible, with inverse L_x. In particular its
  integral lift has odd determinant and full rational rank.
- ε(x)=0 implies L_x²=0 and rank L_x≤D/2. This does not imply a real
  zero divisor. For example 1+e_1 is regular over R, but has rank D/2
  mod 2.
- A product of r distinct y-generators has rank 2^(n−r): multiplication
  sends the square-free monomials disjoint from those generators bijectively
  onto monomials containing all of them and kills the rest.

All basis associators have one signed XOR coordinate with coefficient
0, +2 or −2. Mod 2 destroys them; mod 4 identifies their support but not
orientation, and mod 8 distinguishes all three. This is a specialization of
the existing [tensor arithmetic](tensor-arithmetic.md) analysis; it is not
a claim about arbitrary sums of associators whose coefficients can be larger.

### Exact dimension-16 binary rank distribution

Set n=4 and write the element as a square-free polynomial f in the y_i.
The minimum nonzero homogeneous degree determines rank except when that
degree is two.

- Constant term nonzero: rank 16 (32,768 polynomials).
- Nonzero linear leading term: rank 8. Replace one linear generator by f,
  extending its linear part to a basis; the resulting substitutions are
  invertible because their associated graded linear change is invertible
  and the augmentation filtration is finite. All positive-degree
  elements square to zero, so the substitution is a valid algebra map.
  There are 15 choices of linear part and 2^11 higher terms.
- Nonzero quadratic leading term q: rank 2+rank(q·−: degree 1 → degree 3).
  Indeed f·1 spans one direction with degree-two leading part.
  The images of degree-one inputs project to q times each linear
  form in degree three; all their remaining degree-four components lie
  in the span of the degree-four volume monomial. Multiplication by
  some degree-two input produces that monomial, since q is nonzero.
  Inputs of higher degree vanish. Thus those three contributions give
  exactly the asserted rank, even for arbitrary cubic and quartic tails.
  An alternating two-form in four variables has rank two or four;
  the normal forms y1 y2 and y1 y2+y3 y4 give multiplication ranks
  two and four on degree one respectively. The Pfaffian is
  q12 q34+q13 q24+q14 q23 in F_2.
  There are 35 nonzero rank-two forms (one per two-plane: 15·14/(3·2)),
  and 63−35=28 rank-four forms. Each admits 2^5 higher tails,
  giving 1,120 elements of multiplication rank 4 and 896 of rank 6.
- Nonzero cubic leading term: rank 2 (15·2=30 elements); f·1 has
  degree-three component and one degree-one input yields the volume
  monomial. Degree-four-only has rank 1; zero has rank 0.

This calculation explains the whole census using first principles.
The implementation compares the leading-degree/Pfaffian formula to
independent XOR row reduction for every one of the 65,536 input masks.
It is a useful baseline for higher dimensions, not a claim of priority
for the standard exterior-algebra classification of two-forms.

### No finite residue recovers real annihilator dimension on the unrestricted lattice

Choose a primitive integral pure sedenion zero divisor z (e.g. the signed
basis pair in the evidence). For any modulus m≥2, z and z+mt·1 have the same
residue and remain primitive since some imaginary coefficient is ±1.
The determinant of L_z+mt I as a polynomial in t has degree D and nonzero
leading coefficient m^D. Hence at least one t in {1,...,D+1} makes the
lift regular. This proves failure for every finite modulus, not just powers
of two. The real trace form makes L_z skew-adjoint for pure z, so in fact
any nonzero real scalar shift is invertible: taking the inner product of
(L_z+cI)b=0 with b gives c||b||²=0. The evidence checks c=2^4.

The obstruction applies to the whole annihilator and the predicate of
being a zero divisor as well as its dimension. It does not preclude recovery
on a stated bounded or otherwise restricted class; a known parity-odd
observation already certifies regularity. It also does not contradict simplicity
over R: the reduction occurs before extension to R.

## 4. Exact finite-precision recovery

### 4.1 Optimal scalar and independent-coordinate precision

For integer radix p>1 (not necessarily prime), observe
O(x)=p^v x mod p^s and request F(x)=p^w x mod p^t. All exponents are
nonnegative and modulus one means the constant zero. Two observations
coincide exactly if p^max(s−v,0) divides the input difference by cancellation
in Z. The target is recoverable iff

    max(t−w,0) ≤ max(s−v,0).

Necessity: the pair 0 and p^max(s−v,0) is invisible to the observation
but visible to the target if the inequality fails. Sufficiency: the
observation congruence implies the target congruence. Minimum s is zero
if t≤w, otherwise v+t−w. The decoder on an attainable canonical residue
y is p^w floor(y/p^v) mod p^t (division plays no role when the target is
zero). It works for negative as well as positive x. The coordinatewise
result holds with independent integer inputs: a single-coordinate
perturbation certifies necessity, and independent decoding suffices.
The corresponding results are machine-checked in gororoba-math's
[ObservationRecovery.lean](https://github.com/Oichkatzelesfrettschen/gororoba-math/blob/5bc24b642bbea36c63c10217b3adb87d405acfed/lean/GororobaMath/Algebra/ObservationRecovery.lean) ([PR #308](https://github.com/Oichkatzelesfrettschen/gororoba-math/pull/308)).

### 4.2 General linear targets, not just recovery of the entire input

Let A be an integer m×d matrix, B an integer h×d target matrix, p prime.
Observation and target are Ax mod p^s and Bx mod p^t. Choose an integral
Smith decomposition U A V = D_S, put x=Vz, and let α_i be the p-adic
valuation of the i-th diagonal factor (infinity for zero or absent factors).
Put β_i=min_j v_p((BV)_(j,i)), infinity for a zero column.
For an invisible difference, coordinate z_i can vary independently by
multiples of p^max(s−α_i,0), with unrestricted variation when α_i=∞.

Exact recovery is possible iff, for every i:

- if β_i≥t: no information on that coordinate is required;
- if β_i<t: α_i must be finite and s≥α_i+t−β_i.

Proof: each generator of the observation kernel must lie in the target
kernel. Its target column has valuation β_i+max(s−α_i,0); a failed
condition produces an explicit single-coordinate collision. This also
proves necessity against arbitrary nonlinear decoders. The smallest s
is the maximum of the stated finite lower bounds (zero for an empty
set), or no finite s if an unobserved direction is target-sensitive.
For decoding, transform y by U, divide each determined diagonal channel
by p^α_i, invert its unit part modulo the remaining digits, choose any
representative and evaluate BVz mod p^t. This proof uses standard Smith
theory; only the diagonal/coordinate special case is formalized here.

### 4.3 Local profiles, kernel counts and a conservative rank certificate

Let d be the domain dimension, r the rational rank and α_1,...,α_r the
finite Smith valuations of an integer matrix M. For prime p,

    log_p |ker(M mod p^k)| = (d−r)k + sum_i min(k,α_i).

The increment from k−1 to k equals d−r plus the number of finite α_i≥k.
Consequently finite observations resolve a lower bound on rational rank
(the number of α_i<k), not a field rank over Z/p^k Z. A plateau is not
proof of exact rank, since arbitrarily large finite valuations can delay
resolution. For a matrix with a known coefficient bound B≥1 and
r_0=min(rows,columns), every nonzero maximal minor is bounded by
(r_0 B)^r_0 (e.g. determinant expansion). Its magnitude bounds the
product of the nonzero Smith factors, so p^k>(r_0 B)^r_0 suffices to
resolve every finite valuation. This is a conservative sufficient bound,
not an optimal uniform precision theorem. An input bound and
injective coefficient encoding may permit much sharper bounds.

The implementation `local_profile` splits off an odd pivot by unit row
and column operations; the remaining block is even, division by two
shifts all its valuations down one and consumes one bit. Induction
justifies the counts. It returns truncated counts, not a Smith basis.
`bounded_rank` derives the bound from the known full integer input, not
from an arbitrary finite residue. The finite kernel counts are tested
against independent enumeration of all vectors, including rectangular
and rank-deficient matrices.

Compare real approximation: a certified perturbation bound δ and a
singular value of an observed matrix exceeding δ give a rank lower
bound via singular-value stability. A certified upper bound needs
additional structure or exact witnesses; singular vs regular matrices
can be arbitrarily close. A modular precision theorem is not a theorem
about floating-point roundoff.

## 5. New repository integration: the exact fiber of the signed Gram map

The existing all-level pure symmetric-entry Gram observation Φ has mixed
blocks that are invertible mod 2, and its diagonal block J−I has size
D−1 (D≥4 a power of two). Its determinant has valuation one, since the
exceptional all-diagonal direction has eigenvalue D−2 and the other
diagonal eigenvalues are −1. Thus modulo 2^k the full kernel has exactly
two elements, 0 and 2^(k−1)I, where I is the pure-coordinate identity
matrix. The latter is explicitly killed by Φ. On every realized
observation the entire fiber consequently consists of

    H and H+2^(k−1)I (mod 2^k).

This strengthens the earlier trace-digit recovery into an invariant-specific
classification. An arbitrary invariant is recoverable iff unchanged under
this shift. For a linear target B(H) mod 2^k, the iff is B(I)=0 mod 2.
Off-diagonal entries and diagonal differences are therefore already
identifiable at k bits. An individual diagonal entry or the trace (D−1
is odd) is not. Every full tensor needs exactly one additional bit of
uniform observation precision, or the one missing trace bit. This is
a statement about unrestricted symmetric-entry tensors, not only
positive semidefinite rank-constrained Gram matrices.

`gram_fiber` uses the existing signed Gram inverse with an arbitrary
consistent trace lift, then enumerates its sole other preimage. The tests
independently evaluate the original unpaired Φ rows and check both lifts
at D=4,8,16,32 and k=1,2,5. It rejects invalid image parity via the
existing inverse; no PSD/rank prior is silently assumed.

The [coefficient identifiability analysis](coefficient-identifiability.md) now resolves
the restricted case: rational rank below half the dimension removes the second
residue class. Rank-one coefficients need no extra Gram bit; actual integer
magnitudes and signs have separate sharp height-dependent precision bounds.
The full-rank Q² twist is treated separately.

## 6. Computation and reproducibility

[Exact census and signed profiles](../../evidence/quotient-recovery/precision-profile.json)
contain the full output at k=4. Binary-coefficient vectors are labeled
rather than symmetry-class representatives.

| D | Number of vectors | Rank:count over F_2 |
|---:|---:|---|
| 1 | 2 | 0:1, 1:1 |
| 2 | 4 | 0:1, 1:1, 2:2 |
| 4 | 16 | 0:1, 1:1, 2:6, 4:8 |
| 8 | 256 | 0:1, 1:1, 2:14, 4:112, 8:128 |
| 16 | 65,536 | 0:1, 1:1, 2:30, 4:1,120, 6:896, 8:30,720, 16:32,768 |

These 65,814 vectors validate the parity control, and the D=16 rank-six
class warns against inferring all local ranks from monomial examples.
The signed dimension-16 witness z=e_1+e_10 and z+16·1 have equal local
valuation counts (8,4,0,0) and kernel size 2^20, but rational ranks 12
and 16. Other cases include the unit, unit plus imaginary, and all-ones
vectors through D=32. This is a deterministic CPU experiment, not a
QPU receipt.

From the repository root using its pinned Python environment:

```sh
PYTHONPATH=gororoba_quantum python -m quotient_recovery --bits 4
PYTHONPATH=gororoba_quantum python -m pytest -q tests/test_quotient_recovery.py tests/test_gram_recovery.py
```

The scalar/coordinate decoders are proved in Lean over signed integers.
The Python scalar formula has independent finite fiber and rejection
tests; the Python matrix code and Gram wrapper are not extracted from
Lean and are not asserted to be universally machine-verified. Formal
matrix refinement is an explicit continuation, not a completed item.

## 7. Research work packages and falsification criteria

1. **Local rank distribution.** Determine ranks of multiplication by
   elements in each augmentation-ideal layer of F_2[(C_2)^n]. Next,
   extend the proved n=4 rank-six classification to n≥5; stratify by lowest nonzero
   square-free degree, nonlinear support and stabilizer, and compare
   against modular-representation literature. Falsify a degree-only
   prediction by equal-degree different-rank pairs. Derive counts before
   claiming formulas. Use bounded/orbit or SAT enumeration at n≥5;
   2^32 direct enumeration is not a routine CI gate.
2. **Lifted local profiles.** Enumerate primitive signed support-two and
   support-four classes at D=16,32, stratified by rational annihilator
   dimension, and compare exact Smith factors at p=2 and small odd
   primes. Check against independent global SNF or certified minors.
   Test whether local profiles distinguish specified bounded strata;
   any same-profile different-target pair falsifies the claim.
3. **Restricted invariant recovery.** Define the admissible population
   (box bound, sparse support, known scalar, real zero-divisor stratum,
   or normalized Gram rank). Determine the exact minimum k by finding
   collision witnesses at k−1 and proving their absence at k. For a
   restricted Gram fiber, test the two lifts against the actual prior
   instead of presuming a trace measurement. Derive necessary/sufficient
   conditions for determinantal valuations, annihilator dimension and
   annihilator subspace/Plücker data; rank equality alone does not identify
   a subspace. Connect to the existing A5 fiber-cone work, not a replacement.
4. **Formal refinement.** Formalize the exact quotient-annihilator sequence
   and integral reduction to the group algebra in gororoba-math. Formalize
   general linear target kernel containment, then certify local elimination
   with invertible elementary transforms, decreasing digit count and
   a checkable rank certificate. Use scalar decoder lemmas as building
   blocks; connect the implementation to an executable refinement or a
   separately checked certificate. Challenge statements should be
   independently restated. No claim of novelty based on a checker alone.
5. **Admission before a novelty claim.** Reconcile the prior-art table and
   query log against MathSciNet/zbMATH, citation graphs of the CD and modular
   rank papers, equivalent terminology (local elementary divisors,
   determinantal divisors, Jordan types, augmentation filtration, recovery
   of invariants), and later literature. Record positive matches and negative
   searches with dates, exact claims, hypotheses, and reading scope. A candidate
   becomes a research result only after proof, independent checks,
   counterexample searches and a precise comparison with nearest prior art.

The research frontier is the CD-specific relationship between real
annihilator strata, modular local profiles, structured observations and
restricted recoverability; the general algebraic infrastructure is
standard. See also [annihilator varieties prior art](cd-annihilator-varieties-prior-art.md).
