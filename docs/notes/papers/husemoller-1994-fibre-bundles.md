# Husemoller 1994: Fibre Bundles, Third Edition (Graduate Texts in Mathematics 20)

## Source copy and license

The [source PDF](https://doi.org/10.1007/978-1-4757-2261-1) remains external to the published library. It is a scan of the Springer third edition, acquired from a third-party mirror as a DjVu file and converted to PDF; the digest names the converted file. PDF page 4, the imprint page, carries the line (c) 1994 Springer-Verlag New York, Inc. and the statement that all rights are reserved; the PDF holds no redistribution grant, so the registry records it as external-only under `NOASSERTION` with the imprint page as the rights locator. The reading copy is the ignored `docs/local_source_cache/husemoller-1994-fibre-bundles.pdf`, and the owner's private documents repository holds the source file. Attribution to Dale Husemoller applies to every statement marked [P] below.

Tag convention: [P] marks a statement of the book; [I] marks repository interpretation. No machine check ran for this note.
On the pages read, the printed page number is the PDF page index minus 20: PDF page 52 is printed p. 32, PDF page 114 is p. 94 and PDF page 132 is p. 112.

## Citation and provenance

- Author: Dale Husemoller. Title: "Fibre Bundles", third edition, Graduate Texts in Mathematics 20, Springer-Verlag New York, 1994, ISBN 0-387-94087-1 (imprint page). The imprint page adds that McGraw-Hill published the first edition in 1966.
- DOI [10.1007/978-1-4757-2261-1](https://doi.org/10.1007/978-1-4757-2261-1). The Crossref record (title, author, series, publisher, 1994) is a registered retrieval receipt; it lists only the Springer text-mining terms. The DOI is not printed in the PDF.
- Retained PDF: 377 pages, 30866878 bytes, SHA-256 `1098fb22f96d4834d72d3a99e194dd03ff8b953e5b4d5a1d1aa01f5d06497996`.
- Reading scope: PDF pages 4, 52, 53, 113 to 115, 131, 132 and 136 to 138 opened as images: the imprint page; printed pp. 32 and 33 (Chapter 3, end of Section 5); pp. 93 to 95 (Chapter 8, end of Section 3, and Section 4); pp. 111 and 112 (Chapter 9, Section 1); pp. 116 to 118 (Chapter 9, Section 3 from Definition 3.4 to its end). The rest was not read, the results of Chapters 1 to 4 that the proofs cite and Section 2 of Chapter 9 included.
- Status: published book.

## Trivial summands and cancellation (Chapter 9, Section 1, pp. 111 and 112)

- [P] Setting (p. 111): `F` is `R`, `C` or `H`, `c = dim_R F`, and throughout the section `X` denotes an `n`-dimensional CW-complex. Two vector bundles `xi` and `eta` are called s-equivalent when `xi + theta^n` and `eta + theta^m` are isomorphic for some `n` and `m`, with `theta^m` the trivial bundle of dimension `m`.
- [P] Proposition 1.1 (p. 111): a `k`-dimensional vector bundle `xi` with `n <= ck - 1` is isomorphic to `eta + theta^1` for some vector bundle `eta`.
- [P] Theorem 1.2 (p. 112): with `m = <((n + 1)/c) - 1>`, where `<x>` is the smallest integer at least `x`, each `k`-dimensional vector bundle is isomorphic to `eta + theta^(k-m)` for some `m`-dimensional `eta`.
- [P] Proposition 1.4 (p. 112): two monomorphisms `u, v: theta^1 -> xi^k` with `n <= ck - 2` have isomorphic cokernels over `X`.
- [P] Theorem 1.5 (p. 112): with `m = <((n + 2)/c) - 1>`, two `k`-dimensional vector bundles `xi_1`, `xi_2` such that `m <= k` and `xi_1 + theta^l` and `xi_2 + theta^l` are isomorphic for some `l` are isomorphic. The proof on that page restates the condition as `n <= c(k + 1) - 2`.

## Reduced K-theory and stable equivalence (Chapter 9, Section 3, pp. 116 to 118)

- [P] Definitions 3.4 and 3.5 (pp. 116 and 117): `K_F(X)` is the ring completion of the semiring `Vect_F(X)` of isomorphism classes of vector bundles (the group completion for `F = H`), and reduced `K_F(X)` is the kernel of the rank `K_F(X) -> Z`.
- [P] Definition 3.6 (p. 117): `xi` and `eta` over a space `X` are s-equivalent when `xi + theta^n` and `eta + theta^q` are isomorphic for some `q` and `n`; a bundle s-equivalent to 0 is called s-trivial.
- [P] Remark 3.7 (p. 117): over an `n`-dimensional CW-complex, two `k`-dimensional bundles are isomorphic if and only if they are s-equivalent when `n <= c(k + 1) - 2`. The remark restates Theorem 1.5.
- [P] Theorem 3.8 (p. 117): let `X` have property (S): for each vector bundle `xi` over `X` there is a vector bundle `eta` over `X` with `xi + eta` isomorphic to some `theta^m`. Then `alpha(xi) = xi - rk(xi)` maps `Vect_F(X)` onto reduced `K_F(X)`, and `alpha(xi) = alpha(eta)` if and only if `xi` and `eta` are s-equivalent. The proof runs from p. 117 to p. 118 and was read to its end.
- [P] Property (S) (Chapter 3, p. 32): Definition 5.7 calls a bundle of finite type when a finite open covering trivializes it, the text after it says that every vector bundle over a finite-dimensional CW-complex is of finite type, and Proposition 5.8 makes finite type equivalent to the existence of a bundle `eta` with `xi + eta` trivial.

## Stable range of the unitary groups (Chapter 8, Section 4, pp. 94 and 95)

- [P] Theorem 4.1 (p. 94): the inclusions `U_F(n) -> U_F(n + q)` induce maps `pi_i(U_F(n)) -> pi_i(U_F(n + q))` that are isomorphisms for `i <= c(n + 1) - 3` and epimorphisms for `i <= c(n + 1) - 2`; the same holds for `SU_F` with `F = R` or `C`. The proof (pp. 94 and 95) uses the bundles `U_F(n + 1) -> S^((n+1)c-1)` and covers `q = +infinity`.
- [P] Remark 4.2 (p. 95): `pi_i(U_F(n)) -> pi_i(U_F)` is an isomorphism for `i <= n - 2` in the real case, `i <= 2n - 1` in the complex case and `i <= 4n + 1` in the quaternionic case.

## Mapping to this repository

- [I] The [a5-kernel-bundles record](../../evidence/a5-kernel-bundles/README.md) uses this lemma: on a CW complex of dimension `d`, a stably trivial complex bundle of rank `k` is trivial when `d <= 2k`, and a real one of rank `r` when `d < r`. Theorem 1.5 with `xi_2` trivial gives both: `c = 2` turns `n <= c(k + 1) - 2` into `n <= 2k`, and `c = 1` turns it into `n <= k - 1`.
- [I] Instances in [the A_5 ledger](../../evidence/a5-exceptional-fibers/ledger.tsv): row A5-381 uses real rank 16 over dimension 11 (`11 <= 15`); row A5-385 uses complex rank 6 over dimension 11 (`11 <= 12`) and over dimension 7 (`7 <= 12`). Each inequality holds.
- [I] Row A5-396 uses the theorem's range as a limit: for the rank-4 complex bundle `2 xi` over the eleven-dimensional Stiefel factor, `11 > 2 * 4`, so Theorem 1.5 gives no conclusion, and the [nullity-8 record](../../evidence/a5-kernel-bundles-nullity8/README.md) claims no triviality there. Its real equalities `R^4 + xi_R = R^8` come from an explicit complement, not from cancellation.
- [I] Theorem 1.5 takes an isomorphism after adding the same trivial bundle `theta^l` to both sides. Row A5-381 supplies it explicitly, from the octonion splitting `E_R + R^12 = R^28`; its complex class is nonzero. Row A5-385 supplies it from a vanishing class in reduced complex K-theory: Theorem 3.8 turns `alpha(xi) = 0` into an s-equivalence with a trivial bundle, and for two bundles of equal rank that is an isomorphism after adding one trivial bundle. Row A5-396 uses the same step to call `2 xi` on `W8` stably trivial.
- [I] Property (S) holds for the finite CW models of the rows by the statements on p. 32, so Theorem 3.8 applies to them.
- [I] Row A5-385 also uses `pi_6(U(6)) = pi_6(U)`. Remark 4.2 gives it, because `6 <= 2 * 6 - 1 = 11`; the value `pi_6(U) = 0` is in [Bott 1959](bott-1959-stable-homotopy-classical-groups.md).
- [I] Theorem 1.5's hypothesis is that `X` is a CW-complex of dimension `n`. The rows apply it to spaces with a stated CW dimension (the Stiefel manifold `V_2(R^7)` of dimension 11 and a seven-dimensional CW model); that those spaces carry such structures is a premise of the rows, not of the book.

## Relevance

- [I] Calibration-aware compilation on IBM hardware: none.
- [I] Cayley-Dickson structure: low. The book supplies the cancellation step that turns a stable trivialization of a kernel bundle of the 32-dimensional algebra into an actual one; it treats no Cayley-Dickson algebra on the pages read.
- [I] Factoring resource estimates: none.

## Boundaries

[I] Only the pages listed under the reading scope were opened. The note asserts nothing about the results the proofs cite (among them Theorem 2(7.1), 3(4.6), 3(8.2), 3(9.6), and the homotopy sequence 1(5.3)) or about the rest of the book.
