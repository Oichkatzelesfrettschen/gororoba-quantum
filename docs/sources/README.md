# Sources and research notes

[INDEX.md](../INDEX.md) distinguishes hosted papers from ignored local reading copies
and links every PDF source to its note and hosting evidence.

One note per paper under [notes/papers/](../notes/papers/); a note that a retained record
names by path stays in [notes/](../notes/). Each note:
- carries the citation, the URL that served the PDF, and its sha256;
- tags every statement as from-paper or inference;
- rates relevance to (a) calibration-aware compilation on IBM hardware,
  (b) Cayley-Dickson structure, and (c) factoring resource estimates.

The canonical source library lives under `docs/`: paper descriptions in
`notes/`, retained primary PDFs in `pdf/`, and repeatable research checks in
`evidence/`. [SOURCES.json](../SOURCES.json) records each PDF's URL, SHA-256,
byte count, page count, acquisition status, owning note, and exact-version
license evidence. The library publishes licensed PDFs and their aliases, and
external sources retain citations and optional ignored local reading copies;
`"$PYTHON" docs/verify_sources.py` prints the current count of each class.
Licensed original software archives retain upstream notices under
`source_archives/`; the verifier checks their inspected members and licenses.
The repository hosts no PDF; `scripts/fetch_source_cache.py` restores any reading
copy from the documents repositories and admits it only at its registered SHA-256.

The `literature -> docs` compatibility link preserves historical paths used
in source comments, verification manifests, and retained parallel-experiment checksum
paths. Both names identify the same retained files. New browser links use `docs/`, since
GitHub displays a directory symlink as a link blob. The two implementation-audit
ledgers and the two mathematical guides named by their manifests retain their original
bytes. Per-paper notes retain the scope and dates of their original readings;
older references to an ignored/local cache describe that acquisition history.
The registry records the retained copies and their fresh hash checks.

Most Nature articles are paywalled. The retained arXiv preprints remain distinct
from the versions of record, including the two explicitly named PDF aliases.
Two open-access Nature-family versions of record (s41586-026-10423-9 and
s41567-026-03466-2) carry article-level CC BY 4.0 grants and are retained.
HTML-only sources and their reading scopes appear in the registry and notes.
The repository hosts no document: a source whose license
permits redistribution (CC BY 4.0, CC BY-SA 4.0 or CC0) receives an external record with
`redistribution: explicit_license_verified`, its reading copy lives in
gororoba-documents-public, and the verifier still checks its license capture. A
publisher's license notice printed on the PDF itself counts through the `pdf-notice`
route: a JSON capture under `docs/evidence/source_rights/` records the page, the notice
verbatim, the PDF's sha256 and every metadata source that names a different license
(Chapman and Vishkautsan, Communications in Mathematics 33, on its CC BY-SA 4.0
notice). ArXiv-only
hosting grants, personal-copy permissions, and sources without an established
rehosting grant receive external records and ignored local copies under
`local_source_cache/`. The registry retains first-party evidence URLs and hashes.
Downloaded documents retain their authors' notices and licenses; repository
licensing does not relabel third-party papers. The source verifier checks local
copies when present and permits a fresh checkout without those optional files.
[`scripts/fetch_source_cache.py`](../../scripts/fetch_source_cache.py) restores
those copies from the registered URLs or from checkouts of the owner's documents
repositories gororoba-documents-public and gororoba-documents-private, which
also hold their Markdown transcriptions, and admits a file only when its size
and SHA-256 match the registry.
`reading-copies.md`, rendered on demand and git-ignored ([generated views](../runbooks/generated-views.md)) from the registry and
[`reading-copy-locations.tsv`](reading-copy-locations.tsv) by
[`scripts/source_reading_copies.py`](../../scripts/source_reading_copies.py)
and checked by the gate `sources-reading-copies-index`, links each external PDF
to its note, its public source and its copy in one of those repositories.

The [Cayley-Dickson survey at dimension 16 and above](cayley-dickson-2n-ion-survey.md) records every candidate source and its disposition.

The [coordinated research roadmap](../RESEARCH_ROADMAP.md) consolidates the
cumulative objectives, verified results, ownership, ordering, and remaining
proof and hardware gates.

The [rank-stratum research decomposition](../notes/koebisu_rank_stratum_research.md)
connects Koebisu's Question 4, exact rank predicates, local kernel reductions,
attachment geometry, and bounded hardware measurements. The
[folding and Rocq audit](../notes/open_gororoba_folding_proofs.md) identifies which
dimensional reductions preserve the algebraic information and which formal
statements the sister repository actually proves. The
[model-discrimination decision](../notes/model_discrimination_optimizer.md)
sets the hardware priority before broad atlas expenditure.

The [reality-ripple measurement design](../notes/reality_ripple_measurement_design.md)
joins the Cayley-Dickson sources to the planned atlas, walk, rank-sector, and
joint-error views. The [current campaign preparation](../../results/ripple/CAMPAIGN_PREPARATION.md)
qualifies the correction, ripple and rank cases against one audited runtime
source closure; reviewed
merge, fresh live bindings and independent family execution admission remain
gates. The completed folded-QPE archive supplies the measured evidence.
The [de Marrais source note](../notes/math-0403113.md) records
the bounded box-kite reading and the local PDF identity. A
[version-bound open_gororoba evidence contract](open_gororoba/README.md)
retains the sister repository's algebraic corrections with its provenance
and license text.

The [formal-evidence dependency plan](../notes/formal_evidence_dependencies.md)
connects faithful fold repairs, checked arithmetic, prospective count
certificates, tomography and adaptive stopping to explicit assumptions.
Its [Rocq replay bundle](../evidence/formal_certificates/README.md) retains
the new scalar obstruction and rational/real terminal-channel certificates.
The [migration validation](../VALIDATION.json) preserves the earlier 50-source
snapshot; the Howard note adds the 51st source and records its separate audit.

| note | paper | (a) | (b) | (c) |
|---|---|---|---|---|
| s41567-023-02340-9 | Glick et al., Covariant quantum kernels for data with group structure, Nat. Phys. 20, 479 (2024); preprint arXiv:2105.03406 | medium | low | low |
| [s41586-026-10423-9](../notes/papers/s41586-026-10423-9.md) | Matsumoto et al., Two-qubit logic and teleportation with mobile spin qubits in silicon, Nature 653, 391 (2026) | low | none | none |
| [s41567-026-03466-2](../notes/papers/s41567-026-03466-2.md) | Wu et al., Simultaneous high-fidelity single-qubit gates in a spin qubit array, Nat. Phys. (2026) | low | none | none |
| [2102.01682](../notes/2102.01682.md) | Corcoles et al., Exploiting dynamic quantum circuits in a quantum algorithm with superconducting qubits, PRL 127, 100501 (2021) | high | none | low |
| 2411.05760 | Deshpande et al., Dynamic parameterized quantum circuits | low | none | none |
| s42254-024-00770-9 | Abbas et al., Challenges and opportunities in quantum optimization, Nat. Rev. Phys. 6, 718 (2024); preprint arXiv:2312.02279 | high | none | low |
| 2501.09702 | Yu et al., Quantum-centric algorithm for sample-based Krylov diagonalization (ibm_fez) | medium | none | none |
| 2507.08088 | Cobos et al., Real-time dynamics in a (2+1)-D gauge theory (ibm_kingston, ibm_marrakesh) | high | none | low |
| 2505.22629 | Chen et al., Disambiguating Pauli noise in quantum computers, PRX Quantum 7, 033045 (2026) | high | none | low |
| 2509.18259 | Pokharel et al., Order from chaos with adaptive circuits on quantum hardware (ibm_fez) | medium | none | low |
| 2505.15917 | Gidney, How to factor 2048 bit RSA integers with less than a million noisy qubits | none | none | high |
| 1207.4230 | Kirshtein, Multiplication groups and inner mapping groups of Cayley-Dickson loops (2012) | none | high | none |
| 0905.2987 | Biss, Christensen, Dugger, Isaksen, Eigentheory of Cayley-Dickson algebras (2009) | none | high | none |
| math-0511691 | Biss, Dugger, Isaksen, Large annihilators in Cayley-Dickson algebras (2005) | none | high | none |
| math-0702075 | Biss, Christensen, Dugger, Isaksen, Large annihilators in Cayley-Dickson algebras II (2007) | none | high | none |
| math-0512517 | Moreno, Constructing zero divisors in the higher dimensional Cayley-Dickson algebras (2005) | none | high | none |
| 2411.18881 | Reggiani, The geometry of sedenion zero divisors (2024) | none | high | none |
| 2512.13002 | Koebisu, Determinant factorization for left multiplication in the sedenions (v2, 2026) | none | high | none |
| 1602.02843 | Bales, Periodicity of the Cayley-Dickson twists (2016) | none | high | none |
| 1602.02317 | Bales, An alternate Cayley-Dickson product (2016) | none | medium | none |
| math-9802116 | Albuquerque and Majid, Quasialgebra structure of the octonions (1998) | none | high | none |
| mckay-hadamard-matrices | McKay, Hadamard matrices: equivalence-class representatives (combinatorial data page) | none | medium | none |
| schafer-1954-cayley-dickson-flexible | Schafer, On the algebras formed by the Cayley-Dickson process (1954) | none | medium | none |
| [2205.07986](../notes/papers/2205.07986.md) | Ren and Zhao, The explicit twisted group algebra structure of the Cayley-Dickson algebra (2023) | none | high | none |
| [1003.0429](../notes/papers/1003.0429.md) | Morier-Genoud and Ovsienko, A series of algebras generalizing the octonions and Hurwitz-Radon identity (2011) | none | medium | none |
| [2512.07210](../notes/papers/2512.07210.md) | Wilmot, Automorphisms of Sedenions (2026) | none | high | none |
| [2609.10569](../notes/papers/2609.10569.md) | Gresnigt, Sedenions, Clifford Algebras, and Three Fermion Generations: A Focused Review (2026) | none | medium | none |
| [1907.07024](../notes/papers/1907.07024.md) | Heikoop, Nunez Ponasso, O Cathain and Pugmire, Morphisms of Skew Hadamard Matrices (2020) | none | low | none |
| [ocathain-2012-nonaffine-hadamard](../notes/papers/ocathain-2012-nonaffine-hadamard.md) | O Cathain, Difference sets and doubly transitive actions on Hadamard matrices, J. Combin. Theory Ser. A 119, 1235 (2012) | none | medium | none |
| [kivunge-2013-sign-matrices-2n-ons](../notes/papers/kivunge-2013-sign-matrices-2n-ons.md) | Kivunge, Sign matrices for frames of 2^n-ons under Smith-Conway and Cayley-Dickson multiplications (conference slides, 2013) | none | high | none |
| [0709.1447](../notes/papers/0709.1447.md) | Luhn, Nasri and Ramond, Simple finite non-abelian flavor groups, J. Math. Phys. 48, 123519 (2007) | none | low | none |
| [2007.01808](../notes/papers/2007.01808.md) | Ziller, On differences between consecutive numbers coprime to primorials (2020) | none | none | none |
| [erdos-854-consecutive-coprime-gaps](../notes/papers/erdos-854-consecutive-coprime-gaps.md) | Bloom, Erdos Problem 854: missing even gaps between consecutive integers coprime to a primorial (web record) | none | none | none |
| [openai-2026-jacobsthal-quadratic-bound](../notes/papers/openai-2026-jacobsthal-quadratic-bound.md) | OpenAI, A quadratic bound for Jacobsthal's function (openai/math manuscript, 2026, unrefereed) | none | none | none |
| [openai-2026-mub-dimension-six](../notes/papers/openai-2026-mub-dimension-six.md) | OpenAI, The maximum number of mutually unbiased bases in dimension six (openai/math manuscript, 2026, unrefereed) | none | none | none |
| [openai-2026-hadamard-order-six-fourier-certificates](../notes/papers/openai-2026-hadamard-order-six-fourier-certificates.md) | OpenAI, Exact Fourier certificates for complex Hadamard matrices of order six (openai/math manuscript, 2026, unrefereed) | none | none | none |
| [openai-2026-exact-quantum-factoring](../notes/papers/openai-2026-exact-quantum-factoring.md) | OpenAI, Exact quantum factoring over a fixed finite gate set (openai/math manuscript, 2026, unrefereed) | none | none | low |
| [openai-2026-torsion-free-zero-divisors](../notes/papers/openai-2026-torsion-free-zero-divisors.md) | OpenAI, A Torsion-Free Group Algebra with Zero Divisors (openai/math manuscript, 2026, unrefereed) | none | low | none |
| [openai-2026-torsion-free-not-directly-finite](../notes/papers/openai-2026-torsion-free-not-directly-finite.md) | OpenAI, A Torsion-Free Group Algebra That Is Not Directly Finite (openai/math manuscript, 2026, unrefereed) | none | low | none |
| [openai-2026-exotic-four-spheres](../notes/papers/openai-2026-exotic-four-spheres.md) | OpenAI, family 381 on exotic four-spheres: six manuscripts, read in part (openai/math manuscripts, 2026, unrefereed) | none | low | none |
| [openai-2026-kadison-kaplansky-projection](../notes/papers/openai-2026-kadison-kaplansky-projection.md) | OpenAI, A torsion-free counterexample to the Kadison-Kaplansky projection conjecture (openai/math manuscript, 2026, unrefereed) | none | low | none |
| [1107.1375](../notes/papers/1107.1375.md) | Bales, Cayley-Dickson and Clifford algebras as twisted group algebras (2003; arXiv 2011) | none | medium | none |
| [2103.12805](../notes/papers/2103.12805.md) | Flaut and Boboescu, A twisted group algebra structure for an algebra obtained by the Cayley-Dickson process (2021) | none | medium | none |
| [0804.3416](../notes/papers/0804.3416.md) | de Marrais 2008: Voyage by Catamaran, zero-divisor ensembles of the 2^N-ions | none | high | none |
| [0907.2047](../notes/papers/0907.2047.md) | Cawagas et al. 2009: subalgebra structure of the 32-dimensional Cayley-Dickson algebra | none | high | none |
| [math-0404395](../notes/papers/math-0404395.md) | Moreno 2004: alternative elements in the Cayley-Dickson algebras (arXiv math/0404395) | none | high | none |
| [math-0512516](../notes/papers/math-0512516.md) | Moreno 2005: monomorphisms between Cayley-Dickson algebras (arXiv math/0512516) | none | medium | none |
| [math-0405424](../notes/papers/math-0405424.md) | Moreno 2004: the exponential map on the Cayley-Dickson algebras (arXiv math/0405424) | none | medium | none |
| [math-0404172](../notes/papers/math-0404172.md) | Moreno 2004: the Hopf construction map in higher dimensions (arXiv math/0404172) | none | medium | none |
| [1102.5151](../notes/papers/1102.5151.md) | Kirshtein 2012: automorphism groups of Cayley-Dickson loops | none | high | none |
| [1405.6888](../notes/papers/1405.6888.md) | Saniga, Holweck and Pracna 2014: Cayley-Dickson algebras and finite geometry | none | medium | none |
| [2606.27798](../notes/papers/2606.27798.md) | Aryapoor, Back and Pautrel 2026: involutions in the Cayley-Dickson construction | none | medium | none |
| [2609.11588](../notes/papers/2609.11588.md) | Lemley 2026: quasilinear multiplication in the Cayley-Dickson tower (arXiv 2609.11588; versions 1 and 2) | none | high | none |
| [2603.20495](../notes/papers/2603.20495.md) | Chapman and Levin 2026: central products of Cayley-Dickson loops (arXiv 2603.20495) | none | high | none |
| [2501.00123](../notes/papers/2501.00123.md) | Chapman, Levin, Vishne and Zaninelli 2024: loops with involution and the Cayley-Dickson doubling process | none | high | none |
| [1707.07318](../notes/papers/1707.07318.md) | Bales: the Cayley-Dickson doubling products (arXiv 1707.07318) | none | high | none |
| [1107.1301](../notes/papers/1107.1301.md) | Bales 2011: a catalog of Cayley-Dickson-like products (arXiv 1107.1301) | none | high | none |
| [hep-th-0601033](../notes/papers/hep-th-0601033.md) | Kuwata, Fujii and Nakashima 2006: alternativity and reciprocity in the Cayley-Dickson algebra (arXiv hep-th/0601033) | none | medium | none |
| [2505.06011](../notes/papers/2505.06011.md) | Wilmot 2025: exceptional Lie algebra G2 and non-associative algebras from Clifford algebra (arXiv 2505.06011) | none | medium | none |
| [2205.05605](../notes/papers/2205.05605.md) | Chapman, Guterman, Vishkautsan and Zhilina 2022: roots and critical points of polynomials over Cayley-Dickson algebras (arXiv 2205.05605) | none | medium | none |
| [2512.22134](../notes/papers/2512.22134.md) | Gazeau 2026: a mnemonic matrix rule for octonionic multiplication and its extension to the Cayley-Dickson tower (arXiv 2512.22134) | none | medium | none |
| [brown-1967-generalized-cayley-dickson](../notes/papers/brown-1967-generalized-cayley-dickson.md) | R. B. Brown 1967: on generalized Cayley-Dickson algebras (Pacific J. Math. 20) | none | high | none |
| [chan-dokovic-2006-sedenion-subalgebras](../notes/papers/chan-dokovic-2006-sedenion-subalgebras.md) | Chan and Dokovic 2006: conjugacy classes of subalgebras of the real sedenions | none | high | none |
| 0811.3208 | Roetteler, Quantum algorithms for highly non-linear Boolean functions (2008) | none | medium | none |
| 0911.4724 | Roetteler, Hidden shift for quadratics and functions of large Gowers norm (2009) | none | medium | none |
| 1103.3017 | Gavinsky, Roetteler, Roland, Quantum algorithm for the Boolean hidden shift problem (2011) | none | medium | none |
| quant-ph-0703195 | Decker and Wocjan, Hidden quadratic and cubic polynomial function graphs (2007) | none | low | none |
| 1107.2189 | Decker, Ivanyos, Santha, Wocjan, Hidden symmetry subgroup problems (2011) | none | low | none |
| 2202.08688 | Kaufman and Minzer, Improved optimal testing results from global hypercontractivity (2022) | none | medium | none |
| elkies-2013-m256 | Elkies, Math 256x course notes on error-correcting codes (2013) | none | medium | none |
| pmc-4957665-nonlinearity-measures | Boyar, Find, Peralta, On various nonlinearity measures for Boolean functions | none | medium | none |
| quant-ph-9511007 | Griffiths and Niu, Semiclassical Fourier transform for quantum computation (1996) | medium | none | high |
| 1111.4147 | Martin-Lopez et al., Shor's algorithm with qubit recycling (2012) | medium | none | high |
| 2102.05321 | Niu and Todri-Sanial, Multi-programming for NISQ quantum computing (QuMC) | high | none | none |
| [das-2019-multiprogramming](../notes/papers/das-2019-multiprogramming.md) | Das et al., A Case for Multi-Programming Quantum Computers (MICRO 2019) | high | none | low |
| [2112.07091](../notes/papers/2112.07091.md) | Ohkura, Satoh, Van Meter, Simultaneous execution of quantum circuits (palloq) | high | none | low |
| [2109.01714](../notes/papers/2109.01714.md) | Resch et al., Accelerating Variational Quantum Algorithms Using Circuit Concurrency (CQCS) | high | none | low |
| [2112.00387](../notes/papers/2112.00387.md) | Niu and Todri-Sanial, How Parallel Circuit Execution Can Be Useful for NISQ Computing? (QuCP) | high | none | low |
| [1204.6308](../notes/papers/1204.6308.md) | Gambetta et al., Characterization of addressability by simultaneous randomized benchmarking (2012) | high | none | low |
| [1810.08240](../notes/papers/1810.08240.md) | Howard et al., Time-uniform confidence sequences (2021 journal; inspected v9, 2022) | high | none | low |
| [1810.05651](../notes/papers/1810.05651.md) | Rudinger et al., Probing Context-Dependent Errors in Quantum Processors (2019) | high | none | low |
| [1908.09855](../notes/papers/1908.09855.md) | Sarovar et al., Detecting crosstalk errors in quantum information processors (2020) | high | none | low |
| [1907.13608](../notes/papers/1907.13608.md) | Proctor et al., Detecting and tracking drift in quantum information processors (2020) | high | none | low |
| [1504.07999](../notes/papers/1504.07999.md) | Bremner, Montanaro, Shepherd, Average-case complexity versus approximate simulation of commuting quantum computations (2016) | low | medium | low |
| 1904.00633 | Kissinger and Meijer-van de Griend, CNOT circuit extraction for topologically-constrained quantum memories (2019) | medium | none | medium |
| 1806.01838 | Gilyen, Su, Low, Wiebe, Quantum singular value transformation and beyond (2018) | low | low | none |
| 1811.08580 | Freedman, Shokrian-Zini, Wang, Quantum computing with octonions (2018) | none | medium | none |
| levratti-2026-fano-css | Levratti, Fano duality, projective orthogonality and the CSS bridge (author-hosted, 2026) | none | high | none |
| levratti-2026-active-stabilizers | Levratti, Active stabilizers in Reed-Muller CSS codes from Cayley-Dickson zero-divisors (author-hosted manuscript, 2026) | none | low | none |
| [levratti-2026-sign-parity-zero-divisors](../notes/papers/levratti-2026-sign-parity-zero-divisors.md) | Levratti, Sign-parity classification of zero divisors in Cayley-Dickson algebras (Zenodo preprint, 2026): the count 336 x [n-1 choose 3]_2 checked at 16 and 32 dimensions | none | high | none |
| [skiouris-2026-algebraic-hiddenness](../notes/papers/skiouris-2026-algebraic-hiddenness.md) | Skiouris, Algebraic hiddenness in the sedenion algebra (Zenodo preprint, 2026): determinant identity, 4-8-4 spectrum and R_l centrality checked | none | high | none |
| [skiouris-2026-aphanics-pathion](../notes/papers/skiouris-2026-aphanics-pathion.md) | Skiouris, Aphanics at the pathion level (Zenodo preprint, 2026): stratified Gram spectra and the Clifford triad checked | none | medium | none |
| [1505.05210](../notes/papers/1505.05210.md) | Kustin, Polini and Ulrich, The equations defining blowup algebras of height three Gorenstein ideals (Algebra Number Theory 11, 2017) | none | low | none |
| [1207.1060](../notes/papers/1207.1060.md) | Branco Correia and Zarzuela, Divisors of a module and blow up (J. Pure Appl. Algebra 217, 2013) | none | low | none |
| [2302.07486](../notes/papers/2302.07486.md) | Kumar and Venugopal, Rees algebra of maximal order Pfaffians and its diagonal subalgebras (Comm. Algebra, 2024) | none | low | none |
| [2104.13811](../notes/papers/2104.13811.md) | Cooper and Price, Bounding the degrees of the defining equations of Rees rings for determinantal and Pfaffian ideals (J. Algebra 606, 2022) | none | low | none |
| [alg-geom-9707001](../notes/papers/alg-geom-9707001.md) | Bertram, A log version of Kodaira vanishing and complete skew forms (arXiv 1997) | none | low | none |
| [1803.09011](../notes/papers/1803.09011.md) | Massarenti, Birational geometry of spaces of complete forms II, skew-forms (J. Algebra 546, 2020) | none | low | none |
| [math-0105151](../notes/papers/math-0105151.md) | Ghorpade and Krattenthaler, The Hilbert series of Pfaffian rings (2003) | none | low | none |
| [1308.0582](../notes/papers/1308.0582.md) | Jeffries, Montano and Varbaro, Multiplicities of classical varieties (Proc. LMS 110, 2015) | none | low | none |
| [math-0302241](../notes/papers/math-0302241.md) | Corso, Ghezzi, Polini and Ulrich, Cohen-Macaulayness of special fiber rings (Comm. Algebra 31, 2003) | none | low | none |
| [math-0212119](../notes/papers/math-0212119.md) | D'Cruz, Raghavan and Verma, Cohen-Macaulay fiber cones (1999) | none | medium | none |
| [2512.16165](../notes/papers/2512.16165.md) | Ansaldi et al., Special fibers of coordinate sections of Hankel matrices (2025) | none | low | none |
| [conca-herzog-valla-1996-sagbi-bases](../notes/papers/conca-herzog-valla-1996-sagbi-bases.md) | Conca, Herzog and Valla, Sagbi bases with applications to blow-up algebras (J. reine angew. Math. 474, 1996) | none | low | none |
| [conca-herzog-trung-valla-1997-diagonal-subalgebras](../notes/papers/conca-herzog-trung-valla-1997-diagonal-subalgebras.md) | Conca, Herzog, Trung and Valla, Diagonal subalgebras of bigraded algebras (Amer. J. Math. 119, 1997) | none | low | none |
| [math-0402345](../notes/papers/math-0402345.md) | Gannon, Monstrous moonshine: the first twenty-five years (Bull. LMS 38, 2006) | none | none | none |
| [1208.6254](../notes/papers/1208.6254.md) | Carnahan, Generalized Moonshine IV: Monstrous Lie algebras (2016) | none | none | none |
| [1812.08439](../notes/papers/1812.08439.md) | Cunha and Elduque, Codes, S-structures, and exceptional Lie algebras (Glasgow Math. J. 62, 2020) | none | low | none |
| [2504.16513](../notes/papers/2504.16513.md) | Kollross, The bracket of the exceptional Lie algebra E8 (2026) | none | low | none |
| [2009.00390](../notes/papers/2009.00390.md) | Dray, Huerta and Kincaid, The magic square of Lie groups: the 2 x 2 case (Lett. Math. Phys. 104, 2014) | none | low | none |
| [math-0411104](../notes/papers/math-0411104.md) | Krutelevich, Jordan algebras, exceptional groups and Bhargava composition (J. Algebra 314, 2007) | none | low | none |
| [2605.09333](../notes/papers/2605.09333.md) | Corradetti, Integral elements of Okubo algebra and the E8-lattice (2026) | none | low | none |
| [2204.04996](../notes/papers/2204.04996.md) | Wilson, Dray and Manogue, An octonionic construction of E8 and the Lie algebra magic square (Innov. Incidence Geom. 20, 2023) | none | low | none |
| [2401.10534](../notes/papers/2401.10534.md) | Dray, Manogue and Wilson, A new division algebra representation of E7 from E8 (J. Math. Phys. 65, 2024) | none | low | none |
| [0909.0551](../notes/papers/0909.0551.md) | Baez and Huerta, Division algebras and supersymmetry I (2010) | none | low | none |
| [1102.4857](../notes/papers/1102.4857.md) | Ferrara, Marrani and Yeranyan, Freudenthal duality and generalized special geometry (Phys. Lett. B 701, 2011) | none | none | none |
| [1402.0206](../notes/papers/1402.0206.md) | Flaut, About some properties of algebras obtained by the Cayley-Dickson process (2014) | none | low | none |
| [2311.16704](../notes/papers/2311.16704.md) | Chapman and Vishkautsan, Roots and right factors of polynomials and left eigenvalues over Cayley-Dickson algebras (Comm. Math. 33, 2025) | none | medium | none |
| [1307.3641](../notes/papers/1307.3641.md) | Flaut and Shpakivskyi, Holomorphic functions in generalized Cayley-Dickson algebras (Adv. Appl. Clifford Algebras 25, 2015) | none | low | none |
| [math-0403263](../notes/papers/math-0403263.md) | Cohn and Kumar, Optimality and uniqueness of the Leech lattice among lattices (Ann. Math. 170, 2009) | none | none | none |
| [2307.02505](../notes/papers/2307.02505.md) | Tang and Tang, A unified sedenion model for three generations of leptons (2023) | none | medium | none |
| [2304.01213](../notes/papers/2304.01213.md) | Singh, The exceptional Jordan algebra and its implications for gravitation and the weak force (2023) | none | low | none |
| [2606.15235](../notes/papers/2606.15235.md) | Baez and Schwahn, The Standard Model gauge group from the exceptional Jordan algebra (2026) | none | low | none |
| [hep-th-0301037](../notes/papers/hep-th-0301037.md) | Boya, Octonions and M-theory (GROUP 24, 2003) | none | low | none |
| [2112.09698](../notes/papers/2112.09698.md) | D'Andrea, Landi and Lizzi, Tolerance relations and quantization (Lett. Math. Phys. 112, 2022) | none | low | none |
| [2410.14267](../notes/papers/2410.14267.md) | Fox and Tkachev, Algebraic constructions of cubic minimal cones (2024) | none | low | none |
| [2208.03285](../notes/papers/2208.03285.md) | Aurisano and Whitehead, End-to-end analysis using image classification (2022) | none | none | none |
| [conway-norton-1979-monstrous-moonshine](../notes/papers/conway-norton-1979-monstrous-moonshine.md) | Conway and Norton, Monstrous moonshine (Bull. LMS 11, 1979) | none | none | none |
| [0811.4523](../notes/papers/0811.4523.md) | Tuite, Exceptional vertex operator algebras and the Virasoro algebra (Contemp. Math. 497, 2009) | none | none | none |
| [hep-th-0205068](../notes/papers/hep-th-0205068.md) | Gaberdiel, Olive and West, A class of Lorentzian Kac-Moody algebras (Nucl. Phys. B 645, 2002) | none | none | none |
| [0810.2088](../notes/papers/0810.2088.md) | Connes, On the spectral characterization of manifolds (J. Noncommut. Geom. 7, 2013) | none | none | none |
| [hep-th-9209099](../notes/papers/hep-th-9209099.md) | Lada and Stasheff, Introduction to SH Lie algebras for physicists (Int. J. Theor. Phys. 32, 1993) | none | none | none |
| [math-ph-0507015](../notes/papers/math-ph-0507015.md) | Fernandez Nunez, Garcia Fuertes and Perelomov, Calogero-Sutherland model for E7 (J. Math. Phys. 46, 2005) | none | none | none |
| [2207.14076](../notes/papers/2207.14076.md) | Lin, Topological modularity of Monstrous Moonshine (Ann. Henri Poincare 25, 2024) | none | none | none |
| [math-0404517](../notes/papers/math-0404517.md) | Eisenbud, Green, Hulek and Popescu, Small schemes and varieties of minimal degree (Amer. J. Math. 128, 2006) | none | low | none |
| [1404.7403](../notes/papers/1404.7403.md) | Weinstein and Yekutieli, Selective Sign-Determining Multiple Confidence Intervals with FCR Control (Statistica Sinica, 2020) | none | low | none |
| [efron-2011-tweedie-formula](../notes/papers/efron-2011-tweedie-formula.md) | Efron, Tweedie's Formula and Selection Bias (J. Am. Stat. Assoc. 106, 2011) | none | low | none |
| [2102.01682](../notes/2102.01682.md) | Corcoles et al., Dynamic phase estimation on superconducting qubits, PRL 127, 100501 (2021) | high | indirect | limited |
| [2608.08232](../notes/2608.08232.md) | Koebisu, Dimension-32 determinant factorization and rank-stratum Question 4 (2026 preprint) | none | high | none |
| [2608.26893](../notes/2608.26893.md) | Zhilina, Doubly alternative zero divisors (2023 journal; 2026 arXiv posting) | none | high | none |
| [2608.28176](../notes/papers/2608.28176.md) | Zhilina, Orthogonality graphs Part I (2021 journal; 2026 arXiv posting) | none | high | none |
| [2608.28163](../notes/papers/2608.28163.md) | Zhilina, Orthogonality graphs Part II (2021 journal; 2026 arXiv posting) | none | high | none |
| [2608.26890](../notes/papers/2608.26890.md) | Zhilina, Diameter of the commutativity graph of the real sedenions (2024 journal; 2026 arXiv posting) | none | high | none |
| [guterman-zhilina-2023-split-algebras](../notes/papers/guterman-zhilina-2023-split-algebras.md) | Guterman and Zhilina, Cayley-Dickson split-algebras: doubly alternative zero divisors and relation graphs (J. Math. Sci. 2023; abstract only, no open copy) | none | low | none |
| [cawagas-2004-sedenion-structure](../notes/papers/cawagas-2004-sedenion-structure.md) | Cawagas, On the structure and zero divisors of the Cayley-Dickson sedenion algebra (DMGAA 2004; journal host unreachable, metadata only) | none | medium | none |
| [2103.03008](../notes/papers/2103.03008.md) | Rudinger et al., Quantum-instrument GST (2021 preprint, 2022 journal) | high | none | none |
| [2602.03938](../notes/papers/2602.03938.md) | Wysocki et al., Interpretable mid-circuit measurement errors (2026 preprint) | high | none | none |
| [Coste](../notes/coste-semialgebraic-geometry.md) | Semialgebraic geometry: compatible triangulation, Hardt triviality and local conic structure (2002) | none | method | none |
| [Hatcher](../notes/hatcher-algebraic-topology.md) | Algebraic Topology, Chapter 0, attachment and quotient hypotheses | none | method | none |
| [Carlstrom](../notes/wheels-carlstrom.md) | Wheels: total division by zero, the wheel of fractions and its axioms (2001 report; MSCS 2004) | none | method | none |
| [1903.02492](../notes/papers/1903.02492.md) | Rol et al., Net Zero bipolar flux-pulse CZ gate (2019) | high | medium | low |
| [2008.07411](../notes/papers/2008.07411.md) | Negirneac et al., Sudden Net Zero CZ gate (PRL 126, 220502, 2021) | high | medium | low |
| [2102.13071](../notes/papers/2102.13071.md) | Marques et al., logical-qubit operations on a Surface-7 transmon processor (Nat. Phys. 18, 80, 2022) | medium | low | low |
| [1708.07677](../notes/papers/1708.07677.md) | Fu et al., QuMA experimental control microarchitecture (2017) | medium | none | none |
| [1808.02449](../notes/papers/1808.02449.md) | Fu et al., eQASM executable QISA with explicit timing (HPCA 2019) | medium | none | none |
| [2310.01120](../notes/papers/2310.01120.md) | van der Schoot et al., quantum metrics on Quantum Inspire Starmon-5 (2023) | high | none | medium |
| [1809.01043](../notes/papers/1809.01043.md) | Klimov et al., T1 fluctuations from two-level-system spectral diffusion (PRL 121, 090502, 2018) | medium | medium | none |
| [1901.05352](../notes/papers/1901.05352.md) | Schloer et al., low-frequency burst noise from single fluctuators in a transmon (PRL 123, 190502, 2019) | medium | medium | none |
| [1903.01043](../notes/papers/1903.01043.md) | Sung et al., non-Gaussian noise spectroscopy with a flux qubit sensor (Nat. Commun. 10, 3715, 2019) | low | medium | none |
| [2006.14044](../notes/papers/2006.14044.md) | Bravyi et al., tensor-product and CTMP readout-error mitigation (PRA 103, 042605, 2021) | medium | high | low |
| [2108.12518](../notes/papers/2108.12518.md) | Nation et al., matrix-free measurement mitigation (M3; PRX Quantum 2, 040326, 2021) | medium | high | low |
| [1801.07904](../notes/papers/1801.07904.md) | Heinsoo et al., rapid multiplexed readout and its crosstalk (PR Applied 10, 034040, 2018) | medium | medium | low |
| [2002.01471](../notes/papers/2002.01471.md) | Geller, rigorous justification of transition-matrix measurement correction (QST 5, 03LT01, 2020) | low | high | low |
| [1606.05721](../notes/papers/1606.05721.md) | Sank et al., measurement-induced state transitions (PRL 117, 190503, 2016) | low | low | low |
| [2403.09514](../notes/papers/2403.09514.md) | Baeumer et al., Quantum Fourier transform using dynamic circuits, PRL 133, 150602 (2024) | high | none | medium |
| [2403.06852](../notes/papers/2403.06852.md) | Seif et al., Suppressing correlated noise via context-aware compiling, ISCA 2024 | high | none | low |
| [1101.4707](../notes/papers/1101.4707.md) | Bylander et al., Noise spectroscopy through dynamical decoupling with a superconducting flux qubit, Nat. Phys. 7, 565 (2011) | medium | none | none |
| [1612.00858](../notes/papers/1612.00858.md) | McKay et al., Efficient Z gates for quantum computing, PRA 96, 022330 (2017) | high | none | low |
| [1207.1655](../notes/papers/1207.1655.md) | Granade et al., Robust online Hamiltonian learning, NJP 14, 103013 (2012) | medium | none | none |
| [1504.06597](../notes/papers/1504.06597.md) | Sheldon et al., Characterizing errors on qubit operations via iterative randomized benchmarking, PRA 93, 012301 (2016) | medium | none | none |
| [1502.02677](../notes/papers/1502.02677.md) | Kimmel, Low and Yoder, Robust calibration via robust phase estimation, PRA 92, 062315 (2015); erratum PRA 104, 069901 (2021) | medium | none | none |
| [1301.7007](../notes/papers/1301.7007.md) | Smolin, Smith and Vargo, Oversimplifying quantum factoring, Nature 499, 163 (2013) | low | none | high |
| [0907.3740](../notes/papers/0907.3740.md) | Maurer and Pontil, Empirical Bernstein bounds and sample variance penalization, COLT 2009 | medium | none | none |
| [2010.09686](../notes/papers/2010.09686.md) | Waudby-Smith and Ramdas, Estimating means of bounded random variables by betting, JRSSB 86, 1 (2024) | medium | none | none |
| [hoeffding-1963](../notes/papers/hoeffding-1963.md) | Hoeffding, Probability inequalities for sums of bounded random variables, JASA 58, 13 (1963) | high | none | none |
| [2306.00874](../notes/papers/2306.00874.md) | Maring et al., A versatile single-photon-based quantum computing platform, Nature Photonics 18, 603 (2024) | none | none | none |
| [2310.15349](../notes/papers/2310.15349.md) | Fyrillas et al., Scalable machine learning-assisted clear-box characterization for optimally controlled photonic circuits, Optica 11, 427 (2024) | low | none | none |
| [2506.05988](../notes/papers/2506.05988.md) | Fyrillas et al., Resource-efficient crosstalk mitigation for the high-fidelity operation of photonic integrated circuits with induced phase shifters (2025) | low | none | none |
| [2606.18408](../notes/papers/2606.18408.md) | Tully, Washburn and Simons, Characterization of nested Walsh parity-check filters in a single-photon eight-mode register on a cloud photonic processor (2026, unrefereed) | none | low | none |
| [2005.01743](../notes/papers/2005.01743.md) | Ollivier et al., Hong-Ou-Mandel interference with imperfect single photon sources, Phys. Rev. Lett. 126, 063602 (2021) | none | none | none |
| [2004.14018](../notes/papers/2004.14018.md) | White et al., Demonstration of non-Markovian process characterisation and control on a quantum processor, Nat. Commun. 11, 6301 (2020) | low | none | none |
| [riley-2008-nist-sp-1065](../notes/papers/riley-2008-nist-sp-1065.md) | Riley, Handbook of Frequency Stability Analysis, NIST SP 1065 (2008) | low | none | none |
| [quant-ph-0501020](../notes/papers/quant-ph-0501020.md) | Toth and Guhne, Entanglement detection in the stabilizer formalism, Phys. Rev. A 72, 022340 (2005) | none | none | none |
| [jafferis-2022-traversable-wormhole](../notes/papers/jafferis-2022-traversable-wormhole.md) | Jafferis et al., Traversable wormhole dynamics on a quantum processor, Nature 612, 51 (2022) | none | none | none |
| [2302.07897](../notes/papers/2302.07897.md) | Kobrin, Schuster and Yao, Comment on "Traversable wormhole dynamics on a quantum processor" (2023) | none | none | none |
| [2303.15423](../notes/papers/2303.15423.md) | Jafferis et al., Comment on "Comment on 'Traversable wormhole dynamics on a quantum processor'" (2023) | none | none | none |
| [2310.16903](../notes/papers/2310.16903.md) | Silvestri et al., Experimental observation of Earth's rotation with quantum entanglement, Sci. Adv. 10, eado0215 (2024) | none | none | none |
| [1807.06205](../notes/papers/1807.06205.md) | Planck Collaboration, Planck 2018 results. I. Overview and the cosmological legacy of Planck, A&A 641, A1 (2020) | none | none | none |
| [2206.00570](../notes/papers/2206.00570.md) | Dreissen et al., Improved bounds on Lorentz violation from composite-pulse Ramsey spectroscopy in a trapped ion, Nat. Commun. 13, 7314 (2022) | none | none | none |
| [quant-ph-0203033](../notes/papers/quant-ph-0203033.md) | Peres, Scudo and Terno, Quantum entropy and special relativity, PRL 88, 230402 (2002) | none | none | none |
| [2109.12238](../notes/papers/2109.12238.md) | Bothwell et al., Resolving the gravitational redshift across a millimetre-scale atomic sample, Nature 602, 420 (2022) | none | none | none |
| [1105.4531](../notes/papers/1105.4531.md) | Zych, Costa, Pikovski and Brukner, Quantum interferometric visibility as a witness of general relativistic proper time, Nat. Commun. 2, 505 (2011) | none | none | none |
| [1311.1095](../notes/papers/1311.1095.md) | Pikovski, Zych, Costa and Brukner, Universal decoherence due to gravitational time dilation, Nat. Phys. 11, 668 (2015) | none | none | none |
| [1707.01339](../notes/papers/1707.01339.md) | Yin et al., Satellite-based entanglement distribution over 1200 kilometers, Science 356, 1140 (2017) | none | none | none |
| [ashby-nelson-2009-gps-relativity](../notes/papers/ashby-nelson-2009-gps-relativity.md) | Ashby and Nelson, The global positioning system, relativity, and extraterrestrial navigation, Proc. IAU 5(S261), 22 (2009) | none | none | none |
| [ashby-2018-null-test-lpi](../notes/papers/ashby-2018-null-test-lpi.md) | Ashby, Parker and Patla, A null test of general relativity based on a long-term comparison of atomic transition frequencies, Nat. Phys. 14, 822 (2018) | none | none | none |
| [2001.09190](../notes/papers/2001.09190.md) | Vepsäläinen et al., Impact of ionizing radiation on superconducting qubit coherence, Nature 584, 551 (2020) | low | none | low |
| [2402.03208](../notes/papers/2402.03208.md) | Harrington et al., Synchronous detection of cosmic rays and correlated errors in superconducting qubit arrays, Nat. Commun. 16, 6428 (2025) | low | none | low |
| [quant-ph-0302031](../notes/papers/quant-ph-0302031.md) | Horodecki, Shor and Ruskai, Entanglement breaking channels, Rev. Math. Phys. 15, 629 (2003) | none | none | none |
| [quant-ph-9807091](../notes/papers/quant-ph-9807091.md) | Horodecki, Horodecki and Horodecki, General teleportation channel, singlet fraction and quasidistillation, Phys. Rev. A 60, 1888 (1999) | none | none | none |
| [1210.4583](../notes/papers/1210.4583.md) | Chitambar, Leung, Mancinska, Ozols and Winter, Everything you always wanted to know about LOCC, Commun. Math. Phys. 328, 303 (2014) | none | none | none |
| [quant-ph-0007058](../notes/papers/quant-ph-0007058.md) | Calsamiglia and Lutkenhaus, Maximum efficiency of a linear-optical Bell-state analyzer, Appl. Phys. B 72, 67 (2001) | none | none | none |
| [quant-ph-9605038](../notes/papers/quant-ph-9605038.md) | Horodecki, Horodecki and Horodecki, Separability of mixed states: necessary and sufficient conditions, Phys. Lett. A 223, 1 (1996) | none | none | none |
| [2411.12387](../notes/papers/2411.12387.md) | Laneve et al., Quantum teleportation with dissimilar quantum dots over a hybrid quantum network (2024 preprint) | none | none | none |
| [1103.1528](../notes/papers/1103.1528.md) | Specht et al., A single-atom quantum memory (2011) | none | none | none |
| [1201.4149](../notes/papers/1201.4149.md) | Gündoğan et al., Quantum storage of a photonic polarization qubit in a solid (2012) | none | none | none |
| [quant-ph-0301059](../notes/papers/quant-ph-0301059.md) | Gill, Time, finite statistics, and Bell's fifth position (2003) | medium | none | none |
| [1108.2468](../notes/papers/1108.2468.md) | Zhang, Glancy and Knill, Asymptotically optimal data analysis for rejecting local realism (2011) | medium | none | none |
| [1312.2999](../notes/papers/1312.2999.md) | Bierhorst, A robust mathematical model for a loophole-free Clauser-Horne experiment (2015) | medium | none | none |
| [2310.20521](../notes/papers/2310.20521.md) | Polacchi et al., Teleportation of a genuine single-rail vacuum-one-photon qubit from a quantum dot (2024) | none | none | none |
| [1301.1170](../notes/papers/1301.1170.md) | Chiribella and Xie, Optimal design and quantum benchmarks for coherent state amplifiers (2013) | none | none | none |
| [1901.02260](../notes/papers/1901.02260.md) | Anderson et al., Quantum teleportation using telecom C-band quantum dots (2020) | none | none | none |
| [1210.1282](../notes/papers/1210.1282.md) | Ma et al., Experimental quantum teleportation over a high-loss free-space channel (2012) | none | none | none |
| [2411.12904](../notes/papers/2411.12904.md) | Strobel et al., Quantum teleportation with telecom photons from remote quantum emitters (2024 preprint) | none | none | none |
| [1302.0932](../notes/papers/1302.0932.md) | van Enk and Blume-Kohout, When quantum tomography goes wrong: drift of quantum sources and other errors, New J. Phys. 15, 025024 (2013) | low | none | none |
| [roadmap-2026-03](../notes/quandela/roadmap-2026-03.md) | Quandela, Roadmap 2026-2033 (March 2026) and the Quandela-Welinq interconnect announcement (provider documents) | none | none | none |
| [2104.05219](../notes/papers/2104.05219.md) | McEwen et al., Resolving catastrophic error bursts from cosmic rays in large arrays of superconducting qubits, Nat. Phys. 18, 107 (2022) | low | none | low |
| [ioannidis-2005-false-findings](../notes/papers/ioannidis-2005-false-findings.md) | Ioannidis, Why most published research findings are false, PLoS Med. 2, e124 (2005) | none | none | none |
| [munafo-2017-reproducible-science](../notes/papers/munafo-2017-reproducible-science.md) | Munafo et al., A manifesto for reproducible science, Nat. Hum. Behav. 1, 0021 (2017) | none | none | none |
| [1602.06402](../notes/papers/1602.06402.md) | Hinuma, Pizzi, Kumagai, Oba and Tanaka, Band structure diagram paths based on crystallography, Comput. Mater. Sci. 128, 140 (2017) | none | low | none |
| [1808.01590](../notes/papers/1808.01590.md) | Togo, Shinohara and Tanaka, Spglib: a software library for crystal symmetry search, Sci. Technol. Adv. Mater. Methods 4, 2384822 (2024; version of record hosted, CC BY 4.0) | none | low | none |
| [asa-2016-p-value-statement](../notes/papers/asa-2016-p-value-statement.md) | ASA release on the Statement on Statistical Significance and P-Values, Am. Stat. 70, 129 (2016) | none | none | none |
| [diedenhofen-musch-2015-cocor](../notes/papers/diedenhofen-musch-2015-cocor.md) | Diedenhofen and Musch, cocor: comparison of correlations, PLOS ONE 10, e0121945 (2015) | none | none | none |
| [1910.06343](../notes/papers/1910.06343.md) | Eisert et al., Quantum certification and benchmarking, Nat. Rev. Phys. 2, 382 (2020) | low | none | none |
| [2407.08828](../notes/papers/2407.08828.md) | Proctor et al., Benchmarking quantum computers, Nat. Rev. Phys. 7, 105 (2025) | medium | none | low |
| [quantum-journal-referee-instructions](../notes/papers/quantum-journal-referee-instructions.md) | Quantum journal, guidelines for referees and editorial policies (web pages) | none | none | none |
| [2111.08152](../notes/papers/2111.08152.md) | Costa, An, Sanders, Su, Babbush and Berry, Optimal scaling quantum linear systems solver via discrete adiabatic theorem (2021) | none | none | none |
| [2305.11352](../notes/papers/2305.11352.md) | Jennings, Lostaglio, Pallister, Sornborger and Subasi, Randomized adiabatic quantum linear solver algorithm with optimal complexity scaling and detailed running costs (2023) | none | none | none |
| [2406.12086](../notes/papers/2406.12086.md) | Dalzell, A shortcut to an optimal quantum linear system solver (2024) | none | none | none |
| [2410.18178](../notes/papers/2410.18178.md) | Low and Su, Quantum linear system algorithm with optimal queries to initial state preparation (2024) | none | none | none |
| [2601.16697](../notes/papers/2601.16697.md) | Mori, Kikuchi, Benedetti and Rosenkranz, Sparsity-dependent complexity lower bound of quantum linear system solvers (2026) | none | none | none |
| [2609.22445](../notes/papers/2609.22445.md) | Patel, A near-optimal joint lower bound for sparse quantum linear system solvers (2026) | none | none | none |
| [2502.11239](../notes/papers/2502.11239.md) | Tu, Dubynskyi, Mohammadisiahroudi, Riashchentceva, Cheng, Ryashchentsev, Terlaky and Liu, Towards identifying possible fault-tolerant advantage of quantum linear system algorithms in terms of space, time and energy (2025) | none | none | low |
| [2411.02522](../notes/papers/2411.02522.md) | Morales, Pira, Schleich, Koor, Costa, An, Aspuru-Guzik, Lin, Rebentrost and Berry, Quantum linear system solvers: a survey of algorithms and applications (2024) | none | none | none |
| [1910.06151](../notes/papers/1910.06151.md) | Chia, Gilyen, Li, Lin, Tang and Wang, Sampling-based sublinear low-rank matrix arithmetic framework for dequantizing quantum machine learning (2019) | none | none | none |
| [1712.06239](../notes/papers/1712.06239.md) | Chen and Gao, Quantum algorithms for Boolean equation solving and quantum algebraic attack on cryptosystems (2017) | none | none | low |
| [2111.00405](../notes/papers/2111.00405.md) | Ding, Gheorghiu, Gilyen, Hallgren and Li, Limitations of the Macaulay matrix approach for using the HHL algorithm to solve multivariate polynomial systems (2021) | none | none | low |
| [2510.05588](../notes/papers/2510.05588.md) | Li, A new quantum linear system algorithm beyond the condition number and its application to solving multivariate polynomial systems (2025) | none | none | none |
| [1712.07211](../notes/papers/1712.07211.md) | Faugere, Horan, Kahrobaei, Kaplan, Kashefi and Perret, Fast quantum algorithm for solving multivariate quadratic equations (2017) | none | none | low |
| [2609.28901](../notes/papers/2609.28901.md) | Lee, Jeong and Kim, A quantum circuit for Gaussian elimination (2026) | none | low | low |
| [2608.23929](../notes/papers/2608.23929.md) | Maeda and Yano, Quantum algorithms and hardness for point-count approximation over finite fields (2026) | none | none | none |
| [math/0411623](../notes/papers/math-0411623.md) | Kedlaya, Quantum computation of zeta functions of curves (2004) | none | none | low |
| [quant-ph/0405081](../notes/papers/quant-ph-0405081.md) | van Dam, Quantum computing and zeroes of zeta functions (2004) | none | none | none |
| [2408.08292](../notes/papers/2408.08292.md) | Jordan, Shutty, Wootters, Zalcman, Schmidhuber, King, Isakov, Khattar and Babbush, Optimization by decoded quantum interferometry (2024) | none | none | none |
| [quant-ph/0409035](../notes/papers/quant-ph-0409035.md) | Buhrman and Spalek, Quantum verification of matrix products (2004) | none | none | none |
| [1103.0842](../notes/papers/1103.0842.md) | Belovs, Span-program-based quantum algorithm for the rank problem (2011) | none | none | none |
| [1005.5663](../notes/papers/1005.5663.md) | Idrees, Pfister and Steidel, Parallelization of modular algorithms (J. Symb. Comput. 46, 2011) | none | none | none |
| [1207.1651](../notes/papers/1207.1651.md) | Boehm, Decker, Fieker and Pfister, The use of bad primes in rational reconstruction (Math. Comp. 84, 2015) | none | none | none |
| [1504.04564](../notes/papers/1504.04564.md) | Boku, Decker, Fieker and Steenpass, Groebner bases over algebraic number fields (PASCO 2015) | none | none | none |
| [arnold-2003-modular-groebner](../notes/papers/arnold-2003-modular-groebner.md) | Arnold, Modular algorithms for computing Groebner bases (J. Symb. Comput. 35, 2003) | none | none | none |
| [1111.7263](../notes/papers/1111.7263.md) | Bruns, Conca and Varbaro, Relations between the minors of a generic matrix (Adv. Math. 244, 2013) | none | none | none |
| [1909.11705](../notes/papers/1909.11705.md) | Huang, Perlman, Polini, Raicu and Sammartano, Relations between the 2 x 2 minors of a generic matrix (Adv. Math. 386, 2021) | none | none | none |
| [1303.6874](../notes/papers/1303.6874.md) | De Negri and Gorla, Invariants of ideals generated by pfaffians (Contemp. Math. 555, 2011) | none | none | none |
| [bruns-simis-trung-1991-straightening-closed](../notes/papers/bruns-simis-trung-1991-straightening-closed.md) | Bruns, Simis and Trung, Blow-up of straightening-closed ideals in ordinal Hodge algebras (Trans. AMS 326, 1991) | none | none | none |
| [math-0303268](../notes/papers/math-0303268.md) | Ein, Lazarsfeld and Mustata, Contact loci in arc spaces (Compos. Math. 140, 2004) | none | none | none |
| [math-9810140](../notes/papers/math-9810140.md) | Landsberg and Manivel, On the projective geometry of rational homogeneous varieties (Comment. Math. Helv. 78, 2003) | none | low | none |
| [0803.2369](../notes/papers/0803.2369.md) | Lejeune-Jalabert and Teissier, Clôture intégrale des idéaux et équisingularité (Ann. Fac. Sci. Toulouse Math. 17(4), 2008) | none | none | none |
| [mumford-1999-red-book-varieties-schemes](../notes/papers/mumford-1999-red-book-varieties-schemes.md) | Mumford, The Red Book of Varieties and Schemes, second edition (Lecture Notes in Mathematics 1358, 1999) | none | none | none |
| [huneke-swanson-2006-integral-closure-ideals-rings-modules](../notes/papers/huneke-swanson-2006-integral-closure-ideals-rings-modules.md) | Huneke and Swanson, Integral Closure of Ideals, Rings, and Modules (LMS Lecture Note Series 336, 2006) | none | none | none |
| [vasconcelos-1994-arithmetic-blowup-algebras](../notes/papers/vasconcelos-1994-arithmetic-blowup-algebras.md) | Vasconcelos, Arithmetic of Blowup Algebras (LMS Lecture Note Series 195, 1994) | none | none | none |
| [greuel-pfister-2008-singular-introduction-commutative-algebra](../notes/papers/greuel-pfister-2008-singular-introduction-commutative-algebra.md) | Greuel and Pfister, A Singular Introduction to Commutative Algebra, second edition (Springer, 2008) | none | none | none |
| [baetica-1998-rees-algebra-pfaffians](../notes/papers/baetica-1998-rees-algebra-pfaffians.md) | Baetica, Rees algebra of ideals generated by pfaffians (Comm. Algebra 26, 1998) | none | none | none |
| [jozefiak-pragacz-1979-ideals-generated-pfaffians](../notes/papers/jozefiak-pragacz-1979-ideals-generated-pfaffians.md) | Jozefiak and Pragacz, Ideals generated by Pfaffians (J. Algebra 61, 1979) | none | none | none |
| [eisenbud-harris-2000-geometry-of-schemes](../notes/papers/eisenbud-harris-2000-geometry-of-schemes.md) | Eisenbud and Harris, The Geometry of Schemes (Graduate Texts in Mathematics 197, Springer, 2000) | none | none | none |
| [hartshorne-1977-algebraic-geometry](../notes/papers/hartshorne-1977-algebraic-geometry.md) | Hartshorne, Algebraic Geometry (Graduate Texts in Mathematics 52, Springer, 1977) | none | none | none |
| [fulton-1998-intersection-theory](../notes/papers/fulton-1998-intersection-theory.md) | Fulton, Intersection Theory, second edition (Springer, 1998) | none | none | none |
| [kleppe-laksov-1980-pfaffian-schemes](../notes/papers/kleppe-laksov-1980-pfaffian-schemes.md) | Kleppe and Laksov, The algebraic structure and deformation of pfaffian schemes (J. Algebra 64, 1980) | none | none | none |
| [buchsbaum-eisenbud-1977-finite-free-resolutions-codimension-3](../notes/papers/buchsbaum-eisenbud-1977-finite-free-resolutions-codimension-3.md) | Buchsbaum and Eisenbud, Algebra structures for finite free resolutions, and some structure theorems for ideals of codimension 3 (Amer. J. Math. 99, 1977) | none | none | none |
| [hartshorne-1962-complete-intersections-connectedness](../notes/papers/hartshorne-1962-complete-intersections-connectedness.md) | Hartshorne, Complete intersections and connectedness (Amer. J. Math. 84, 1962) | none | none | none |
| [northcott-rees-1954-reductions-ideals-local-rings](../notes/papers/northcott-rees-1954-reductions-ideals-local-rings.md) | Northcott and Rees, Reductions of ideals in local rings (Proc. Cambridge Philos. Soc. 50, 1954) | none | none | none |
| [swanson-2011-rees-valuations](../notes/papers/swanson-2011-rees-valuations.md) | Swanson, Rees valuations (in Commutative Algebra: Noetherian and Non-Noetherian Perspectives, Springer, 2011) | none | none | none |
| [pfister-2007-modular-computation-standard-basis](../notes/papers/pfister-2007-modular-computation-standard-basis.md) | Pfister, On modular computation of standard basis (An. Stiint. Univ. Ovidius Constanta 15(1), 2007) | none | none | none |
| [kaji-ohno-yasukura-1999-adjoint-varieties-secant-varieties](../notes/papers/kaji-ohno-yasukura-1999-adjoint-varieties-secant-varieties.md) | Kaji, Ohno and Yasukura, Adjoint varieties and their secant varieties (Indag. Math. 10, 1999) | none | none | none |
| [bruns-herzog-1998-cohen-macaulay-rings](../notes/papers/bruns-herzog-1998-cohen-macaulay-rings.md) | Bruns and Herzog, Cohen-Macaulay Rings, revised edition (Cambridge Studies in Advanced Mathematics 39, 1998) | none | none | none |
| [fulton-harris-2004-representation-theory](../notes/papers/fulton-harris-2004-representation-theory.md) | Fulton and Harris, Representation Theory: A First Course (Graduate Texts in Mathematics 129, Springer, 2004) | none | none | none |
| [kato-1995-perturbation-theory-linear-operators](../notes/papers/kato-1995-perturbation-theory-linear-operators.md) | Kato, Perturbation Theory for Linear Operators, reprint of the 1980 edition (Classics in Mathematics, Springer, 1995) | none | none | none |
| [hodgkin-1975-equivariant-kunneth-theorem](../notes/papers/hodgkin-1975-equivariant-kunneth-theorem.md) | Hodgkin, The Equivariant Künneth Theorem in K-Theory (in Topics in K-Theory, Lecture Notes in Mathematics 496, Springer, 1975) | none | medium | none |
| [bott-1959-stable-homotopy-classical-groups](../notes/papers/bott-1959-stable-homotopy-classical-groups.md) | Bott, The stable homotopy of the classical groups (Ann. of Math. 70, 1959) | none | low | none |
| [husemoller-1994-fibre-bundles](../notes/papers/husemoller-1994-fibre-bundles.md) | Husemoller, Fibre Bundles, third edition (Springer, 1994) | none | low | none |
| [mostow-1955-covariant-fiberings-klein-spaces](../notes/papers/mostow-1955-covariant-fiberings-klein-spaces.md) | Mostow, On covariant fiberings of Klein spaces (Amer. J. Math. 77, 1955) | none | low | none |
| [borel-1954-homologie-groupes-de-lie-compacts](../notes/papers/borel-1954-homologie-groupes-de-lie-compacts.md) | Borel, Sur l'homologie et la cohomologie des groupes de Lie compacts connexes (Amer. J. Math. 76, 1954) | none | low | none |
| [mimura-nishimoto-2002-cellular-decomposition-g2](../notes/papers/mimura-nishimoto-2002-cellular-decomposition-g2.md) | Mimura and Nishimoto, On the cellular decomposition of the exceptional Lie group G_2 (Proc. Amer. Math. Soc. 130, 2002) | none | low | none |
| [hatcher-2002-algebraic-topology](../notes/papers/hatcher-2002-algebraic-topology.md) | Hatcher, Algebraic Topology (Cambridge University Press, 2002; author's web copy): mapping torus and product formula | none | low | none |
| [hatcher-2017-vector-bundles-k-theory](../notes/papers/hatcher-2017-vector-bundles-k-theory.md) | Hatcher, Vector Bundles and K-Theory, Version 2.2 (author's web text, 2017) | none | low | none |
| [atiyah-hirzebruch-1961-vector-bundles-homogeneous-spaces](../notes/papers/atiyah-hirzebruch-1961-vector-bundles-homogeneous-spaces.md) | Atiyah and Hirzebruch, Vector bundles and homogeneous spaces (Proc. Sympos. Pure Math. 3, 1961; second copy in the Cambridge University Press reprint) | none | low | none |
| [hodgkin-1967-k-theory-lie-groups](../notes/papers/hodgkin-1967-k-theory-lie-groups.md) | Hodgkin, On the K-theory of Lie groups (Topology 6, 1967) | none | low | none |
| [pixton-2009-alternators](../notes/papers/pixton-2009-alternators.md) | Pixton, Alternators in the Cayley-Dickson algebras (Forum Mathematicum 21, 2009) | none | high | none |
| [mostow-1962-covariant-fiberings-klein-spaces-ii](../notes/papers/mostow-1962-covariant-fiberings-klein-spaces-ii.md) | Mostow, Covariant fiberings of Klein spaces, II (Amer. J. Math. 84, 1962) | none | low | none |
| [mimura-toda-1991-topology-of-lie-groups](../notes/papers/mimura-toda-1991-topology-of-lie-groups.md) | Mimura and Toda, Topology of Lie Groups, I and II (Transl. Math. Monogr. 91, American Mathematical Society, 1991) | none | low | none |

The [parallel-experiment synthesis](../notes/quantum_experiment_parallelism.md)
connects these sources to fixed and varied companions, patch/time blocking,
joint-shot inference, billed usage, and IQP claim boundaries. The
[design and execution documentation note](../notes/quantum_experiment_design_sources.md)
records NIST, Qiskit and IBM sources with capture hashes. The two openly licensed parallel-experiment
PDFs live in gororoba-documents-public with registered checksums; direct,
version-pinned retrieval links and reading scopes live in each paper note.
The remaining parallel-experiment papers retain direct URLs, hashes, and
reading notes as external sources. The Das notice expressly requires permission
for server redistribution; an arXiv-only grant also differs from permission to
rehost a PDF. The source registry records each individual decision.

Every note from the prior-work review labels each overlapping repository
claim as known theorem reproduced, new proof or formalization, new
implementation or measurement, or candidate new result.
[prior_work_synthesis.md](../notes/prior_work_synthesis.md) owns current status
and experiment priority. The [archive/handbacks/](../archive/handbacks/) directory preserves the
delegates' original findings and disclosures with explicit current-status
links. Its [A] labels identify the original scratch checks; later retained
gates carry their own evidence links.

The per-paper notes own current citations, hypotheses, theorem locators, and
typographical corrections: [BDI 2005](../notes/math-0511691.md),
[BCDI 2007](../notes/math-0702075.md), [BCDI 2009](../notes/0905.2987.md), and
[Reggiani 2024](../notes/papers/2411.18881.md). The
[shared sparse census](../notes/topics/cayley_dickson_sparse_census.md) owns count
conventions and routes the dimension-32 count to its canonical exact JSON.

Two notes survey the sister repository rather than a paper:

- notes/open_gororoba_survey.md maps open_gororoba at fe668020: its Rocq
  corpus graded proven, tested, or asserted; its dimension ladder from 16
  through 4096; its butterfly, Walsh, and zero-divisor chunking structure; and
  the candidate connections to factoring, with category errors named.
- notes/open_gororoba_survey_deep_notes.md holds the evidence trail behind every
  number: read-only commands, Rocq axiom scans, the GF(2) form of the sign
  recursion and its circuit, closed forms for the defect and edge counts, and
  replay scripts.

docs/design/factoring/notes.md re-checks the sign recursion and the
defect count independently.

The first eight quantum and factoring papers in the table contain no Cayley-Dickson,
octonion, sedenion, zero-divisor, or nonassociative content. The
[annihilator source ledger](../notes/cayley_dickson_annihilator_sources.md) and
[rank-topology source ledger](../notes/cayley_dickson_rank_topology_sources.md)
remain historical implementation-audit snapshots. Their source retrievals,
theorem applications, and local derivations retain the provenance of the
corresponding implementation. Current per-paper notes consolidate overlapping
paper facts; the snapshots retain their original bytes because execution
manifests bind their hashes.

| Snapshot | Source revision | SHA-256 | Manifest binding |
| --- | --- | --- | --- |
| Annihilator ledger | `bd5d6b2e97165d560df588084098056fce5a2fd1` | `02f4cf4fb7dee46e5fd87052cf5d4c0a81087c848948bad17af246b764f080d5` | [topology verification](../../results/hw_estimate/cayley_dickson_topology_verification.json), `source_sha256` |
| Rank-topology ledger | `f4eda251822b380d695564fcf39a7a9e528f994e` | `bd478146132ddade390396b5b330f3a08091b2ebae83d9bacab1d23644756a30` | [rank verification](../../results/hw_estimate/rank_topology_verification.json), `documentation_sha256` |

[FACTORING_NOTES.md](../design/factoring/notes.md) carries the factoring
analysis.


The [proof and experiment dependency synthesis](../notes/research_proof_experiment_dependencies.md)
connects curve realization, exact matrix certificates, circuit/instrument
semantics, tomography, stopping and full-workload allocation to primary sources.
The [field-model opportunity map](../notes/vacuum_field_run_opportunities.md)
separates physical device-noise sensing, encoded field simulation, and calibrated
force/radiation measurements. Its [finite CPU reference](../evidence/vacuum_models/README.md)
retains cutoff, coherence, synthesis and SPAM-identifiability checks; future
hardware cases retain their independent admission gates.

| Additional source group | Notes and application |
| --- | --- |
| Curve realization | [Basu--Roy](../notes/1803.00505.md), [Greenberg](../notes/papers/greenberg-henselian-lifting.md), expanded [BCDI II](../notes/math-0702075.md) and [Coste](../notes/coste-semialgebraic-geometry.md); real-arc and lifting hypotheses |
| Formal interfaces | [SQIR/VOQC](../notes/papers/sqir-voqc-proof-interfaces.md), [MathComp/CoqEAL](../notes/papers/mathcomp-coqeal-matrix-certificates.md), [CoqInterval](../notes/papers/coqinterval-certified-enclosures.md); checked semantics, rank witnesses and numerical enclosures |
| Identification and resource design | [GST](../notes/papers/2009.07301.md), expanded [QILGST](../notes/papers/2103.03008.md), [optimal design](../notes/papers/quant-ph-0411093.md), [SHOALS](../notes/papers/2201.13438.md), [shadows](../notes/papers/2002.08953.md); gauge, measurement choice and complete costs |
| Device noise | [Schoelkopf](../notes/cond-mat-0210247.md), [Clerk](../notes/0810.4729.md), [Jin](../notes/1412.2772.md); spectral convention, residual populations and calibrated inference |
| Encoded field models | [Digital optics](../notes/1909.04408.md), [Gaussian coherence](../notes/papers/1610.03272.md), [lattice Casimir](../notes/papers/2105.02032.md), [Gaussian simulation](../notes/papers/quant-ph-0109047.md), [collision models](../notes/2106.11974.md); encoding, model bias and classical baselines |
| Physical interpretation and execution | [Physical DCE](../notes/papers/1105.4714.md), [real-material Casimir](../notes/papers/0902.4022.md), [circuit QED](../notes/papers/2005.12667.md), [IBM policy](../notes/papers/ibm_fractional_execution_sources.md); apparatus, observable and runtime boundaries |
| Vacuum, dark sector and negative energy | [ALPS II](../notes/papers/2512.14110.md), [Dark SRF](../notes/papers/2510.02427.md), [dielectric haloscope](../notes/papers/2503.23354.md), [qubit haloscope](../notes/papers/2503.18315.md), [atom interferometry](../notes/papers/2511.09750.md), [LZ](../notes/papers/2609.02823.md), [DES Y6](../notes/papers/2601.14559.md), [worldline DCE](../notes/papers/2604.13237.md), [magnetic-fluid Casimir](../notes/papers/2601.00483.md), [quantum inequalities](../notes/papers/gr-qc-9607003.md), [QET theory](../notes/papers/1002.0200.md) and [hardware](../notes/papers/2301.02666.md), [journal and IBM pages](../notes/papers/casimir-dark-sector-web-sources.md), [Pais patents, NAWCAD record and gyroscope nulls](../notes/papers/pais-patent-web-sources.md); exclusions, nuisances and energy accounting before any new-physics reading |
| Cayley-Dickson associator structure | [defect census](../notes/topics/cd_associator_defect_census.md), [Wilmot (versions 3 and 4)](../notes/papers/2505.11747.md), [Kirshtein](../notes/1207.4230.md); closed forms, subspace types and the sufficient conditions of Lemma 3 |
| Sedenion automorphisms, sign matrices and Hadamard groups | [Wilmot automorphisms](../notes/papers/2512.07210.md), [Gresnigt review](../notes/papers/2609.10569.md), [Kivunge slides](../notes/papers/kivunge-2013-sign-matrices-2n-ons.md), [skew Hadamard morphisms](../notes/papers/1907.07024.md), [O Cathain](../notes/papers/ocathain-2012-nonaffine-hadamard.md), [PSL_2(7)](../notes/papers/0709.1447.md); printed sedenion tables checked against `cd_core`, the `S3` maps certified on basis pairs, the sign-matrix and Paley statements linked to the [star-lattice tower](../notes/topics/cd-star-lattice-tower.md) |
| External algebra packages | [package index](../notes/packages/README.md): measured relation of eight hypercomplex packages to cd_core, independence, licenses and correct use |
| Octonion structure checks | [associator codes, box-kite frustration and walk sectors](../notes/topics/octonion_structure_checks.md): RM(1,3) and E8 from the associator slices, shared-sign and shared-phase frustration minima 4 and 3, exact walk sector weights by Ramanujan sums, and the doubling-convention bridge |
| Sedenion hardware witnesses | [review of an external proposal](../notes/topics/sedenion_hardware_witness_review.md): the encoding Designs A to D measure, exact corrections (the annihilator of e1 + e10, the degree-4 sign, the post-selected zero-divisor observable), the measured Design C verdicts and the zero-divisor test's price |
| Review reconciliation | [QPU, Cayley-Dickson and vacuum review claims](../notes/topics/qpu_vacuum_cd_review_reconciliation.md); each claim with its status and settling artifact |
| Singular sectors and dilation | [sector split, census link and dynamics](../notes/singular_sector_dynamics.md): dark, bright and anticommuting sectors of every two-term element, the Hermitian dilation's frequencies, product-formula exactness, the frozen Design B walk and its echo-matched control; [LCU](../notes/papers/1202.5822.md), [oblivious amplification](../notes/papers/1312.1414.md), [Hamiltonian block encoding](../notes/papers/2510.06316.md), [QSVT](../notes/papers/1806.01838.md) |
| Measurement foundations | [coherence decay](../notes/papers/0909.4585.md), [trajectories](../notes/papers/1305.7270.md), [efficient tomography](../notes/papers/1101.4366.md), [pulse removal, tomography API and early superconducting tomography](../notes/papers/measurement_foundations_web_sources.md); which laboratory reconstructions transfer to the cloud gate set |
| Relativistic metrology and radiation | [Earth-rotation Sagnac phase](../notes/papers/2310.16903.md), [CMB dipole](../notes/papers/1807.06205.md), [Lorentz-violation bounds](../notes/papers/2206.00570.md), [spin entropy under boosts](../notes/papers/quant-ph-0203033.md), [gravitational redshift](../notes/papers/2109.12238.md), [proper-time visibility](../notes/papers/1105.4531.md), [time-dilation decoherence](../notes/papers/1311.1095.md), [satellite entanglement](../notes/papers/1707.01339.md), [solar gravity in clock comparisons](../notes/papers/ashby-nelson-2009-gps-relativity.md), [local position invariance](../notes/papers/ashby-2018-null-test-lpi.md), [radiation limit on T1](../notes/papers/2001.09190.md), [cosmic-ray coincidences](../notes/papers/2402.03208.md), [cosmic-ray error bursts](../notes/papers/2104.05219.md); the size of each relativistic effect against the repository's observed instability and the sidereal, orientation or coincidence signature a real astronomical coupling needs |
| Hypercomplex theory and operational encodings | [normed division algebras](../notes/papers/math-0105155.md), [single-photon hypercomplex test](../notes/papers/1602.01624.md) with [Adler's critique](../notes/papers/1604.04950.md) and [the reply](../notes/papers/1607.01648.md), [superconducting](../notes/papers/2210.10255.md) and [trapped-ion](../notes/papers/2305.03766.md) non-Abelian anyons, [Crossref records](../notes/papers/hypercomplex_quantum_crossref_records.md), [associator audit](../evidence/reviewer_associator_audit/PROVENANCE.md); encoding an algebra in complex quantum mechanics against testing a hypercomplex theory |
| Dark-subspace certificate | [source map](../notes/quandela/bdsc_sources.md): [eigentheory](../notes/0905.2987.md), [detector tomography](../notes/papers/0807.2444.md), [GST](../notes/papers/2009.07301.md), [optical dilation](../notes/papers/1712.01413.md), [interferometer design](../notes/papers/1603.08788.md), [matrix Bernstein](../notes/papers/1004.4389.md), [subspace verification](../notes/papers/2410.12551.md); target spectrum, Kraus dilation, confidence radii and the preparation premise |
| Photonic characterization, drift, witness and wormhole dispute | [Ascella platform](../notes/papers/2306.00874.md), [clear-box characterization](../notes/papers/2310.15349.md), [induced phase shifters](../notes/papers/2506.05988.md), [Belenos Walsh filters](../notes/papers/2606.18408.md), [HOM with imperfect sources](../notes/papers/2005.01743.md), [process tensor](../notes/papers/2004.14018.md), [NIST SP 1065](../notes/papers/riley-2008-nist-sp-1065.md), [stabilizer witnesses](../notes/papers/quant-ph-0501020.md), [the wormhole article](../notes/papers/jafferis-2022-traversable-wormhole.md) with its [comment](../notes/papers/2302.07897.md) and [reply](../notes/papers/2303.15423.md); device error model, Belenos acceptance and routing controls, drift-series statistics, the two-qubit fidelity witness and the emulation-claim controls |

## Historical action items and current status

The list below records the source review's original proposals. The
[execution roadmap](../../gororoba_quantum/QPU_EXECUTION_ROADMAP.md) owns live
completion status. The folded mechanism ladder completes in two retained jobs;
native static mitigation and coherent/dynamic option separation exist in the
runner. Dynamic DD/twirling compatibility, N21 admission, initialization-delay
qualification, and fresh hardware approval retain their documented gates.
The [decision note](../notes/model_discrimination_optimizer.md) supersedes any
historical ordering that places a broad atlas before model discrimination.

The notes were written against the dense design B: 224 CZ, P_zd = 0.319. The
structural compile in gororoba_quantum/select_lcu.py supersedes it at 42 to 46
CZ, so the shot and gamma budgets the notes derive from 224 CZ overstate the
cost.

In place in `live_run.py`:
- Live layout scoring from calibration: ESP over gate and readout errors on
  every candidate (2509.18259 d1, s42254 d1).
- Per-run calibration record: backend medians, exclusions, timestamps, chosen
  layouts, and scheduled durations in results/live/ (s41567 d1, 2507.08088 d5,
  2509.18259 d2).
- Backend selection across the three reachable devices from live state
  (s42254 d4).
- Historical comparison through target_history at execution time (2501.09702
  d1).

Open, by task:
- Mirror-circuit ODR, one calibration per witness, at 16,384 or more shots
  (2507.08088 d1-d2).
- Twirling and dynamical decoupling through the client-side Sampler options,
  XpXm or XY4, DD on and off (2507.08088 d4, s41567 d2, s42254 d2).
- Dephased and depolarized null models, plus the uniform-random null
  (2509.18259 d3, 2501.09702 d2).
- A coherence factor exp(-t/T2) in the layout score (2509.18259 d1).
- At least three disjoint layouts per witness, with shot, instance, and layout
  variance separated (2507.08088 d3, 2509.18259 d4).
- Dynamic-circuit capability and feed-forward latency on each backend
  (2411.05760 d4), the precondition for the semiclassical-QFT test in
  FACTORING_NOTES.md.
- PEC: count distinct CZ layers and compute gamma before committing shots. The
  paper's learning settings take 740 to 1340 s at about 1 ms per shot, more
  than the 600 s monthly budget (2505.22629 d1-d5).
- Reproduce Gidney Table 5 at n = 2048 from the Zenodo code, and keep the Eq.
  22 deviation bound as a unit test (2505.15917 d2-d3; not run).
