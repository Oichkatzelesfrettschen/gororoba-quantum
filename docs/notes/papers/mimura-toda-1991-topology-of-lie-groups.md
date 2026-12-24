# Mimura and Toda 1991: Topology of Lie Groups, I and II (Translations of Mathematical Monographs 91)

## Source copy and license

The [source PDF](https://doi.org/10.1090/mmono/091) remains external to the published library. It is a scan of the American Mathematical Society edition of 1991, acquired from a third-party mirror as a DjVu file and converted to PDF; the digest names the converted file. PDF page 3, the copyright page, carries the lines "Copyright (c) 1991 by the American Mathematical Society. All rights reserved." and "The American Mathematical Society retains all rights except those granted to the United States Government."; the PDF holds no redistribution grant, so the registry records it as external-only under `NOASSERTION` with that page as the rights locator. The reading copy is the ignored `docs/local_source_cache/mimura-toda-1991-topology-of-lie-groups.pdf`, and the owner's private documents repository holds the source file. Attribution to Mamoru Mimura and Hirosi Toda applies to every statement marked [P] below.

Tag convention: [P] marks a statement of the book; [I] marks repository interpretation. No machine check ran for this note.
On the pages read from p. 202 on, the printed page number is the PDF page index minus 5: PDF page 425 is printed p. 420.

## Citation and provenance

- Authors: Mamoru Mimura and Hirosi Toda. Title: "Topology of Lie Groups, I and II", translated from the Japanese by the authors, Translations of Mathematical Monographs 91, American Mathematical Society, 1991, ISBN 0-8218-4541-1 (copyright page). The Japanese original appeared in 1978 (copyright page). The back cover prints a second ISBN, 0-8218-1342-0.
- DOI [10.1090/mmono/091](https://doi.org/10.1090/mmono/091). The Crossref record (title, both authors, series, publisher) is a registered retrieval receipt. It gives the publication date August 18, 2000 where the copyright page prints 1991, lists the back-cover ISBN among three, and carries no license. The DOI is not printed on the pages read.
- Retained PDF: 457 pages, 16266873 bytes, SHA-256 `a7ece9296a42d23428f3f259b22f7688c36aa134a31b5c2abc2657ac97e28754`.
- Reading scope: PDF pages 3 to 5, 207, 208, 352, 361 to 366, 421, 424, 425, 444 to 447 and 454 to 457 opened as images: the copyright page; the contents; printed pp. 202 and 203 (Chapter IV, Section 5), 347 (Chapter VI, Section 5), 356 to 361 (Chapter VI, Section 7, its part on `F_4` and `G_2`), 416 (Chapter VII, Section 5), 419 and 420 (Chapter VII, Section 6), 439 to 442 (Postscript), the cumulative index, pp. 449 to 451, and the back cover. The rest was not read.
- The converted PDF has no text layer. A text search for `G_2`, cells and cellular decompositions, integral cohomology and Hodgkin's name used the text layer of the DjVu original, which has the same 457 pages and is rough in the formulas.
- Status: published book.

## What the book prints on `G_2`

- [P] Theorem 5.10 of Chapter VI (p. 347): `G_2` has type `(3, 11)`, so `H^*(G_2; Q)` is the exterior algebra on classes of degrees 3 and 11.
- [P] Theorem 7.4 (2) of Chapter VI (p. 357) and Theorem 7.8 (2) (p. 359): `G_2` has a subgroup isomorphic to `SU(3)`, and `H^*(G_2/SU(3))` is the exterior algebra on one class of degree 6. Remark 7.8' on the same page identifies `G_2/SU(3)` with `S^6`.
- [P] Theorem 7.12 (1) of Chapter VI (p. 360) and Remark 7.12' (p. 361): `pi_3(G_2) = Z`, `pi_i(G_2) = 0` for the other `i < 6`, and `pi_6(G_2) = Z_3`.
- [P] Theorem 5.12 of Chapter VII (p. 416): the homology and cohomology of a simply connected exceptional group has `p`-torsion in listed cases, and the list has `G_2` with `p = 2` alone. The Postscript (p. 440) gives the pairs `(G, p)` for which `H^*(G)` has `p`-torsion by the same list.
- [P] Theorem 6.2 of Chapter VII (p. 420): `H^*(G_2; Z_2) = Z_2[x_3]/(x_3^4) tensor Lambda(x_5)`, where `x_5 = Sq^2 x_3`. The proof rests on Lemma 6.1 (p. 419), an isomorphism from `H^*(Z, 3; Z_2)` in degrees below 8. The proof of Corollary 6.3 (p. 420) uses `x_3^2 = Sq^3 x_3`.
- [I] The pages read print no cellular decomposition of `G_2`, no boundary or incidence number for it, and no integral cohomology ring of `G_2`, and the text search found none. The index has no entry for a cellular decomposition. The search bounds the claim and does not prove it.
- [P] Theorem 5.4 of Chapter IV (p. 203) gives a cellular decomposition of `SU(n + 1)`, by products of cells of odd dimension. It is the only cellular decomposition of a Lie group that the search found.

## The K-theory of a group (Postscript, pp. 439 to 442)

- [P] The Postscript sketches Hodgkin's theorem. Theorem 16' (p. 441): `K^*(G)` has no torsion for `G` semisimple and simply connected. Theorem 21 (p. 442): for a semisimple simply connected compact Lie group `G` of rank `l`, `K^*(G)` is the exterior algebra on `beta(rho_1), ..., beta(rho_l)`, with `rho_i` the irreducible representations of the fundamental weights. The text refers to Araki, Atiyah and [Hodgkin 1967](hodgkin-1967-k-theory-lie-groups.md) for the details.
- [I] For `G_2`, of rank 2, Theorem 21 gives `K^0(G_2) = K^1(G_2) = Z^2`. The book prints the general theorem, and the pages read do not state the case.

## Mapping to this repository

- [I] The [nullity-8 record](../../evidence/a5-kernel-bundles-nullity8/README.md) and row A5-394 of [the A_5 ledger](../../evidence/a5-exceptional-fibers/ledger.tsv) use cells of `G_2` in degrees 0, 3, 5, 6, 8, 9, 11 and 14 with boundaries `d_6 = d_9 = 2`. This book is no source for the cells: they are Theorem 4.2 of [Mimura and Nishimoto 2002](mimura-nishimoto-2002-cellular-decomposition-g2.md). The boundaries are a deduction from those cells and the integral cohomology in [Borel 1954](borel-1954-homologie-groupes-de-lie-compacts.md), Théorème 17.2.
- [I] This book gives a second route to the boundaries, once the eight cells are given. Theorem 6.2 has one class in each of the eight degrees, so `d_6` and `d_9` are even. `Sq^1 x_5 = Sq^1 Sq^2 x_3 = Sq^3 x_3 = x_3^2` and `Sq^1 (x_3 x_5) = x_3^3` are nonzero, so each boundary is 2 times an odd number. The torsion list leaves 2 as the only torsion prime, so the odd number is 1 up to sign.

## Relevance

- [I] Calibration-aware compilation on IBM hardware: none.
- [I] Cayley-Dickson structure: low. The book supplies the mod 2 cohomology and low homotopy groups of the automorphism group of the octonions; it treats no Cayley-Dickson algebra on the pages read.
- [I] Factoring resource estimates: none.

## Boundaries

[I] Only the pages listed under the reading scope were opened. The proofs were not checked, and Sections 1 to 6 of Chapter VI and 1 to 5 of Chapter VII, which they use, were not read beyond pp. 347 and 416.
