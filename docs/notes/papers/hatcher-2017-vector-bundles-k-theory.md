# Hatcher 2017: Vector Bundles and K-Theory, Version 2.2 (exact sequences and products)

## Source copy and license

The [source PDF](https://pi.math.cornell.edu/~hatcher/VBKT/VB.pdf) remains external to the published library. It is the author's web copy of an unfinished book, held as a private reading copy. PDF page 1 prints "Copyright (c) 2003 by Allen Hatcher", the sentence "Paper or electronic copies for noncommercial use may be made freely without explicit permission from the author." and "All other rights reserved."; the lines grant no redistribution in a public repository, so the registry records the file as external-only under `NOASSERTION` with that page as the rights locator. The reading copy is the ignored `docs/local_source_cache/hatcher-2017-vector-bundles-k-theory.pdf`, and the owner's private documents repository holds the source file. Attribution to Allen Hatcher applies to every statement marked [P] below.

Tag convention: [P] marks a statement of the text; [I] marks repository interpretation. No machine check ran for this note. `K~` denotes reduced complex K-theory.
The printed page number is the PDF page index minus 4: PDF page 55 is printed p. 51. Page numbers are those of this copy, whose PDF metadata gives the creation date January 7, 2022.

## Citation and provenance

- Author: Allen Hatcher. Title: "Vector Bundles and K-Theory", Version 2.2, November 2017 (PDF page 1). The table of contents marks Sections 2.4, 2.5 and 4.2 as not yet written.
- No DOI is registered: the Crossref bibliographic search returned three chapters of another volume and no record of this text.
- Retained PDF: 124 pages, 1563812 bytes, SHA-256 `04282b30dfa6305183827d399deddd0bd98240c2e6d2d0c416b06e2d4e1fa097`.
- Reading scope: PDF pages 1, 2, 55, 58, 59 and 60 (the title page, the contents and printed pp. 51, 54, 55 and 56) opened as images. PDF pages 3, 4, 43 and 57 (the end of the contents, the preface and pp. 39 and 53) were read in the text layer of the same file only. The rest was not read, the proof of the product theorem (pp. 41 to 51) included.
- Status: author's web text, unpublished.

## Exact sequences and Bott periodicity (Sections 2.1 and 2.2)

- [P] Standing hypothesis of Chapter 2 (p. 39, text layer): vector bundles are complex and base spaces are compact Hausdorff.
- [P] Proposition 2.9 (p. 51): for `X` compact Hausdorff and `A` a closed subspace, the maps `A -> X -> X/A` induce `K~(X/A) -> K~(X) -> K~(A)`, and the kernel of the second map equals the image of the first.
- [P] Long exact sequence (p. 53, text layer): `... -> K~(SX) -> K~(SA) -> K~(X/A) -> K~(X) -> K~(A)`, with `S` the suspension.
- [P] Splitting (p. 54): `K~(X x Y) = K~(X ^ Y) + K~(X) + K~(Y)`, with `X ^ Y` the smash product.
- [P] Smash with a sphere (p. 54): `S^n ^ X` is the iterated reduced suspension of `X`, and the quotient map from the ordinary suspension induces an isomorphism on `K~`.
- [P] Theorem 2.11 (p. 54), Bott periodicity: `K~(X) -> K~(S^2 X)`, `a -> (H - 1) * a`, is an isomorphism for all compact Hausdorff `X`. Corollary 2.12 (p. 55): `K~(S^(2n+1)) = 0` and `K~(S^(2n)) = Z`.
- [P] Six-term sequence (p. 55): with `K~^(2i)(X) = K~(X)` and `K~^(2i+1)(X) = K~(SX)`, the sequence of a pair of compact Hausdorff spaces rolls up into a six-term periodic exact sequence in `K~^0` and `K~^1` of `(X,A)`, `X` and `A`.
- [P] In the proof of Proposition 2.14 (p. 56): switching the two ends of a suspension `SY` induces multiplication by -1 in `K~(SY)`.

## Mapping to this repository

- [I] Row A5-383 of [the A_5 ledger](../../evidence/a5-exceptional-fibers/ledger.tsv), through the [a5-kernel-bundles record](../../evidence/a5-kernel-bundles/README.md), needs the K-groups of the mapping torus `M_-` of the antipodal map of `S^6` and of `S^1 x M_-`. The text states neither computation. Both spaces are compact Hausdorff, so its statements apply to them.
- [I] The K-theory Wang sequence of `M_-` is the six-term sequence of the pair `(M_-, S^6)` for one fiber. The quotient `M_-/S^6` is `S^6 x I` with both ends collapsed to one point, which has the homotopy type of `S^7 v S^1`, so `K~^0(M_-, S^6) = 0` and `K~^1(M_-, S^6) = K~(S^8) + K~(S^2) = Z^2`, a copy of `K^0(S^6)`. The connecting map from `K~^0(S^6) = Z` is `1 - g^*` up to sign, by the derivation that [Example 2.48 of Hatcher's Algebraic Topology](hatcher-2002-algebraic-topology.md) gives in homology.
- [I] The antipodal map `-I` of `S^6` has determinant -1, so it lies in the component of `O(7)` that holds the reflection switching the two ends of `S^6 = S(S^5)`. By p. 56 it acts on `K~(S^6)` as -1, and `1 - g^*` is multiplication by 2. The sequence gives `K~^0(M_-) = 0` and `K~^1(M_-) = Z^2/(0,2) = Z + Z/2`, the record's `K^0(M_-) = Z` and `K^1(M_-) = Z + Z/2`.
- [I] The splitting of p. 54 with `K~(S^1) = 0` (Corollary 2.12) and `K~(S^1 ^ M_-) = K~^1(M_-)` gives `K~^0(S^1 x M_-) = K~^0(M_-) + K~^1(M_-) = Z + Z/2`, the record's reduced group of the open `V` unit section.
- [I] The unit section of `V` is not compact, and the text defines K-theory for compact Hausdorff spaces alone; the row's K-groups are those of the compact model. That the unit section has the homotopy type of the model is the record's own argument.

## Relevance

- [I] Calibration-aware compilation on IBM hardware: none.
- [I] Cayley-Dickson structure: low. The text supplies the K-theory sequences for one stratum of the 32-dimensional algebra; it treats no Cayley-Dickson algebra on the pages read.
- [I] Factoring resource estimates: none.

## Boundaries

[I] Only the pages listed under the reading scope were opened. The proofs of Proposition 2.9 beyond its first paragraph and of the product theorem behind Theorem 2.11 were not read.
