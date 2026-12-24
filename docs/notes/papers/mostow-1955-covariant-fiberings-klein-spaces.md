# Mostow 1955: On Covariant Fiberings of Klein Spaces (American Journal of Mathematics 77)

## Source copy and license

The [source PDF](https://doi.org/10.2307/2372530) remains external to the published library. It holds the 32 pages of the article, extracted from an open Internet Archive scan of the journal issue, and is held as a private reading copy. The first and last pages, opened as images, print no copyright line, license or rights statement, and a text search of the OCR layer of all 32 pages found none; the registry records the file as external-only under `NOASSERTION` with that search as the rights locator. The reading copy is the ignored `docs/local_source_cache/mostow-1955-covariant-fiberings-klein-spaces.pdf`, and the owner's private documents repository holds the source file. Attribution to G. D. Mostow applies to every statement marked [P] below.

Tag convention: [P] marks a statement of the paper; [I] marks repository interpretation. No machine check ran for this note.
The printed page number is the PDF page index plus 246: PDF page 1 is printed p. 247 and PDF page 32 is p. 278.

## Citation and provenance

- Author: G. D. Mostow. Title: "On Covariant Fiberings of Klein Spaces". American Journal of Mathematics, Vol. 77, No. 2 (April 1955), pp. 247-278; received February 19, 1954, revised October 18, 1954 (p. 247).
- DOI [10.2307/2372530](https://doi.org/10.2307/2372530). The Crossref record (title, author, journal, volume 77, issue 2, first page 247, April 1955) is a registered retrieval receipt; it carries no last page and no license. The DOI is not printed in the PDF.
- Retained PDF: 32 pages, 6981885 bytes, SHA-256 `76db3f809fc2bd39e87c690360b5d5814477ed4fc2031adec2b32a2f99c09e4c`.
- Reading scope: PDF pages 1, 14, 17 and 32 (printed pp. 247, 260, 263 and 278) opened as images. PDF pages 2, 13, 15, 16 and 18 (pp. 248, 259, 261, 262 and 264) were read in the OCR layer of the same file only. The rest was not read: pp. 249 to 258 with Theorem 2.1, and Sections 5 to 7.
- Status: published journal article. Its sequel, G. D. Mostow, "Covariant Fiberings of Klein Spaces, II", American Journal of Mathematics 84 (1962), 466-474, has its own note, [Mostow 1962](mostow-1962-covariant-fiberings-klein-spaces-ii.md).

## Retraction of a homogeneous space (Sections 1 and 3)

- [P] Setting (p. 247): a Klein space is the quotient `G/S` of a Lie group `G` by a closed subgroup `S`; it is called h-compact when `G` is compact. The introduction recalls that a connected Lie group is topologically the product of a compact subgroup and a Euclidean space, asks how far a similar theorem holds for Klein spaces, and says that examples show that "such a result does not hold" when the isotropy subgroup is not connected. For a connected isotropy group it announces the retraction: the Klein space retracts by a strong deformation retraction to a subspace homeomorphic to an h-compact Klein space.
- [P] Theorem 2.2 (p. 259, OCR layer): for a connected Lie group `G` and a maximal compact subgroup `M`, `G = M U` topologically, with `U` a Euclidean subspace invariant under conjugation by `M`.
- [P] Standing hypothesis of Section 3 (p. 260), as printed: "`G` denotes a connected closed subgroup, and `M` any maximal compact subgroup of `G` which includes a maximal compact subgroup of `C`".
- [I] The printed sentence has lost words and never introduces `C`. The introduction (p. 247), the proof, which applies Theorem 2.2 to `C`, and Corollary 1 fix the reading: `G` is a connected Lie group and `C` a closed connected subgroup of it.
- [P] Theorem 3.1 (p. 260): `G/C` can be retracted by a strong deformation retraction to a subset homeomorphic to `M/(M cap C)`, so the two spaces have the same homotopy type.
- [P] Corollary 1 (p. 261, OCR layer): the conclusion holds for a closed subgroup `S` with `G/S` simply connected, because `S` is then connected.
- [I] The theorem states no hypothesis that `G` or `C` is reductive.

## The covariant fibering (Section 4)

- [P] Definition (p. 263): let `G` be a connected Lie group that operates transitively on `H = G/C`. A `G`-covariant fibering of `H` is a differentiable fibering into Euclidean fibers that some maximal compact subgroup `M` permutes transitively, such that the subgroup of `M` keeping a fiber invariant acts on it as a linear group.
- [P] Theorem 4.1 (p. 263): for a connected Lie group `G` that operates transitively on `H` with connected isotropy subgroup `C`, `H` admits a `G`-covariant fibering when `C` is self-adjoint modulo the radical. The introduction (p. 248, OCR layer) says the self-adjoint hypothesis can in all probability be dropped.
- [I] The sequel drops it: Theorem A of [Mostow 1962](mostow-1962-covariant-fiberings-klein-spaces-ii.md) (p. 473) and its closing theorem (p. 474) hold for a Lie group and a closed subgroup with finitely many components each, without the self-adjoint hypothesis and without connectedness.
- [I] Theorem 3.1 gives a retraction and Theorem 4.1 a fibering. A record that needs the homotopy type alone needs Theorem 3.1, without the self-adjoint hypothesis.

## Mapping to this repository

- [I] The [nullity-8 record](../../evidence/a5-kernel-bundles-nullity8/README.md) and row A5-394 of [the A_5 ledger](../../evidence/a5-exceptional-fibers/ledger.tsv) retract each orbit `H/S`, with `H = G_2(C) x SO(2,C) x C^*`, onto a compact quotient. `H` is connected, so Theorem 3.1 with `G = H` and `C = S` gives the retraction for each closed connected stabilizer `S`, a nontrivial unipotent radical included.
- [I] The record's condition that a core point be "Mostow-adapted" is the hypothesis on `M`: the fixed maximal compact subgroup of `H` must contain a maximal compact subgroup of the stabilizer.
- [I] The compact stabilizer on `W8` has two components, so the stabilizer is disconnected and Theorem 3.1 applies to its identity component alone. The theorem states no compatibility of the retraction with a finite component group; the record treats that quotient by its own finite-component step. Theorem A of the sequel admits the disconnected stabilizer itself and takes its maximal compact subgroup, components included, as input.

## Relevance

- [I] Calibration-aware compilation on IBM hardware: none.
- [I] Cayley-Dickson structure: low. The paper supplies the homotopy type of the orbits that carry kernel bundles of the 32-dimensional algebra; it treats no Cayley-Dickson algebra on the pages read.
- [I] Factoring resource estimates: none.

## Boundaries

[I] Only the pages listed under the reading scope were opened. The proof of Theorem 3.1 on pp. 260 and 261 was read, and not Theorem 2.1 or the solidity statement it cites from Steenrod's book. The 1962 sequel is read in its own note.
