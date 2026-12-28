# A_5 Stiefel inclusion and gap-witness germs from the Pfaffian factorization

`result.json` is the output of
[`scripts/a5_stiefel_pfaffian_germs.py`](../../../scripts/a5_stiefel_pfaffian_germs.py) `--out`.
It carries two registry statements, each proved in writing below. The first is that every
nonzero A_5 Stiefel element is a zero divisor (`a5-stiefel-universal`). The second is that
the tangent bound is the local dimension at the twelve gap witnesses
(`a5-nonzero-divisor-two-dimension-gap`). Every decision rests on an exact computation over
Z, Z[i] or Q(i) from `gororoba_quantum/cd_core.py`; no floating-point value and no random
draw enters. Gate core-690 regenerates `result.json` with `--check`, and gate core-691 runs
`--self-test` in normal and `-O` modes.

## Conventions

The product is the cd_core doubling (a, b)(c, d) = (ac - conj(d) b, da + b conj(c)), with
e_p e_q = cd_sign(dim, p, q) e_(p XOR q). An element y = (p, q) of A_5 with p, q in A_4 is
doubly pure when y_0 = y_16 = 0. For such a y put z = p + i q in C^15, z_k = y_k + i
y_(16+k) (k = 1..15), where i is a scalar unit that commutes with the algebra. Write u =
z_1..z_7, mu = z_8 and v = z_9..z_15. Every product of two vectors below is complex
bilinear, with no conjugation:

- U = u.u, V = v.v, W = u.v;
- Q = z.z = U + mu^2 + V;
- Delta = U V - W^2 and G = Q^2 - 4 Delta.

C_z is the 15 x 15 Im-block of left multiplication by z on Im (A_4)_C. Its entry (a, b) is
the e_a coefficient of z e_b, which is cd_sign(16, a XOR b, b) z_(a XOR b) for a != b.
A(z, t) = [[0, -t^T], [t, C_z]] is 16 x 16. R_k = {y : rank L_y <= 32 - k} is the closed
rank cone and S_k = {rank L_y = 32 - k} the exact stratum. D_(5,k) is the unit section of
S_k ([local-dimension record](../rank_locus_local_dimension/README.md)).

## Finite computations

Each item is an exact check in the record. Each states what it establishes.

1. **Cofactor identity** (`factorization`). Over Z[z]:
   - C_z is skew and C_z z = 0;
   - for j = 1..15 the signed maximal Pfaffian P_j = (-1)^(j-1) Pf(C_z with row and column
     j removed) equals Q G z_j, coefficient by coefficient (995 terms each);
   - over Z[z, t], Pf A(z, t) = -(z.t) Q G.

   The Pfaffians come from memoized expansion along the first index. The routine is checked
   against Pf^2 = det (flint) on integer skew matrices of orders 2 to 10.
2. **Transport** (`transport`). On all 30 imaginary basis elements y and all 32 basis
   vectors x, the map phi(r, s) = r + i conj(s) satisfies phi(y x) = A(z, conj z)
   conj(phi(x)). Here conj(s) is the Cayley-Dickson conjugate, and the outer conj acts
   coefficientwise. Both sides are real-linear in y and in x, so the identity holds on the
   whole doubly pure space. phi is a real-linear bijection R^32 -> C^16, so rank_R L_y = 2
   rank_C A(z, conj z).
3. **Square-zero cross-check** (`square_zero_route`). Over Z[z], z (z x) = -Q x for the eight
   vectors x in {(h, 0), (0, h) : h = 1, u, v, uv}, where uv is the octonion product. At u =
   e_1, v = 2e_1 + 2e_2, mu = 3i, where Q = 0, the eight vectors have complex rank 8.
4. **Derivations** (`derivations`). The derivations of the cd_core octonions form a
   14-dimensional space, solved exactly. Each, acting as D (+) D on both octonion halves of
   A_4, is a skew derivation of the sedenion table on all 256 basis pairs, and it kills e_0
   and e_8.
5. **Witness rows** (`witnesses`). These are the twelve rows of the
   [local-dimension record](../rank_locus_local_dimension/README.md) whose family has a
   non-zero-divisor entry: witnesses 1, 8 and 15 (nonzd-axis); 4, 11 and 18
   (zd-nonzd-locus); 5, 12 and 19 (zd-nonzd-generic); 6, 13 and 20 (nonzd-nonzd-locus).
   The script regenerates them and requires them to equal the retained coordinates. At each
   it computes, by exact integer kernels:
   - the nullity;
   - the rank of the Schur differential h -> N_l^T L_h N_r, giving the cone dimension of
     T(x);
   - whether e_8 and e_24 lie in T(x);
   - dim T(x) cap H_5^perp, where H_5 = span{e_0, e_8, e_16, e_24}.

   It also records the family-specific data that the proofs below cite.
6. **Controls** (`controls`). These are structured points with no random draw.
   - e_1 and e_1 + e_2 + e_18 have Q G != 0 and nullity 0.
   - e_1 + e_18 has Q = 0 and nullity 12.
   - Moreno's e_1 + e_10 + 2 e_24 has G = 0, Q = -2 and nullity 4.
   - In the incidence pair e_1 + e_10 + e_25 + e_27 (nullity 8) and e_1 + e_10 + e_25 + e_28
     (nullity 4), both points have Q = G = 0. The curve test of the nullity-8 proof passes at
     the first and fails at the second.

The self-test breaks each identity:
- a flipped e_3 e_12 structure constant leaves C_z non-skew;
- a skew sign flip of one C_z entry pair breaks the cofactor and bordered identities;
- no cofactor equals G z_j or Q z_j, so both factors are needed;
- transport without conj(s) fails;
- z (z e_m) = -Q e_m fails on 14 of the 16 basis vectors;
- the G.I9 nullity-4 point fails the curve test.

It also rejects eight corrupted witness rows.

## Theorem 1: every nonzero A_5 Stiefel element is a zero divisor

Let y = (a, b) with a, b pure in A_4, <a, b> = 0 and |a| = |b|, y != 0.

*Proof.* y is doubly pure, and z = a + i b has Q(z) = |a|^2 - |b|^2 + 2i<a, b> = 0. By item
1, Pf A(z, conj z) = -(z.conj z) Q(z) G(z) = 0. Then det A = (Pf A)^2 = 0. The rank of a
skew matrix is even, so rank_C A <= 14. Item 2 gives rank_R L_y <= 28, so L_y has a kernel
of dimension at least 4. A nonzero x with y x = 0 makes y a zero divisor. QED.

The proof uses no density or genericity step. It covers every Stiefel point, including
those where u and v are dependent or isotropic. By `a5-stiefel-pfaffian-reduction`,
|det L_(a,b)| = |Pf(L_a + i R_b)|^4. Theorem 1 therefore says Pf(L_a + i R_b) vanishes on
the whole Stiefel set, which is the condition the registry boundary of
`a5-stiefel-universal` names. The same identity gives det_R L_y = |Pf A|^4 = N^4 |Q G|^4
with N = z.conj z for every doubly pure y. A doubly pure y is therefore a zero divisor
exactly when Q(z) G(z) = 0.

**Independent cross-check (item 3).** This route does not use item 1.
- For pure z with Q(z) = 0, left multiplication L_z on (A_4)_C squares to zero on the span
  X(z) of the eight vectors. So L_z X(z) lies in ker L_z, and dim ker L_z >= 4 wherever X(z)
  has rank 8.
- That set is Zariski open in the quadric Q = 0. It is nonempty by the exact point of item
  3, and Q = 0 is irreducible, since a quadratic form of rank 15 is not a product of linear
  forms. So the set is dense, and the 13 x 13 minors of L_z vanish on the whole quadric.
- ker L_z cap Im (A_4)_C lies in ker C_z and has dimension at least 3. So rank C_z <= 12 and
  rank A(z, t) <= 14 for every t.

The route is a computational form of the companion's alternativity argument (its Theorem
G10) and reaches the same bound.

## Theorem 2: the tangent bound is the local dimension at the twelve gap witnesses

At each witness x of the four families below, the germ of R_k at x is a smooth manifold P
of cone dimension dim T(x). Hence S_k = R_k = P near x. D_(5,k) has local dimension dim
T(x) - 1, which is the unit tangent bound and two above the family. T(x) is the direct sum
of the family tangent and span{e_8, e_24}.

**Sandwich lemma.** Let x have nullity k and choose a nonzero (32 - k)-pivot block of L_x.
Near x, rank L_y = 32 - k + rank S(y), where S is the Schur complement, so R_k = {S = 0}.
The differential of S at x is h -> N_l^T L_h N_r for the kernel bases fixed by the pivot.
Another choice of bases changes it by invertible maps. If this map has rank c, then c
entries of S with independent differentials cut out a smooth manifold M of dimension 32 - c
= dim T(x), and R_k lies in M near x. Suppose a smooth manifold P of dimension dim T(x)
passes through x inside R_k. Then the inclusion P -> M is a local diffeomorphism, so P = R_k
= M as germs. The pivot persists near x, so rank L_y >= 32 - k there and S_k = R_k near x.
The cone is transverse to the sphere at x != 0, which subtracts one dimension.

**The four pieces.** Item 5 holds at every witness:
- the recorded nullity equals the family's;
- e_8 and e_24 lie in T(x);
- dim T(x) cap H_5^perp = dim T(x) - 2;
- dim T(x) - 1 = family dimension + 2.

| Family | Witnesses | k | Piece P through x | dim T(x) (cone) | P in R_k by |
| --- | --- | --- | --- | --- | --- |
| nonzd-axis | 1, 8, 15 | 12 | quadric cone V | 16 | `a5-nullity12-quadric-germ` (established) |
| zd-nonzd-locus | 4, 11, 18 | 8 | orbit image below | 22 | curve identity plus automorphism invariance |
| zd-nonzd-generic | 5, 12, 19 | 4 | {y_0 = y_16 = 0, G(z) = 0} | 28 | Theorem 1's identity: G = 0 gives Pf A = 0 |
| nonzd-nonzd-locus | 6, 13, 20 | 4 | Stiefel cone {y_0 = y_16 = 0, Q(z) = 0} | 28 | Theorem 1 |

- *Nullity 4.* At witnesses 6, 13 and 20, Q(z) = 0, and at 5, 12 and 19, G(z) = 0, all
  exactly. Q is nonzero at 5, 12 and 19. The real Jacobian of y_0, y_16, Re F and Im F has
  exact rank 4 at x, for F = Q or G. So P is a smooth 28-manifold near x, and P lies in R_4
  because Pf A(z, conj z) = -N Q G vanishes on it.
- *Nullity 12.* Witnesses 1, 8 and 15 are e_1 + e_25, e_2 + e_26 and e_3 + e_27, which lie
  on V. The established claim proves V = R_12 there. The record repeats the tangent
  dimension 16 and the e_8 and e_24 memberships.
- *Nullity 8.* Let x be a zd-nonzd-locus witness, z its coordinates, lambda = u.v / U and n
  = v - lambda u. The record finds U != 0, mu = 0 and lambda = -i. It also finds n
  isotropic, orthogonal to u and an eigenvector of the octonion cross product of u with
  eigenvalue rho, where rho^2 = -U and rho is in Q(i). The proof uses only U != 0 and mu =
  0. Define the polynomial curve

  z(k) = ((1 + U k^2) u, -2 lambda U k, lambda (1 - U k^2) u + (1 + U k^2) n),

  with z(0) = z. It is the conic mu^2 + (1 + lambda^2) U = 0 through x, scaled to clear
  denominators.
  - *z(k) lies in R_8 for every complex k.* Each order-12 principal Pfaffian of C_(z(k)) is
    a polynomial in k of degree at most 12, since z(k) has degree 2. rank C_(z(k)) = 10 at
    the 13 integers k = 0..12 makes all of them vanish there, hence identically. For a skew
    matrix, vanishing of every order-12 principal Pfaffian is rank <= 10, since a nonzero
    Pfaffian of order 14 expands into order-12 ones. Bordering adds at most 2 to the rank,
    so rank_C A(z(k), conj z(k)) <= 12, and item 2 gives nullity L_y >= 8.
  - *The orbit stays in R_8.* For X in C^14, D_X is a complex combination of the item-4
    derivations. g = exp(D_X) is an automorphism of (A_4)_C, by the Leibniz rule. It fixes
    1 and maps Im (A_4)_C to itself, so C_(g w) = g C_w g^(-1). Scalars s give C_(s w) = s
    C_w. So Psi(X, s, k) = s exp(D_X) z(k) has rank C <= 10 and lies in R_8.
  - *Dimension.* At (0, 1, 0) the complex differential of Psi spans {D_i z} together with z
    and z'(0) = -2 lambda U e_mu, of complex rank 11 (exact). The real differential
    therefore has rank 22 at the base point, and rank at least 22 nearby. The image lies in
    R_8 near x, which lies in the 22-dimensional Schur manifold M, so the rank is at most
    22. By the constant-rank theorem the image of a small neighborhood is an embedded
    22-manifold P in R_8 through x, and the sandwich lemma applies.

  The pieces sit in R_8, so this route needs neither G2(C) transitivity nor the SL_3
  stabilizer.

**The e_8, e_24 clause.** T(x) is the tangent space of the germ. It contains e_8 and e_24,
and T(x) cap H_5^perp has dimension dim T(x) - 2. The family lies in S_k cap H_5^perp, so
its tangent space lies in T(x) cap H_5^perp. That space has the family's cone dimension, so
the two coincide, and T(x) = T_family (+) span{e_8, e_24}.

## Imported results

- `a5-nullity12-quadric-germ` (established, gate core-677) for witnesses 1, 8 and 15.
- The family dimensions 13, 19, 25 and 25 of the local-dimension record. They come from
  Theorem 1.5 of math/0702075 and Theorem 15.7 of math/0511691. They enter only the clause
  "two above the family" and the identification of the H_5^perp part of T(x).
- Standard facts:
  - the principal-minor theorem for skew matrices;
  - Pf^2 = det;
  - the Leibniz rule for exp of a derivation;
  - the implicit-function and constant-rank theorems;
  - irreducibility of a nondegenerate quadric, for the cross-check only.

## Falsifiers and scope

Any of the following refutes the argument where it occurs:
- a cofactor coefficient off Q G z_j;
- a transport mismatch on a basis pair;
- a witness off its piece, or a Jacobian rank other than 4;
- a curve point with rank C_z above 10;
- an orbit rank below 11;
- e_8 or e_24 outside T(x);
- a nullity other than the family's.

None occurred. Theorem 1 is universal over the Stiefel set. Theorem 2 is a statement about
local germs at the twelve recorded witnesses only. It does not cover:
- a covering of D_(5,4), D_(5,8) or D_(5,12);
- smoothness elsewhere on the families;
- the Proposition 8.2 and Moreno points outside H_5^perp (Proposition 8.2's are in
  `a5-nullity12-quadric-germ`);
- the U = 0 or n = 0 parts of the incidence equations.

Theorem 1's zero-divisor statement is formalized in Rocq in gororoba-math (commit f69cf7506, the pin of
`ci/gororoba_math.pin`): `gororoba-math:rocq/quantum/StiefelA5ZeroDivisor.v` proves `stiefel_zero_divisor` over any field
that contains an i with i^2 = -1 and in which 2 is invertible, and `gororoba-math:rocq/quantum/StiefelA5Real.v` proves
`real_stiefel_zero_divisor` over R. The Pfaffian expansion and its symplectic kernel lemma are in `Pfaffian.v`, the
coefficient certificate in `StiefelA5Certificate.v` (checked by `vm_compute`), its evaluation in `StiefelA5Pfaffian.v`
and the transport identities in `StiefelA5Transport.v`. In Lean, gororoba-math at
commit 428e4be6c proves the nullity bound of Theorem 1 (`four_le_finrank_ker_stiefel`) and `det L_y = N^4 |Q G|^4` on
doubly pure y (`det_mulLeft_level_five`), in
`lean/GororobaMath/CayleyDickson/StiefelZeroDivisorDimension.lean` (sha256
`bf4ec450d81709e8bc3330b1c1bf96a48c53c75ffcc37891f5a4aa2a412e6256`) and `DoublyPureDeterminant.lean` beside it (sha256
`4e83a6ce191bcfa6c116fd9263dd8cca58bdc53ada3c17ffec7ae55e21445f33`). On doubly pure y the identity D_14 = N |Q G|^2 for
Koebisu's polynomial, defined from the traces of (L_y^T L_y)^k as in his paper, is `Koebisu.D14_mk` of
`lean/GororobaMath/CayleyDickson/KoebisuDoublyPure.lean` at commit fabd7215b (sha256
`c61ec0d89b9c8a07db014616088141b22d53c1d31e7b50ab401f3fc76ea080f1`). Theorem 2 is not formalized.

## Relation to the companion and the earlier review

The arguments revise chapters 02 and 03 of the DAS MERGUS companion.
- Theorem G12, the identity P_j = Q G z_j, is recomputed here by independent code.
- G10 appears as the item-3 cross-check.
- G11 and G13's germ step correspond to the nullity-4 rows.
- G16's nullity-8 inclusion is replaced. The companion moves (u, n) to a canonical form by
  G2(C) and SL_3 transitivity and certifies 455 Pfaffians there. This bundle proves
  inclusion only for the orbit of a curve through each witness, which removes both
  transitivity imports. G16's universal statement, that every point of the incidence
  equations with U != 0 lies in R_8, is neither checked nor established here.

The [earlier review](../../archive/reviews/2026-10-25-das-mergus-algebra-review.md)
supported Theorem 1 by randomized identity tests and left the nullity-8 inclusion resting
on imported transitivity. The present computations replace both with exact identities.

## Literature

Moreno asks (math/0512517, Section 5) whether every Stiefel element of A_(n+1) is a zero divisor;
[the A_6 witness](../moreno_stiefel/README.md) answers no at A_6. A search on 2026-10-25 of arXiv, the
twelve citations of math/0512517 that Semantic Scholar listed on that date, and zbMATH Open found no answer for A_5. Two
registered sources bear on it:

- [Biss, Christensen, Dugger and Isaksen](../../notes/math-0702075.md), Theorem 1.5, settles a
  codimension-2 slice for every n. Their element {a, b} = (a + b, i (b - a)) / sqrt 2, with a, b in
  C_n^perp and i = i_n, parametrizes H_(n+1)^perp, the complement of the span of (1, 0), (0, 1), (i, 0)
  and (0, i). With p = a + b and q = i (b - a), L_i is an isometry and skew, so
  |p|^2 - |q|^2 = 4 <a, b> and <p, q> = 2 <a, i b>: the Stiefel conditions on (p, q) are exactly
  C-orthogonality of a and b, and the paper's summary of Theorem 1.5 reads "if a and b are C-orthogonal,
  then {a, b} is always a zero-divisor". A scratch exact computation with `cd_core` confirmed both
  relations, signs included, on 400 integer pairs. The A_6 witness has coefficient 1 on e_48 = (0, i_5),
  so it lies off that slice. Theorem 1 here adds the e_8 and e_24 directions at n + 1 = 5, which the
  paper's introduction leaves for future work.
- [Koebisu](../../notes/2608.08232.md) proves det L_x = N(x)^2 D_14(x)^2 in A_5, so x is a zero
  divisor exactly when D_14(x) = 0, and asks whether D_14 has an expression in simple geometric invariants.
  On doubly pure elements Theorem 1 gives D_14 = N |Q G|^2, which the paper does not state; its explicit
  factorization covers only the embedded sedenions (a, 0).

A wider search on 2026-11-22 and 2026-11-23 found no answer either. It covered:

- the works citing math/0512517: twelve in OpenAlex and thirteen in Semantic Scholar. Ten works are in both lists.
  OpenAlex alone lists BCDI II (math/0702075) and Latre's 2019 thesis on hypercomplex algebras for computation.
  Semantic Scholar alone lists Koebisu's sedenion paper (arXiv 2512.13002), a report on hypercomputation that it dates
  2007 (CERFACS TR/PA/03/34 of 2003, identified below) and a 2003 paper on Siegel modular forms, a false match.
  Zhilina's arXiv 2611.20105 on Barnes-Wall
  lattices concerns lattice closure and cites the preprint in a background range citation ("Moreno [15-17]"). Latre's
  thesis cites it only for the count of distinct eigenvalues of L_x^2 (Moreno's Section 3). Both were filed in
  gororoba-documents-private with transcriptions on 2026-11-23. Every citing passage with a transcription was read. Zhilina's papers (arXiv
  2608.28176, 2608.28163, 2608.26903, 2608.26893, 2608.26890) cite the preprint as background; 2608.26893 and
  2608.26890 do so in range citations such as "Moreno [14-16]". Koebisu's 2512.13002 cites it as later geometry in higher algebras. The BCDI eigentheory
  paper (arXiv 0905.2987) cites it, as a 2007 preprint of Moreno and González-Flores, for the start of its eigentheory
  approach. None states an answer to the question. Guterman and Zhilina's two Journal of Mathematical Sciences papers
  (zbMATH 1471.17009, 2019, and 1508.05105, 2023) have no arXiv version. The 2019 paper, its Zapiski POMI 472 original
  (already filed) and the Fundam. Prikl. Mat. 23:3 original of the 2023 paper, filed on 2026-11-23, cite the preprint
  only in their reference lists and in a background sentence on attempts to classify zero divisors. Chatelin's
  Dickson-algebra chapter (Qualitative Computing, 2012) credits Moreno's reports of 2001 and 2003 and drafts of his
  2004 and 2006 papers, and states nothing about Stiefel elements. Chapter 4 of the same book does. Its Corollary 4.8.2
  (p. 142) proves that a nonzero (a, b) is a zero divisor when a and b are doubly pure, |a| = |b| and <a, b> = <ã, b> = 0, with
  ã = (-a_2, a_1) for a = (a_1, a_2), and Theorem 4.8.2 (p. 143) places a complex Stiefel manifold of such pairs among the
  zero divisors. These pairs lie on H^perp, the slice of BCDI Theorem 1.5, so they do not answer the question. The journal
  versions of 2608.26903 (2021), 2608.26893 (2023) and 2608.26890 (2024) and of the Fundam. Prikl. Mat. paper (2023), read
  on 2026-12-26 for each citation of the preprint, cite it as background too, and none of the four names a Stiefel element;
- Moreno's 14 documents in zbMATH Open, where math/0512517 appears only as the arXiv preprint; the later items were
  screened by title, and no title treats the question;
- zbMATH Open "Cayley-Dickson zero divisors" (39 documents, titles screened) and "Cayley-Dickson Stiefel" (6, among
  them Reggiani's sedenion geometry and Moreno's Hopf-construction paper);
- arXiv abstracts with Stiefel and Cayley-Dickson, sedenion or pathion (3: math/0512517 and two sedenion papers),
  and the 7 Cayley-Dickson zero-divisor abstracts of 2024 to 2026;
- the papers read in full, per the reading scopes their notes record: Moreno's companions math/0404172 (22 pages) and
  math/0512516 (12 pages), BDI (math/0511691, 29 pages), BCDI 2007 (math/0702075, 22 pages) and BCDI 2009 (0905.2987,
  17 pages). Koebisu's A_5 paper (arXiv 2608.08232, 11 pages) was read where its note cites it; neither the note
  nor its docs/SOURCES.json entry, whose reading scope covers the rights check, records a mathematical reading scope. Every Cayley-Dickson transcription in the documents repositories that mentions a Stiefel element was
  also read.

OpenAIRE and BASE were searched on 2026-11-23. OpenAIRE found two CC BY Zenodo preprints by Zhou and Zhou, now in
gororoba-documents-public. Their stratified catalogue of trigintaduonion zero divisors (Zenodo 23451124, 2026-10-18)
places the parallel Stiefel family ((u, 0), (0, εu)) of A_5 at left-annihilator dimension 12; its "500 equal-norm
orthogonal samples, all zero divisors" calibrate the sedenion (n = 4) criterion, not A_5. It states no theorem about
every A_5 Stiefel element and does not answer the question. BASE returned only math/0512517 and Reggiani's sedenion
geometry.

The Internet Archive's Wayback Machine holds the CERFACS report server and settles the Chatelin leads, all read on
2026-11-23. The report that Semantic Scholar lists as of 2007 is F. Chaitin-Chatelin, *Elements of Hypercomputation on R and
Z2 with the Dickson-Albert inductive process*, CERFACS TR/PA/03/34 (2003; captures of 2005 to 2007). It and her reports
TR/PA/05/56, TR/PA/06/07 and TR/PA/07/55 credit Moreno's weak alternativity, his complexification of the singular values of
L_a and private communications of 2004, and state nothing about Stiefel elements. Their references identify the Moreno
manuscripts her book cites: *Alternative elements in the Cayley-Dickson algebras* (arXiv math/0404395), *The exponential
map on the Cayley-Dickson algebras* (math/0405424) and *Hopf construction map in higher dimensions* (math/0404172), all
already read; *The higher dimensional Cayley-Dickson algebras* (CINVESTAV manuscript, 2001) has no public copy found.
TR/PA/07/55 (2007) is dedicated to the memory of Guillermo Moreno. Chatelin's
2007 chapter (Randomness and Complexity, from Leibniz to Chaitin, World Scientific, DOI 10.1142/9789812770837_0002) does not
cite Moreno. Her book *Qualitative Computing* (2012) is a lending-only item at archive.org (qualitativecompu0000chai);
its Section 4.8.4 was read on 2026-12-26 and is described above.
archive.org's item search for Cayley-Dickson, sedenion and Moreno returns only arXiv mirrors already read.

MathSciNet and Google Scholar were not searched. On 2026-11-23 MathSciNet answered with its institutional login page,
also in a visible Firefox session, and no working sign-in was available; Google Scholar answered with a JavaScript bot
challenge, and in the visible Firefox session its CAPTCHA repeated after each solution. The Semantic Scholar website
asks for a human check as well. A record of the paper as a CINVESTAV internal report ("Reporte
interno - CINVESTAV", listed by biblat.unam.mx behind a browser check) is unscreened; it may be the 2007 version that
BCDI cite. The hypercomputation report (Semantic Scholar CorpusId 6523462) has no Crossref or OpenAlex record under its
title; the CERFACS report lists identify it as TR/PA/03/34.

The queries of 2026-11-23, with their raw counts:

| Index | Query | Hits | Identifiers |
|---|---|---|---|
| Semantic Scholar | `GET /graph/v1/paper/arXiv:math/0512517/citations` | 13 | arXiv 2611.20105, 2512.13002, 2608.26890, 2608.26893, 2608.28163, 2608.28176, 2608.26903, 0905.2987, math/0511691; DOI 10.1007/s10958-023-06285-5, 10.1007/s10958-019-04390-y; math/0304432 (a false match); CorpusId 6523462 (CERFACS TR/PA/03/34) |
| OpenAlex | citing works of W1666677827 | 12 | the ten works both lists share, plus BCDI II (math/0702075) and W7148922902 (Latre 2019); without Koebisu 2512.13002, the false match and TR/PA/03/34 |
| zbMATH Open | `ai:moreno.guillermo-romero` | 14 (a later replay returned 15, one by a different author) | math/0512517 indexed as the arXiv preprint (zbMATH 900026941) |
| zbMATH Open | `Cayley-Dickson zero divisors` | 39 | titles screened |
| zbMATH Open | `Cayley-Dickson Stiefel` | 6 | Reggiani 2024; Moreno 2004 (Hopf construction) and 2005; Lambert-Kibler 1988; Rodriguez-Ordonez 2010; Antolin Camarena-Villarreal 2026 |
| arXiv API | `all:Stiefel AND (all:"Cayley-Dickson" OR all:sedenion OR all:pathion)` | 3 | math/0512517, 2411.18881, 2512.13002 |
| zbMATH Open | `au:Zhilina ti:Cayley` | 10 | 1471.17009 and 1508.05105 (Journal of Mathematical Sciences, closed), 1511.17003, 1511.17004, 1537.17010, 1523.17002, arXiv 2611.20105, 2608.26893, 2608.28176, 2608.28163 |
| arXiv API | `au:Zhilina` | 16 | no arXiv version of 1471.17009 or 1508.05105 |
| Crossref | `query.bibliographic=Elements of Hypercomputation Dickson-Albert inductive process` | no title match | nearest: Chatelin, "Hypercomputation in Dickson Algebras" (2012 chapter, DOI 10.1142/9789814322935_0002) |
| OpenAlex | `Elements of Hypercomputation on R and Z2 with the Dickson-Albert inductive process` | 0 | none |
| OpenAIRE | `graph/v1/researchProducts?search=Stiefel Cayley-Dickson` | 9 | Lambert-Kibler 1988, math/0512517, 2411.18881, Rodriguez-Ordonez 2010, Zenodo 23451124 and 23151835 (Zhou and Zhou), three unrelated |
| BASE | `Stiefel "Cayley-Dickson"` | 4 | math/0512517 and 2411.18881, each from arXiv and DataCite |
| Wayback CDX | `cerfacs.fr/algor/reports/<year>/TR_PA_*` and the report lists `algo_reports_<year>.html`, 2000 to 2008 | 6 Chatelin hypercomplex reports | TR/PA/00/74, 03/08, 03/34, 05/56, 06/07, 07/55 |
| archive.org advancedsearch | `Moreno AND "Cayley-Dickson"`; `"Qualitative computing" AND Chatelin` | 5; 1 | q-alg/9710013, math/0404172, math/0404395, math/0405424, math/0511691; qualitativecompu0000chai (lending only) |
| arXiv API | `(abs:"zero divisor" OR abs:"zero divisors") AND abs:"Cayley-Dickson" AND submittedDate:[202401010000 TO 202612312359]` | 7 | 2608.28176, 2608.28163, 2608.26893, 2608.08232, 2606.27798, 2505.11747, 2411.18881 |

## Replay

```sh
"$PYTHON" -B -W error scripts/a5_stiefel_pfaffian_germs.py --check docs/evidence/a5-stiefel-pfaffian-germs/result.json
"$PYTHON" -B -W error scripts/a5_stiefel_pfaffian_germs.py --self-test && "$PYTHON" -B -W error -O scripts/a5_stiefel_pfaffian_germs.py --self-test
```

The check recomputes everything and compares the record, minus its `versions` field. It
measured 1.9 s on 12 CPUs (3.7 s on a cold start) and 1.7 s serially
(`GOROROBA_WORKERS=1`), with python-flint 0.9.0 on Python 3.14.7. The self-test measured
1.2 s in normal mode and 1.4 s under `-O`.
