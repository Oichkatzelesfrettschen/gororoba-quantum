# Prior-art audit: quotient information loss and CD reconstruction

Search date: 2026-12-14. Companion to [quotient recovery](quotient-recovery.md)
and [the earlier CD annihilator-varieties search](cd-annihilator-varieties-prior-art.md).
This is a broad **bounded** novelty screen, not an exhaustive proof of absence
from the world's mathematical literature. The sources below are downloadable
external references; this note does not claim to have retrieved, hashed,
fully read or licensed their original PDF bytes for rehosting. Formal
source registration, download and archival verification follow the existing
source-ledger process when the original bytes are obtained. Abstract,
indexed-excerpt, repository-note and full-proof reading scopes are
distinguished. Links are supplied for future acquisition, not promises of
permanent free access.

## Claim-by-claim disposition and bibliography

| Work / stable identifier | Direct PDF or source | Evidence and implication |
|---|---|---|
| S. Burris, H. P. Sankappanavar, *A Course in Universal Algebra* | [Author PDF](https://www.math.uwaterloo.ca/~snburris/htdocs/UALG/univ-algebra2012.pdf) | Ch. II, homomorphism theorem (6.12), indexed text. Congruence kernels, factorization and quotients are established. General observation factorization also exists as `Function.FactorsThrough` in Mathlib; the semiring identity has no novelty claim. |
| P. Nystedt, J. Öinert, *Simple Rings and Degree Maps*, arXiv:1303.6533 | [PDF](https://arxiv.org/pdf/1303.6533) | Example 3.23, indexed section. Simplicity of real CD rings is known; the short norm argument in the companion note is a proof, not a novelty claim. |
| H. Albuquerque, S. Majid, *Quasialgebra structure of the octonions*, arXiv:math/9802116 | [PDF](https://arxiv.org/pdf/math/9802116) | Abstract/indexed text. Twisted group formulation supplies the structural context for signed XOR. |
| C. Flaut, R. Boboescu, *A twisted group algebra structure for an algebra obtained by the Cayley–Dickson process*, arXiv:2103.12805, DOI 10.37863/umzh.v74i6.6949 | [PDF](https://arxiv.org/pdf/2103.12805), [journal](https://umj.imath.kiev.ua/index.php/umj/article/view/6949) | Abstract and indexed text; CD twisted group structure. Its characteristic assumptions matter; use the integral signed multiplication table to derive mod 2, not an unsupported transfer of a characteristic-not-two result. |
| J. F. Carlson, E. M. Friedlander, J. Pevtsova, *Modules of constant Jordan type* | [Author PDF](https://sites.math.washington.edu/~julia/Preprints/constant/cfp.pdf) | Indexed text; modular Jordan-type and rank invariants. Must compare rank of multiplication by augmentation elements to ranks of restricted group algebra modules; not the same classification problem by default. |
| J. F. Carlson, E. M. Friedlander, J. Pevtsova, *Representations of elementary abelian p-groups and bundles on Grassmannians*, arXiv:1106.4474 | [PDF](https://arxiv.org/pdf/1106.4474) | Abstract and indexed journal text explicitly use truncated polynomial subalgebras, constant radical/socle types. Thus the ring model is established. Mine principal ideals, radical layers and Jordan-type techniques for n≥5. |
| J.-G. Dumas, B. D. Saunders, G. Villard, *On Efficient Sparse Integer Matrix Smith Normal Form Computations*, DOI 10.1006/jsco.2001.0451 | [Author PDF](https://membres-ljk.imag.fr/Jean-Guillaume.Dumas/Publications/valence.pdf) | Theorem 5.1 and indexed passages on local ranks via elimination mod p^e. This anticipates local Smith factor algorithms. Compare actual arithmetic complexity and certificates before any algorithmic priority claim. |
| X. Caruso, D. Roe, T. Vaccon, *Tracking p-adic precision*, arXiv:1402.7142 | [PDF](https://arxiv.org/pdf/1402.7142), [author PDF](https://math.mit.edu/~roed/writings/research/padicprec.pdf) | Abstract/indexed p-adic lattice precision and differential method. Read precise hypotheses of the precision lemma and compare correlated observations, not scalar digit counts alone. |
| X. Caruso, D. Roe, T. Vaccon, *Characteristic Polynomials of p-adic Matrices* | [Author PDF](https://math.mit.edu/~roed/writings/research/charpoly.pdf) | Indexed text; matrix invariants and precision. Related, does not establish recovery of CD annihilator strata on the admissible classes considered here. |
| D. K. Biss, D. Dugger, D. C. Isaksen, *Large annihilators in Cayley–Dickson algebras*, arXiv:math/0511691 | [PDF](https://arxiv.org/pdf/math/0511691), [author PDF](https://pages.uoregon.edu/ddugger/lann.pdf) | Abstract/indexed result: for nonzero elements at n≥4 the annihilator dimensions are multiples of four, bounded by 2^n−4n+4, and all such multiples occur. Known real strata; use as exact labels and sanity checks, not as a MOD-2 rank classification. |
| D. K. Biss, J. D. Christensen, D. Dugger, D. C. Isaksen, *Large annihilators in Cayley–Dickson algebras II*, arXiv:math/0702075 | [PDF](https://arxiv.org/pdf/math/0702075), [author PDF](https://pages.uoregon.edu/ddugger/bracket.pdf) | Abstract/indexed text and earlier repo note. Analyze D-locus, near-maximal ann strata and sphere-bundle structure as restricted populations. |
| Biss, Christensen, Dugger, Isaksen, *Eigentheory of Cayley–Dickson algebras*, arXiv:0905.2987 | [PDF](https://arxiv.org/pdf/0905.2987) | Prior repository note: normalized L_a*L_a spectral structure; use for certified shifts, singular-value bounds, and comparing real versus integral rank. |
| G. Moreno, *The zero divisors of the Cayley–Dickson algebras over the real numbers*, arXiv:q-alg/9710013 | [PDF](https://arxiv.org/pdf/q-alg/9710013) | Existing repository prior-art ledger; real zero-divisor classification/control. |
| G. Moreno, *Constructing zero divisors in the higher dimensional Cayley–Dickson algebras*, arXiv:math/0512517 | [PDF](https://arxiv.org/pdf/math/0512517) | Existing repository ledger; constructive examples for signed support classes. |
| S. Reggiani, *The geometry of sedenion zero divisors*, arXiv:2411.18881 | [PDF](https://arxiv.org/pdf/2411.18881) | Earlier repository note; use the Stiefel-manifold description and symmetry information to compare restrictions on coefficient lifts. |
| S. Koebisu, *Determinant Factorization for Left Multiplication in the Sedenions*, arXiv:2512.13002 | [PDF](https://arxiv.org/pdf/2512.13002) | Earlier repo note; determinant factorization informs exact rank and integer minor bounds. |
| S. Koebisu, *Determinant Factorization of Left Multiplication in the 32 Dimensional Cayley Dickson Algebra*, arXiv:2608.08232 | [PDF](https://arxiv.org/pdf/2608.08232) | Earlier repo note; 32-dimensional determinant and strata-related polynomials. Compare their arithmetic valuations before asserting new rank certificates. |
| S. Zhilina, *On doubly alternative zero divisors in Cayley-Dickson algebras*, arXiv:2608.26893, DOI 10.1007/s10958-023-06444-8 | [PDF](https://arxiv.org/pdf/2608.26893) | Earlier repo note; characteristic not two, explicit annihilators. Candidate comparison with odd-prime reductions. |
| *Arithmetic tensor geometry*, 2026-12-11 preprint | [Pinned PDF](https://raw.githubusercontent.com/openai/math/0a7d702ba75db81ba09de7600adeefcd637588c1/preprints/Arithmetic-tensor-geometry-December-11-2026/paper.pdf) | Existing [tensor arithmetic note](tensor-arithmetic.md), not a new reading of the external paper. The existing repository Gram recovery is the direct antecedent of the objective-specific fiber test. |
| Mathlib, v4.35.0 | [Function.Basic source](https://github.com/leanprover-community/mathlib4/blob/v4.35.0/Mathlib/Logic/Function/Basic.lean) | Local pinned source: factorsThrough_iff and standard factorization definitions. Formalization extends executable scaled-digit correctness, not the general factorization theorem. |

## Query log

Web searches and arXiv full-text searches used the following families (case
and punctuation may vary); results were examined by returned snippets,
abstracts and available indexed page text. Search hits were checked for
relevance; merely containing both mathematical terms is not a direct
match. Earlier repo note links above are a separate prior reading path.

- Universal algebra congruence quotient factorization kernel Burris Sankappanavar course universal algebra pdf homomorphism theorem; deterministic information loss function fibers identifiability inverse problem functional reconstruction quotient kernel.
- Cayley Dickson algebra ideals simplicity nonassociative rings annihilators zero divisors Biss Dugger Isaksen; Cayley Dickson annihilator dimension zero divisors Biss Dugger Isaksen arxiv; Cayley Dickson sedenion algebra simple ideal real nonassociative rings simplicity Oinert; "Cayley-Dickson" "simple" nonassociative rings arxiv 1303.6533.
- Cayley Dickson algebra integral orders reduction modulo 2 associator zero divisors finite rings; Cayley Dickson characteristic two group algebra elementary abelian Cayley Dickson algebra modulo 2; Cayley Dickson algebras over rings characteristic 2 group algebra integral Cayley Dickson Bales Albuquerque Majid twisted group algebra; Albuquerque Majid quasialgebra structure octonions Cayley Dickson twisted group algebra arxiv.
- Cayley Dickson algebras characteristic 2 group algebra elementary abelian 2 group nilpotent Kisielewicz rank multiplication; Cayley Dickson reduction modulo prime integer zero divisors finite field annihilator rank mod p; "Cayley-Dickson" "modulo" "zero divisors" integer algebra finite characteristic reduction.
- Linear algebra over integers modulo prime power Smith normal form reconstruct linear map invariant kernel finite precision; Smith normal form p adic elementary divisors rank modulo prime power kernel orders exact algorithms Dumas Saunders Villard; Dumas Saunders Villard Smith normal form valence local ranks modular pdf Kannan Bachem polynomial algorithms Smith Hermite; Dumas Saunders Villard on efficient sparse Smith normal form computations pdf; Kannan Bachem polynomial algorithms Smith Hermite normal forms integer matrices pdf.
- Cayley Dickson multiplication matrix Smith normal form sedenion octonion 2-adic elementary divisors; Cayley Dickson algebra multiplication matrices Smith normal form integral mod 2 rank zero divisor finite precision; "Cayley-Dickson" "Smith normal form" zero divisors; "Cayley-Dickson" "Smith" multiplication integer lattice mod 2 annihilator rank.
- Rank multiplication square zero F2 elementary abelian group algebra Jordan type rank varieties Carlson modular representation theory; elementary abelian 2-group group algebra characteristic 2 truncated polynomial algebra augmentation ideal rank multiplication Carlson Jordan type pdf; Carlson Friedlander Pevtsova modules of constant Jordan type elementary abelian group algebra truncated polynomial pdf; rank distribution principal ideals group algebra elementary abelian 2 group augmentation ideal multiplication Boolean functions rank convolution; "group algebra" "rank" "elementary abelian" "principal ideals" characteristic two rank distribution F2 16; "exterior algebra" characteristic 2 "rank" multiplication quadratic form Pfaffian principal ideals.
- Cayley Dickson algebra singular values numerical rank perturbation exact integer rank p-adic Smith normal form precision Caruso Roe Vaccon; Caruso Roe Vaccon tracking p-adic precision arxiv; Caruso Roe Vaccon tracking p-adic precision lattice precision arxiv pdf; "Tracking p-adic precision" Caruso Roe Vaccon arxiv 1402.
- arXiv full-text query families: "Cayley-Dickson" "characteristic 2" group algebra; "Cayley-Dickson" "Smith normal form".

## Novelty gate

Established (not original): universal algebra factorization; real CD
simplicity; group algebra/truncated polynomial model; alternating
two-form normal forms; Smith theory and modular local ranks; precision
propagation; generic annihilator quotient exact sequence. The elementary
conditional arithmetic is not an independent research contribution.

Concrete deductions and new repository work: exact mod-2 census and
dimension-16 leading-form rank proof; all-modulus indistinguishable
primitive CD lifts with different annihilator dimensions; exact Gram
observation fiber and invariant-sensitive missing bit; a formal scalar/
coordinate precision criterion and decoder. All use standard techniques.
No exact priority is asserted for any of these deductions. In the bounded
queries above, no directly matching paper on the combined problem of
signed CD integral local Smith profiles versus real annihilator strata
was identified. Neither the absence nor the match of a particular
rank-count table to a specific earlier paper has been established in
full-text bibliographic databases.

Next: search MathSciNet and zbMATH Open directly (including subject and
citation fields, publication language variants); mine cited/citing works
for modular CD orders, multiplication matrices of characteristic-two
exterior algebras, principal ideals under automorphisms, modular
representations, local determinantal divisors, and precision-lattice
tracking. Read relevant theorems/proofs, register verified bibliographic
identities and hashes only for retrieved originals, and maintain a
theorem-overlap matrix. In particular look for principal-ideal rank
distributions rather than assuming the n=4 count establishes novelty.
Compare larger n and restricted lift problems to those precise claims.
Do not make a worldwide novelty claim until this is done; even a more
comprehensive search cannot logically prove that no prior result exists.


## Follow-up: closer recovery literature

The [coefficient identifiability note](coefficient-identifiability.md#10-closest-prior-art-and-reading-scope)
adds generalized phase retrieval, constrained tomography, rank-metric codes
over finite chain rings, valued rank codes and rational reconstruction.
The rank-metric branch was a gap in this initial search; its nonzero
Smith-factor rank is directly relevant to the candidate-selection algorithm.
It also documents the distinct rank-one aaᵀ and full-rank Q² input classes,
sharp bounded magnitude thresholds and their exact failure witnesses.
