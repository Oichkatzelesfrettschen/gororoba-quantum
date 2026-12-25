# Surreal numbers: the exact core, the archive claims placed on it, and four derived statements

The owner's ChatGPT export of 2026-10-27 uses the word "surreal" in 302 conversations. This note fixes the part of that
material that is mathematics: the surreal numbers built from their definitions with exact checks, a ruling on each
construction the archive builds on the word, the verdicts of a screen of the mathematical passages, and four statements
derived from the core. The checks are [scripts/surreal_core.py](../../../scripts/surreal_core.py) and
[scripts/surreal_derive.py](../../../scripts/surreal_derive.py) with
[their test](../../../tests/scripts/test_surreal_core.py). Evidence classes: [E] exact computation or written proof
here, [P] published theorem, [R] record of a count that the public tree cannot replay.

## Sampling

The export holds 32,018 occurrences of the word: 25,616 in message text (20,241 assistant, 5,375 user), 3,193 in model
thoughts, 3,199 in message metadata and 10 in titles [R]. 22,922 of the message-text occurrences fall in 2025-02 to
2025-04. The screen read, by message, every paragraph with mathematical notation that holds the word or stands within
two paragraphs of one that does, and every such paragraph of a message with three or more passages of surreal-number
vocabulary: 12 slices of that core (2.36 MB), 9 slices of the remaining notation (1.61 MB) and 10 slices of text the
user pasted (1.75 MB). Left unread: paragraphs without notation (1.95 MB), code blocks (490 blocks), model thoughts and
metadata. One Haiku call per slice named 1,122 distinct candidates (101 on the numbers, 120 on algebras over them, 418
formulas and values, 361 definitions, 62 attributions, 57 objections from pasted reviews) [R]. Conversation text and
titles stay private; this note paraphrases.

## The core, from the definitions

1. **Forms.** A form is a pair {L | R} of sets of earlier forms; it is a number when no member of L is at least any
   member of R. The order is one recursive rule: x <= y exactly when no left option of x is >= y and no right option of
   y is <= x. Sum, negation and product are the recursive definitions of Conway (On Numbers and Games, chapter 0).
   `surreal_core.py` implements them on finite forms; {-1 | 1} = 0, {1 | 1} is not a number, 1/2 + 1/2 = 1 and
   2 * 1/2 = 1 hold by evaluation of the definitions [E].
2. **Values and simplicity.** A number form equals the simplest number between its options: the one of least birthday.
   Day n creates exactly 2^n numbers for n >= 1, and the numbers of all finite days are the dyadic rationals; the
   census through day 10 and the agreement of form arithmetic with rational arithmetic on every pair of numbers born
   by day 2 are checked [E].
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
   (docs/evidence/a5-zero-product-jets, "Valued coefficients"). Statement D4 below is the first statement here about
   the valuation that is neither of those.

## The constructions the archive builds on the word

| Construction | Earliest formula | Ruling | Reduces to |
|---|---|---|---|
| Surreal tensor | a named symbol without entries; later a trigonometric polynomial T(x) | undefined as written; repairable as a tensor with entries in No or in a Hahn field | D3: its rank is the border rank of its standard part |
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

**D2. The archive's entropy formulas [E].** S(A_x) = x 2^-x ln 2 is one term of the entropy of the uniform
distribution on the 2^x basis elements of A_x. S(A_(x-1)) - S(A_x) = (x - 2) 2^-x ln 2; the archive's value for large x,
about -2^-x ln 2, agrees at x = 1 alone and has the wrong sign from x = 3 on. The recursion S_(n+1) = S_n / 2 + f(n) has forward difference -S_n / 2 +
f(n), so its continuum form carries the forcing f, not f'.

**D3. Rank of a tensor with surreal entries [P, transfer form E].** Let v be nontrivial. For a real tensor T, the border rank of T equals
the least rank over K of a K-tensor whose entries differ from those of T by infinitesimals. Proof: "some tensor of rank
at most r lies within e of T" is a first-order formula in e with real parameters, and R is an elementary substructure
of K (Tarski); read it at one positive infinitesimal e in one direction and at every real e > 0 in the other. Witness:
W = aab + aba + baa has rank 3, and omega((a + eps b)^3 - (a - eps b)^3) / 2 = W + eps^2 bbb is a sum of two rank-one
tensors with hyperdeterminant 4 eps^2 > 0. This is the epsilon-definition of border rank (Bini, Capovani, Lotti and
Romani 1979; Lehmkuhl and Lickteig 1989) read in a real-closed field.

**D4. Valuations of a sedenion zero divisor [E].** Input: x = (a, b) in A_4 over a formally real field is a zero
divisor exactly when a and b are pure octonions with <a, b> = 0 and N(a) = N(b) != 0 (Moreno 1998; checked here
against exact rank on 400 rational samples, with nullity 0 or 4, and on five kinds of near miss at 60 points of the
cone, each of full rank, one of them with orthogonality alone broken). Write alpha_i = v(a_i) and beta_i = v(b_i),
i = 1..7; the real coordinates a_0 and b_0 are 0.

*Theorem.* A pair (alpha, beta) of vectors in (Gamma u {inf})^7 is the coordinate valuation vector of a zero divisor
of A_4(K) exactly when (T1) min alpha = min beta < inf and (T2) the minimum of alpha_i + beta_i over i is attained at
least twice or is inf.

*Proof.* Necessity: v is convex and squares are positive, so 0 < a_j^2 <= sum a_i^2 <= 7 max a_i^2 gives
v(N(a)) = 2 min alpha, and N(a) = N(b) gives T1; the ultrametric inequality on sum a_i b_i = 0 gives T2. Sufficiency:
take any a_i and b_i of the prescribed valuations, 0 where the valuation is inf. If the minimum e of alpha_i + beta_i is
finite, attained on S with |S| >= 2, fix p in S, choose signs with a_i b_i > 0 on S \ {p}, and replace b_p by
-(sum over i != p of a_i b_i) / a_p, of valuation e - alpha_p = beta_p. Scale b by lambda = sqrt(N(a) / N(b)), which
exists in K, is positive and has valuation 0 by T1; the scaling keeps <a, b> = 0 and every beta_i. The script builds
the pair in normal forms for 255 random patterns with valuations 0 to 3 or inf and checks both failure directions.

*Corollary 1.* The two octonion halves of a zero divisor of A_4(K) have equal valuation: no zero divisor mixes
Archimedean classes between its halves. Proposed reading: this is one specification of the non-Archimedean
stratification that gororoba-open claim C-1521 leaves untested; that claim's own text fixes no such specification.
Inside a half every pattern T2 allows occurs: (1 - eps^2) e_1 + 2 eps e_2 + (1 + eps^2) e_11 is a zero divisor with
coordinates of valuation 0, 1 and 0.

*Corollary 2.* The law stops at level 4 in this form: (z, 0) is a zero divisor of A_5 for every sedenion zero divisor
z, so the sedenion halves of a zero divisor of A_5 need not have equal valuation.

Novelty bound: T1 is positivity of sums of squares in an ordered valued field, T2 is the real, sign-aware form of
Kapranov's theorem for the hypersurface sum a_i b_i = 0, and the zero-divisor locus is the cone over the Stiefel
manifold V_2(R^7); D4 is the coordinatewise real tropicalization of that cone, inside the framework of Jell, Scheiderer
and Yu (Real tropicalization and analytification of semialgebraic sets, arXiv 1810.05132). Searches of 2026-12-25 in zbMATH and arXiv (tropical with
sedenion or Cayley-Dickson; Cayley-Dickson with valuation, non-Archimedean or surreal) return no statement of it [R].
It is not a transfer from R in the language of ordered fields, since it speaks of v; in the language of ordered fields
with a valuation it holds in every real-closed field with a nontrivial convex valuation at once (completeness of that
theory, Cherlin and Dickmann, recalled and not opened). It is not the residue base change, since T1 and T2 constrain
coordinates below the leading residue. An independent hostile read re-derived the input criterion by exact expansion
and upheld the theorem with the two repairs carried above (the zero real coordinates, elements in place of monomials).

## Verdicts of the screen

One reader ruled each candidate, with exact assertions in a private check file where a computation decides it; no
second reader re-ran the rulings, and a ruling marked recalled rests on memory of the source [R]. 1097 of 1,122
candidates carry a ruling; the remaining 25 were not reached.

| Kind | Rulings |
|---|---|
| On the numbers (101) | published 55, holds 12, in part 8, fails 20, vague 6, undecided 0 |
| On algebras over them (123) | published 53, holds 43, in part 1, fails 15, vague 9, undecided 2 |
| Formulas and values (418) | published 75, holds 104, in part 39, fails 61, vague 48, undecided 66 |
| Definitions (361) | well-defined 130, repairable 96, undefined 135 |
| Attributions (62) | correct 39, unverifiable 17, misstated 5, misattributed 1 |
| Objections from pasted reviews (57) | sound 19, partly 9, unsound 5, vague 24 |

Rulings that recur: the birthday of 1/2 is 2; the product of surreal numbers is associative, so every associator the
archive writes for it vanishes; the sedenions are not a division algebra and flexibility alone does not give
power-associativity. The readers named 15 holding rows as possibly outside the textbooks. On reading, 13 are a standard fact, an elementary
identity, or true by the definition they introduce, and one more (a bound 2|c|^2 <= |e|^2 on an idempotent c of a
commutative algebra with an associative positive form) has a two-line proof: e - c is an idempotent orthogonal to c.
The last is det(L_x)^2 = N^8 (N^2 - 4W)^4 on the sedenions, W = |a|^2 |b|^2 - <a, b>^2 for the pure halves a and b: the
hostile read proves it by exact expansion (L_x^T L_x has eigenvalues N eight times and N +- 2 sqrt(W) four times each),
it is the polynomial form of the input criterion of D4, and its presence in the repositories was not searched.
Statement D4 comes from the decomposition above, not from the archive.

The screen's prediction, written before any model read, named 10 or more of the 13 surreal statements of the earlier
audits as its recovery bar. A match on wording finds 3, so the recovery prediction is not met; a keyword match by
subject, built after that miss and therefore exploratory, finds 10. The count of archive statements that hold and are
neither transfers nor residue base changes is 0 confirmed with the determinant identity as one open lead, inside the
predicted 0 to 3.

## Open

- The coordinate valuation vectors of zero-divisor pairs (x, y) with x y = 0 in A_4(K), and of zero divisors of A_5(K).
- A Lean statement of D4 beside `CayleyDickson/ValuatedTower` in gororoba-math.
- The paragraphs without notation, the code blocks and the model thoughts of the export stay unread for this word.
