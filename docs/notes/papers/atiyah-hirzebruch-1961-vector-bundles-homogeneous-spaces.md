# Atiyah and Hirzebruch 1961: Vector Bundles and Homogeneous Spaces (Proceedings of Symposia in Pure Mathematics 3)

## Source copy and license

The [source PDF](https://doi.org/10.1090/pspum/003/0139181) remains external to the published library. It is a scan of the whole volume "Differential Geometry", Proceedings of Symposia in Pure Mathematics 3, edited by Carl B. Allendoerfer (American Mathematical Society, 1961), acquired from a third-party mirror as a DjVu file and converted to PDF; the digest names the converted file. PDF page 5, the copyright page, carries the line (c) 1961 by the American Mathematical Society and the statement that all rights are reserved except those granted to the United States Government and that the book may not be reproduced in any form without permission of the publishers; the registry records the file as external-only under `NOASSERTION` with that page as the rights locator. The reading copy is the ignored `docs/local_source_cache/atiyah-hirzebruch-1961-differential-geometry-pspm-3.pdf`.

A [second PDF](https://doi.org/10.1017/CBO9780511662584.020) is a scan of the reprint of the paper as item 19 of J. F. Adams, "Algebraic Topology: A Student's Guide" (Cambridge University Press, 1972), obtained from a third-party university web page. It holds the reprint's pages alone, without a title or imprint page of the volume. The five pages opened as images print no copyright line, license or rights statement, and a text search of the OCR layer of all 26 pages found none; the registry records this file too as external-only under `NOASSERTION`, with that search as the rights locator. Its reading copy is the ignored `docs/local_source_cache/atiyah-hirzebruch-1961-vector-bundles-homogeneous-spaces.pdf`.

The owner's private documents repository holds both source files as private reading copies. Attribution to M. F. Atiyah and F. Hirzebruch applies to every statement marked [P] below.

Tag convention: [P] marks a statement of the paper; [I] marks repository interpretation. No machine check ran for this note.
Page numbers in this note are those of the 1961 printing, pp. 7 to 38, where the printed page number is the PDF page index minus 9: PDF page 26 is printed p. 17. A page of the reprint is named as such; there the printed page number is the PDF page index plus 196.

## Citation and provenance

- Authors: M. F. Atiyah and F. Hirzebruch. Title: "Vector bundles and homogeneous spaces". Proceedings of Symposia in Pure Mathematics 3 (American Mathematical Society, 1961), pp. 7-38. The volume holds the proceedings of the Third Symposium in Pure Mathematics of the Society, Tucson, February 18-19, 1960 (PDF page 3).
- DOI [10.1090/pspum/003/0139181](https://doi.org/10.1090/pspum/003/0139181); DOI of the reprint [10.1017/CBO9780511662584.020](https://doi.org/10.1017/CBO9780511662584.020). The Crossref records of both DOIs are registered retrieval receipts. The reprint's record gives the title, the two authors with J. F. Adams, the volume title and pages 196-222, while the first page of the text prints 197; it carries no year and no license. Neither scan prints a DOI; the year 1972 of the reprint volume comes from the title of a 1973 review in the Crossref search registered for the note on [Hatcher 2002](hatcher-2002-algebraic-topology.md).
- Retained PDF, 1961 printing: 210 pages, 19399663 bytes, SHA-256 `3f39cd40e35e921d863d8455e62cfe01bf34c19f68cc76ff2e7d05417d6aaf06`.
- Retained PDF, reprint: 26 pages, 985125 bytes, SHA-256 `41f0da0f4c6b0301405f5a01cb37bbb23dc2ed5918a0ff6aabe952238bb3cfe3`.
- Reading scope, 1961 printing: PDF pages 3 to 5 (front matter), 16, 17, 25 to 28 and 40 to 47 opened as images: printed pp. 7, 8, 16 to 19 and 31 to 38. The rest of the paper, pp. 9 to 15 and 20 to 30, was not read in this printing.
- Reading scope, reprint: PDF pages 1, 11, 12, 25 and 26 (reprint pp. 197, 207, 208, 221 and 222) opened as images. PDF pages 2, 3, 10, 13 and 24 (reprint pp. 198, 199, 206, 209 and 220) were read in the OCR layer of the same file only.
- The reprint has no Section 5: its text runs from 4.11 on reprint p. 221 to the references on reprint p. 222, without a gap in the page numbers. The 1961 printing has Section 5 on pp. 31 to 37.
- Status: published conference paper.

## The spectral sequence (Section 2, pp. 16 to 19)

- [P] Class of spaces (1.1, p. 8): the paper works with the class of spaces that can carry the structure of a finite CW-complex.
- [P] The theorems carry no numbers of their own; the numbers 2.1 to 2.5 are those of the paragraphs they stand in.
- [P] Theorem of 2.1 (p. 17; reprint p. 207): for a finite simplicial complex `X` and a point `x_0`, there is a spectral sequence with `E_1^(p,q) = C^p(X; K^q(x_0))`, `d_1` the ordinary coboundary, `E_2^(p,q) = H^p(X; K^q(x_0))` and `E_infinity^(p,q)` the graded group of `K^(p+q)(X)` for the filtration by the kernels of restriction to the skeleta. The differential `d_r` vanishes for `r` even, because `K^q(x_0) = 0` for `q` odd.
- [P] Theorem of 2.3 (p. 17; reprint p. 207): the same with the grading of `q` dropped: `E_2^p = H^p(X; Z)`, and `E_infinity^p` is the graded group of `K^*(X)`.
- [P] Remark (p. 18; reprint p. 208): from `r = 2` on, the sequence is an invariant of homotopy type, and it is defined for every space with the homotopy type of a finite simplicial complex, finite CW-complexes included. The differential `d_3` is the Steenrod operation `Sq^3`.
- [P] Theorem of 2.4, the collapse theorem (p. 18; reprint p. 208): the sequence collapses, so `d_r = 0` for `r >= 2` and `E_2` equals `E_infinity`, if `H^*(X; Z)` has no torsion, or if `H^i(X; Z) = 0` for all odd `i`.
- [P] Second theorem of 2.4 (p. 19): the sequence tensored with the rational numbers collapses, and the Chern character maps `K^0(X) tensor Q` onto the even and `K^1(X) tensor Q` onto the odd rational cohomology, bijectively.
- [P] Corollary in 2.5 (p. 19; reprint p. 209): `K^*(X)` is a finitely generated abelian group, the rank of `K^0(X)` is the sum of the even Betti numbers of `X`, and the rank of `K^1(X)` the sum of the odd ones.

## The K-theory of `G/U` for a subgroup of maximal rank (Section 5, pp. 31 to 37)

- [P] Setting (5.1, pp. 31 and 32): `G` is a compact connected Lie group and `U` a closed connected subgroup of maximal rank. Then `K^1(G/U) = 0`, and the canonical `U`-bundle gives a homomorphism `alpha(G, U): R(U) -> K^*(G/U) = K^0(G/U)`. The section asks when it is surjective.
- [P] Theorem 5.2 (p. 32): if `alpha(G, T)` is surjective for a maximal torus `T` of `U`, then `alpha(G, U)` is surjective. Theorem 5.3 (p. 32), credited to Borel: if `H^*(G/U; Z)` has no torsion and `alpha(U, T)` and `alpha(G, U)` are surjective, then `alpha(G, T)` is surjective.
- [P] Special cases (5.4, pp. 33 to 35): even spheres as quotients of spinor groups, complex quadrics, `G_2/SU(3) = S^6` and the Cayley plane `F_4/Spin(9)`; `alpha(G, U)` is surjective in each.
- [P] Proposition 5.7 (p. 36): if `H^*(G; Z)` has no torsion, `alpha(G, T)` is surjective, and by the corollary so is `alpha(G, U)`. The conjecture that follows asks for no torsion in `H_1(G; Z)` alone.
- [P] Theorem 5.8 (p. 36): the conjecture holds when `G` has no local factor of type `E_6`, `E_7` or `E_8`. The proof covers `G_2`. Paragraph 5.9 (p. 37) computes in `H^*(G_2/T; Z)` as an example.
- [I] Section 5 does not reach `V_2(R^7) = G_2/SU(2)`: `SU(2)` has rank 1 and `G_2` rank 2, so the subgroup is not of maximal rank. Accordingly `K^1` of that space is `Z`, while 5.1 gives zero for the spaces it treats.

## Mapping to this repository

- [I] The [a5-kernel-bundles record](../../evidence/a5-kernel-bundles/README.md) and row A5-381 of [the A_5 ledger](../../evidence/a5-exceptional-fibers/ledger.tsv) run this sequence on `V_2(R^7)`, with `H^0 = Z`, `H^6 = Z/2` and `H^11 = Z`. The hypothesis holds through the record's finite four-cell model.
- [I] Neither condition of the collapse theorem of 2.4 (p. 18) holds for `V_2(R^7)`: its cohomology has torsion, and `H^11` is odd. The collapse is the record's own argument. By degree the only differentials between nonzero groups are `d_5`, `d_6` and `d_11`: `d_6` is zero because 6 is even, `d_5: H^6 -> H^11` is a homomorphism from `Z/2` to `Z` and so zero, and `d_11: H^0 -> H^11` is zero because a base point splits the constant class off `K^*(X)`.
- [I] The result `K^0 = Z + Z/2`, `K^1 = Z` has the ranks 1 and 1 that the corollary in 2.5 requires.

## Relevance

- [I] Calibration-aware compilation on IBM hardware: none.
- [I] Cayley-Dickson structure: low. The paper supplies a second route to the K-groups under the kernel bundles of the 32-dimensional algebra; it treats no Cayley-Dickson algebra on the pages read.
- [I] Factoring resource estimates: none.

## Boundaries

[I] Only the pages listed under the reading scope were opened. The theorems of 2.1, 2.3 and 2.4 were read as images in both printings; the rest of the two printings was not compared.
