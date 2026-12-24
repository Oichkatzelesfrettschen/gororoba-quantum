# Hodgkin 1975: The Equivariant Künneth Theorem in K-Theory (Lecture Notes in Mathematics 496)

## Source copy and license

The [source PDF](https://doi.org/10.1007/BFb0082284) remains external to the published library. It is a copy of the Springer volume "Topics in K-Theory" (Lecture Notes in Mathematics 496), which holds two papers: Hodgkin's on printed pp. 1 to 101 and Snaith's "Dyer-Lashof Operations in K-Theory" from p. 103. The copy was acquired from a third-party mirror and is held as a private reading copy. PDF page 2 (the imprint page) carries the sentence "This work is subject to copyright. All rights are reserved" and the line "(c) by Springer-Verlag Berlin Heidelberg 1975"; the PDF holds no redistribution grant, so the registry records it as external-only under `NOASSERTION` with the imprint page as the rights locator. The reading copy is the ignored `docs/local_source_cache/hodgkin-1975-equivariant-kunneth-theorem.pdf`, and the owner's private documents repository holds the source file. Attribution to Luke Hodgkin applies to every statement marked [P] below.

Tag convention: [P] marks a statement of the paper; [I] marks repository interpretation. No machine check ran for this note.
On the pages read, the printed page number is the PDF page index minus 3: PDF page 7 is printed p. 4, PDF page 8 is p. 5, PDF pages 62 and 63 are pp. 59 and 60, PDF page 88 is p. 85 and PDF page 104 is p. 101.

## Citation and provenance

- Author: Luke H. Hodgkin (Department of Mathematics, King's College, London), as the imprint page prints it. Title of the paper (PDF page 3): "The Equivariant Künneth Theorem in K-Theory"; the half-title on PDF page 4 and the Crossref chapter record print "K-Theorem" in place of "K-Theory". Volume: L. Hodgkin and V. Snaith, Topics in K-Theory, Lecture Notes in Mathematics 496, Springer-Verlag, Berlin, Heidelberg, New York, 1975; ISBN 3-540-07536-4 and 0-387-07536-4 (PDF page 2).
- DOI of the volume [10.1007/BFb0082284](https://doi.org/10.1007/BFb0082284) and of the paper [10.1007/BFb0082285](https://doi.org/10.1007/BFb0082285). The Crossref records (volume: title, both authors, publisher, year 1975, ISBNs; chapter: author Hodgkin, pages 1-101) are registered retrieval receipts; they list the Springer text-mining terms, which are Springer's own terms and no Creative Commons or public-domain grant. The DOIs are not printed in the PDF.
- Retained PDF: 296 pages, 4035951 bytes, SHA-256 `3e70ea425727c6be6c2cd6b6c6085ab04debc138c594d9f98b6abf83ecc61893`.
- Reading scope: PDF pages 2, 7, 8, 62, 63, 87 to 89 and 104 opened as images (the imprint page; printed pp. 4 and 5 of the introduction; pp. 59 and 60 with the statement of Theorem 8.1; pp. 84 to 86 with the end of Section 11 and the start of Section 12; p. 101 with the bibliography of Part II). PDF pages 1, 3 to 6 and 64 were read in a machine transcription, and PDF pages 85 and 86 (pp. 82 and 83) in the OCR layer, of the same file only; no image of those pages was opened. The rest was not read: Part I (Sections 1 to 6, pp. 15 to 52), Sections 7, 9 and 10, Section 11 before p. 82, Section 12 after p. 86, the proofs of Theorem 5.1 and Proposition 7.1, the other bibliographies, and Snaith's paper.
- Status: published paper in a book series.

## The Künneth spectral sequence (introduction, pp. 3 to 5)

- [P] Setting (p. 3 and p. 4): `G` is a compact Lie group, `X` and `Y` are `G`-spaces, all `G`-spaces being locally contractible and of finite covering dimension; `K_G^*` is Segal's equivariant K-theory, with values in `Z/2`-graded modules over the representation ring `R(G) = K_G^*(point)`; `G` acts on `X x Y` diagonally.
- [P] Theorem 1 (p. 4), which the text calls a synthesis of Theorem 5.1, Proposition 7.1 and Theorem 8.1 (iii): there is a strongly convergent spectral sequence `{E_r(X, Y)}` with (i) `E_2(X, Y) = Tor_(R(G))(K_G^*(X), K_G^*(Y))`; (ii) its limit `H(X, Y)` is a functor of the `G`-spaces `X`, `Y`; (iii) there is a natural homomorphism `Phi: H(X, Y) -> K_G^*(X x Y)`, an isomorphism when `X` or `Y` is a trivial `G`-space. The text adds that the sequence is useful only when `Phi` is an isomorphism, and that this is "not always true" (p. 4).
- [P] Theorem 2 (p. 4): for `G` connected with `pi_1(G)` torsion-free, the `I(G)`-adic completion of `Phi` is an isomorphism, and `Phi` is an isomorphism provided that `X` or `Y` is a free `G`-space. The text says this is proved as Theorem 8.1.
- [P] Corollary 1 (p. 5): with `G` as a free `G`-space by left translation, `K_G^*(G) = Z` and `K_G^*(X x G) = K^*(X)` (attributed to Segal), so there is a strongly convergent spectral sequence `Tor_(R(G))(K_G^*(X), Z) => K^*(X)` when `G` is connected and `pi_1(G)` is torsion-free.
- [P] Corollary 2 (p. 5): for `G` as above and `H` a closed subgroup, `K_G^*(G/H) = R(H)` and the sequence becomes `Tor_(R(G))(R(H), Z) => K^*(G/H)`. The text refers to its Section 9 for both corollaries.

## Convergence (Section 8, pp. 59 and 60)

- [P] Theorem 8.1 (pp. 59 to 60): (i) for `G` connected with `pi_1(G)` torsion-free, the `I(G)`-adic completion `Phi^: H(X, Y)^ -> K_G^*(X x Y)^` is an isomorphism; (ii) if in addition `X` or `Y` is a free `G`-space, then `Phi` is itself an isomorphism; (iii) if `X` or `Y` is a trivial `G`-space, then `Phi` is an isomorphism, for any `G`.
- [P] Page 59, before the theorem: the answer to the convergence question "is not always 'yes'", and the section gives examples of bad convergence at its end (not read).

## The K-theory of a group (Section 11, p. 85)

- [P] Statement (11.1) (p. 85): for `G` connected with `pi_1(G)` torsion-free and `rho_1, ..., rho_l` generators of `R(G)`, `K^*(G)` is, as a ring, the exterior algebra over `Z` on `beta(rho_1), ..., beta(rho_l)`, with `beta` defined in Corollary 10.2 (not read). The text introduces it as the result of its reference [13], "rephrasing theorem A in our terminology", and completes the proof of Theorem 8.1 with it.
- [P] The page says "generators of `R(G)` as above". Page 83 (OCR layer) fixes them: `rho_1, ..., rho_l` denotes a set of generators, and `I(G)` is a free `R(G)`-module on the differences of the `rho_i` and their augmentations.
- [P] Page 85, below display (6), places `beta(rho_i)` in `K^1(G)`, as the image of the degree-one generators of the Koszul complex.
- [P] Generators (p. 82, OCR layer, and p. 86): for the simply connected factor of `G`, `R` is the polynomial ring on the basic representations, and p. 86 writes `l = rank G` and `rho_1, ..., rho_l` for the basic representations of a simply connected simple group.
- [P] Reference [13] (p. 101) reads: L. H. Hodgkin, "The K-theory of Lie groups", Topology 6 (1967), 1-36.
- [I] The 1967 paper itself prints the title "On the K-Theory of Lie Groups"; [its note](hodgkin-1967-k-theory-lie-groups.md) reads Theorem A on p. 1.
- [P] Page 86, after the proof: the spectral sequence `Tor_(R(G))(R(H), Z) => K^*(G/H)` may be used whenever `G` is connected with `pi_1(G)` torsion-free.

## Mapping to this repository

- [I] Ledger row A5-381 of [the A_5 ledger](../../evidence/a5-exceptional-fibers/ledger.tsv) computes the complex K-theory of the Stiefel manifold `V_2(R^7) = G_2/SU(2)` from `Tor_(R(G_2))(R(SU(2)), Z)` by a Koszul complex and names Hodgkin's equivariant Künneth theorem as its premise. Rows A5-385, A5-394 and A5-396 name Hodgkin's theorem as a premise without naming a statement of the paper. Reading that premise as Corollary 2 (p. 5), which rests on Theorem 8.1 (ii) with `Y = G` free, is a repository reading, and it covers the K-groups of `V_2(R^7)` alone.
- [I] A second paper of the same author is a separate source: the nullity-8 record takes `K^*(G_2)` for the `G_2` core of rows A5-394 and A5-396 from Hodgkin, "On the K-Theory of Lie Groups", Topology 6 (1967). Its own note, [Hodgkin 1967](hodgkin-1967-k-theory-lie-groups.md), reads that theorem, and statement (11.1) of the 1975 paper restates it.
- [I] For the compact `G_2`, simply connected and of rank 2, statement (11.1) gives the exterior algebra on two classes of `K^1`: `K^0(G_2) = Z{1, beta(rho_1) beta(rho_2)} = Z^2` and `K^1(G_2) = Z{beta(rho_1), beta(rho_2)} = Z^2`, the groups of the record.
- [I] Hypotheses to check for those rows: `G` compact, connected, with `pi_1(G)` torsion-free, and `H` closed. The compact `G_2` is connected and simply connected; that fact is standard and is not on the pages read. The pages read do not say that the spectral sequence collapses at `E_2`, and give no computation for `G_2`; the collapse the rows use is their own argument.
- [I] The pages read give no statement on the other premises those rows name: Bott periodicity, registered as [Bott 1959](bott-1959-stable-homotopy-classical-groups.md), stable-range cancellation for vector bundles, registered as [Husemoller 1994](husemoller-1994-fibre-bundles.md), the retraction of a homogeneous space onto a compact one, registered as [Mostow 1955](mostow-1955-covariant-fiberings-klein-spaces.md) and [Mostow 1962](mostow-1962-covariant-fiberings-klein-spaces-ii.md), the cells and the cohomology of `G_2`, registered as [Mimura and Nishimoto 2002](mimura-nishimoto-2002-cellular-decomposition-g2.md) and [Borel 1954](borel-1954-homologie-groupes-de-lie-compacts.md), the Atiyah-Hirzebruch spectral sequence, registered as [Atiyah and Hirzebruch 1961](atiyah-hirzebruch-1961-vector-bundles-homogeneous-spaces.md), and the theorem on `K^*(G)`, registered as [Hodgkin 1967](hodgkin-1967-k-theory-lie-groups.md). The nullity-8 record also cites [Mimura and Toda 1991](mimura-toda-1991-topology-of-lie-groups.md), for the mod 2 cohomology of `G_2`.

## Relevance

- [I] Calibration-aware compilation on IBM hardware: none.
- [I] Cayley-Dickson structure: medium. The paper supplies the K-theory tool for the kernel bundles over the `G_2` orbits of the 32-dimensional algebra; it treats no Cayley-Dickson algebra.
- [I] Factoring resource estimates: none.

## Boundaries

[I] Only the pages listed under the reading scope were opened. The note asserts nothing about the proofs, about the examples of bad convergence at the end of Section 8, or about the unread parts of Sections 9 to 12, where the paper treats homogeneous spaces and the case of torsion-free `pi_1`. A row that cites Corollary 2 cites a statement of the introduction whose proof this note did not read.
