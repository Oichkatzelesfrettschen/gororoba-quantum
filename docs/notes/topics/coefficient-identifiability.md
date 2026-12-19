# Relative coefficients: exact invariants, observations and admissible inputs

This resolves the restricted-recovery questions in [quotient recovery](quotient-recovery.md).
For dynamical real observations, see [control-conditioned identifiability](control-identifiability.md).
The results below concern a **fixed canonical signed Cayley-Dickson basis**.
Relative energies and magnitude ratios are invariant under common nonzero
scale and global sign; absolute magnitudes retain scale. These coordinate
quantities are not invariant under arbitrary changes of basis or algebra automorphisms. No physical measurement model is assumed.
The elementary saturated counting identity is not used as a theorem about rings.

## 1. Specify the target before choosing the decoder

Let D=2^n≥4, m=D−1, and a=(a_1,...,a_m) be a nonzero pure coefficient
vector. Distinguish these targets:

- Absolute magnitudes: mu(a)=(|a_i|).
- Relative energies: rho_i(a)=a_i²/sum_j a_j². They specify all relative
  magnitudes, with |a_i|/|a_j|=sqrt(rho_i/rho_j) when rho_j>0, and handle
  zeros without introducing undefined ratios.
- Signed projective ray: [a]={lambda*a: lambda≠0}. This retains relative
  signs and magnitudes, losing common scale only.
- Right annihilator ker L_a, left annihilator, their dimensions, the
  zero-divisor predicate, and singular-value ratios of L_a. These are
  determined by the signed projective ray since L_(lambda*a)=lambda L_a.
  They are generally not determined by rho alone.

For an observation O and admissible population C, an invariant F is exactly
recoverable iff O(a)=O(b), a,b in C implies F(a)=F(b). For linear observations
of a matrix H, this is the usual restricted difference-set/kernel condition.
Quantifiers over C are essential: injectivity on unrestricted symmetric
matrices differs from injectivity on rank-one matrices or a bounded box.

## 2. Exact diagonal measurements already determine relative magnitudes

Take H=aa^T and the existing signed Gram map Phi, in ordinary symmetric-entry
coordinates. Its diagonal is y_i=E−a_i², where E=sum a_j². Thus S=sum y_i=(m−1)E
and

    rho_i = 1 − (m−1)y_i/S.

Only nonzero a, a fixed basis and exact measurements are required. If all y_i
are multiplied by one unknown positive gain, this formula is unchanged.
An additive baseline must be known and removed first (including the 2I term
in the twist measurement); unknown additive offsets do not cancel.
No separate norm measurement is needed. Raw y with known gain also determines
E=S/(m−1); normalized y retains no absolute scale. For general positive
semidefinite H, the same formula determines H_ii/tr H, not the magnitudes
of individual entries in an unknown Gram factor.

Signs and sign-dependent invariants cannot be reconstructed from these
measurements. With normalized readings z_i=y_i/S and errors at most delta,
energy errors are at most (m−1)delta. For unnormalized reading errors at most
epsilon, if S>m epsilon then

    |rhohat_i−rho_i| ≤ (2m−1)epsilon/(S−m epsilon).

Proof: expand yhat_i/Shat−y_i/S, use |Shat−S|≤m epsilon and
0≤y_i≤S/(m−1). Square roots are only one-half Holder continuous at zero;
ratio stability requires a positive lower bound on the denominator energy.
Exact support or rank from noisy measurements also needs a gap or structural
prior. These are real-noise bounds, separate from modular precision.

## 3. The full modular Gram observation and its low-rank separation

For integer a, define O_k(a)=Phi(aa^T) mod M, M=2^k, k≥1.
The established [signed Gram result](tensor-arithmetic.md) gives exactly

    ker(Phi mod M) = {0, (M/2)I_m}.

Consequently an observed full upper triangle has two candidate Gram residues.
The candidate selection must use the ORIGINAL input class; reducing an integer
low-rank matrix can make a canonical residue representative have high rational
rank.

**Theorem.** If two integer matrices H,K lie in opposite candidate classes,
then rank_Q(H)+rank_Q(K)≥m. Indeed

    H−K = (M/2)(I+2N)

for an integer matrix N. The determinant of I+2N is odd, hence nonzero, so
rank_Q(H−K)=m. Apply rank subadditivity. Therefore rank at most r with
2r<m suffices to select the Gram residue uniquely. In particular m≥3
suffices for H=aa^T, without primitivity, positivity or coefficient bounds.
This recovers a residue, not an unrestricted integer lift.

The rank threshold is sharp for integral positive semidefinite matrices:
H=(M/2)diag(1_S), K=(M/2)diag(1_(S-complement)) for a balanced partition
have the same observation, opposite candidates and ranks adding to m.
For m odd the maximum rank is (m+1)/2. This is a statement about integer
PSD matrices; prescribing an integer Gram factor with exactly r columns is
an extra restriction. The example has that factorization directly when
M/2 is a square (k odd). Positivity alone does not remove the ambiguity.
Knowing tr(H) mod M does remove it for any rank, since m is odd.

The Lean module [LowRankObservation.lean](https://github.com/Oichkatzelesfrettschen/gororoba-math/blob/1a2e7036eab3820b3c7699509ce0fa52ec3b5ced/lean/GororobaMath/Algebra/LowRankObservation.lean)
checks this determinant/rank argument, including the rank-one corollary.
The two-class description is an explicit hypothesis in the formal theorem;
the module does not claim to formalize Phi's CD structure or its decoder.

### Executable selection and a rejected shortcut

The local Smith routine counts nonzero invariant factors modulo M. That
count is the least rational rank of an unrestricted integer lift: take
an integer Smith form, set all factors divisible by M to zero, and reverse
the unimodular transformations. The two candidate minimum ranks therefore
sum to at least m. For a valid input of rank≤r<m/2, exactly one can have
count≤r. The decoder uses this necessary condition on the two candidates.

Vanishing (r+1)-minors is insufficient over Z/2^k Z. For k≥2 every 2-by-2
minor of (M/2)I vanishes modulo M, although every integer lift has full
rank. Nor does local rank one certify an integral outer product: diag(2,0,...)
has local rank one but its first diagonal is not a square modulo four.
The coefficient decoder additionally checks square lifting and all pairwise
sign constraints, including cycle consistency, to certify an actual aa^T.

## 4. Sharp uniform bounds for absolute and relative magnitudes

Let C_B={a in Z^m: a≠0, max|a_i|≤B}, B≥1. Let T(k) be the first upper
endpoint of a nonnegative square collision: the least s>r≥0 with
s²=r² mod 2^k. Then

    T(1)=T(2)=2;
    T(2b)=2^b                   (b≥1);
    T(2b+1)=3*2^(b−1)           (b≥1).

**Theorem.** Both mu and labeled rho are universally reconstructible
from O_k on C_B if and only if B<T(k).

Sufficiency: the rank-one result recovers aa^T mod M, and squaring is
injective on 0..B. Decode each diagonal. Necessity: any first square
collision r<s gives a=(r,s,0,...), b=(s,r,0,...). Their off-diagonal
products agree, their squares agree modulo M, and their observations
coincide. Their norms also agree, but their labeled energy profiles differ.

Proof of the T formula: for k≥3 a colliding pair has equal parity. An
even pair reduces to a collision modulo 2^(k−2) after division by two.
For odd r,s, exactly one of s−r and s+r has 2-adic valuation one, so the
other is a nonzero multiple of 2^(k−1). Since r≤s−2, this forces
s≥2^(k−2)+1. The pair (2^(k−2)−1,2^(k−2)+1) attains that odd bound.
Thus T(k)=min(2T(k−2),2^(k−2)+1), giving the formulas above.

The popular sufficient bound B²<M is slightly stronger than necessary.
For example M=512 admits B=23: 23²=529 wraps to 17, but no other
magnitude at most 23 has that residue. In the sharp safe region B²<2M,
so the decoder tests square lifts of a residue and that residue plus M.

## 5. Primitivity gives a much larger safe box

Here dyadically primitive means at least one odd coordinate; gcd one is
sufficient but not necessary. If aa^T=bb^T mod M, an odd pivot a_j also
makes b_j odd and gives b=u*a mod M with u=b_j/a_j and u²=1 mod M.
For k≥3 the four roots are 1, −1, 1+M/2, −1+M/2.

**Theorem.** On dyadically primitive C_B, the sharp uniform magnitude
bounds are B≤1 for k=1, B≤2 for k=2, and

    B≤M/4=2^(k−2), for k≥3.

For k≥3 the result is stronger: a is recovered up to one common sign.
For u=±1, the box excludes wraparound. For the other two roots, an odd
pivot has magnitude at most M/4−1 (M/4 is even); adding M/2 sends its
closest residue representative to magnitude at least M/4+1. It cannot
lie in the box.

Sharpness: write h=M/4. The two vectors (h−1,h+1,0,...) and
(h+1,h−1,0,...) are positive on the same support, gcd-one primitive,
have equal norm and identical Gram residue, but interchange unequal
magnitudes. They first enter at B=h+1. At k=1 use (1,0,0) versus
(1,2,0) at B=2; at k=2 use (1,3,0) versus (3,1,0) at B=3.

At the edge precisions, magnitudes and signs differ: (1,1,0) and
(1,−1,0) collide mod2; (1,2,0) and (1,−2,0) collide mod4.
The implementation lifts the at-most-four roots of an odd diagonal
square, reconstructs each vector by division at that pivot, and checks
the box and every Gram entry. It never enumerates the entire coefficient box.

### Full sign recovery, common powers of two and minimum bits

Let b=floor(log2 B). For arbitrary C_B, the exact minimum precision
for recovering a up to global sign is 2b+2 bits. At one fewer bit,
a=(2^b,2^b,0,...) and b'=(2^b,−2^b,0,...) collide. For sufficiency,
write a=2^v*u with u dyadically primitive. At k=2b+2 the nonzero Gram
reveals v from half the minimum diagonal valuation, and the effective
precision is k−2v. If b=v the reduced box has bound one and two bits
suffice; otherwise floor(B/2^v)≤2^(b−v+1)−1≤2^(2(b−v)), inside the
primitive theorem's bound at that effective precision. This also shows
that invisible common powers of two cannot be ignored: if 2v≥k,
the full observed Gram is zero and arbitrary directions can be hidden.

For primitive C_B, signed recovery needs exactly 2+ceil(log2 B) bits.
For primitive magnitudes only, the minimum is one bit at B=1, two
bits at B=2, and 2+ceil(log2 B) for B≥3. For arbitrary magnitudes the
minimum follows directly from B<T(k); the implementation computes it
without floating-point logarithms.

| B | All vectors: magnitudes | All vectors: signed direction | Primitive: magnitudes | Primitive: signed direction |
|---:|---:|---:|---:|---:|
| 1 | 1 | 2 | 1 | 2 |
| 2 | 3 | 4 | 2 | 3 |
| 3 | 4 | 4 | 4 | 4 |
| 4 | 5 | 6 | 4 | 4 |
| 8 | 7 | 8 | 5 | 5 |
| 16 | 9 | 10 | 6 | 6 |
| 64 | 13 | 14 | 8 | 8 |
| 100 | 14 | 14 | 9 | 9 |

These are uniform thresholds on the declared boxes. A particular fiber
may be identifiable below its class's worst-case threshold. The API
rejects out-of-domain bounds rather than claiming per-fiber impossibility.

## 6. Relative ratios can survive an unbounded common scale

A different domain is a=c*v, where c is any odd integer and v has
bounded primitive shape. An odd anchor a_j gives the modular ratios

    H_ij / H_jj = a_i/a_j = v_i/v_j mod M.

If each reduced ratio has numerator magnitude and positive denominator
at most B, with an odd denominator, M>2B² guarantees a unique rational
lift. Proof: two distinct such fractions would have a nonzero cross
product divisible by M, but its magnitude is at most 2B²<M. The
continued-fraction/Euclidean rational-reconstruction algorithm is
classical; the implementation validates the resulting ratios against
the full Gram. This bound is sufficient, and is not claimed sharp for
all possible projective shape classes. It concerns a different input
class from the M≥4B primitive absolute-box theorem.

This method returns a signed projective ray and therefore the same
annihilator subspace and singular-value ratios despite arbitrarily
large odd scale. A common even scale consumes two observation bits
per factor of two; unless constrained or visible it can erase the map.

## 7. Explicit falsifiers: what still does not survive

### Fixed norm, positivity, support and primitivity do not replace height

For every M=2^k, the vectors

    a=(1,M,8M), b=(1,4M,7M)

are positive on identical full support, gcd-one primitive, and have
identical norm squared 1+65M². Their coefficient residues, Gram residues
and observations agree, while even their sorted relative magnitudes
differ. Append common positive ones to both in higher dimensions to preserve
full support, positivity and equality of norms. Thus no fixed finite
precision works uniformly on the unbounded population, even when the norm
is supplied as an additional observation. A particular known norm E DOES
provide a height bound |a_i|≤floor(sqrt(E)); sufficiently large precision
depending on E can restore recovery. The examples show failure at specified
(M,E), not impossibility for every precision on a single fixed-norm sphere.

### Magnitude recovery does not imply annihilator recovery

In the canonical sedenion basis take

    z=e1+e2+e9−e10,   r=e1+e2+e9+e10.

They have identical support, norm squared four, and normalized energies
one quarter on each nonzero coordinate. Nevertheless rank L_z=12 and
rank L_r=16. The explicit right-annihilator witness v=−e7+e12 gives
z*v=0 while r*v=−2e6−2e13. The octonionic halves have equal norms;
z has orthogonal halves whereas r has parallel halves, in agreement
with the known sedenion zero-divisor characterization.

Scale both by two and observe modulo eight. All nonzero Gram products
are ±4, so even the FULL observation agrees. Magnitudes are exactly
recoverable at B=2,k=3, but annihilator dimensions four and zero remain
indistinguishable. At k=4 the relative signs become identifiable.
More generally, scaling by 2^b proves that the uniform sedenion
annihilator-dimension and zero-divisor threshold on C_B is also
2floor(log2 B)+2: the upper bound recovers the signed vector, and the
example gives a failure one bit below. This last threshold concerns
sedenions; for nonzero quaternions/octonions annihilator dimension is
constantly zero and needs no observation at all.

Once magnitudes are known, connect coordinates i,j exactly when
2|a_i a_j| is nonzero modulo M. Along an edge the Gram entry determines
the relative sign. A graph with c nonempty components permits exactly
2^(c−1) signed directions up to global sign (after checking consistency
around cycles). The decoder reports these components instead of silently
assigning missing signs. Positive-coefficient restrictions can independently
fix signs; they do not remove the magnitude collisions beyond the bounds.

### Which tensor magnitudes do survive sign loss?

In the fixed signed-XOR basis, every entry of L_a is a signed copy of
exactly one a_i. Thus |L_a| entrywise and ||L_a||_F²=D||a||² survive
absolute-magnitude observation, even though rank, kernel and the singular
spectrum need not. The z,r example is a direct rank falsifier.
For the input-dependent associator T_a(u,v)=(au)v−a(uv), the coefficient
of e_l in T_a(e_j,e_k) is

    a_(l XOR j XOR k) * associator_sign(l XOR j XOR k,j,k),

where the known basis associator sign lies in {0,−2,2}. Hence its absolute
coefficient tensor and zero pattern are also determined by |a|; normalized
absolute patterns are determined by rho. Relative signs are needed for
orientation and for cancellations on general linear combinations of inputs.
A signed projective ray determines T_a up to common scale, so its flattening
kernels and ranks survive. If a is known only up to ± sign, all absolute
scales are recovered but oriented values may still flip. The fixed algebra's
full structure tensor is already given by the multiplication convention;
it must not be confused with this input-dependent contraction.

### Exact diagonal and modular full observations are different maps

Modulo eight, a=(2,0,0) and b=(0,2,2) have the same diagonal observations,
but different full Gram observations. The exact diagonal formula cannot
be used by interpreting residues as the original real readings.

## 8. The existing twist Q² is a separate admissible population

The repository's A5 twist source defines H=Q² for real symmetric Q and
observes G=2I+Phi(Q²). Such H is normally full rank, not aa^T. The
rank-one theorem is therefore a new coefficient-vector application,
not an automatic improvement to that original full-rank workflow.

With exact unmodded G, Phi is invertible over the reals, so H is known.
This determines Q's singular-value magnitudes, their ratios, and the
row energies H_ii=sum_j Q_ij². If Q is positive definite, the positive
square root of H recovers Q uniquely. If only definiteness is known,
Q is ±sqrt(H), so all entry magnitudes still agree. If Q may be
indefinite, even exact H can lose entry magnitudes: I and a symmetric
coordinate-swap reflection both square to I but have different supports.
Diagonal Q is another special case in which diagonal H gives |Q_ii|.

Finite residues require height control even for positive-definite
integral diagonal Q: modulo eight Q=diag(2,4,6) and Q'=diag(4,2,8)
have H diagonals (4,16,36) and (16,4,64), differing by 4I modulo eight.
Their complete observations agree and their relative coefficient
magnitudes differ. PSD or positive definiteness alone cannot justify
choosing one candidate. For general Q, arbitrary denominators require
an explicitly specified grid or rational-height bound as well.

## 9. Validation and remaining formal boundary

[Implementation](../../../gororoba_quantum/coefficient_recovery.py) contains:
exact projective-diagonal inversion, low-rank candidate selection,
sharp precision limits, square-lift and primitive decoding, sign-component
recovery, and bounded rational reconstruction for unbounded odd scale.
[Behavioral tests](../../../tests/test_coefficient_recovery.py) use canonical
unpaired Phi rows and include the counterexamples above. The independent
[census](../../evidence/coefficient-recovery/README.md) tests complete residue
and bounded signed populations, and stores failures at the sharp boundaries.

The new Lean module checks low-rank separation under the explicit fiber
hypothesis. The sharp scalar-square/primitive thresholds, real noise
bounds, sign graph, and Python refinement have mathematical proofs here
and independent computational controls; they are not all Lean-checked.
The next formal step is to connect the actual Phi kernel theorem, local
Smith algorithm, square-root lift and signed-ray decoder to this lemma.

## 10. Closest prior art and reading scope

The general observation-fiber principle, phase retrieval, rank-distance
argument, Smith methods and rational reconstruction are established.
The earlier novelty screen omitted the particularly close rank-metric
coding branch; this addition corrects that gap. No priority claim is made
for the specific sharp box formulas without a fuller literature comparison.

| Source | Download | Scope inspected and use |
|---|---|---|
| Wang, Xu, Generalized Phase Retrieval: Measurement Number, Matrix Recovery and Beyond, arXiv:1605.08034 | [PDF](https://arxiv.org/pdf/1605.08034) | Definition 1.1, §§1.1.2, Theorems 2.1–2.2: quadratic lifting aa* and constrained matrix recovery; real/complex fields, not dyadic rings |
| Heinosaari, Mazzarella, Wolf, Quantum Tomography under Prior Information, arXiv:1109.5478 | [PDF](https://arxiv.org/pdf/1109.5478) | Proposition 2: restricted difference-set/kernel criterion for normalized PSD states |
| Bandeira, Cahill, Mixon, Nelson, Saving Phase: Injectivity and Stability for Phase Retrieval, arXiv:1302.4618 | [PDF](https://arxiv.org/pdf/1302.4618) | Lemma 9; its simplified rank-two criterion uses positive measurement operators and cannot be transferred unchanged to arbitrary signed maps |
| Kalachi, Kamche, On the Rank Decoding Problem Over Finite Principal Ideal Rings, arXiv:2106.11569 | [PDF](https://arxiv.org/pdf/2106.11569) | §2.3, Definitions 2.3–2.4, Example 2.6: module rank counts nonzero Smith factors; diag(2,2) over Z/4 has rank two despite zero determinant |
| El Maazouz, Hahn, Neri, Stanojkovski, Valued Rank-Metric Codes, arXiv:2104.03216 | [PDF](https://arxiv.org/pdf/2104.03216) | Abstract only: rank changes under reduction and valuation-ring codes; full theorem comparison still required |
| Wang, Guy, Davenport, P-adic Reconstruction of Rational Numbers, SIGSAM Bulletin 16(2), 1982, pp.2–3 | [PDF](https://www.cecm.sfu.ca/personal/monaganm/teaching/TopicsinCA13/GuyDavenWang.pdf) | Full two-page paper: uniqueness and continued-fraction reconstruction in the balanced height box |
| Reggiani, The Geometry of Sedenion Zero Divisors, arXiv:2411.18881 | [PDF](https://arxiv.org/pdf/2411.18881) | §2.2 Proposition 2.1, crediting Biss–Dugger–Isaksen: imaginary orthogonal octonionic halves with equal nonzero norm; supports the sign-sensitive falsifier |

Supplementary search families: generalized phase retrieval kernel rank
inertia; prior-constrained tomography difference set; modular rank-one
outer products over Z/2^k; local-ring Veronese recovery; finite-chain-ring
rank metric; valued rank codes; dyadic square-one unit roots; bounded
rational reconstruction. Some finite-field phase-retrieval results instead
concern complex representations of finite groups and do not establish a
modular-ring recovery theorem. New results should be compared against
these precise settings and the [earlier audit](quotient-recovery-prior-art.md),
with direct bibliographic database access still outstanding.
