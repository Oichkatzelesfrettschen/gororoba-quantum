# Atiyah and Hirzebruch 1961: Vector Bundles and Homogeneous Spaces (read in the reprint in Adams, Algebraic Topology: A Student's Guide)

## Source copy and license

The [source PDF](https://doi.org/10.1017/CBO9780511662584.020) remains external to the published library. It is a scan of the reprint of the paper as item 19 of J. F. Adams, "Algebraic Topology: A Student's Guide" (Cambridge University Press, 1972), obtained from a third-party university web page and held as a private reading copy. The scan holds the reprint's pages alone, without a title or imprint page of the volume. The five pages opened as images print no copyright line, license or rights statement, and a text search of the OCR layer of all 26 pages found none; the registry records the file as external-only under `NOASSERTION` with that search as the rights locator. The reading copy is the ignored `docs/local_source_cache/atiyah-hirzebruch-1961-vector-bundles-homogeneous-spaces.pdf`, and the owner's private documents repository holds the source file. Attribution to M. F. Atiyah and F. Hirzebruch applies to every statement marked [P] below.

Tag convention: [P] marks a statement of the paper; [I] marks repository interpretation. No machine check ran for this note.
The printed page number of the reprint is the PDF page index plus 196: PDF page 1 is printed p. 197 and PDF page 26 is p. 222. Page numbers in this note are the reprint's.

## Citation and provenance

- Authors: M. F. Atiyah and F. Hirzebruch. Title: "Vector bundles and homogeneous spaces". First published in Proceedings of Symposia in Pure Mathematics 3 (American Mathematical Society, 1961), pp. 7-38, DOI [10.1090/pspum/003/0139181](https://doi.org/10.1090/pspum/003/0139181). That volume was not read, and no page of it is cited here.
- DOI of the reprint [10.1017/CBO9780511662584.020](https://doi.org/10.1017/CBO9780511662584.020). The Crossref records of both DOIs are registered retrieval receipts. The reprint's record gives the title, the two authors with J. F. Adams, the volume title and pages 196-222, while the first page of the text prints 197; it carries no year and no license. The scan prints neither DOI nor the name of either volume; the volume's year 1972 comes from the title of a 1973 review in the Crossref search registered for the note on [Hatcher 2002](hatcher-2002-algebraic-topology.md).
- Retained PDF: 26 pages, 985125 bytes, SHA-256 `41f0da0f4c6b0301405f5a01cb37bbb23dc2ed5918a0ff6aabe952238bb3cfe3`.
- Reading scope: PDF pages 1, 11, 12, 25 and 26 (reprint pp. 197, 207, 208, 221 and 222) opened as images. PDF pages 2, 3, 10, 13 and 24 (pp. 198, 199, 206, 209 and 220) were read in the OCR layer of the same file only. The rest was not read.
- The introduction announces Sections 3 to 5, and the scan has no Section 5: the text runs from 4.11 on p. 221 to the references on p. 222. The 26 printed page numbers run without a gap at that place, so the omission is the reprint's, not a lost scan page.
- Status: published conference paper, read in a published reprint.

## The spectral sequence (Section 2, pp. 206 to 209)

- [P] Class of spaces (p. 198, OCR layer): the paper works with the class of spaces that can carry the structure of a finite CW-complex.
- [P] Theorem of 2.1 (p. 207): for a finite simplicial complex `X` and a point `x_0`, there is a spectral sequence with `E_1^(p,q) = C^p(X; K^q(x_0))`, `d_1` the ordinary coboundary, `E_2^(p,q) = H^p(X; K^q(x_0))` and `E_infinity^(p,q)` the graded group of `K^(p+q)(X)` for the filtration by the kernels of restriction to the skeleta. The differential `d_r` vanishes for `r` even, because `K^q(x_0) = 0` for `q` odd.
- [P] Theorem of 2.3 (p. 207): the same with the grading of `q` dropped: `E_2^p = H^p(X; Z)`, and `E_infinity^p` is the graded group of `K^*(X)`.
- [P] Remark (p. 208): from `r = 2` on, the sequence is an invariant of homotopy type, and it is defined for every space with the homotopy type of a finite simplicial complex, finite CW-complexes included.
- [P] Theorem of 2.4 (p. 208): the sequence collapses at `E_2` if `H^*(X; Z)` has no torsion, or if `H^i(X; Z) = 0` for all odd `i`.
- [P] Corollary in 2.5 (p. 209, OCR layer): the rank of `K^0(X)` is the sum of the even Betti numbers of `X`, and the rank of `K^1(X)` the sum of the odd ones.

## Mapping to this repository

- [I] The [a5-kernel-bundles record](../../evidence/a5-kernel-bundles/README.md) and row A5-381 of [the A_5 ledger](../../evidence/a5-exceptional-fibers/ledger.tsv) run this sequence on `V_2(R^7)`, with `H^0 = Z`, `H^6 = Z/2` and `H^11 = Z`. The hypothesis holds through the record's finite four-cell model.
- [I] Neither condition of the collapse theorem holds for `V_2(R^7)`: its cohomology has torsion, and `H^11` is odd. The collapse is the record's own argument. By degree the only differentials between nonzero groups are `d_5`, `d_6` and `d_11`: `d_6` is zero because 6 is even, `d_5: H^6 -> H^11` is a homomorphism from `Z/2` to `Z` and so zero, and `d_11: H^0 -> H^11` is zero because a base point splits the constant class off `K^*(X)`.
- [I] The result `K^0 = Z + Z/2`, `K^1 = Z` has the ranks 1 and 1 that the corollary in 2.5 requires.

## Relevance

- [I] Calibration-aware compilation on IBM hardware: none.
- [I] Cayley-Dickson structure: low. The paper supplies a second route to the K-groups under the kernel bundles of the 32-dimensional algebra; it treats no Cayley-Dickson algebra on the pages read.
- [I] Factoring resource estimates: none.

## Boundaries

[I] Only the pages listed under the reading scope were opened. The note does not compare the reprint with the 1961 printing, whose page numbers differ.
