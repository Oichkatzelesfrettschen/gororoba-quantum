# Bott 1959: The Stable Homotopy of the Classical Groups (Annals of Mathematics 70)

## Source copy and license

The [source PDF](https://doi.org/10.2307/1970106) remains external to the published library. It is a JSTOR scan of the article, acquired from a third-party mirror and held as a private reading copy. PDF page 1 is the JSTOR cover page, which states that use of the archive is subject to the JSTOR Terms and Conditions; the PDF holds no redistribution grant, so the registry records it as external-only under `NOASSERTION` with the cover page as the rights locator. The reading copy is the ignored `docs/local_source_cache/bott-1959-stable-homotopy-classical-groups.pdf`, and the owner's private documents repository holds the source file. Attribution to Raoul Bott applies to every statement marked [P] below.

Tag convention: [P] marks a statement of the paper; [I] marks repository interpretation. No machine check ran for this note.
The printed page number is the PDF page index plus 311: PDF page 2 is printed p. 313 and PDF page 26 is p. 337.

## Citation and provenance

- Author: Raoul Bott. Title: "The Stable Homotopy of the Classical Groups". Annals of Mathematics, Second Series, Vol. 70, No. 2 (September 1959), pp. 313-337 (cover page and the header of p. 313); received November 17, 1958 (p. 313).
- DOI [10.2307/1970106](https://doi.org/10.2307/1970106). The Crossref record (title, author, journal, volume 70, issue 2, first page 313, September 1959) is a registered retrieval receipt; it lists no license. The DOI is not printed in the PDF; the cover page prints the stable URL of the same JSTOR item.
- Retained PDF: 26 pages, 1906059 bytes, SHA-256 `91be5d7b9f46704ec64f7aece609f10ac6e27ce1b07f6c245b0333d57181d79e`.
- Reading scope: PDF pages 3 and 4 (printed pp. 314 and 315) opened as images. PDF pages 1 and 2 (the cover page and p. 313) were read in the text layer of the same file only. The rest was not read: pp. 316 to 337, with the reduction theorems, the suspension theorem, Theorem IV, the proofs and the references.
- Status: published journal article.

## Periodicity (Section 1, pp. 314 and 315)

- [P] Theorem II (p. 314) gives three sequences of symmetric spaces, (1.2), (1.3) and (1.4), which end at `U(2n)`, `Sp(2n)` and `SO(8n)`, each a "nu-sequence" in the sense the paper defines on that page, with the value of `|nu|` indicated at each step; (1.2) reads `U(2n)/U(n) x U(n) -> U(2n)` with `|nu| = 2n + 2`.
- [P] Stable values (p. 314): the text says `|nu|` tends to infinity with `n` at each step, and calls it "well known" that for each of the symmetric spaces involved `pi_k` becomes independent of `n` for `n` much larger than `k`; the stable values are written without the subscript `n`. The page gives no explicit stable range.
- [P] Corollary (p. 314, formula (1.5)): the stable homotopy of the classical groups is periodic, `pi_k(U) = pi_(k+2)(U)`, `pi_k(O) = pi_(k+4)(Sp)` and `pi_k(Sp) = pi_(k+4)(O)` for `k = 0, 1, ...`.
- [P] Values (p. 315): the groups `pi_k(U)` are `0`, `Z` for `k = 0, 1`, so `0, Z` is the period of `pi_*(U)`; the period of `pi_*(O)` is `Z_2, Z_2, 0, Z, 0, 0, 0, Z`.
- [P] Page 315 adds that the formulas (1.5) to (1.7) were announced in the paper's reference [4], and that the unitary groups were discussed by a different method in its reference [5], where the unstable group `pi_(2n)(U(n))` was evaluated as `Z/n!Z`.

## Mapping to this repository

- [I] Ledger row A5-385 of [the A_5 ledger](../../evidence/a5-exceptional-fibers/ledger.tsv) uses `pi_6(U(6)) = 0` "by Bott periodicity" to trivialize a rank-6 complex bundle. From the pages read: `pi_6(U) = pi_0(U) = 0` by formula (1.5) and the values on p. 315.
- [I] The step from the stable group to `U(6)` is not on the pages read. It needs the stable range `pi_k(U(n)) = pi_k(U)` for `k < 2n`, here `6 < 12`, which follows from the fibrations `U(n) -> U(n+1) -> S^(2n+1)`; [Husemoller 1994](husemoller-1994-fibre-bundles.md), Chapter 8, Theorem 4.1 and Remark 4.2 (pp. 94 and 95), states it. Bott's paper states stability without a range. The unstable value quoted on p. 315, `pi_(2n)(U(n)) = Z/n!Z`, sits at the first degree outside that range and is consistent with it.
- [I] Other premises of the kernel-bundle rows are in separate sources: the equivariant Künneth theorem in [Hodgkin 1975](hodgkin-1975-equivariant-kunneth-theorem.md), the exterior algebra `K^*(G)` of a group in [Hodgkin 1967](hodgkin-1967-k-theory-lie-groups.md), stable-range cancellation in [Husemoller 1994](husemoller-1994-fibre-bundles.md), the retraction onto a compact homogeneous space in [Mostow 1955](mostow-1955-covariant-fiberings-klein-spaces.md) and [Mostow 1962](mostow-1962-covariant-fiberings-klein-spaces-ii.md), the cells and the cohomology of `G_2` in [Mimura and Nishimoto 2002](mimura-nishimoto-2002-cellular-decomposition-g2.md) and [Borel 1954](borel-1954-homologie-groupes-de-lie-compacts.md), and the Atiyah-Hirzebruch spectral sequence in [Atiyah and Hirzebruch 1961](atiyah-hirzebruch-1961-vector-bundles-homogeneous-spaces.md).

## Relevance

- [I] Calibration-aware compilation on IBM hardware: none.
- [I] Cayley-Dickson structure: low. The paper supplies one homotopy group used to trivialize a kernel bundle of the 32-dimensional algebra; it treats no Cayley-Dickson algebra.
- [I] Factoring resource estimates: none.

## Boundaries

[I] Only the pages listed under the reading scope were opened. The note asserts nothing about the proofs or about pp. 316 to 337. A row that cites the periodicity cites a corollary whose proof this note did not read, and takes the stable range from outside the paper, from Husemoller's book.
