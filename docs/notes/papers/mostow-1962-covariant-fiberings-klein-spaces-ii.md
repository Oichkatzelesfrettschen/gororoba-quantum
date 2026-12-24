# Mostow 1962: Covariant Fiberings of Klein Spaces, II (American Journal of Mathematics 84)

## Source copy and license

The [source PDF](https://doi.org/10.2307/2372983) remains external to the published library. It is a JSTOR scan of the article, acquired from a third-party mirror and held as a private reading copy. PDF page 1 is the JSTOR cover page, which states that use of the archive indicates acceptance of the JSTOR Terms and Conditions of Use; the PDF holds no redistribution grant, so the registry records it as external-only under `NOASSERTION` with the cover page as the rights locator. The reading copy is the ignored `docs/local_source_cache/mostow-1962-covariant-fiberings-klein-spaces-ii.pdf`, and the owner's private documents repository holds the source file. Attribution to G. D. Mostow applies to every statement marked [P] below.

Tag convention: [P] marks a statement of the paper; [I] marks repository interpretation. No machine check ran for this note.
The printed page number is the PDF page index plus 464: PDF page 2 is printed p. 466 and PDF page 10 is p. 474.

## Citation and provenance

- Author: G. D. Mostow. Title: "Covariant Fiberings of Klein Spaces, II". American Journal of Mathematics, Vol. 84, No. 3 (July 1962), pp. 466-474 (cover page); received January 26, 1962 (p. 466).
- DOI [10.2307/2372983](https://doi.org/10.2307/2372983). The Crossref record (title, author, journal, volume 84, issue 3, first page 466, July 1962) is a registered retrieval receipt; it carries no last page and no license. The DOI is not printed in the PDF; the cover page prints the stable URL of the same JSTOR item.
- Retained PDF: 10 pages, 698856 bytes, SHA-256 `0ce5e98a2b8e99587e69febd85079c0305cd8e4d79c9e951eb470c5ec51cb25a`.
- Reading scope: all 10 PDF pages opened as images: the cover page and the whole article, pp. 466 to 474.
- Status: published journal article, the sequel of [Mostow 1955](mostow-1955-covariant-fiberings-klein-spaces.md), which it cites as CFI.

## What the paper drops (Sections 1 to 3, 6 and 7)

- [P] Page 466: a Klein space is a quotient `G/G'` of a Lie group by a closed subgroup. For connected `G` and connected closed `G'`, `G/G'` has a strong deformation retraction to `K/K'`, with `K` maximal compact in `G` and `K'` maximal compact in `G'`. An example of Samelson shows that `G/G'` need not be the direct product of `K/K'` and a Euclidean space.
- [P] Page 466: the first paper proves that covariant fiberings exist when `G` and `G'` are connected and `G'` is self-adjoint modulo the radical of `G`. It was conjectured that the self-adjoint hypothesis can be dropped, and the proof of that conjecture is the purpose of this paper.
- [P] Page 467: the method applies equally to Lie groups `G` and `G'` that have finitely many connected components, called fcc groups.
- [P] Definitions (p. 467): a decomposition of an fcc group is a topological direct product `G = K E`, with `K` a compact subgroup, necessarily maximal compact, and `E` a closed subspace homeomorphic to Euclidean space. Decompositions of `G` and `G'` are coherent when `G = K E`, `G' = K' E'`, `K` contains `K'`, `E = F E'` with `F` a Euclidean subspace, and `k F k^-1 = F` for every `k` in `K'`.
- [P] Page 469 restates Theorem 2.1 of the first paper for a connected closed subgroup that is self-adjoint modulo the radical; p. 470 extends it to a closed fcc subgroup of a connected group.

## Theorem A and the covariant fibering (Section 10, pp. 473 and 474)

- [P] Theorem A, hypotheses (p. 473): `G` is a Lie group with a finite number of connected components, `G'` is a closed subgroup with a finite number of connected components, `K'` is a maximal compact subgroup of `G'`, and `K` is any maximal compact subgroup of `G` that contains `K'`.
- [P] Theorem A, conclusion (pp. 473 and 474): there are closed Euclidean subspaces `F` and `E'` in `G` with `G' = K' E'` and `G = K F E'` as topological direct products, and `k F k^-1 = F` for every `k` in `K'`.
- [P] Page 474: from Theorem A, `G/G' = K x_(K') F`, the bundle over `K/K'` with fiber `F`.
- [P] Closing theorem, unnumbered (p. 474): for an fcc group `G` and a closed fcc subgroup `G'`, `G/G'` admits a covariant fibering.
- [I] Neither theorem assumes that `G` or `G'` is connected, that `G'` is reductive, or that `G'` is self-adjoint modulo the radical. The intermediate steps of Sections 7 to 9 take `G` connected, and p. 470 shows that this loses no generality.
- [I] The fibers are Euclidean, so `G/G'` is homotopy equivalent to `K/K'` for every pair that Theorem A admits. The paper prints a retraction only for connected `G'`, on p. 466.
- [I] Two printed letters do not fit their context. Page 466 sets `K' = K cap G` where the sentence needs `K cap G'`. Page 473 sets `F = V_2` with `E' = V_2 E^0`, while the line above gives `G = K V_1 V_2 E^0`, so `F` is `V_1`.

## Mapping to this repository

- [I] The [nullity-8 record](../../evidence/a5-kernel-bundles-nullity8/README.md) and row A5-394 of [the A_5 ledger](../../evidence/a5-exceptional-fibers/ledger.tsv) replace each orbit `H/S`, with `H = G_2(C) x SO(2,C) x C^*`, by a compact core `K/K'`. The record cites this paper because `S` has a unipotent radical of dimension 2 or 3 on E8-bar, `Iso`, `X_+` and `X_-`. Theorem A covers those stabilizers: it puts no condition on the radical of `G'`.
- [I] `H` is connected, and `S` is an algebraic subgroup, so it is closed with finitely many components. Theorem A therefore applies to the full stabilizer `S` on all five orbits, the disconnected one on `W8` included.
- [I] Theorem A takes `K'` as given: a maximal compact subgroup of the full `S`, inside `K`. It does not compute `K'` or its components. On `W8` the record's finite-component step supplies the component group `Z/2` of `K cap S` and the form of `K/K'` as a mapping torus, so the `W8` core still rests on that step.
- [I] Open input: the record compares the dimension of `K cap S` with that of the reductive quotient of `S`, which makes the identity component of `K cap S` maximal compact in the identity component of `S`. That `K cap S` meets every component of `S` is a further condition, on all five orbits, and the record prints no separate check of it.

## Relevance

- [I] Calibration-aware compilation on IBM hardware: none.
- [I] Cayley-Dickson structure: low. The paper supplies the homotopy type of the orbits that carry kernel bundles of the 32-dimensional algebra; it treats no Cayley-Dickson algebra.
- [I] Factoring resource estimates: none.

## Boundaries

[I] The whole article was read, and its proof was not checked independently. The proof cites results of the first paper and of three other papers of the same author on self-adjoint groups, maximal subgroups and homogeneous spaces of finite invariant measure; of these, only the pages listed in the note on the first paper were opened.
