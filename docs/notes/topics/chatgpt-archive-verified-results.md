# ChatGPT brainstorm archive: verified results, refuted claims and the reference audit

The owner's ChatGPT export (8,504 conversations, export manifest dated 2026-10-27 UTC) holds raw brainstorms on
moonshine, exceptional algebra, L-infinity algebras, spectral triples and Cayley-Dickson algebras. Four conversations
densest in those topics were checked claim by claim against held primary sources and by computation; every reference
identifier in the whole export was resolved. This note keeps what survived, what failed and why, and the reliability
of the archive's citations. The sibling [persona-corpus report](persona-corpus-verified-results.md) holds the checked
results of an earlier LLM-persona corpus; where the two overlap (L-infinity conventions, Sugawara, Kac determinants)
that note is the home and this one points to it.

Tags: [E] computed (q-series from Eisenstein series, E8 root systems, Cayley-Dickson products through
`gororoba_quantum/cd_core.py`, whose basis and sign convention fix every Cayley-Dickson count and defect below; each
[E] value comes from the script its section names, else from [scripts/chatgpt_archive_checks.py](../../../scripts/chatgpt_archive_checks.py), which raises when
one fails, and [its test](../../../tests/scripts/test_chatgpt_archive_checks.py) runs in the `tests` check); [T] proved here in a line; [P] a published result, cited by paper and
page; [R] settled by an existing repository note. Each section lists the conversation's checkable claims that
survive and those that fail, and names the claims with no checkable content.

## Reference audit of the whole export

| Identifier | Found | Resolves | Fails |
|---|---|---|---|
| arXiv id | 1,862 distinct | 1,851 exist on arXiv | 11 nonexistent ids |
| DOI | 1,874 distinct | 1,237 through Crossref, 340 more through doi.org (DataCite DOIs, URL suffixes removed) | 219 dead, 20 placeholders (10.12345/..., zenodo.1234567), 58 cut by the extractor at a parenthesis |

An identifier that resolves is not yet a correct citation. In the "Sedenion Research Articles" conversation all 12
arXiv ids exist, yet six carry a wrong title or a false description of the paper's content, and two cited works are
fabricated by attaching a new title and venue to a real paper or a reused DOI. The six: 0804.3416 (a fabricated
subtitle), math/0703745 (a wrong title), 2307.02505 ("and Quarks" added; the paper treats leptons only), 2208.03285
(described as hypercomplex neural networks; it reviews end-to-end deep learning in high-energy physics), 2410.14267
(described as Monster-related; it names the Monster only in a list of examples) and hep-th/9912113 (the same, in one
background sentence). The two fabrications: an "Oberwolfach 2023" title over arXiv 1003.0429, and a "Modular Forms in
Twisted Algebras" title carrying the DOI of a 2018 Burdik-Catto paper. A citation from the archive counts
only after the resolved title and the cited content are checked against the paper itself.

## Monstrous Moonshine and Pulsars (2025-02-18)

Survives:
- The j-function coefficients 744, 196884, 21493760, 864299970 from j = E4^3 / Delta, and McKay's decompositions
  196884 = 1 + 196883 and 21493760 = 1 + 196883 + 21296876, matching Conway and Norton, Monstrous Moonshine, Table 1
  (p. 324) and p. 309. [E][P] They serve as a known-good q-series test vector and carry no research content here.

Fails:
- The j-coefficients are not irreducible degrees of the Monster; McKay-Thompson series begin at q^-1 and their
  coefficients are character values.
- The Monster Lie algebra is graded by the even unimodular Lorentzian lattice II_{1,1}, not by the Leech lattice, and
  the bracket the conversation gives is the Virasoro relation. [P] Borcherds' 1992 paper is "Monstrous moonshine and
  monstrous Lie superalgebras"; the conversation misnames it and invents a co-author.
- The Rademacher sum is ill-formed and the stated asymptotic drops the 4 pi in the exponent.
- Lin, "Topological modularity of Monstrous Moonshine" (arXiv 2207.14076), treats moonshine and topological modular
  forms and contains no black-hole or neutron-star content; the cited Ng paper contains no modular forms; a 2008
  "Smallest Black Hole" paper and its venue resolve nowhere.
- The "sedenionic j-function" has no definition, its "Monster alignment" consists of coefficients entered by hand, and
  pulsar, gravitational-wave and spin-foam moonshine define no observable.

## E7 E8 Algebra Amplification (2025-02-19)

Survives:
- e8(-24) contains e7(-25) + sl(2, R) as a subalgebra and decomposes under it as (133, 1) + (1, 3) + (56, 2),
  248 = 133 + 3 + 112, from Dray, Manogue and Wilson (arXiv 2401.10534, abstract and pp. 1-3). [P] Recomputed: the E8 roots split 126 / 2 / 112 by inner product 0 / plus or minus 2 /
  plus or minus 1 with a fixed root, and 126 + 7 = 133, 2 + 1 = 3. [E]
- E4 / eta^8 = j^(1/3) exactly, as the cube root with leading term q^(-1/3): Delta = eta^24 and j = E4^3 / Delta give
  it, and the coefficients 1, 248, 4124, ... cube to 1, 744, 196884, .... [E]
- The quantum trigonometric Calogero-Sutherland ground-state and excitation formulas: the general formula, eq. (15)
  of Fernandez Nunez, Garcia Fuertes and Perelomov's E7 paper (arXiv math-ph/0507015), evaluated on E8 data,
  reproduces the conversation's E8 coefficient list; their E8 paper is arXiv 0806.1011. [P][E]
- McKay's question relating E8, E7, E6 to the Monster, the Baby Monster and the Fischer group Fi24 is a real open
  problem, listed as problem (10) in Borcherds' "Problems in moonshine" (zbMATH 1077.11503), which names Fi24 and
  Fi24.2. [P]

Fails:
- The magic-square rows are shifted: e6 sits at C (x) O, e7 at H (x) O, e8 at O (x) O, and Dray-Manogue-Wilson build e8
  over O' (x) O. H3(O) is the Albert algebra, whose derivation algebra is f4, not e6.
- E7 has 126 roots, not 133; j(i) = 1728, not 1; the E8 level-1 character is j^(1/3), not j - 744.
- The stated E7 Calogero-Sutherland Hamiltonian, ground state and spectrum, the Freudenthal product and the cubic norm
  of the triple system are wrong, and the theorems and numerical outputs the conversation generated fail where
  checked (j(i) = 1 against 1728 [E]). Its L-functions, entropies and machine-learning outputs carry no checkable definition.

## L-infinity Algebras and Spectral Triples (2026-07-07 and 2026-07-10)

Survives: the L-infinity conventions once corrected (skew-symmetric l_n of degree 2 - n, Lada and Stasheff, arXiv
hep-th/9209099), Kontsevich formality for every Poisson manifold, the Connes distance formula, the Sugawara central
charge and the Kac determinants. These are recorded in the
[persona-corpus report](persona-corpus-verified-results.md) [R]; two values that report does not list are the
level-2 singular-vector coefficients a = -3/(2(2h + 1)) of (L_-2 + a L_-1^2)|h>, -3/4 at h = 1/2 and -4/3 at
h = 1/16 for c = 1/2, and the Ising embedding levels. [E]

Fails: the Sugawara contraction f^{abc} f^{acd} = +2h delta^{bd} for real antisymmetric structure constants, whose
contraction is negative (-2 delta^{bd} for su(2) with f = epsilon, -4 delta^{bd} = -2h delta^{bd} with long roots of
squared length 2), the value +2h holding only in the i-convention, as the persona-corpus report records; Poincare duality presented as a hypothesis of Connes'
reconstruction theorem (arXiv 0810.2088, Theorem 1.1 does not assume it); global formality called open; the
finite-eigenspace hypothesis of the conformal-net and vertex-algebra correspondence placed on the net rather than on
its representations (the conversation attributes it to Henriques and Tener without a theorem; the attribution is
unverified here).

Survives but nearly empty: the later conversation's chain from a spectral triple through its differential forms to a
strict L-infinity algebra, since every differential graded algebra gives one.

## Sedenion Research Articles (2024-12-08)

Survives: the real papers, nine of them already held and six carrying notes under [papers](../papers/) (Reggiani
2411.18881, de Marrais math/0207003, 0704.0112, math/0703745, 0804.3416, Morier-Genoud and Ovsienko 1003.0429).

Fails: the doubling formula the conversation states breaks octonion norm multiplicativity (x = e1 + e4,
y = e2 + e7 give N(xy) = 8 against N(x)N(y) = 4), its "Prather" variant fails at dimension 4 (x = e0 + e2,
y = e1 + e3 give N(xy) = 0 against 4), and N(xy) = N(x)N(y) across the hierarchy fails at the sedenion zero divisor
(e3 + e10)(e6 - e15) = 0 [E]; "fractal doping" adds to x the multiples phi^-k x, k >= 1, which sum to phi x, so the doped
element is (1 + phi) x = phi^2 x, a scalar rescaling. The de Marrais names agree through dimension 256; "reston" and "dudon" appear in no held source.

## Four conversations dense in display equations (created 2026-03 to 2026-10)

An exploratory batch, with no prediction recorded before it ran. The export was ranked by display equations per
character over the 318 conversations whose assistant text matches the keywords of at least three of seven fields twice
each (Cayley-Dickson and octonions, exceptional algebras, moonshine and the Leech lattice, Clifford and Hurwitz, p-adic
numbers, Kac-Moody algebras, magic squares). The batch takes ranks 1, 7, 8 and 24: of the six among the first 24 that
were created in 2026, the four of moderate length. Ranks 22 and 23, of more than 900,000 characters each, and the 18 of
2024 and 2025 are unread. Its topics are a Dirac operator on the sedenions, box-kite tables, annihilator maps, and a
stability bound for the Navier-Stokes equations. Of 43 checkable claims 36 hold or are published results, one holds in
part and 6 fail; the row-by-row verdicts stay with the owner's private export. Most restate results of this repository.
The [E] values below come from
[scripts/annihilator_differential_checks.py](../../../scripts/annihilator_differential_checks.py) and [its
test](../../../tests/scripts/test_annihilator_differential_checks.py), a second implementation beside the exact checks
of the audit.

Let K = ker L(e1 + e10), of dimension 4, P its orthogonal projector, and d_b = P L_b (I - P) for b in K.

The kernel K, its SU(2) isotropy in G2 and the compressions of left multiplications to it are recorded in
[a5-kernel-bundles](../../evidence/a5-kernel-bundles/README.md); the maps d_b are not found in this repository or in
gororoba-math by keyword search.

Survives:
- d_b has square 0, which holds for any projector, and rank 4 with image K for b != 0 real. Its homology has dimension
  16 - 2 * 4 = 8, and no harmonic vector meets K. At b = e4 - e15 the Laplacian d^T d + d d^T has
  eigenvalues 0, 2, 4 with multiplicities 8, 4, 4, and the next item carries this to every real b with |b|^2 = 2, so
  I - (3/4) Lap + (1/8) Lap^2 is the harmonic projector. [E]
- d_b^T d_b is |b|^2 times one fixed matrix for every real b in K. [E]
- For complex b = (k + e^(i t) k')/sqrt 2 with orthogonal k, k' in K of squared length 2, let s = sin t and let u in
  [-1, 1] be w03 - w12, where w_ij are the coordinates of k ^ k' on the basis e4 - e15, e5 + e14, e6 - e13,
  e7 + e12. Beside 12 zeros the eigenvalues of d_b^H d_b are the roots of x^2 - (6 +- 2 u s) x + 8 (1 - s^2). Two of
  the roots vanish at |s| = 1, so the rank falls from 4 to 2 there for every pair. [E] The conversation gives the case
  u = 0, 3 +- sqrt(1 + 8 s^2).
- For imaginary octonions x, y the anticommutator of L_x and L_(y e8) sends (c, d) to ([x, conj d, y], [y, conj c, x])
  with the associator [ , , ]. [E] The conversation states the first component with the opposite sign.

Fails:
- Three complex structures I, J, K fixed on a basis of K and moved along the orbit of K by G2. The stabilizer su(2) of
  e1 and e2 commutes with none of the three, so the moved structures depend on the group element chosen. [E]
- Projection of the derivative onto K taken as the canonical connection of G2/SU(2): the two differ, since the
  projected action of the complement of su(2) on K is not zero. [E]
- 19 octahedra in the seven overflow emanation tables of dimension 32: each table holds 72 cells
  ([2008 trip-synchronicity note](../papers/0804.3416.md)), that is 3 octahedra, so the total is 21. [E][R]

## Eight more conversations of the same ranking (created 2024-12, 2025-02 and 2026-03 to 2026-09)

Two batches, each with a selection rule and a prediction written before any of its conversations was opened. The
row-by-row verdicts stay with the owner's private export.

| Batch and stratum | Ranks | Checkable claims | Hold | Published | In part | Fail | Undecided |
|---|---|---|---|---|---|---|---|
| 2A: 2026, density rank at most 150, at most 140,000 characters | 38, 83, 135 | 106 | 65 | 28 | 2 | 5 | 6 |
| 2B: 2024-2025, the two shortest of ranks 2 to 23 | 6, 9 | 52 | 8 | 7 | 6 | 30 | 1 |
| 3: 2024-2025, titles that name an algebra studied here | 59, 157, 189 | 91 | 23 | 24 | 8 | 35 | 1 |

The predictions on truth hold: at least 70 percent of 2A (measured 88), at most 50 percent of 2B (29) and at least 50
percent of 3 (52) hold or are published. The prediction on use failed as written. It counted each claim that holds, is
absent here and in gororoba-math by keyword search and restates no cited result, and expected 1 to 5 in 2A and none in
2B; the count is 41 and 6, most of them textbook lines that no note states. A narrower criterion replaces it: the claim
settles or narrows a question a record states as open, exhibits an object a record cites, or refutes a record. It was
chosen after batch 2 was read, so its count there, three in 2A and none in 2B, is exploratory. It was written down before
batch 3 was opened, and there it finds none, as predicted, against 10 under the first count. The strata differ in size and topic as
well as in year, so the split names no cause.

The three claims concern the eigenvalue 1 of left multiplication. The [E] values below come from
[scripts/eigenvalue_one_dimension_checks.py](../../../scripts/eigenvalue_one_dimension_checks.py) and [its
test](../../../tests/scripts/test_eigenvalue_one_dimension_checks.py), a second implementation beside the exact checks
of the audit.

For a nonzero in A_n let M_a = L_a^T L_a / |a|^2 and Eig_1(a) its eigenspace of eigenvalue 1
([0905.2987](../0905.2987.md)). For imaginary a it is the alternator {x : a(ax) = (aa)x}, since a(ax) = -L_a^T L_a x and
(aa)x = -|a|^2 x. [T]

Survives:
- Six sums of four basis units of A_5 realize every dimension that Remark 4.5 of [math/0511691](../math-0511691.md)
  reports for alternators there from computer calculations. With T the characteristic variable of L_a^T L_a, so that eigenvalue 1 is
  the root T = 4: [E]

  | a | dim Eig_1(a) | characteristic polynomial of L_a^T L_a |
  |---|---|---|
  | e1 + e2 + e12 + e25 | 4 | T^4 (T - 4)^4 (T - 2)^8 (T^2 - 16 T + 56)^4 (T^2 - 8 T + 8)^4 |
  | e1 + e2 + e3 + e17 | 8 | (T - 4)^8 (T^2 - 8 T + 8)^12 |
  | e1 + e2 + e9 + e24 | 12 | T^4 (T - 4)^12 (T^2 - 12 T + 16)^4 (T^2 - 8 T + 4)^4 |
  | e1 + e2 + e3 + e9 | 16 | (T - 4)^16 (T^2 - 8 T + 8)^8 |
  | e1 + e2 + e3 + e28 | 24 | (T - 4)^24 (T^2 - 8 T + 4)^4 |
  | e1 + e2 + e3 + e4 | 32 | (T - 4)^32 |

- The dimension 28 is excluded in A_5 by the trace: the eigenvalues sum to 32 and each multiplicity is a multiple of
  4, so four remaining eigenvalues would equal 1. The same step excludes 2^n - 4 in every A_n; its integer part is
  the Rocq theorem `alternator_no_codim4` of gororoba-math (`rocq/open/theories/AlternatorTraceExclusion.v`), which
  takes both facts as given. In dimension 20 the trace leaves two patterns for the remaining 12 eigenvalues:
  multiplicities (8, 4) with 2 l + m = 3, or (4, 4, 4) with l + m + n = 3. Whether 20 occurs stays open. [T]
- Two published constructions, (a, 2a) with dimension 2 dim Eig_1(a) and (a, i a) with 8 + dim Eig_(1/2)(a), carry
  the six elements to the dimensions 8, 16, 24, 32, 48 and 64 of A_6. Pixton
  ([2009](../papers/pixton-2009-alternators.md), Theorem 4.6) realizes every value that Question 9.2 of
  [0905.2987](../0905.2987.md) conjectures, at every n >= 5, and excludes the rest for n >= 7; dimension 20 in A_5 and 52 in
  A_6 stay open. [E][P]

Fails:
- A zero divisor with annihilator dimension k, moved to eigenvalue 1/2 by a multiple of the doubling unit and then
  doubled, gives dimension 8 + k. At a = e1 + e2 + e12 + e13 with b = a + 2 e8 the prediction is 12 and the dimension is
  8, since the formula needs b orthogonal to e0 and e8. [E]

## All remaining conversations, read by a screen (created 2024 to 2026)

The other 306 conversations of the ranking were read whole, in 471 slices without their code blocks, by one screening
call per slice (Claude Haiku 5.5) that quoted each precise claim, ranked it from 1 to 3 and tagged it when it touched an
open question or a recorded fact. The screen returned 1,855 distinct candidates. All 324 tagged claims, the 27 untagged
ones of the top rank and the 593 others that two keyword rules place in hypercomplex, nonassociative, Lie or exceptional
algebra were examined against an exact check or a named source, with the outcomes below. The other 911 were not. In a
random sample of 100 of them, 94 concerned other subjects (physics, analysis, number theory, shot statistics) and six a
lattice point set, a product on it or a 64D or 128D table built in the conversations. In a calibration on a conversation whose results were
known the screen found three of four, so a missed claim stays possible.

| Claims | Examined | Hold | Published | In part | Fail | Undecided | Vague |
|---|---|---|---|---|---|---|---|
| Top rank, and second rank with a tag | 292 | 139 | 45 | 13 | 76 | 9 | 10 |
| Lowest rank with a tag | 59 | 22 | 16 | 4 | 9 | 2 | 6 |
| No tag, hypercomplex by keyword | 593 | 191 | 55 | 37 | 246 | 21 | 43 |

In the third row most claims that the screen objected to are judged as the conversation states them, and some as the
screen restates them, so its split between hold and fail depends on that choice. That row settles one conjecture recorded
here, the dimension of the span below; its other survivors are elementary or already recorded.

Written before the checks of the first row ran: 45 to 70 percent hold or are published (measured 63), 15 to 35 percent
fail (measured 26), and at most five settle or narrow an open question (measured none). The A_5 rank loci, the Pfaffian cofactors, the cone of
degree 14 and the associator counts that hold were already recorded here or in gororoba-math. The [E] values below come
from [scripts/sedenion_norm_defect_checks.py](../../../scripts/sedenion_norm_defect_checks.py) and [its
test](../../../tests/scripts/test_sedenion_norm_defect_checks.py), a second implementation beside the exact checks of the
audit.

Survives. A search of the paper notes in their own vocabulary found the structure behind most items recorded or
published; each item names its source and what the archive adds:
- The norm defect of the sedenion product is one quadratic form in the planes of the two factors. For a fixed the defect
  is the form of L_a^T L_a - |a|^2, and for imaginary halves its eigenvalues and eigenspaces are published ([P], Biss,
  Christensen, Dugger and Isaksen, Theorem 7.2 and Corollary 7.3, [0905.2987](../0905.2987.md)). The closed form below,
  symmetric in the two factors, was not found in the recorded notes. Write a = (a_0 + u, a_8 + w) and b = (b_0 + r, b_8 +
  s) with u, w, r, s in R^7, and let x be the cross product of R^7. Then

  |ab|^2 = |a|^2 |b|^2 + 4 [ (u x w).(r x s) - (u.r)(w.s) + (u.s)(w.r) ].

  Both sides are quadratic in a and in b, so agreement on the 136 elements e_i and e_i + e_j in each factor is a proof.
  [E] The archive states the 21 x 21 matrix K of this form with its spectrum; the closed form is K = P^T P - 1, where P
  sends u ^ w to u x w. Since P P^T = 3, K has the eigenvalue 2 on the seven-dimensional image of P^T and -1 on the kernel
  of P, fourteen skew matrices that act on R^7 by derivations of the cross product, hence all of g2. [E][T] The norm is
  therefore multiplicative on a pair (a, b) exactly when (u x w).(r x s) = (u.r)(w.s) - (u.s)(w.r). [T]
- The matrices L_a^T L_a span a space of dimension 22 among the 136 dimensions of symmetric matrices: one for |a|^2 and
  21 for u ^ w. It follows from the closed form, since K is invertible. [E][T] The [section on that span](#the-span-of-the-matrices-l_at-l_a-in-every-a_n)
  gives the dimension in every A_n.
- The annihilator of each of the 84 zero divisors e_i + s e_(8+j) is a two-qubit stabilizer code: in the four-qubit index
  basis its projector is (1 + S_1)(1 + S_2)/4 for two commuting signed Pauli operators. [E] The two factors are the sector
  S+ and the dark sector of [singular_sector_dynamics.md](../singular_sector_dynamics.md); the addition is that the
  diagonal sign of S+ is a product of Z operators at dimension 16.
- The 84 unit vectors (e_i + s e_(8+j))/sqrt(2) sum to 6 times the projector on the 14 coordinates 1 to 7 and 9 to 15. As
  84 equally likely quantum states they are told apart with probability at most 14/84 = 1/6, and the measurement with E_i
  = b_i b_i^T / 6, completed by the projector on the coordinates 0 and 8, reaches it. The sum is elementary: the two signs
  of a plane add to the projector on e_i and e_(8+j), and each of the 14 units lies in six planes. [E][T]
- Every zero divisor of A_4 lies in an eight-dimensional subalgebra that itself has zero divisors: each of the 42 basis
  planes lies in the span of eight units, closed under the product, that holds a nonzero annihilator of each zero divisor
  e_i + s e_(8+j) in it. These are the quasi-octonion copies of Cawagas, whose Proposition 2 places the 84 listed pairs in
  them ([P], [note](../papers/cawagas-2004-sedenion-structure.md)). G_2 carries every zero divisor to one of the 84 up to
  scale ([P], [2411.18881](../papers/2411.18881.md), Theorem 2.2, attributed there to Moreno 1998), so the statement
  extends to all of them, although a zero divisor with four spanning units lies in no coordinate copy. [E][T]
- In the zero-product graph on the signed elements e_i + s e_(8+j), a component has 24 vertices, the six planes of
  one box-kite with their signs ([P], [math/0403113](../math-0403113.md)); exactly 24 elements
  with four coefficients 1 or -1 on imaginary units annihilate e6 + e13, 120 annihilate some vertex of its component, and
  the graph on the 144 elements has 1,344 edges, with 96 vertices of degree 12 and 48 of degree 32. [E]

Fails:
- det L_v = |v|^8 ((|v_1|^2 - |v_2|^2)^2 + 4 <v_1, v_2>^2)^2 for every sedenion v = (v_1, v_2): at v = e0 + e9 the right side
  is 0 and the determinant is 256. The published formula for every v is |v|^8 (|v|^4 - 4 |u ^ w|^2)^2 with u and w the
  imaginary parts of the two halves ([P], Koebisu, Theorem 3.7, [2512.13002](../papers/2512.13002.md)). For imaginary
  halves the eigenvalues of L_v^T L_v, |v|^2 (eight times) and |v|^2 +- 2 |u ^ w| (four times each), are published too
  ([P], Skiouris, Theorem 4.1, [note](../papers/skiouris-2026-algebraic-hiddenness.md)). The script reproduces both for
  every v: B = L_v^T L_v - |v|^2 satisfies B^3 = 4 |u ^ w|^2 B, tr B = 0 and tr B^2 = 32 |u ^ w|^2 as polynomial
  identities, which gives the eigenvalues and the square of the determinant, and the value 1 at v = e0 gives its
  sign. [E][T] The archive's formula agrees with the published one when both halves are imaginary.
- Sums over all basis units as zero divisors, products of distinct basis units that vanish, zero divisors that first
  appear above dimension 16, and scalar multiples of an algebra ("fractal embeddings") that reduce its zero divisors. [T]

### Pass-2 algebraic audit of the remaining 911 screened-only claims

Filtering the 911 previously unexamined screened rows by algebra, lattice, modular, p-adic, Kac-Moody, and exceptional-group
vocabulary yielded 357 rows (27 high-target quantitative or structural assertions; raw row text and metadata stay with
the private export). Exact checks in `scripts/chatgpt_archive_checks.py` settle the checkable algebraic classes [E]:

Survives:
- The regular A_2 = su(3) root split of E_8 (`e8_to_e6_su3_branching`): 72 orthogonal roots (E_6, dim 78), 6 roots of
  A_2 (su(3), dim 8), and six 27-element weight orbits (162 mixed roots, (27, 3) + (27-bar, 3-bar)), giving
  248 = 78 + 8 + 81 + 81. [E]
- Hensel lifting of simple roots mod p^n in Z_p[x] (standard Hensel's lemma; implemented in `gororoba-open`
  `crates/gororoba_algebra/src/construction/padic.rs`). [P][R]
- Scalar scaling of j^fractal(tau) = sum_{n>=1} j(tau)/n^beta = zeta(beta) j(tau) for beta > 1 preserves SL(2, Z)
  invariance only because the sum pulls out as a constant scalar zeta(beta). [T]

Fails:
- Finite dimension dim(E_11) = 133,496 (`e11_infinite_dimensional`): the 11 x 11 very-extended Kac-Moody Cartan matrix
  A(E_11) has subdeterminants det(E_8) = 1, det(E_9) = 0, det(E_10) = -1, and det(E_11) = -2 < 0, and the strictly
  positive vector alpha = (1, 1, 2, 4, 6, 8, 10, 12, 8, 4, 6) satisfies alpha^T A(E_11) alpha = -2 < 0, proving E_11 is
  indefinite and infinite-dimensional. [E][T]
- Discrete topology on Q_p and |x|_p = |x|^-p (`padic_topology_and_norm_refutations`): 3^k != 0 satisfies |3^k|_3 =
  3^-k -> 0 (1/729 at k = 6), so 0 is not isolated in Q_3; and at p = 3, |3|_3 = 1/3 != 3^-3 = 1/27 and |2|_3 = 1 !=
  2^-3 = 1/8. [E][T]
- Modular numerical and series-convergence errors (`modular_fractal_and_j_2i`): zeta(2) = pi^2/6 = 1.644934..., not
  1.63; j(2i) = 66^3 = 287,496, not 744; (1/2) ln(196884) = 6.095125..., not 6.14; and the argument-scaled series
  f^fractal(tau) = sum_{n>=1} j(tau/n)/n^beta diverges at tau = 2i for every finite real beta because SL(2, Z)
  S-invariance gives j(2i/n) = j(n i / 2) = exp(pi n) + 744 + O(exp(-pi n)) (verified for n = 2, 4, 6, 8 with
  j(4i) / j(3i) > 535, so the summands grow exponentially and fail to tend to zero). Moreover, the finite N = 2
  truncation F_2(tau) = j(tau) + j(tau/2)/4 fails S-invariance at tau = 2i with F_2(-1/(2i)) - F_2(2i) =
  (j(4i) - 1728)/4 > 10^9. [E][T]
- 128D (a + b) * c table reporting 7,936 weight-1 and 128 weight-3 rows (`cd_128d_triple_hamming_control`): for any
  distinct basis units e_a, e_b and any unit e_c in A_7, e_a e_c = +-e_(a xor c) and e_b e_c = +-e_(b xor c) occupy
  distinct coordinates a xor c != b xor c, so (e_a + e_b) e_c has Hamming weight 2 identically across all 768 tested
  products (0 of weight 1, 0 of weight 3). [E][T]

Unsupported: self-contradictory 256D/512D/1024D/2048D synthetic point-cloud means and norms (e.g. mean reported as both
-2.54 and -1.19, norm as both 56.67 and 50.48), Wasserstein-2 distances, and fixed spectral cumulants carrying no
reproducible defining map.

## Potent operators in 58 conversations outside the ranking (created 2023 to 2026)

A search of the whole export for idempotents, nilpotents, tripotents, Peirce decompositions, derivation algebras, Kac-Moody
algebras, K-theory, M-theory and triality finds 214 conversations with at least three uses of one term beside mathematics, 58 of
them outside the ranking above. In those 58 only the paragraphs that hold such a term beside a mathematical one were read, about
145,000 characters in 43 conversations; the rest of their text was not. Most of these paragraphs state no checkable claim. Four do.

- **Holds in a sharper form [T].** Several conversations of 2025 posit S_(m+1) = X S_m + N S_(m-1) with X "x-potent", N nilpotent and
  [X, N] = c N. Over the complex numbers in finite dimension and for c != 0 the relation alone makes N nilpotent: X and N span a solvable
  Lie algebra, Lie's theorem puts both in triangular form, and N = [X, N]/c is strictly triangular. The same form gives
  det(z^2 - z X - N) = z^d det(z - X), so the growth rates of the recursion are the eigenvalues of X and zeros, and N does not
  enter them.
- **New consequence, proved in Lean.** If X^k = X with k >= 2 and c != 0, then N^3 = 0, and N^2 = 0 for even k. An eigenvector
  of X with eigenvalue z goes under N to the eigenvalue z + c, every eigenvalue is 0 or a (k-1)-th root of unity, and the unit
  circle with its center holds no four points in arithmetic progression; three such points are -w, 0, w. The matrix
  diag(1, 0, -1) with its raising matrix has N^2 != 0. The proof is gororoba-math `lean/GororobaMath/Algebra/PotentGrading.lean`
  (sha256 `29c59035c71b7ab49bacddbbc6b8b59a037f52867984616b9a1eecb146b84e67` at commit
  `7102b65d4b7e5c605c0bab50d1fab8c32051fef3`), theorems `PotentGrading.pow_three_eq_zero`, `sq_eq_zero_of_even` and `exists_sq_ne_zero`.
- **Fails [T].** The conversations derive a contracting recursion from |a| + |b| < 1 for scalars a, b in place of X and N. A nonzero X
  with X^k = X has an eigenvalue of absolute value 1, so the recursion does not contract. They also report c about 0.3. For N != 0 the
  number c is a difference of two solutions of z^k = z (`PotentGrading.exists_root_pair`), an algebraic integer, so it is
  not 3/10 exactly; differences near 0.3 occur for large k.
- **Fails [T].** "Under z -> z^2 + d with d a zero divisor every orbit reaches 0 in finitely many steps or diverges." If d y = 0 with
  y != 0, then 0 = (d y, y) = Re(d) |y|^2, since left multiplication by an imaginary element is skew. So d is purely imaginary,
  R + R d is a copy of the complex numbers, and the map there is z^2 + i |d|. At |d| = 1/10 it has an attracting fixed point w != 0
  with w = w^2 + i/10, which is neither. Zero divisors span no "idempotent subspaces": the
  idempotents of A_n over the reals are 0 and 1.

A second reading took 2,036 further paragraphs of the 58 conversations, chosen by term, and a third the paragraphs with the word
tripotent. Later screens are described below the list. These statements have a short proof or a retained check.

- **Holds [T].** Nonzero sedenions x, y with x y = 0 are orthogonal. L_x is Re(x) plus a skew matrix, so x and likewise y are imaginary, and
  (x, y) = -Re(x y) = 0. That zero divisors are imaginary is in Proposition 2.1 of [Chan and Dokovic](../papers/chan-dokovic-2006-sedenion-subalgebras.md).
- **Holds, checked exactly.** {x, y, z} = ((x y*) z + (z y*) x)/2 satisfies the Jordan triple identity on every basis 5-tuple of the quaternions and the
  octonions and fails it for the sedenions (gororoba-open `crates/gororoba_algebra/src/physics/tripotent_topology.rs`, function
  `triple_product`, at commit 75efb870f). An element with p^3 = p under the product is 0, 1 or -1 there, while every unit vector has
  (p p*) p = p, so the two senses of "tripotent" differ.
- **Holds in part.** Four of seven box-kites vanish at the strut constants 9 to 15 in dimension 32. In dimension 64 the visible numbers are 35, 19, 7 and 23, and
  no strut constant hides 19, as one conversation states ([box-kites by strut constant](../../evidence/cd-box-kite-strut-counts/README.md)).
- **Holds for the strut constants 9 to 15 [T].** "Dimension 2^N has 2^(N-4) (2^(N-4) - 1) + (2^(N-3) - 1)(2^(N-3) - 2)/6 box-kites": 3, 19, 91, 395 at N = 5, 6, 7, 8.
  The formula satisfies F(N) = 4 F(N-1) + 2^(N-3) - 1 with F(5) = 3, which is the recursion of the same record for these strut constants. The constants 1 to 8 have 7
  at dimension 32.
- **Fails [T].** "(a, b)(b*, -a) = 0 for all octonions a, b." The first component is a b* + a* b, which is -2 e_3 at a = e_1, b = e_2.
- **Fails [T].** "e_i e_j = -delta_ij + epsilon_ijk e_k on the indices 0 to 7 defines the octonions." It gives e_0 e_0 = -1, so e_0 is no unit.
- **Fails [T].** "Conjugations x -> u x u* by unit octonions realize the reflections of the E_8 root system." The determinant of the conjugation is
  continuous in u on the 7-sphere and 1 at u = 1; a reflection has determinant -1.
- **Empty [T].** "The classes in the weight lattice modulo the root lattice restrict triads of E_7 roots." Every root has class 0.
- **Fails [T].** "An operator with polynomial coefficients is bounded on every Sobolev space H^s." For f = (1 + x^2)^(-3/4) on the line, f lies in every
  H^s and x f is not square-integrable.
- **Fails [T].** "The integral of |(-Laplacian)^alpha f|^2 over R^8 is the double integral of |f(x) - f(y)|^2 / |x - y|^(8 + 2 alpha)." Under f(lambda x) the first
  scales as lambda^(4 alpha - 8) and the second as lambda^(2 alpha - 8).

Later screens read every paragraph of the 58 conversations with at least 80 characters that names one of these subjects or holds notation (2026-12-24 and
2026-12-25). The last two took the 16,449 paragraphs with notation and no such term, 4.7 million characters, and returned 1,131 claims. Each was then judged against its
paragraph, with a computation where one was cheap: 545 are standard, most of them by memory of the literature, 327 state nothing checkable, 203 fail, 20 hold by a short
argument, 4 were left undecided, and 32 describe a paper or a program and were not checked. Of 18 paragraphs that earlier work had judged as well, 14 got the same outcome.
The screens may have missed claims: of 33 paragraphs of this text that earlier work had cited they returned 18; by a reading after the fact, 12 of the 15 others state physics,
timing or arithmetic outside these subjects. Prose with neither notation nor such a term, code blocks and shorter paragraphs were left out. The claims on operators:

- **Fails [T].** "If O^4 = O or O^7 = O, repeated passes converge." O^k = O makes every orbit periodic from the first step, with a period that divides k - 1. A
  cyclic permutation of three points has O^4 = O and does not converge.
- **Fails [T].** "If |P^2 - P| <= eps, then P is within O(eps) of the identity on a subspace of dimension about rank P." P = d 1 with small d has
  |P^2 - P| = d - d^2 and full rank, and moves every vector v by (1 - d)|v|. The dimension is the number of eigenvalues near 1 with
  their multiplicity, and the constant in O(eps) depends on |P|.
- **Holds [T].** For a matrix X and a number c with rho(X) + |c| < 1 the recursion S_(m+1) = X S_m + c S_(m-1) tends to 0. A growth rate r solves
  r^2 = x r + c for an eigenvalue x of X, and |r| >= 1 would give |r|^2 <= (|x| + |c|) |r|^2 < |r|^2. The condition that rho(X) and |c| are each below 1 is not enough:
  X = c = 0.9 has the growth rate 1.5.
- **Fails [T].** "The recursion s_(m+1) = (1 - 2h + g) s_m - g s_(m-1) is stable for |g| < 1 and h < 1/2." By the Schur-Cohn conditions every solution tends to 0
  exactly for |g| < 1 and 0 < h < 1 + g; at h = 2/5, g = -4/5 a root has modulus 1.24. Another passage of the
  same conversation gives this region.
- **Fails [T].** "Phi^3 = (p_0^2 - p_1^2 - p_2^2 - p_3^2) Phi + 4 p_0 Phi for a quaternion." At 1 + i the cube is -2 + 2i and the right side is 4 + 4i.
- **Fails [T].** "Conjugation by a unit sedenion turns one plane and leaves the other directions." Conjugation by e_1 negates the 14 other imaginary units.

## Wormhole, Casimir and zero-point-energy claims (2024-11 to 2025-02)

Five extraction passes read the export's wormhole, throat, Casimir and vacuum-energy excerpts (262 quantitative claim
rows), and a second pass read the part of one shard the first left unread (about 120 merged rows) and reread each
excerpt whose verdict rests on its stated geometry. Each claim class below was checked against
the evidence ladder and number ledger of [casimir-wormhole-zpe-reconciliation.md](casimir-wormhole-zpe-reconciliation.md);
every [E] value comes from [scripts/cataldo_wormhole_ledger.py](../../../scripts/cataldo_wormhole_ledger.py)
(`archive_magnitudes`), and the per-excerpt verdicts stay in the owner's private copy.

Survives:
- Ideal parallel-plate Casimir values: pressure 13.0 Pa at 100 nm, 208 Pa at 50 nm, 1.30e5 Pa (about 1 atm) at
  10 nm; energy density 4.33e4 J/m^3 at 10 nm; 4.33e-8 J (mass equivalent 4.8e-25 kg) for 1 cm^2 at 10 nm. [E]
- An ideal-plate force of 1e-9 N for 1 mm^2 at 1 um (1.30e-9 N). [E]
- The scalar plate coefficient -pi^2/1440 against the electromagnetic -pi^2/720, and the statement that a cycle
  returns no net energy from the vacuum.
- c^4/G = 1.2103e44 N, and the Planck densities 5.15e96 kg/m^3 and 4.6e107 J/cm^3. [E]
- Exotic-energy scales of order 1e40 J for a millimeter throat and 1e43 to 1e44 J for a meter throat agree with the
  one-sided coordinate-volume integral of the omega = 3 family, 8.07e40 J and 8.07e43 J. [E] They are not lower
  bounds: Visser, Kar and Dadhich show the integral can be made arbitrarily small by the choice of shape function. [P]
- A radial tidal acceleration of order c^2/r0 across a 1 m throat: the omega = 3 throat gives 3.0e16 m/s^2 for a 2 m
  body, within a factor of 3 of the claimed 1e17 m/s^2. [E]

Fails:
- A "maximum stabilizable throat" of 3.7e-18 m from the 10 nm Casimir density. The formula used,
  (hbar c/(2 pi^2 |rho|))^(1/4), contains no G; fed the ideal density of gap d it returns (360/pi^4)^(1/4) d, that is
  1.39e-8 m for d = 10 nm, a restatement of the gap. The Einstein equations balance the 10 nm density at a throat of
  6.1e18 m (kappa |rho| r0^2 = 1/omega). [E]
- A required density of 1e44 to 1e45 J/m^3 for a meter throat: the omega = 3 throat at r0 = 1 m has |rho| = 1.6e42
  J/m^3. [E]
- A 56-order gap between a 1 um Casimir cavity (stated as 1e-8 Pa) and a 1 m throat (1e44 Pa): the ideal pressure at
  1 um is 1.3e-3 Pa and the throat's radial pressure is 4.8e42 Pa, a gap of 45.6 orders. [E]
- A Newtonian "negative energy density" rho = -g^2/(8 pi G) of 1e-26 kg/m^3 at g = 9.8 m/s^2: the formula gives
  5.73e10 J/m^3 (6.4e-7 kg/m^3), and the Newtonian field energy is not a covariant stress tensor that could hold a
  throat open. [E]
- A gravitational-wave energy fraction Omega_GW of 1e44: Omega is a fraction of the critical density and stays at or
  below 1; the archive's companion value 1e-44 carries no derivation. [E]
- A multilayer enhancement (1 + 0.078 N) that reaches 1.79e7 J/m^3 at 3 nm with 30 bilayers: that is 3.34 times the
  perfect-conductor value 5.35e6 J/m^3, while the Lifshitz energy of two identical nonmagnetic passive plates is
  bounded by the perfect-conductor value, since the square of each of their reflection coefficients at imaginary
  frequency lies in [0, 1) for both polarizations. [E][T]

- Ideal-plate values at 100 nm stated as 0.013 and 0.13 N/m^2 with 1.3e-4 N on 1 mm^2: the pressure is 13.0 Pa and
  the force 1.30e-5 N. An energy of 1e-27 J for 1 um^2 at 100 nm: the ideal value is 4.3e-19 J. [E]
- A dynamic Casimir force written both as 3.30e21 nN and as 3.3 MN: the two values differ by a factor of 1e6. [E]
- A thrust of 10 uN per cm^2 of cavity, read as a net force on an isolated device: 0.1 Pa is the ideal plate
  pressure at a 338 nm gap, an internal stress, and a massless exhaust carrying that force needs F c = 3.0 kW. [E]
- A power of 1.2e-3 W from a form hbar c A/d^4: the form has units of force (1.30e-3 N at 1 cm^2 and 100 nm), and
  the work of a position-only force over a closed cycle is zero. [E]
- An Einstein ring of 1.8e-7 rad from a 0.5 m throat at 50 m, read as light bent around the throat on the
  observer's side: the ring's impact parameter, 9e-6 m, is 1.8e-5 r0, inside the value (4/3) r0 below which light
  crosses the omega = 3 throat. A ring of rays transmitted from the other side would need a source position and a
  lens equation, which the claim does not state. [E]

Unsupported (no derivation, no held source, no checkable content):
- A force of 1e-7 to 1e-6 N for micrometre plates at sub-100 nm gaps, with no area or gap stated (1 um^2 gives
  1.3e-11 N at 100 nm and 1.3e-7 N at 10 nm [E]); a tabulated 258.6 nN with no geometry; metamaterial boosts of
  2.5 times and 250 percent with no baseline.
- A gravitational-wave phase of 10 rad over 5000 s with no frequency or dispersion law: as a constant fractional
  offset it is 3.2e-6 at 100 Hz [E], against the bound of -3e-15 to +7e-16 on the speed difference from GW170817
  (`arXiv:1710.05834`, abstract) [P].
- Gradiometer sensitivities with no distance or baseline, and a coupling that runs over 133 decades with no
  definition or beta function.
- Dynamic Casimir photon fluxes (4.49e12 photons/s ideal, 1e8 to 1e9 realistic) from golden-ratio cavity stacks.
- Metamaterial shifts of Newton's constant (delta G/G from 1e-3 down to 1e-5 across revisions), fractal force
  enhancements (18 to 25 percent, 1e-5), and a 52 percent modulation that the archive itself recomputed to zero.
- Superforce and Pais claims: a factor 1e4 cut in exotic matter, a collapse threshold of 1e43 N and an EVPA gain of
  1e15 ([pais-claims-falsification.md](pais-claims-falsification.md) holds the refutation of the Superforce reading). [R]
- Throat stabilization by scalar potentials, curvature couplings or reinforcement-learning controllers, which state
  no field equation; the stability record of [casimir-wormhole-zpe-reconciliation.md](casimir-wormhole-zpe-reconciliation.md)
  shows that a declared matter response decides the dynamics. [R]

## p-adic numbers in 197 conversations, read by a second screen (created 2024 to 2026)

A p-adic term beside the word "adic" stands in 5,116 distinct paragraphs of 197 conversations, 60 of them outside the ranking
above; the first screen decided 12 p-adic candidates. A second screen by Claude Haiku read 5,091 paragraphs and short code
blocks of 191 conversations in 14 slices and returned 237 distinct candidates, 75 of them ranked checkable and consequential.
Each has a verdict in a table kept beside the export: 39 hold, 24 restate a standard or published fact, 28 hold in part, 53
fail, 80 are unsupported, 1 is undecided and 12 state a definition or convention and no claim. Of the 75, 20 hold, 11 hold in
part and 39 fail. The exact checks are the functions of `scripts/chatgpt_archive_padic_checks.py` named in parentheses. A
published fact below was read from the abstract in its arXiv or OpenAlex record, except Kozyrev's paper, whose equation (1) and
Theorem 2 were read in its TeX source.

Survives:

- Sums of squares and zero divisors (`sums_of_squares`): -1 is a sum of two squares modulo p^8 for p = 3, 5, 7, 11, 13 by Hensel
  lifting, and x^2 = -7 has the root 16565 modulo 2^16, so the octonion w = x + 2 e_1 + e_2 + e_3 + e_4 has w conj(w) = 0 modulo
  2^16: the octonions over Q_2 hold zero divisors. No a, b, c solve 1 + a^2 + b^2 + c^2 = 0 modulo 8, the residue step of the
  proof that the quaternions over Q_2 hold none. gororoba-math `lean/GororobaMath/CayleyDickson/PadicSplitting.lean` (sha256
  `57f3ea45c69573fe9a781b4e3cba1416bff633106de8a292744c53f1e555f2c0` at commit `ac2b500b4bebc2cac14c9d5ea3e2e2c228b3d0a6`)
  proves the general statement for every level and prime. [R][E]
- Series (`exp_log_series`): the series of exp(9) converges in Q_3, since the n-th term, n >= 1, has valuation 2n - v_3(n!) > n
  (v_3(n!) < n/2 by Legendre's formula; computed to n = 400), and its sum is 10 modulo 81 and not modulo 243. [T][E]
- The Connes distance of two points of the complete graph K_n, n >= 2, every off-diagonal entry of the Dirac matrix equal to m
  != 0, is sqrt(2/n)/|m| (`connes_distance`): the commutator with diag(f) is m (1 f^T - f 1^T), of norm |m| sqrt(n |f|^2 - |sum
  f|^2) for real or complex f, and n |f_1 - f_2|^2 <= 2 (n |f|^2 - |sum f|^2) with equality exactly when every other value of f
  is the mean of f_1 and f_2, as at f = e_1 - e_2. At n = 2 it is the two-point distance 1/|m|. The effective resistance on the
  cycle C_n at graph distance d is d (n - d)/n. [T][E]
- A constant factor (`constant_rescaling`): C_p = p^(-nu) C turns the flow -beta C + gamma C^2 + delta C^3 into -beta C_p +
  gamma p^nu C_p^2 + delta p^(2 nu) C_p^3, moves each fixed point to p^(-nu) times itself, and multiplies a Dixmier trace of
  D^(-s) by p^(nu s). [T]
- Intervals of leaves in the binary tree of depths 3 to 6 (`dyadic_tree`): the fewest aligned blocks that partition [0, L)
  number the binary digit sum of L (the minimum over every partition is computed at depths 3 to 5), the greedy cover equals the
  canonical one at every start, and a cover of L leaves at any start uses at most digit sum plus floor(log_2 L) blocks, with
  equality reached. [E]
- The integer matrix K of `scripts/sedenion_norm_defect_checks.py` (`k_matrix_at_2_and_3`): det K = 2^7, K has rank 14 modulo 2,
  and (K + 1)^2 = 3 (K + 1) with K + 1 of rank 7 modulo 3, so (K + 1)/3 is no integer matrix while (2 - K)/3 is the projector on
  the eigenvalue -1 over Z[1/3]. [R][E]
- Values (`qp_basic_facts`, `small_identities`, `finite_sums`): the 3-adic digits of 1/5 begin 2, 0, 1, 2; |1000|_2 = 1/8 and
  |1000|_5 = 1/125; 4 + phi^3 = 2 + sqrt 5 for phi = (sqrt 5 - 1)/2; the low m base-p digits of 2^k repeat in k with the period
  of 2 modulo p^m, which for m <= 4 is 2 * 3^(m-1), 4 * 5^(m-1) and 3 * 7^(m-1) for p = 3, 5, 7; four stated sums of p^(-k(1 -
  alpha)) agree to their stated digits. [E]
- The Vladimirov operator on a ball (`vladimirov_on_ball`): for an integer order alpha >= 1, on functions on Z/p^N the integer
  operator (L f)(x) = sum over y != x of p^(k (1 + alpha)) (f(x) - f(y)), k = v_p(x - y), acts on the functions of level j,
  which depend on x modulo p^j and sum to 0 over each class modulo p^(j-1), as the number Lambda_j = p^N p^((j-1) alpha) +
  p^(N-1) (p - 1) (1 + p^alpha + ... + p^((j-2) alpha)); these spaces have dimension (p - 1) p^(j-1) and span everything beside
  the constants. At p = 3, N = 3, alpha = 1 the values are 27, 99, 315. With the part t = (1 - 1/p)/(p^alpha - 1) of the
  integral outside Z_p and the constant c = (p^alpha - 1)/(1 - p^(-1-alpha)) of the operator, c (Lambda_j / p^N + t) = p^(alpha
  j), the eigenvalue of Kozyrev's wavelets at scale 1 - j. The reason is one identity: with A_k the average over the classes
  modulo p^k and Lambda_0 = 0, L = Lambda_N - sum over k < N of (Lambda_(k+1) - Lambda_k) A_k, a combination of nested
  projections, so the operators of every order alpha commute and share the level spaces. The spectrum on a ball is discrete, and
  on the level spaces it is a geometric progression in p^alpha after the shift t, not before it; the constants have eigenvalue
  0. [E]
- Published: Kozyrev's wavelets are an orthonormal eigenbasis of the Vladimirov operator (arXiv math-ph/0012019); a p-adic
  AdS/CFT with the Tate curve as bulk is the subject of JHEP 03 (2025) 097; arXiv hep-th/9506097 carries the title a
  conversation gives it, and quant-ph/9506097, cited beside it, returns no arXiv record. [P]

Holds in part:

- The doubling (a, b)(c, d) = (a c - d conj(b), conj(a) d + c b) of one conversation is a composition law through dimension 8
  and first fails at dimension 16, where Hurwitz's theorem forces a failure (`algebra_norms`, by the polarized identity on basis
  quadruples). [E]
- |x|_p = p^(-n) with n an integer holds for nonzero rational x with n = v_p(x), and not for n a real distance. Extending x in
  Q_p by zeros maps Q_p into the adeles additively, multiplicatively and injectively, and sends 1 to no unit element. The
  unrestricted product of all Q_p with R is a ring that contains the adeles and is not the adele ring. [T]
- "A series of C_n / n^beta converges in a mixed real and p-adic norm when the norms of C_n fall as n^(-gamma), gamma > beta":
  for integer beta >= 0 the p-adic terms are at most M n^(beta - gamma) and tend to 0, which is convergence in Q_p; the real
  series needs beta + gamma > 1 in addition, and the limit lies in R x Q_p. [T]
- "An interval of L aligned leaves takes digit-sum-of-L cuts" holds for covering blocks and fails for tree edges: at depth 3 the
  interval [0, 7) is cut off by one edge, and 2, 6, 13, 31 and 67 lengths 0 < L < 2^D at depths D = 3 to 7 need fewer edges than
  their digit sum. With b(D) = 2^D less that count, b(D) = b(D-1) + 2 b(D-2) - b(D-3) at D = 6 to 10 (`dyadic_tree`). [E]
- The sum of |n|^(-2) over the points 0 < |n| <= R of Z^2, less 2 pi log R, tends to Sierpinski's constant K = pi gamma + 4
  beta'(1), beta the L-function of the character modulo 4, by partial summation against the count of lattice points in a disk
  (`lattice_inverse_squares`, derivation in the docstring). K equals pi (2 gamma + 4 log Gamma(3/4) - log pi) = 2.58498 to 30
  digits, and the difference at R = 200 is 2.58411. A reported 2.58 agrees with K, and the value 2.59295 reported after an
  extrapolation misses it by 0.008. [T][E]

Fails:

- Product formula (`product_formula`): the product of |x|_p over the finite primes is 1/|x|, which is 1/12 at x = 12; it equals
  1 only after the real absolute value joins it. [E]
- Q_p embeds in no ordered field, so in particular not in the surreal numbers: -1 is a sum of two squares in Q_p for odd p, by a
  count of the squares modulo p and Hensel's lemma, and of four in Q_2, where -1 = x^2 + 2^2 + 1 + 1 with x^2 = -7. The stated
  obstacle, a mismatch of characteristic, does not exist, since both have characteristic 0 (`sums_of_squares`). [T][E]
- "exp converges on Z_p" and "log(1 + x) converges at |x|_p = 1" (`exp_log_series`): v_p(1/n!) = -(p^j - 1)/(p - 1) at n = p^j,
  the terms 2^n/n! have 2-adic valuation equal to the binary digit sum of n, which is 1 at every power of 2, and 1/n is a 7-adic
  unit for every n = 1 modulo 7. [E]
- Real series weighted by p-adic absolute values (`weighted_real_series`): the sum of |n|_3 phi^n over all integers n, phi = (1
  + sqrt 5)/2 or its inverse, has terms at least the Fibonacci number F_|n| at every |n| = 1 modulo 3 on the side where phi^n
  grows (phi^n = F_(n-1) + F_n phi, replayed to n = 300), and at least 667 of the first 1,000 terms |n|_3^beta equal 1 for every
  beta, so neither series converges; the product of p^(-n) over n >= 1 is 0, with partial product p^(-55) at n = 10. [E]
- Basic facts (`qp_basic_facts`): the inverse limit of Z/p^n is Z_p and not Q_p, since p has no inverse modulo p^n; a p-adic
  expansion holds finitely many negative powers, as |p^(-k)|_p = p^k grows, so a series of infinitely many negative powers with
  digits 0 to p - 1 is a real number in base p and no p-adic one; Q_p is locally compact and not compact; |1/3|_3 = 3; the
  valuation of a nonzero integer x is the exponent of the largest power of p dividing x. [T][E]
- Norms on Cayley-Dickson algebras over Q_p (`algebra_norms`): the sum of squared coordinate norms gives 2, 2 and 1 on (1, 1),
  (1, -1) and their product (2, 0) at p = 3; the minimum of the coordinate norms vanishes at 1; the maximum gives 1, 1 and 1/p
  on 1 + i, 1 - i and their product at p = 2, and on 1 + 2i, 1 - 2i at p = 5. None is multiplicative. [E]
- The p-adic "deformation" T_p(x) = p^(-nu) T(x) of about a dozen claims is multiplication by a real constant
  (`constant_rescaling`, which computes the skewness and kurtosis of a sample at p = 3, 5, 7 and the square of a scaled quarter
  turn; each other sentence is one line): it adds no frequency to a spectrum, leaves skewness and kurtosis unchanged for every
  p, cancels from a modular relation, and sends 1 to p^(-nu), so for nu != 0 it is no representation. Eigenvalues p^(-n), n >=
  0, each of multiplicity 1, are trace class, and their Dixmier trace is 0, not a logarithmic divergence. [T][E]
- A carry lemma on bit streams (`carry_lemma`): with Phi f = f xor (f and (f >> 1)) xor theta, the bound v_2(Phi f) >= v_2(f) -
  1 under v_2(theta) >= k fails at f = 8, theta = 1, k = 0. On b-bit streams it fails exactly when theta != 0 and v_2(theta) <
  v_2(f) - 1, at (2 * 4^(b-1) + 4)/3 - 2^b pairs for every b >= 2 (proved in the docstring, replayed for b = 2 to 7): 620 of the
  4,032 pairs with f != 0 at b = 6, where the other 3,412 hold, 63 of them with Phi f = 0. The archived Coq proof ends in
  Admitted, and Rocq 9.3.1 rejects its valuation, a Fixpoint that recurses on i + 1, with "Cannot guess decreasing argument of
  fix" (measured on the build host). [T][E]
- "The zeta series of x^2 = 1 over Q_p has coefficients (p - 1) p^(n - 1)" (`unit_square_roots`): x^2 = 1 has 2 solutions modulo
  p^n for odd p, since p divides only one of x - 1 and x + 1, and 1, 2, 4, 4 at n = 1 to 4 for p = 2; the stated coefficient
  first differs from the count at n = 1, 2 and 4 for p = 5, 3 and 2. [E]
- Smaller items: for an integer p >= 1 the positive root of x^2 - x - p satisfies x = 1 + p/x and not 1 + 1/(x + p) (2 against
  5/4 at p = 2); pi has no 5-adic expansion and the series of log 2 at x = 1 has unit terms 7-adically; Cl_(n+1) is Cl_n + Cl_n
  as a vector space and not in general as an algebra (Cl_(0,2) is the quaternions, a division algebra); the rationals are an
  ordered field with the 3-adic absolute value, against "an ordered field carries no non-Archimedean absolute value"; a sequence
  of linear complexity 32 excludes P/Q with max(deg P + 1, deg Q) <= 31 and not with max(deg P, deg Q) <= 31, since x^31 has
  linear complexity 32. [T][E]

Unsupported, 80 candidates: measured figures with no retained run or data (silicon area, energy, hit rates, Wasserstein
distances, kurtosis values, error bounds of an embedding into E8); functors and dimension tables with no defining map (a
"dimension 1/4" of Q_p, an inverse Cayley-Dickson process below dimension 1); and physical attributions with no derivation.

## Results that bear on the repository

- The commutator of a Cayley-Dickson algebra of dimension at least 8 carries no L-infinity structure with l_1 = 0,
  since l_1 = 0 forces the strict Jacobi identity, which fails. On imaginary basis triples the Jacobiator vanishes
  exactly on the XOR lines {e_i, e_j, e_(i xor j)}, in every dimension: on a line each bracket term is a multiple of
  [e_k, e_k] = 0, and off a line each of the three cyclic terms is plus or minus 4 e_m with the same
  m = i xor j xor k, so their sum is an odd multiple of 4 e_m. Counts: 7 of 35 triples at dimension 8, 35 of 455 at
  16, 155 of 4,495 at 32. [E][T] These are the lines of PG(n - 1, 2), the known associative-triple structure in
  [the open_gororoba survey](../open_gororoba_survey.md) and the notes on [1405.6888](../papers/1405.6888.md) and
  [2505.06011](../papers/2505.06011.md); the Jacobiator characterization adds the link to Wilmot's Malcev lemma in
  [2505.11747](../papers/2505.11747.md). The statement is elementary and claims no novelty.
- No Cayley-Dickson algebra of dimension at least 8 is a finite tolerance algebra. D'Andrea, Landi and Lizzi state
  this themselves (arXiv 2112.09698, p. 7, the paragraph after Proposition 7, which shows a tolerance algebra
  associative exactly when power-associative); it is their result, not a repository one, and it bears on the
  intrinsic non-associativity recorded in [the math/9802116 note](../math-9802116.md). [P]
- Resolved: the G_2 on the Iso core of the A_5 nullity-8 kernel bundle
  ([verification](../../evidence/a5-kernel-bundles-nullity8/verification.md)) and Dray-Manogue-Wilson's g_2 + g_2(2)
  subalgebra of e_8(-24) (arXiv 2401.10534, Tables II and III) (`g2_iso_core_dmw_conjugacy`) [E][T]. Precision
  correction: on the Iso stratum, G_2 is the transitive compact core manifold (G_2 x T^2)/T' ~= G_2 lifted blockwise
  from Der(O) of `cd_core`, while the point stabilizer T' meets G_2 trivially. Table II of arXiv 2401.10534v1 prints
  two missing minus signs at i(i l) and j(j l) (making i(i l) = (i l)i = +l symmetric); correcting those two entries to
  -l yields an alternative octonion algebra O_DMW isomorphic to `cd_core` via the diagonal reflection
  P = diag(1, 1, 1, -1, -1, 1, 1) in O(7). Exact rational linear algebra confirms P Der(O_DMW) P^T = Der(O_cd_core)
  (dimension 14, negative-definite Killing signature (0, 14, 0)), whereas Der(O') from Table III has dimension 14 and
  indefinite Killing signature (8, 6, 0) (split g_2(2), not conjugate over R to compact g_2). Thus the A_5 Iso core
  action is O(7)-conjugate to the compact g_2 factor of Dray-Manogue-Wilson's e_8(-24) and distinct from its split
  g_2(2) factor.

Every paper cited above as read has a reading copy in the owner's documents repositories.

For the public primary-source reconciliation of Casimir-like wormholes ([2611.20168.md](../papers/2611.20168.md)),
physical Casimir stress, and vacuum-energy bounds, see
[casimir-wormhole-zpe-reconciliation.md](casimir-wormhole-zpe-reconciliation.md).

## The span of the matrices L_a^T L_a in every A_n

For n >= 3 and D = 2^n the real span of { L_a^T L_a : a in A_n } has dimension (D^2 - 9D - 4)/6 + n: 1, 22, 127, 592, 2545
for D = 8 to 128. [T][E] The archive states the formula from the ranks, and the
[note on 0704.0112](../papers/0704-0112.md) recorded it as conjectural; the proof below was not found in the recorded
notes. Every step of it is checked on all classes at D = 8 to 64 by
[scripts/left_square_span.py](../../../scripts/left_square_span.py) and [its
test](../../../tests/scripts/test_left_square_span.py), and the ranks at D = 8 to 128. [E]

**Classes.** For a basis unit e_j the matrices L_j and R_j of left and right multiplication are signed permutations, and for an
imaginary unit they are skew, so L_j^2 = R_j^2 = -1. By polarization the span is generated by the identity and the matrices
S_ij = L_i L_j + L_j L_i with i, j imaginary and distinct. S_ij sends e_k to a multiple of e_(k xor m) with m = i xor j, so the
dimension is 1 plus the sum over m of the rank r_m of the class { S_ij : i xor j = m }. The claim is: r_m = 2^(t-1) - 1 when the
top bit of m is 2^t with t >= 3 and m is not a power of two, and r_m = 0 otherwise. Then the dimension is
1 + sum_(t=3)^(n-1) (2^t - 1)(2^(t-1) - 1) = (D^2 - 9D - 4)/6 + n.

**Doubling.** Write e_i e_j = s(i, j) e_(i xor j) and let G be the dimension of A_t. In the double,
s(a, G+b) = s(b, a) for all a, b < G, and for b nonzero s(G+a, b) = -s(a, b) and s(G+a, G+b) = s(b, a), while s(G+a, 0) = 1 and
s(G+a, G) = -1. Distinct imaginary units anticommute, since conjugation reverses products, so s(b, a) = -s(a, b) for distinct nonzero a, b. For two such
units x and y, x(xy) = -y and (xy)y = -x by L_x^2 = R_y^2 = -1, and anticommutation fills in the table of the quaternions, so
1, x, y, xy span a quaternion algebra Q. The doubling formula uses products and conjugates of Q alone on Q + Q e_G, so this is an
octonion algebra O, for the doubling unit of every level. O is alternative, and x(xz) = (xx)z polarizes to x(yz) + y(xz) = (xy + yx)z:

- (F) x(yz) + y(xz) = 0 for distinct imaginary units x, y of O and every unit z of O.

1. For i, j, k < G the rules give S_ij the same coefficient at e_k and e_(G+k), and S_(G+i, G+j) the same one again, each
   time by two sign changes, when k is not 0, i, j or i xor j; at these k, and for S_(G, G+m) at every k, the units lie in one O and the
   coefficient is 0 by (F). So r_m does not change under later doublings.
2. S_(i, G+i) = 0 and S_(u, G) = 0 by (F), hence r_m = 0 for m = 2^t. For m = G + u with 0 < u < G and i xor j = u, S_(i, G+j) has at
   e_k the coefficient s(j, k) s(i, j xor k) - s(i, k) s(j, i xor k) of the commutator [L_i, L_j] of A_t, and at e_(G+k) its negative,
   except that both are 0 at k = 0, i, j, u by (F). S_(j, G+i) = -S_(i, G+j). So r_m is at most the number G/2 - 1 of unordered
   pairs.
3. For G <= 4 every such coefficient is 0, since k = 0, i, j, u are all the indices there are. For G >= 8 the rows are
   independent, as follows.

**The matrix of a class.** Orient each pair by e_i e_j = e_u, call i its first unit, and let M hold half the coefficient of
[L_i, L_j] at the first unit of each pair. The rows of step 2 at the same units form 2 (M - 1), once the diagonal of M is 1:

- (O) Let (x, y) and (z, z') be oriented pairs of the class. If z = x then x(yx) = y and y(xx) = -y, so the entry is 1. If the
  pairs differ and x, y, z lie in one O, then z lies outside the quaternion algebra of x and y: z is none of x, y, and not xy, since
  z' is imaginary. Hence x(yz) = -(xy)z in O. With xy = zz' and (zz')z = -(z'z)z = z' this is -z', and y(xz) = z' by (F), so the entry
  is -1.
- (C) L_i and L_j are skew, so [L_i, L_j] is skew and L_i L_j + L_j L_i symmetric. For z z' = e_u the coefficient of the first at z' is
  minus the one at z, and that of the second is the same at both.

Put G = 2H and g = H/2 - 1 >= 1, and write c and a for half the coefficients of [L_i, L_j] and of L_i L_j + L_j L_i in A_(t-1), the
algebra of dimension H, on its oriented pairs (i, j) and (k, l).

- u < H. The oriented pairs are the g pairs (i, j), the g pairs (H+j, H+i) and (H, H+u). When k is not one of 0, i, j, u, the
  doubling rules give [L_i, L_j] and [L_(H+i), L_(H+j)] the coefficient 2c(k) at e_k and 2c(l) at e_(H+l), and c(l) = -c(k) by (C). The
  oriented upper pair is (H+j, H+i), whose commutator has the opposite sign. So the blocks are B, -B, -B, B with B the matrix M of the
  class u of A_(t-1). A pair against its own copy, and each other entry in the
  row or column of (H, H+u), lies in one O, so (O) gives -1 there, which is also -B on the diagonal.
- u = H. The pairs are (H+i, i) with 0 < i < H. Two of them lie in Q + Q e_H, so M = 2 - J by (O), with J the all-ones matrix of
  size H - 1.
- u = H + v with 0 < v < H. For the oriented pairs (i, j) of the class v of A_(t-1) the oriented pairs are (H+j, i), (j, H+i) and
  (v, H). When k is not one of 0, i, j, v, the doubling rules give [L_(H+j), L_i] the coefficient 2a(l) at e_(H+l) and -2a(l) at e_l,
  and [L_j, L_(H+i)] the negatives; a(l) = a(k) by (C). So the blocks are B, -B, -B, B with B = 1 + K, where K has zero diagonal and
  the entries a(k). The remaining entries are -1 by (O), as before.

Here c and a are half the sum or difference of two signs, so B is an integer matrix. The algebras O used are those of Q + Q e_H with Q
generated by the units i and j of the row, or by the unit u or v and one unit of the other pair. So for u = H one has M = 2 - J, and otherwise M = [[B, -B, -1], [-B, B, -1], [-1^T, -1^T, 1]] with an integer matrix B, where 1 also
stands for the all-ones column of length g.

**Independence.** For u = H, M - 1 = 1 - J has determinant 2 - H, nonzero for H >= 4. Otherwise M - 1 maps (x, -x, 0) to (y, -y, 0)
with y = (2B - 1) x, and the determinant of 2B - 1 is odd. It maps (x, x, z) to (-x - z 1, -x - z 1, -2 1^T x), which vanishes only
for x = -z 1 and 2 g z = 0. Each of the two subspaces is mapped into itself, and
they have dimensions g and g + 1 and meet in 0, so M - 1 is invertible and
r_m = G/2 - 1 = 2^(t-1) - 1. [T]

## Integer point tables, half-integer octonions and doubling rules in 104 conversations (created 2023 to 2026)

104 conversations reach a threshold in a count of lattice terms: named lattices, their invariants, integer rings, point tables
and codebooks. A screen by Claude Haiku returned 5,718 claims, of which 1,636 concern lattices, integer orders, point tables
or zero-divisor graphs. Each of these has a verdict on what the conversation states, in a table kept beside the export: 472
hold, 373 agree with published results, 202 hold in part, 316 fail, 153 cannot be reproduced, 117 are vague and 3 are
undecided, so 23 percent of the 1,363 decided claims fail. Limits: 49 of the published results were read again at a source, and 106
verdicts rest on recall or an unscripted elementary step. A second blind reader took 1,635 of the claims, and before adjudication
agreed with the first verdict on 69 percent of 757 and on 71 percent of 878. The items below rest on none
of this: a sentence tagged [E] is computed by the function of
[scripts/chatgpt_archive_lattice_checks.py](../../../scripts/chatgpt_archive_lattice_checks.py) named in parentheses, and [its
test](../../../tests/scripts/test_chatgpt_archive_lattice_checks.py) runs nightly in `full.yml`.

The conversations map basis elements of the algebras of dimension 32 to 2,048 to integer points of R^8 and name these lattice
points of E_8 after its root polytope 4_21. gororoba-open keeps the five tables, the one of 32 rows under
`curated/01_theory_frameworks/` and the others under `data/csv/cayley_dickson/`.

Survives:
- One rule generates all five tables: row i is the i-th vector of {-1, 0, 1}^8 with even coordinate sum, in dictionary order.
  The check compares the rule with a recorded digest of the points of each file (`generating_rule`), and tests in
  gororoba-open, `crates/algebra_experimental/src/cd_external/filtration.rs`, read the files. The rule names no product, so
  the points carry nothing of the algebras beyond the row number. The definition of the base set in gororoba-open lists two
  more conditions. An even number of nonzero coordinates follows from the even sum, because x and |x| have equal parity and
  |x| is 0 or 1 here. "First coordinate not 1" cuts the 3,281 even-sum vectors after the first 2,187, so it holds in every
  table by the order. [T][E]
- One rule also gives the basis labels, which are nested pairs with a single entry 1. In a table of 2^d rows the label of
  row i places the 1, from the outermost pair inward, by the bits 0, 1, ..., d - 3, d - 1, d - 2 of i, with 0 for the
  left member (`label_order`). [E] Equivalently, the list starts with the four units of the quaternions in their usual order and
  replaces each label b by (b, 0), (0, b). Plain bit reversal exchanges the two highest bits, and so agrees on half of the rows. The
  labels are thus in another order than the index of `cd_core`, whose highest bit is the outermost member. [T]
- The table of 2,048 rows holds the negatives of 815 of its points, and 8 signed coordinate permutations preserve it, as
  stated in the conversations. The tables of 32, 256, 512 and 1,024 rows have 192, 24, 4 and 4 (`roots_in_tables`,
  `table_symmetries`). [E]
- The octonions with all coordinates in Z or all in Z + 1/2 are closed under the product (`half_integer_octonions`): the units
  e_i and h = (e_0 + ... + e_7)/2 span them over Z, and every product of two of these nine lies in the set. A map that would
  restore closure has nothing to restore. The set is no maximal order: adding (e_0 + e_i + e_j + e_k)/2 for a line {i, j, k}
  of the Fano plane gives a larger closed set, one for each of the seven lines. [E]

Fails:
- The points are not the vertices of 4_21, which are the 240 roots of E_8. In the usual coordinates 112 of the roots are
  integer and 128 half-integer. The table of 32 rows holds no root, and those of 256, 512, 1,024 and 2,048 rows hold 1, 3, 14
  and 97; the points have squared norms up to 8 (`roots_in_tables`). [E] Every integer vector with even coordinate sum does
  lie in the E_8 lattice: the integer roots e_i + e_j and e_i - e_j generate D_8, which is the set of these vectors. [T]
- The half-integer octonions above are not the E_8 lattice. With the norm as the sum of squares they hold 16 vectors of norm
  1; those of even coordinate sum hold 240 of norm 2 and none of norm 1 (`half_integer_octonions`). [E] The latter are D_8
  with its shift by h, since h has coordinate sum 4, and that is the E_8 lattice in its usual coordinates. [T]
- The doubling rule (a, b)(c, d) = (ac - d b*, a d + b c*) of one conversation loses |xy|^2 = |x|^2 |y|^2 at dimension 4
  (`doubling_rules`), where its halves commute and it is the "Prather" variant recorded above. With a* d + c b in the second
  place the identity holds through dimension 8, as the p-adic section records. [E]
- The dimension 248 = 240 + 8, roots and rank, belongs to the Lie algebra e_8. The lattice and the polytope 4_21 lie in R^8
  and span it, so their dimension is 8, and not 248, 56 or 4, as several conversations state. [T]

Unsupported: spectra, averages and simulation results that the conversations report without the code or data behind them,
since the export holds no output of a tool, and statements whose maps or objects the conversation leaves undefined.

### Zero products of two-term elements as a graph

The conversations count the zero products (e_a + s e_(h+b)) (e_c + t e_(h+d)) = 0 with signs s, t in the algebra of dimension 2h, h a
power of two from 8 on, with a, b, c, d in 1, ..., h - 1 and a xor b = c xor d = S, the strut. The vertices are the pairs (a, b) with a not b, and
(a, b) ~ (c, d) when some choice of signs gives 0. This graph is that of the [box-kites by strut
constant](../../evidence/cd-box-kite-strut-counts/README.md), which has twelve edges for each box-kite. The function `zero_product_graphs` multiplies the elements of
every cell at dimension 16, 32 and 64.

Write x y for the product of units, which is a unit up to sign. Distinct imaginary units anticommute, and x (x y) = -y = (y x) x. A pair (a, b) is
adjacent neither to itself nor to its exchange (b, a): in both products the two components ask for opposite values of s t. [T] The statements
below leave these cells out.

1. (a, b) ~ (c, d) exactly when e_a, e_c, e_b do not associate, and the graph has E = (h - 2)(h - 4)(h + 6)/4 edges in all. [T] Let s(x,y) be the
   sign of e_x e_y. The doubling (p, q)(r, u) = (p r - u* q, u p + q r*) gives s(h+b,h+d) = s(d,b), s(a,h+d) = s(d,a) and s(h+b,c) = -s(b,c). Both
   components of the product hold two terms on one unit. They vanish exactly when s t = -s(a,c) s(d,b) and s t = s(d,a) s(b,c), so some signs give
   0 exactly when s(a,c) s(d,b) = -s(d,a) s(b,c), an equation in the algebra of dimension h, where d = a xor b xor c. The rules above give s(a xor c, b) = -s(d,b), s(a, c xor b) = s(d,a) and s(c,b) = -s(b,c), so
   (e_a e_c) e_b = e_a (e_c e_b) reads s(a,c) s(d,b) = s(b,c) s(d,a). Two units generate an associative algebra, so a
   non-associating triple has independent indices, and then (a, b) and (c, d) are vertices, distinct and not exchanged. Ordered edges and ordered
   non-associating triples of dimension h thus correspond one to one. The relation ~ is symmetric by anticommutation, so E is half the number
   (h - 2)(h - 4)(h + 6)/2 of the [associator census](cd_associator_defect_census.md). In D = 2h this is E = D^3/32 - 7D/2 + 12, which the
   [survey](open_gororoba_survey_deep_notes.md) finds at five dimensions and leaves unproved.
2. Exchanging c and d keeps an edge and reverses its type, the product s t. [T] The two components demand s t = -s(a,c) s(h+b,h+d) and
   s t = -s(a,h+d) s(h+b,c), and the exchange turns each demand into the negative of the other. Hence each strut has as many edges
   of type +1 as of type -1. The three exchanges at a triangle act freely, because no vertex is adjacent to its exchange, and an orbit of 8
   holds the four type patterns of one parity twice each. So a quarter of all triangles have three equal types, as the conversations report from counts.
3. The graph has (h - 2)(h - 4)(3 h^2 + 18 h - 196)/60 triangles for every h = 2^k >= 2. [T] The proof, with its check, is statement 2 of the
   [sign automaton record](../../evidence/cd-sign-automaton/README.md), whose statement 1 also proves the rule for the edges in 1 a second time.

The share of edges among the cells of one strut is the share B/T of box-kites among the octahedra. The recursion of the record above gives T - B a
factor of 4 per doubling for a fixed strut, while T = (g - 1)(g - 2)/6 with g = h/2. For the struts 9 to 15 the share is 3/7 at dimension 32, then
19/35, 91/155 and 395/651, that is 1 - (3/8) h^2 / ((h - 2)(h - 4)), and tends to 5/8. One conversation states that it tends to 1, which is
false for every strut that is neither at most 8 nor a power of two. [T]
