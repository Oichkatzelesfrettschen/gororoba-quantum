# Surreal numbers: the exact core, the archive claims placed on it, and six derived statements

The owner's ChatGPT export of 2026-10-27 uses the word "surreal" in 302 conversations. This note fixes the part of that
material that is mathematics: the surreal numbers built from their definitions with exact checks, a ruling on each
construction the archive builds on the word, the verdicts of a screen of the mathematical passages, and six statements
derived from the core. The checks are [scripts/surreal_core.py](../../../scripts/surreal_core.py) and
[scripts/surreal_derive.py](../../../scripts/surreal_derive.py) with
[their test](../../../tests/scripts/test_surreal_core.py). Evidence classes: [E] exact computation or written proof
here, [P] published theorem, [R] record of a count that the public tree cannot replay.

## Sampling

The export holds 32,018 occurrences of the word: 25,616 in message text (20,241 assistant, 5,375 user), 453 in model
thoughts (303 without a stored duplicate, in 203 distinct paragraphs), 5,939 in message metadata, most of them quoted
web snippets, and 10 in titles [R]. 22,922 of the message-text occurrences fall in 2025-02 to 2025-04. The screen read,
by message, every paragraph with mathematical notation that holds the word or stands within two paragraphs of one that
does, and every such paragraph of a message with three or more passages of surreal-number vocabulary: 12 slices of that
core (2.36 MB), 9 slices of the remaining notation (1.61 MB) and 10 slices of text the user pasted (1.75 MB). A sample
decided the rest ("The paragraphs without notation"). Left unread: code blocks (490 blocks) and metadata. One Haiku call
per slice named 1,122 distinct candidates (101 on the numbers, 123 on algebras over them, 418 formulas and values, 361
definitions, 62 attributions, 57 objections from pasted reviews) [R]. Conversation text and titles stay private; this
note paraphrases.

## The core, from the definitions

1. **Forms.** A form is a pair {L | R} of sets of earlier forms; it is a number when every member of L and of R is a
   number and no member of L is at least any member of R. The order is one recursive rule: x <= y exactly when no left
   option of x is >= y and no right option of y is <= x. Sum, negation and product are the recursive definitions of
   Conway (On Numbers and Games, chapter 0). `surreal_core.py` implements them on finite forms; {-1 | 1} = 0, {1 | 1}
   is not a number, 1/2 + 1/2 = 1 and 2 * 1/2 = 1 hold by evaluation of the definitions [E].
2. **Values and simplicity.** A number form equals the simplest number between its options: the one of least birthday.
   Day n creates exactly 2^n numbers for n >= 1, and the numbers of all finite days are the dyadic rationals; the
   census through day 10 and the agreement of form arithmetic with rational arithmetic on every pair of numbers born by
   day 2 are checked [E].
3. **Sign expansions.** A number is a path of signs from 0 in the binary tree; the length of the path is the birthday,
   and the order of numbers is the lexicographic order of paths with minus below the end of the path below plus. Every
   real that is not dyadic has a path of length omega: 1/3 is + - - + - + ... and is born on day omega, with every
   other non-dyadic real [E for the first 40 signs; P Conway, Gonshor].
4. **Normal form and valuation.** Every number is a sum of terms r omega^y with real r and decreasing surreal exponents
   y (Conway normal form), so the numbers are the Hahn series field R((omega^No)) with support conditions [P]. The
   class `CNF` holds finite sums with rational r and exponents again in normal form: an ordered ring with omega,
   epsilon = 1/omega, omega^(1/2) and omega^omega, on which v(x) = -(leading exponent) is a valuation [E].
5. **What the field is.** The surreal numbers are a real-closed ordered field and a proper class [P]. Consequences that
   settle recurring archive claims: x^2 > 0 for x != 0, so there is no nonzero nilpotent and no square root of -1; the
   complex numbers, the quaternions and the p-adic fields are not subfields; the surcomplex numbers No[i] are
   algebraically closed and do contain C.
6. **What the repositories realize.** gororoba-open `surreal_algebra` holds the dyadic rationals (the numbers of the
   finite days, with their birthday) and truncated Hahn series over Q with rational exponents; gororoba-math
   `lean/GororobaMath/Surreal/` models both and proves the valuation of a product. Forms, sign expansions and normal
   forms with surreal exponents were in neither repository before these scripts.
7. **Algebras over the numbers.** A_n(No) is the scalar extension of A_n(R); every first-order statement about A_n at
   fixed rational points transfers, and a product loses valuation exactly when the leading residues multiply to zero
   (docs/evidence/a5-zero-product-jets, "Valued coefficients"). Statements D4 to D6 below are the first ones here
   about the valuation that are neither of those.

## The constructions the archive builds on the word

| Construction | Earliest formula | Ruling | Reduces to |
|---|---|---|---|
| Surreal tensor | a named symbol without entries; later a trigonometric polynomial T(x) | undefined as written; repairable as a tensor with entries in No or in a Hahn field | D3: over a real-closed field, the least rank among the tensors at infinitesimal distance from a real tensor is its real border rank; a single such tensor can have larger rank |
| Surreal entropy | S(A_x) = x 2^-x ln 2 | well-defined | -p ln p at p = 2^-x; D1 and D2 |
| Surreal recursion | S_(n+1) = S_n / 2 + f(n) | well-defined | a linear recurrence; the archive's continuum form has f' where the forcing belongs (D2) |
| Surreal noncommutative algebra | a list of properties without a product; a star product a b + (i theta / 2){da, db} | undefined; the star product is the Moyal product to first order | crosswalk note, archive table |
| Inverse Cayley-Dickson step | A_(n-1) = A_n / 2 | undefined | halving exists only as the projection (a, b) -> a, which is not multiplicative |
| Negative or fractional dimension | D_n = 2^-n | undefined as an algebra | a sequence of numbers |

## Derived statements

K is a real-closed field with a convex valuation v, value group Gamma and residue field R: a Hahn field inside No, or
No with the omega-map.

**D1. Birthday as code length [E].** Day n >= 1 creates the 2^n numbers whose sign expansion has n signs, so within
its day a number costs birthday bits and the sum over a day of 2^-birthday is 1. Under the stopping walk on the number
tree (stop with probability 1/2, else step to either child with probability 1/4) a number of birthday n has probability
2^-(2n+1), day n has probability 2^-(n+1) and the mean birthday is 1. Reduces to counting binary strings and the Kraft
equality.

**D2. The archive's entropy formulas [E].** S(A_x) = x 2^-x ln 2 is one term of the entropy of the uniform distribution
on the 2^x basis elements of A_x. S(A_(x-1)) - S(A_x) = (x - 2) 2^-x ln 2; the archive's value for large x, about -2^-x
ln 2, agrees at x = 1 alone and has the wrong sign from x = 3 on. The recursion S_(n+1) = S_n / 2 + f(n) has forward
difference -S_n / 2 + f(n), so its continuum form carries the forcing f, not f'.

**D3. Rank of a tensor with surreal entries [P, transfer form E].** Let K contain R, as a Hahn field over R and No do,
and let v be nontrivial. For a real tensor T, the real border rank of T (the least r such that T is a limit of real
tensors of rank at most r) equals the least rank over K of a K-tensor whose entries differ from those of T by
infinitesimals. Proof: "some tensor of rank at most r lies within e of T" is a first-order formula in e with real
parameters, and R is an elementary substructure of K (Tarski); read it at one positive infinitesimal e in one direction
and at every real e > 0 in the other. The real and the complex border rank can differ: e_000 - e_011 - e_101 - e_110 has
hyperdeterminant -4, real border rank 3 and complex rank 2. Witness: W = aab + aba + baa has rank 3, and
omega((a + eps b)^3 - (a - eps b)^3) / 2 = W + eps^2 bbb is a sum of two rank-one tensors with hyperdeterminant
4 eps^2 > 0. Bläser (Fast Matrix Multiplication, Theory of Computing Graduate Surveys 5, 2013, Definition 6.1) defines
border rank with an indeterminate eps in place of the limit; the effect goes back to Bini, Capovani, Lotti and Romani,
cited there.

**D4. Valuations of a sedenion zero divisor [E].** Input: x = (a, b) in A_4 over a formally real field is a zero
divisor exactly when a and b are pure octonions with <a, b> = 0 and N(a) = N(b) != 0 (over R: Biss, Dugger and Isaksen,
arXiv math/0511691, Proposition 12.1; the necessity also Moreno, arXiv q-alg/9710013, Corollaries 1.9 and 2.12; over
every such field: `Tower.mk_isLeftZeroDivisor_iff` of gororoba-math). The script compares it with exact rank on 400
rational samples, with nullity 0 or 4, on five kinds of near miss at 60 points of the cone, each of full rank, and on
four elements that break one condition alone. Write alpha_i = v(a_i) and beta_i = v(b_i), i = 1..7; the real
coordinates a_0 and b_0 are 0.

*Theorem.* A pair (alpha, beta) of vectors in (Gamma u {inf})^7 is the coordinate valuation vector of a zero divisor
of A_4(K) exactly when (T1) min alpha = min beta < inf and (T2) the minimum of alpha_i + beta_i over i is attained at
least twice or is inf.

*Proof.* Necessity: v is convex and squares are positive, so 0 < a_j^2 <= sum a_i^2 <= 7 max a_i^2 gives v(N(a)) = 2
min alpha, and N(a) = N(b) gives T1; the ultrametric inequality on sum a_i b_i = 0 gives T2. Sufficiency: take any a_i
and b_i of the prescribed valuations, 0 where the valuation is inf. If the minimum e of alpha_i + beta_i is finite,
attained on S with |S| >= 2, fix p in S, choose signs with a_i b_i > 0 on S \ {p}, and replace b_p by -(sum over i != p
of a_i b_i) / a_p, of valuation e - alpha_p = beta_p. Scale b by lambda = sqrt(N(a) / N(b)), which exists in K, is
positive and has valuation 0 by T1; the scaling keeps <a, b> = 0 and every beta_i. On 255 random patterns with
valuations 0 to 3 or inf the script builds the orthogonal pair before the scaling (60 patterns, with N(a) and N(b) of
equal valuation; the square root lies outside its finite normal forms) and shows that a pattern without T1 or without
T2 admits none (195 patterns).

*Corollary 1.* The two octonion halves of a zero divisor of A_4(K) have equal valuation: no zero divisor mixes
Archimedean classes between its halves. Proposed reading: this is one specification of the non-Archimedean
stratification that gororoba-open claim C-1521 leaves untested; that claim's own text fixes no such specification.
Inside a half every pattern T2 allows occurs: (1 - eps^2) e_1 + 2 eps e_2 + (1 + eps^2) e_11 is a zero divisor with
coordinates of valuation 0, 1 and 0.

*Corollary 2.* From level 5 on the half valuations are arbitrary: for n >= 5 every pair in (Gamma u {inf})^2 other than
(inf, inf) is the pair of half valuations of a zero divisor of A_n(K). Proof: take z, y != 0 in A_(n-1) with z y = 0;
then y is pure and (s z, t z)(y, 0) = (s z y, -t z y) = 0 for all s, t in K. The family is that of Biss, Dugger and
Isaksen, Theorem 10.1.

*Corollary 3.* In a vanishing product (a, b)(c, d) = 0 of nonzero sedenions the four halves are pure and pairwise
orthogonal, with N(a) = N(b) and N(c) = N(d). So T1 holds for (a, b) and for (c, d), and T2 holds for each of the six
pairs of halves. Over R the algebraic part is contained in Biss, Dugger and Isaksen, Corollary 11.2 and Proposition
12.1. Proof: with all halves pure the product gives a c = -d b and d a = b c, and by alternativity (N(c) + N(d)) a =
[d, b, c]; an octonion associator is orthogonal to its three arguments, so a is orthogonal to b, c and d. The products
(b, -a)(c, d) and (c, d)(a, b) vanish too, and give the same for b and for c. The conditions are not sufficient: (e_1,
e_2) and (e_3, e_4) meet them, and (e_1, e_2)(s e_3, t e_4) = 0 forces s = t = 0, since c must also be orthogonal to
the product a b.

*Conditions on single equations do not suffice.* The product is (a c - d* b, d a + b c*), so in each of its 16
coordinates the least valuation of a term, a_i c_j or b_i d_j in the first eight and a_i d_j or b_i c_j in the others,
is attained at least twice or is inf. This excludes the last pair, and two patterns show that it is still not
sufficient. In both, the listed coordinates have valuation 0 and the others are 0, and no coordinate of the product and
no dot product of two halves has a single term, so T1, T2 and the condition on the terms hold.

- Three halves in a plane: a, b and c on e_1 and e_2, d on e_4 and e_7. A vanishing product would make a, b and c three
  nonzero pairwise orthogonal vectors in a plane.
- A pattern with signs: a on e_1, e_2, e_7; b on e_1, e_2, e_6; c on e_1, e_3, e_6, e_7; d on e_4, e_5. Here the
  coordinates have signs that give each of the 16 coordinates and each dot product terms of both signs, which the first
  pattern does not admit. Coordinates 7 and 12 of a vanishing product read a_1 c_6 = -b_2 d_5 and a_1 d_5 = -b_2 c_6, so
  c_6^2 = d_5^2; coordinates 5 and 14 read a_2 c_7 = -b_1 d_4 and a_2 d_4 = -b_1 c_7, so c_7^2 = d_4^2. Then N(c) = N(d)
  leaves c_1^2 + c_3^2 = 0, and c_1 = c_3 = 0.

Both arguments use several equations at once, so a criterion has to combine them. No exact list of the valuation vectors
of vanishing products is known.

*Machine-checked form.* The theorem, Corollary 1 for both factors of a vanishing product and Corollary 2 are
`Tower.exists_isLeftZeroDivisor_val_iff`, `Tower.nrm_halves_eq_of_mul_eq_zero` and
`Tower.exists_isLeftZeroDivisor_nrm_halves` of gororoba-math
`lean/GororobaMath/CayleyDickson/SedenionZeroDivisorValuation.lean`, sha256
`7fe789565f506289dc4a24a72794889c8ee0e17c1ce185470188cbb39ee0d94c`, commit `80c439ea9`, on the axioms propext,
Classical.choice and Quot.sound. There Corollary 1 needs a compatible partial order with nonnegative squares and a
valuation monotone on nonnegative elements; the theorem needs a linear order, a surjective valuation and square roots of
nonnegative elements; Corollary 2 needs a surjective valuation and no order. T1 and T2 of
Corollary 3 are `Tower.val_halves_of_mk_mul_mk_eq_zero` in `VanishingProductValuation.lean` beside it, sha256
`cf75200ab1cbb2d9eb71d365970f3887b6f63be918449a246db5820392765c42`, commit `ab6c12ba0`. The argument for three halves in
the span of two units is `Tower.mk_mul_mk_ne_zero_of_repr_eq_zero` in `VanishingProductPlane.lean` beside it, sha256
`2d2cc1773f62d6a7dc2960599d92ba29bba3205490148d3e50768e6102155859`, commit `88b6dc04e`; the pattern with signs has
the written proof above.

**D5. A valuation law at level 5 [E].** Let x = (a, b) be a zero divisor of A_5(K), with sedenions a = (p, q) and b =
(r, s), and let q' be the pure part of the octonion q. Write v(a) for the least valuation of a coordinate of a, and inf
for 0.

*Theorem.* The real parts of a and b vanish, and

- (L1) v(q_0) >= v(b);
- (L2) if v(b) > v(a), then v(p) = v(q') = v(a);
- (L3) the minimum of v(p_i) + v(q_i) over i = 1..7 is at least v(a) + v(b) or is attained at least twice;

and the same holds with a and b exchanged, so with (r, s) in place of (p, q). For b = 0 these are q_0 = 0, T1 and T2,
the necessity half of D4.

*Proof.* Let (a, b)(c, d) = 0 with (c, d) != 0. The four halves have real part zero, by positivity alone
(`Tower.re_halves_eq_zero_of_mk_mul_eq_zero` of gororoba-math
`lean/GororobaMath/CayleyDickson/ScaledPairAnnihilator.lean`, sha256
`847113b94821909ac98c8798d2444467ff36a6aac0ad67d38f7134820acad361`, commit `2fbe7781e`, for every level over a
commutative domain with a compatible partial order and nonnegative squares), and |a c| = |d b|, |d a| = |b c|. Write
w(a) = |p ^ q'| for the area the pure parts of the halves of a span. The eigenvalues of L_a^T L_a are N(a) and N(a) +- 2
w(a) (Biss, Christensen, Dugger and Isaksen, Eigentheory of Cayley-Dickson algebras, arXiv 0905.2987, Corollary 7.3 for
q_0 = 0; Proposition 3.10 adds q_0^2 to every eigenvalue, and N(a) grows by the same q_0^2; over R, and a first-order
statement, so it holds over K), and conjugation gives the right multiplications the same bounds. Hence |a c|^2 >= (N(a)
- 2 w(a)) N(c) and |d b|^2 <= (N(b) + 2 w(b)) N(d) <= 2 N(b) N(d), since 2 w(b) <= N(b). The second equation gives the
same with c and d exchanged. The sum of both is N(a) - 2 w(a) <= 2 N(b), and N(a) + 2 w(a) <= 2 N(a), so

N(a)^2 - 4 w(a)^2 <= 4 N(a) N(b).

The left side equals (N(p) - N(q'))^2 + 4 <p, q'>^2 + q_0^2 (2 N(p) + 2 N(q') + q_0^2), a sum of three nonnegative
terms, so each is at most 4 N(a) N(b). The third is at least q_0^2 N(a), which gives L1. The second gives v(<p, q'>) >=
v(a) + v(b), which is L3 by the ultrametric inequality. The first gives v(N(p) - N(q')) >= v(a) + v(b); if v(b) > v(a),
this exceeds 2 v(a), while L1 puts the least valuation of a in p or q', so N(p) and N(q') both have valuation 2 v(a).
The exchange of a and b follows from (b, -a)(c, d) = 0.

The script checks the inequality on 107 zero divisors of A_5 with two nonzero halves. It is sharp in the sizes it
compares: (e_1 + e_10 + t e_8, t e_1) and (e_1 + e_10 + t e_2, t e_1) have nullity 4 at t = 1/10, and with the second
half divided by 1000 both have full rank. It also checks a second route to the spectral bound: the norm defect of the
sedenion product ([verified results](chatgpt-archive-verified-results.md)) is 4 f
with f = -<u, [w, y, z]> / 2, for the pure parts u, w and y, z of the halves of the two factors, on the
7^4 basis quadruples, an alternating form, so |f| <= |u ^ w| |y ^ z|. An adversarial reader of this note proposed the
bound.

*Machine-checked form.* gororoba-math `lean/GororobaMath/CayleyDickson/LevelFiveNormLaw.lean`, sha256
`8581ab6b519b30d9c9484b76510fee39288ddbb9a9a9aebf88e34fdd58e8091a`, commit `06c14220b`, on the axioms propext,
Classical.choice and Quot.sound. `Tower.sq_dot_mul_sub_le` proves the
spectral bound over every linearly ordered commutative ring without an eigenvalue: for a = (p, q) and c = (g, h) with p
pure, (|a c|^2 - |a|^2 |c|^2) / 2 is <h p, q g*> - <p g, h* q>, a form linear in q that vanishes at q = 1 and, by
flexibility, at q = p, so q may be replaced by its part orthogonal to both. The sum of the bounds for a and for b is
`Tower.dot_le_add_of_mul_eq_zero`,

N(a) - N(b) <= 2 w(a) + 2 w(b),

with equality at (e_1 + e_10 + t e_8, t e_1) and at (3 e_1 + e_10, e_2 + e_9). The displayed law is
`Tower.sq_dot_sub_le_of_mul_eq_zero`; L1 (in the sharper
form below), L2 and L3 are `Tower.val_re_le_nrm_of_mul_eq_zero`,
`Tower.nrm_eq_of_mul_eq_zero` and `Tower.exists_ne_val_mul_le_of_mul_eq_zero`, `Tower.mk_swap_mul_eq_zero` exchanges a
and b, as (b, a)(c, -d) = 0, and the
algebraic part of Corollary 3 of D4 is `Tower.halves_of_mk_mul_mk_eq_zero`; D4 names the theorem of its valuation part.

*A sharper form of L1, L1'.* Let b' = (r, s') be b without its coordinate s_0. For every zero divisor

q_0^2 <= N(b') + 2 w(b) <= 2 N(b'),

so L1' holds: v(q_0) >= v(b') and, by the exchange, v(s_0) >= v(a'). L1 allows v(q_0) = v(s_0) < v(b'); L1' does not.
Proof: let e = e_8. The form of the last paragraph is linear in q and vanishes at q = 1, so <a c, e c> = q_0 N(c), and
by conjugation <d a, d e> = q_0 N(d). With a c = -d b and d a = b c the sum is

q_0 (N(c) + N(d)) = <b c, d e> - <d b, e c>.

The part s_0 e of b adds s_0 (<e c, d e> - <d e, e c>) = 0, so b may be replaced by b'. Each of the two terms is at most
(N(b') + 2 w(b))^(1/2) |c| |d|, and 2 |c| |d| <= N(c) + N(d). The first bound is an equality at every a = e_1 + (s + t)
e_8 + e_10, b = s e_2 + t e_9, each in the basis of A_4, with s t >= 0, where N(b') = s^2 + t^2 and w(b) = s t, and both
are at s = t. With m = s + t these are zero divisors by D6: G(z) = m^2 ((s - t)^2 - 2 (s^2 + t^2) + m^2) = 0. The first
reader of the Lean modules conjectured q_0^2 <= 2 N(b') from a numerical search. In the module above this is
`Tower.re_sq_le_of_mul_eq_zero`, with `Tower.re_sq_le_two_mul_of_mul_eq_zero`, and `Tower.val_re_le_nrm_of_mul_eq_zero`
states L1'.

*The law with a singular leading residue is not sufficient.* Let v(e) > 0 and x = e_1 + e_18 + e (e_3 + e_19). It meets
L1 to L3 on both sides, and its leading residue e_1 + e_18 is a zero divisor (rank 20). An element with the coordinate
valuations of x has q = s = 0 and <p, r> = p_3 r_3 != 0. Such an element is regular: on the pairs ((c, 0), (d, 0)) it
acts as the sedenion (p, r), which is regular by D4; on the pairs ((0, c), (0, d)) the equation reads c p = d r and d p
= -c r, so N(c) <p, r> = <c p, c r> = -<d r, d p> = -N(d) <p, r> and c = d = 0. The script finds rank 32 at e = 1/1000
and e = -2/7. The example is due to a second adversarial reader. The residue condition alone also admits
e_1 + e_10 + c e_2 with v(c) > 0, which has full rank in A_4 and in A_5. The condition that couples a with b is D6.

**D6. The zero divisors of level 5, exactly [E].** Let K be a linearly ordered field, i a square root of -1 and z = a +
i b the complex coordinates of x = (a, b) with a = (p, q) and b = (r, s). The basis element e_k of A_5 is e_k in a for k
< 16 and e_(k-16) in b for k >= 16. Write z_k = a_k + i b_k for k = 0..15, u for z_1..z_7, m = q_0 + i s_0 for z_8 and y
for z_9..z_15, all products bilinear without conjugation, and

Q = u.u + m^2 + y.y, G = Q^2 - 4 ((u.u)(y.y) - (u.y)^2).

*Theorem.* x != 0 is a zero divisor of A_5(K) exactly when the real parts of a and b vanish and Q(z) = 0 or G(z) = 0.

Q(z) = 0 says N(a) = N(b) and <a, b> = 0. G is the quartic N(a)^2 - 4 w(a)^2 of D5 read at the complex point z in place
of the real point a: at b = 0 it is that quartic, whose zeros are the zero divisors of A_4. For b != 0 both of its parts
mix the coordinates of a with those of b, which is what L1 to L3 miss: e_1 + e_18 + e (e_3 + e_19) has Q = 2 i e^2 and G
= -4 e^4. Over R the theorem was in this workspace before this note ([the Pfaffian
factorization](../../evidence/a5-stiefel-pfaffian-germs/README.md), the paragraph after
Theorem 1, det L_x = N^4 |Q G|^4), and the degree-14
factor of Koebisu (arXiv 2608.08232) equals N |Q G|^2 there; an earlier text of this note called the coupling condition
unknown and overlooked it. New here are the ordered field and what follows.

*Proof over K.* The real parts of a zero divisor vanish by D5, so let them vanish. The determinant of L_x over the
algebraic closure of K is N^4 (Q G)(z)^2 (Q G)(z')^2 with z' = a - i b and N = N(a) + N(b) != 0. For c, d in K, c + i d
= 0 forces c^2 + d^2 = 0 and c = d = 0, so z and z' give the same two pairs of equations over K.

*Corollary 1.* With f = u + i y and g = u - i y, G = (f.f)(g.g) + 2 m^2 (f.g) + m^4. If the real parts of q and s vanish
as well, then m = 0, and x is a zero divisor exactly when one of the three pairs

(a, b), (p - s, q + r), (p + s, r - q)

is orthogonal with equal norms, (0, 0) included. For the two pairs of octonions this says, by the criterion for A_4 in
D4: the pair is zero, or it is a zero divisor of A_4.

*Corollary 2.* Let K be real-closed with a surjective convex valuation v, and prescribe valuations of the coordinates of
p, q, r and s, inf for the real ones and finite for at least one. They are those of a zero divisor exactly when T1 and
T2, read for vectors of 14 coordinates, hold for the pure coordinates of (p, q) and those of (r, s), or there are
vectors mu and nu in (Gamma u {inf})^7 that satisfy T1 and T2, or are both inf throughout, with

- mu_i = min(v(p_i), v(s_i)) where the two differ, and any mu_i >= v(p_i) where they agree;
- nu_i the same for q_i and r_i.

The first alternative is the case Q(z) = 0. The proof of D4 holds for any number of coordinates, so with q_0 and s_0 as
a fifteenth pair it describes the vectors of Q(z) = 0 for every q_0 and s_0.

Proof: a difference of two elements has exactly these valuations, each choice of mu_i is met by some p_i and s_i of the
prescribed valuations with a given difference, and the proof of D4 builds the pair of differences. The sign of s and of
q does not enter, so (p + s, r - q) adds no pattern. For x = e_1 + e_18 + e (e_3 + e_19) no coordinate of p meets one of
s and none of q meets one of r, so mu and nu are the valuations of p and r; they fail T2 at i = 3, as (a, b) does. The
freedom at equal valuations is needed: p = e_1 + e_2, q = 0, r = s = e_1 is a zero divisor through (p - s, q + r) =
(e_2, e_1), while (a, b) and the vectors mu and nu of least valuation both fail T2 at i = 1. The same cancellation at a
finite valuation gives p = e_1, q = (e - 1) e_3, r = e_3, s = e_1 - e e_2, with differences of valuation v(e) and
Q(z) != 0; elements of the same valuations are zero divisors without it.

*Corollary 3.* For a zero divisor put X = p ^ q' - r ^ s' and Y = p ^ s' + r ^ q'. Then

|N(a) - N(b)| <= 2 |X| and |<a, b>| <= |Y|.

Proof: both left sides vanish when Q(z) = 0. When G(z) = 0, Q^2 = 4 (u ^ y).(u ^ y) with u ^ y = X + i Y. Put A = N(a) -
N(b) and B = 2 <a, b>. The real part reads A^2 - 4 |X|^2 = B^2 - 4 |Y|^2 and the imaginary part A B = 4 <X, Y>, so A^2
B^2 <= (4 |X|^2)(4 |Y|^2), and the two equal differences are not positive. The first inequality implies the law N(a) -
N(b) <= 2 w(a) + 2 w(b) of D5. The first
reader of the Lean modules stated both inequalities.

When Q(z) != 0, the real part itself is a further condition: (N(a) - N(b))^2 - 4 |X|^2 = 4 (<a, b>^2 - |Y|^2), and both
sides are at most 0. So |Y|^2 <= <a, b>^2 + |X|^2 and 4 |X|^2 <= (N(a) - N(b))^2 + 4 |Y|^2, and in valuations v(Y) >=
min(v(<a, b>), v(X)) and v(X) >= min(v(N(a) - N(b)), v(Y)), with v(X) the least valuation of a coordinate of X. The
regular element e_1 + e_8 + (1/29) e_24 + (41/29) e_26, of rank 32 with X = 0, meets the two inequalities of the
corollary and breaks this one: |Y| = 41/29 and <a, b> = 1/29. A reader of the same modules stated the consequence.

*Corollary 4.* Put M = N(p) + N(q') - N(r) - N(s'), mu = q_0^2 - s_0^2, nu = 2 q_0 s_0, alpha = <p, r> - <q', s'>,
beta = <p, s'> + <r, q'> and kappa = <p, r> + <q', s'>. For a zero divisor with Q(z) != 0,

mu^2 + 2 mu M <= nu^2 + 4 nu kappa + 4 alpha^2 + 4 beta^2.

If v(b) > v(a), then v(q_0) + v(a) >= min(v(s_0) + v(a), v(alpha), v(beta)). In coordinates, with i from 1 to 7:
v(q_0) + v(a) is at least the least of v(s_0) + v(a) and the sums min(v(p_i), v(q_i)) + min(v(r_i), v(s_i)).

Proof: G(z) = 0, and the real part of G is the left side minus the right side plus the squares of N(p) - N(r) - N(q') +
N(s') and of 2 (<p, q'> - <r, s'>). For the valuations, v(b) > v(a) gives N(a) > N(b), so Q(z) != 0. Suppose that
v(q_0) + v(a) is less than the minimum. Then mu > 0 has valuation 2 v(q_0), and M > 0 has valuation 2 v(a) by L2. The
left side is at least 2 mu M > 0, so its valuation is at most 2 v(q_0) + 2 v(a). Each term on the right has a larger
one, since the supposition gives v(s_0) > v(q_0), while v(s_0) >= v(b) > v(a) and v(kappa) >= v(a) + v(b).

*Corollary 5.* Let the coordinates of p, q', r and s' vanish outside two indices i != j, and leave q_0 and s_0 free.
Then

G(z) = (m^2 + (u_i + y_j)^2 + (u_j - y_i)^2) (m^2 + (u_i - y_j)^2 + (u_j + y_i)^2).

Let K be real-closed with a surjective convex valuation v. Valuations of the ten coordinates, not all inf, are those of
a zero of G exactly when there are values mu_1, mu_2, nu_1, nu_2 such that (v(q_0), mu_1, mu_2) and (v(s_0), nu_1, nu_2)
satisfy T1 and T2 or are both inf throughout, with

- mu_1 = min(v(p_i), v(q_j)) where the two differ, and any mu_1 >= v(p_i) where they agree;
- mu_2, nu_1 and nu_2 the same for (p_j, q_i), (r_i, s_j) and (r_j, s_i).

The vectors of Q(z) = 0 are those of Corollary 2, so this is the exact list on the plane, for every q_0 and s_0.

Proof: u ^ y has the one coordinate u_i y_j - u_j y_i, so G is the product of Q + 2 (u_i y_j - u_j y_i) and Q - 2 (u_i
y_j - u_j y_i), which are the two sums of squares. The first vanishes exactly when the real vectors (q_0, p_i + q_j,
p_j - q_i) and (s_0, r_i + s_j, r_j - s_i) are orthogonal with equal norms. The proof of D4 gives such vectors for all
valuations that satisfy T1 and T2, and the four pairs of coordinates are disjoint, so the proof of Corollary 2 finds
each pair from its sum or difference. The second factor exchanges the signs of q' and s' and adds no pattern. A reader
of this note stated the corollary.

For v(p_1) = v(q_0) = v(s_2) = 0 < v(s_0) and the other valuations inf, mu_1 = nu_1 = 0 and mu_2 = nu_2 = inf, so T2
compares v(s_0) with 0 and fails: no zero of G has these valuations. The balanced element of Corollary 3 has v(s_0) = 0
as well, and there the corollary does not decide the element: e_1 + e_8 + e_24 + e_26 has the same valuations and G = 0.

*For every vector.* If x is a zero divisor, then for Q or for G, in the real part and in the imaginary part alike, the
least valuation of a monomial in the 30 real coordinates is attained at least twice or is inf. This is not sufficient:
for e_1 + e_18 + e (e_3 + e_19) the least monomials of Re G are p_1^4, r_2^4 and -2 p_1^2 r_2^2, those of Im G are 4
p_1^2 p_3 r_3 and -4 r_2^2 p_3 r_3, and every element with these valuations is regular by Corollary 2. More holds: the
least terms of both parts of Q, or those of both parts of G, have a common zero with nonzero coordinates in the residue
field. K is real-closed, so its positive elements form a divisible group and v has a multiplicative section t on them.
Divide each nonzero coordinate c by t(v(c)); the residues are nonzero, and the residue of a part of Q or G divided by t
of its least valuation is the sum of its least terms at these residues.

*The conditions before Corollary 4 do not suffice together.* Let e be positive with v(e) > 0 and

x = e_1 + e_10 + e (e_8 + e_19 + e_28), so p = p_1 e_1, q = q_0 + q_2 e_2, r = r_3 e_3, s = s_4 e_4.

An element with the coordinate valuations of x has these five coordinates, p_1 and q_2 of valuation 0 and the others of
valuation v(e). L1' reads v(e) >= v(e), L2 holds, and L3 has no finite term. In Corollary 3 the bivector X has the
coordinates p_1 q_2 and -r_3 s_4, of valuations 0 and 2 v(e), Y has p_1 s_4 and r_3 q_2, of valuation v(e), on other
pairs of indices, and <a, b> = 0; the four inequalities hold at x itself. The imaginary parts of Q and G have no term,
and the least terms of Re G are p_1^4, q_2^4 and -2 p_1^2 q_2^2, with a common zero at p_1 = q_2. Yet z has u.y = 0 and
a real m = q_0, so

G(z) = q_0^4 + 2 q_0^2 (p_1^2 + q_2^2 - r_3^2 - s_4^2) + (p_1^2 - q_2^2 - r_3^2 + s_4^2)^2 > 0,

since r_3 and s_4 are infinitesimal beside p_1 and q_2. For the same reason Q(z) > 0, and every such element is regular;
the script finds rank 32 at e = 1/1000, and a rank below 32 once e_8 is removed. The least terms of G form a square,
which vanishes without a change of sign, so the next term decides. Corollary 4 excludes x, since alpha = beta = s_0 = 0
there and q_0 != 0.

*All of the conditions together do not suffice.* Let e be positive with v(e) > 0 and

x' = (1 - 5 e / 4) e_1 - e^2 e_8 + e_10 + e (e_17 + e_24), so p = p_1 e_1, q = q_0 + q_2 e_2, r = r_1 e_1, s = s_0.

Put P = p_1 + i r_1. Then u.y = 0 and

G(z) = (m^2 + (P + q_2)^2) (m^2 + (P - q_2)^2).

A factor vanishes only for m = +-i (P +- q_2), so G(z) = 0 forces |q_0| = |r_1| and |s_0| = |p_1 +- q_2|. The real part
of Q(z) is p_1^2 + q_2^2 + q_0^2 - r_1^2 - s_0^2. An element with the coordinate valuations of x' has v(q_0) = 2 v(e)
and v(r_1) = v(e), and p_1 and q_2 of valuation 0 with r_1 and s_0 smaller; so neither form vanishes and it is regular.
The element x' meets L1', L2 and L3, the four inequalities of Corollary 3, and Corollary 4, where v(q_0) = 2 v(e) is at
least v(s_0) = v(e). The least terms of Re G add to (p_1^2 - q_2^2)^2 and those of Im G to 4 p_1 r_1 (p_1^2 - q_2^2), so
the monomials are matched, and p_1 = q_2 is a common zero with nonzero coordinates. The script finds rank 32 at e =
1/1000 and a singular element at |q_0| = |r_1|. Corollary 5 excludes x' as well: T1 needs mu_1 = v(e), and the sums of
T2 are then 3 v(e), 2 v(e) and inf. Once the least terms cancel, the size of p_1 - q_2 is a new unknown, here mu_1,
which the conditions on the coordinates do not see.

The theorem, Corollary 1 and Corollary 2 are `Tower.mk_isLeftZeroDivisor_level_five_iff`,
`Tower.mk_isLeftZeroDivisor_level_five_iff_of_re_eq_zero` and `Tower.exists_isLeftZeroDivisor_level_five_val_iff` of
gororoba-math `lean/GororobaMath/CayleyDickson/LevelFiveCriterion.lean`, sha256
`f86038458a935178c499996a3f63f017bf1fc768555ed8aebc2b9ecfe2f75be4`, commit `06c14220b`, on the same three axioms.
Corollary 3, its condition from the real part, the two forms of Corollary 4 with alpha and beta, the condition for every
vector and the regular elements with the valuations of x are `Tower.sq_sub_le_and_sq_dot_le_of_mul_eq_zero`,
`Tower.sq_sub_sub_wedgeSubSq_eq_of_mul_eq_zero`, `Tower.re_sq_sub_mul_le_of_mul_eq_zero`,
`Tower.val_re_mul_nrm_le_of_mul_eq_zero`, `Tower.monomialBalanced_of_mul_eq_zero` and
`Tower.mk_mk_mul_ne_zero_of_dot_eq_zero` in `LevelFiveNecessaryConditions.lean` beside it, sha256
`9ef3f482f87c63990651c268356df7bfdbd0a5c782199100d838e4c74e21f017`, commit `88b6dc04e`, on the same axioms; the
regularity of the elements with the valuations of x' has the written proof above. The script compares the theorem with
exact rank on 51 kernel elements, 51 neighbors and 19 named elements, one of which meets G = 0 and fails the real part
alone, and evaluates G by both formulas. It checks the sharper L1 and Corollary 3 on the 51 kernel elements, with a
regular element that breaks each one alone, the two inequalities from the real part on the zeros of G among its cases,
with a regular element that breaks each one alone, Corollary 4 on the zero divisors among its cases with Q(z) != 0, and
the identity behind it on the 49 neighbors and the 18 named elements whose halves have real part 0, and the product of
Corollary 5 on 40 elements of the plane.

Novelty bound: T1 is positivity of sums of squares in an ordered valued field, T2 is the real, sign-aware form of
Kapranov's theorem (Einsiedler, Kapranov and Lind, arXiv math/0408311) for the hypersurface sum a_i b_i = 0, and the
zero-divisor locus is the cone over the Stiefel manifold V_2(R^7); D4 is the coordinatewise real tropicalization of
that cone, inside the framework of Jell, Scheiderer and Yu (Real tropicalization and analytification of semialgebraic
sets, arXiv 1810.05132). Searches of 2026-12-25 in zbMATH, arXiv and OpenAlex (tropical, valuation or non-Archimedean
with sedenion or Cayley-Dickson; tropicalization of Stiefel manifolds) return no statement of D4, and Mathlib at
`3b556f81` holds no surreal or sedenion module [R]. The statement is elementary, and absence from these indexes is no
proof of priority. D5 is a short consequence of the published spectrum in Corollary 7.3; searches of the same day in
arXiv and OpenAlex for norm bounds and eigenvalues in Cayley-Dickson algebras return no statement of it, and Koebisu
(arXiv 2608.08232), who factors the determinant of L_x in dimension 32, states bounds on that determinant and none on
the halves. D6 over R is a rewording of the factorization cited there, and its corollaries are elementary from it; no
search for them was run beyond the ones above. D4 is not a transfer from R in the language of ordered fields, since it
speaks of v. In the language with a valuation, such statements transfer between real-closed fields with nontrivial
convex valuations by the quantifier elimination of Cherlin and Dickmann (Real closed rings II, 1983; read here only
through its citation in Jell, Scheiderer and Yu, Theorem 6.2). D4 is not the residue base change, since T1 and T2
constrain coordinates below the leading residue.

## Verdicts of the screen

One reader ruled each of the 1,122 candidates, with exact assertions in a private check file where a computation decides
it; a ruling marked recalled rests on memory of the source [R]. A second reader, blind to the first, ruled the 260 rows
on the numbers, the algebras and the formulas that the first called holding or failing. The two agree on 232; the other
28 were settled against the text of the row. The definitions, attributions and objections have one reader.

| Kind | Rulings after both readings |
|---|---|
| On the numbers (101) | published 55, holds 12, in part 8, fails 19, vague 7 |
| On algebras over them (123) | published 53, holds 42, in part 3, fails 13, vague 10, undecided 2 |
| Formulas and values (418) | published 77, holds 105, in part 51, fails 52, vague 56, undecided 77 |
| Definitions (361) | well-defined 130, repairable 96, undefined 135 |
| Attributions (62) | correct 39, unverifiable 17, misstated 5, misattributed 1 |
| Objections from pasted reviews (57) | sound 19, partly 9, unsound 5, vague 24 |

A holding row states what the screen wrote down, which for some rows is an error of the archive together with its
correction.

Rulings that recur: the birthday of 1/2 is 2; the product of surreal numbers is associative, so every associator the
archive writes for it vanishes; the sedenions are not a division algebra and flexibility alone does not give
power-associativity. The readers named 15 holding rows as possibly outside the textbooks. On reading, 13 are a standard
fact, an elementary identity, or true by the definition they introduce, and one more (a bound 2|c|^2 <= |e|^2 on an
idempotent c of a commutative algebra with an associative positive form) has a two-line proof: e - c is an idempotent
orthogonal to c. The last, det L_x = N^4 (N^2 - 4W)^2 on the sedenions with W = |a|^2 |b|^2 - <a, b>^2 for the pure
parts a and b of the halves, is Theorem 3.7 of Koebisu, Determinant Factorization for Left Multiplication in the
Sedenions (arXiv 2512.13002). So the readers found no archive statement that is both true and new; statement D4 comes
from the decomposition above.

The screen's prediction, written before any model read, set 10 of the 13 surreal statements of the earlier audits as
its recovery bar. A match on wording finds 3, so the recovery prediction is not met; a keyword match by subject, built
after that miss and therefore exploratory, finds 10. The count of new archive statements that are neither transfers nor
residue base changes is 0, inside the predicted 0 to 3.

### The paragraphs without notation

The screen left out 7,471 distinct paragraphs that hold the word and no notation (1.95 MB) and the model thoughts, 203
distinct paragraphs. The rule was written before any reading: screen the 7,471 exactly when a random 200 of them yield a
precise mathematical statement whose subject the 1,122 candidates lack. One Haiku reader took the 200, all 203
paragraphs of model thoughts and 12 paragraphs of known candidates in one shuffled order under blind numbers; the
session read the 200 in full as well, not blind to the reader's answers [R]. The reader named all 12 known ones, 4 of
the 200 and 19 of the 203. The 4 are three numbers from undefined physics models and one entry attached to the wrong
paragraph; the second reading finds no precise statement in the 200. The 19 restate standard facts (algebras over No are
division algebras up to the octonions, No is real-closed) or basis products of sedenions; one subject, the algebraic
closure of No[i], is absent from the 1,122 candidates and stands in every textbook. So the other 7,271 stay unscreened:
with 0 of 200, at most 1.5 percent of the 7,471 (one-sided 95 percent bound), about 111, hold such a statement. The 12
known paragraphs carry notation, so they measure the reader on that kind of text and not on plain prose.

## Open

- An exact list of the coordinate valuation vectors of the elements of A_5(K) with G(z) = 0 and q_0 or s_0 different
  from 0, outside the planes of Corollary 5 of D6. D6 decides each element, its Corollary 2 each vector with q_0 = s_0 =
  0 and each vector of Q(z) = 0. L1', L2, L3, the four inequalities of Corollary 3, Corollary 4 and a common zero of the
  least terms are necessary and together not sufficient, by the element x' of D6.
- An exact list of the coordinate valuation vectors of vanishing products in A_4(K). The conditions of Corollary 3 of
  D4, with the terms of each coordinate and with signs, are not sufficient.
- The code blocks and the message metadata of the export stay unread for this word, by the scope of the survey
  (mathematics, no code), and 7,271 of the paragraphs without notation stay unscreened, by the rule above.
