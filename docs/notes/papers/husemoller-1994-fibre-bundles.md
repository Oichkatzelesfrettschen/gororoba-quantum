# Husemoller 1994: Fibre Bundles, Third Edition (Graduate Texts in Mathematics 20)

## Source copy and license

The [source PDF](https://doi.org/10.1007/978-1-4757-2261-1) remains external to the published library. It is a scan of the Springer third edition, acquired from a third-party mirror as a DjVu file and converted to PDF; the digest names the converted file. PDF page 4, the imprint page, carries the line (c) 1994 Springer-Verlag New York, Inc. and the statement that all rights are reserved; the PDF holds no redistribution grant, so the registry records it as external-only under `NOASSERTION` with the imprint page as the rights locator. The reading copy is the ignored `docs/local_source_cache/husemoller-1994-fibre-bundles.pdf`, and the owner's private documents repository holds the source file. Attribution to Dale Husemoller applies to every statement marked [P] below.

Tag convention: [P] marks a statement of the book; [I] marks repository interpretation. No machine check ran for this note.
In Chapter 9 the printed page number is the PDF page index minus 20: PDF page 132 is printed p. 112.

## Citation and provenance

- Author: Dale Husemoller. Title: "Fibre Bundles", third edition, Graduate Texts in Mathematics 20, Springer-Verlag New York, 1994, ISBN 0-387-94087-1 (imprint page). The imprint page adds that McGraw-Hill published the first edition in 1966.
- DOI [10.1007/978-1-4757-2261-1](https://doi.org/10.1007/978-1-4757-2261-1). The Crossref record (title, author, series, publisher, 1994) is a registered retrieval receipt; it lists only the Springer text-mining terms. The DOI is not printed in the PDF.
- Retained PDF: 377 pages, 30866878 bytes, SHA-256 `1098fb22f96d4834d72d3a99e194dd03ff8b953e5b4d5a1d1aa01f5d06497996`.
- Reading scope: PDF pages 4, 131 and 132 (the imprint page and printed pp. 111 and 112) opened as images. The rest was not read, the proofs' references to Chapters 2 and 3 and Sections 2 and 3 of Chapter 9 included.
- Status: published book.

## Trivial summands and cancellation (Chapter 9, Section 1, pp. 111 and 112)

- [P] Setting (p. 111): `F` is `R`, `C` or `H`, `c = dim_R F`, and throughout the section `X` denotes an `n`-dimensional CW-complex. Two vector bundles `xi` and `eta` are called s-equivalent when `xi + theta^n` and `eta + theta^m` are isomorphic for some `n` and `m`, with `theta^m` the trivial bundle of dimension `m`.
- [P] Proposition 1.1 (p. 111): a `k`-dimensional vector bundle `xi` with `n <= ck - 1` is isomorphic to `eta + theta^1` for some vector bundle `eta`.
- [P] Theorem 1.2 (p. 112): with `m = <((n + 1)/c) - 1>`, where `<x>` is the smallest integer at least `x`, each `k`-dimensional vector bundle is isomorphic to `eta + theta^(k-m)` for some `m`-dimensional `eta`.
- [P] Proposition 1.4 (p. 112): two monomorphisms `u, v: theta^1 -> xi^k` with `n <= ck - 2` have isomorphic cokernels over `X`.
- [P] Theorem 1.5 (p. 112): with `m = <((n + 2)/c) - 1>`, two `k`-dimensional vector bundles `xi_1`, `xi_2` such that `m <= k` and `xi_1 + theta^l` and `xi_2 + theta^l` are isomorphic for some `l` are isomorphic. The proof on that page restates the condition as `n <= c(k + 1) - 2`.

## Mapping to this repository

- [I] The [a5-kernel-bundles record](../../evidence/a5-kernel-bundles/README.md) uses this lemma: on a CW complex of dimension `d`, a stably trivial complex bundle of rank `k` is trivial when `d <= 2k`, and a real one of rank `r` when `d < r`. Theorem 1.5 with `xi_2` trivial gives both: `c = 2` turns `n <= c(k + 1) - 2` into `n <= 2k`, and `c = 1` turns it into `n <= k - 1`.
- [I] Instances in [the A_5 ledger](../../evidence/a5-exceptional-fibers/ledger.tsv): row A5-381 uses real rank 16 over dimension 11 (`11 <= 15`); row A5-385 uses complex rank 6 over dimension 11 (`11 <= 12`) and over dimension 7 (`7 <= 12`). Each inequality holds.
- [I] Row A5-396 uses the theorem's range as a limit: for the rank-4 complex bundle `2 xi` over the eleven-dimensional Stiefel factor, `11 > 2 * 4`, so Theorem 1.5 gives no conclusion, and the [nullity-8 record](../../evidence/a5-kernel-bundles-nullity8/README.md) claims no triviality there. Its real equalities `R^4 + xi_R = R^8` come from an explicit complement, not from cancellation.
- [I] The theorem takes an isomorphism after adding the same trivial bundle `theta^l` to both sides. Row A5-381 supplies it explicitly, from the octonion splitting `E_R + R^12 = R^28`; its complex class is nonzero. Row A5-385 supplies it from a vanishing class in reduced complex K-theory; that step uses the identification of reduced K-theory with stable classes, which sits in Section 3 of the chapter and was not read.
- [I] The theorem's hypothesis is that `X` is a CW-complex of dimension `n`. The rows apply it to spaces with a stated CW dimension (the Stiefel manifold `V_2(R^7)` of dimension 11 and a seven-dimensional CW model); that those spaces carry such structures is a premise of the rows, not of the book.

## Relevance

- [I] Calibration-aware compilation on IBM hardware: none.
- [I] Cayley-Dickson structure: low. The book supplies the cancellation step that turns a stable trivialization of a kernel bundle of the 32-dimensional algebra into an actual one; it treats no Cayley-Dickson algebra on the pages read.
- [I] Factoring resource estimates: none.

## Boundaries

[I] Only the pages listed under the reading scope were opened. The note asserts nothing about the results the proofs cite (Theorem 2(7.1), 3(4.6), 3(8.2), 3(9.6)) or about the rest of the book.
