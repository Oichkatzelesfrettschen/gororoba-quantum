# Mimura and Nishimoto 2002: On the Cellular Decomposition of the Exceptional Lie Group G_2 (Proceedings of the AMS 130)

## Source copy and license

The [source PDF](https://doi.org/10.1090/S0002-9939-02-06446-8) remains external to the published library. It is the publisher's typeset PDF, taken from an Internet Archive Wayback capture of the publisher's file, and is held as a private reading copy. PDF page 1 prints the line (c) 2002 American Mathematical Society; the PDF holds no redistribution grant, so the registry records it as external-only under `NOASSERTION` with that line as the rights locator. The reading copy is the ignored `docs/local_source_cache/mimura-nishimoto-2002-cellular-decomposition-g2.pdf`, and the owner's private documents repository holds the source file. Attribution to Mamoru Mimura and Tetsu Nishimoto applies to every statement marked [P] below.

Tag convention: [P] marks a statement of the paper; [I] marks repository interpretation. No machine check ran for this note.
The printed page number is the PDF page index plus 2450: PDF page 1 is printed p. 2451 and PDF page 9 is p. 2459.

## Citation and provenance

- Authors: Mamoru Mimura and Tetsu Nishimoto. Title: "On the cellular decomposition of the exceptional Lie group G_2". Proceedings of the American Mathematical Society, Vol. 130, No. 8 (2002), pp. 2451-2459; received March 1, 2001, published electronically February 4, 2002 (p. 2451).
- DOI [10.1090/S0002-9939-02-06446-8](https://doi.org/10.1090/S0002-9939-02-06446-8). The Crossref record (title, authors, journal, volume 130, issue 8, pages 2451-2459, 2002) is a registered retrieval receipt; it lists no license. PDF page 1 prints the item identifier S 0002-9939(02)06446-8 that the DOI contains.
- Retained PDF: 9 pages, 148236 bytes, SHA-256 `303d9865f1a94cd2ba9d58bc2c526fc5636468515c260859830d491d47663ce4`.
- Reading scope: PDF pages 1 and 8 (printed pp. 2451 and 2458) opened as images. The text layer of all nine pages was read; the matrices and formulas of pp. 2453 to 2457 were not checked.
- Status: published journal article.

## The cells of G_2

- [P] Introduction (p. 2451): `G_2` is the automorphism group of the Cayley algebra. The text calls it long known that `G_2` has the homotopy type of `S^3 cup e^5 cup e^6 cup e^8 cup e^9 cup e^11 cup e^14`, and sets out to give a cellular decomposition of `G_2` itself with these cells.
- [P] Section 2 (p. 2453): the cells are `e^0 = {1}`, the images `e^3`, `e^5`, `e^6` of explicit maps, and the products `e^8 = e^5 e^3`, `e^9 = e^6 e^3`, `e^11 = e^6 e^5`, `e^14 = e^6 e^5 e^3`.
- [P] Theorem 4.2 (p. 2458): the cell complex `e^0 cup e^3 cup e^5 cup e^6 cup e^8 cup e^9 cup e^11 cup e^14` so constructed gives a cellular decomposition of `G_2`.
- [P] Proof (p. 2458): the boundary of each cell lies in cells of lower dimension. The boundary of `e^6` is a union of three sets, which are the identity, a subset of `SU(2) = e^0 cup e^3` and a subset of `e^5`; the boundary of `e^9` lies in `e^6 cup e^8`, that of `e^11` in `e^5 cup e^9` and that of `e^14` in `e^8 cup e^9 cup e^11`.
- [I] The paper states no incidence number and computes no homology.

## Mapping to this repository

- [I] The [nullity-8 record](../../evidence/a5-kernel-bundles-nullity8/README.md), and row A5-394 of [the A_5 ledger](../../evidence/a5-exceptional-fibers/ledger.tsv) through it, take a `G_2` cell structure with one cell in each of the degrees 0, 3, 5, 6, 8, 9, 11 and 14. Theorem 4.2 states these eight cells.
- [I] The record's boundaries `d_6 = d_9 = 2` need a second source. The integral cohomology in [Borel 1954](borel-1954-homologie-groupes-de-lie-compacts.md), Théorème 17.2, fixes them up to sign: the only adjacent degrees among the eight are 5, 6 and 8, 9, and `H^6 = H^9 = Z/2` is the cokernel in each case.
- [I] [Mimura and Toda 1991](mimura-toda-1991-topology-of-lie-groups.md) is no source for these cells: the pages read there, and a search of the text layer, show the mod 2 cohomology of `G_2` (p. 420) and no cellular decomposition of it. This paper does not cite that book.

## Relevance

- [I] Calibration-aware compilation on IBM hardware: none.
- [I] Cayley-Dickson structure: low. The paper supplies a cell structure of the automorphism group of the octonions; it treats no algebra beyond the octonions.
- [I] Factoring resource estimates: none.

## Boundaries

[I] The note asserts nothing about the correctness of the explicit inverse maps on pp. 2454 to 2458, which carry the proof.
