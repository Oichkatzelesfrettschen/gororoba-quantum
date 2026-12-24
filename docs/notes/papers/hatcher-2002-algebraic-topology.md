# Hatcher 2002: Algebraic Topology (mapping torus and product formula)

## Source copy and license

The [source PDF](https://pi.math.cornell.edu/~hatcher/AT/AT.pdf) remains external to the published library. It is the author's web copy of the whole book, held as a private reading copy. The cover (PDF page 1) prints "Copyright (c) 2001 by Allen Hatcher", the sentence "Paper or electronic copies for noncommercial use may be made freely without explicit permission from the author." and "All other rights reserved."; the lines are drawn into the cover image and are absent from the text layer. They grant no redistribution in a public repository, so the registry records the file as external-only under `NOASSERTION` with the cover as the rights locator. The reading copy is the ignored `docs/local_source_cache/hatcher-2002-algebraic-topology.pdf`, and the owner's private documents repository holds the source file. The author's separate file of Chapter 0 has [its own note](../hatcher-algebraic-topology.md) with the author's copyright page, which names Cambridge University Press. Attribution to Allen Hatcher applies to every statement marked [P] below.

Tag convention: [P] marks a statement of the book; [I] marks repository interpretation. No machine check ran for this note.
The printed page number is the PDF page index minus 9: PDF page 160 is printed p. 151. Page numbers are those of this copy, whose PDF metadata gives the creation date October 26, 2022.

## Citation and provenance

- Author: Allen Hatcher. Title: "Algebraic Topology", Cambridge University Press, 2002. The cover prints the title and the author; the publisher and the year come from the title of a book review in the registered Crossref search, which lists 556 pages and the ISBNs 0-521-79540-0 and 0-521-79160-X.
- No DOI of the book is registered: the Crossref bibliographic search returned the review, a chapter of another book and one further review, and no record of the book.
- Retained PDF: 560 pages, 8121741 bytes, SHA-256 `bebb3032bf9021b956da3bd070eb6c67dc662cf849be9cdf6679f677560e5618`.
- Reading scope: PDF pages 1, 160, 161, 167 and 225 (the cover and printed pp. 151, 152, 158 and 216) opened as images. The rest was not read, the proof of Theorem 3.15 after p. 216 included.
- Status: published book, read in the author's web copy.

## The exact sequence of a mapping torus (Section 2.2)

- [P] Example 2.48 (p. 151): for maps `f, g: X -> Y`, let `Z` be the quotient of `X x I` and `Y` by `(x,0) ~ f(x)` and `(x,1) ~ g(x)`. There is a long exact sequence `... -> H_n(X) -> H_n(Y) -> H_n(Z) -> H_(n-1)(X) -> ...` whose first map is `f_* - g_*` and whose second is induced by the inclusion of `Y`. When `f` is the identity, `Z` is the mapping torus of `g`.
- [P] Derivation (p. 151): the sequence comes from the map of pairs `(X x I, X x dI) -> (Z, Y)`, which are good pairs with homeomorphic quotients. The example states no condition on `X` and `Y` beyond the maps.
- [P] Example (p. 152): for a reflection of `S^1` the maps are `1 - g_* = 2` on `H_1` and `0` on `H_0`, and the Klein bottle has `H_2 = 0` and `H_1 = Z_2 + Z`.
- [P] Exercise 30 (p. 158) restates the sequence for the mapping torus `T_f` of `f: X -> X` with first map `1 - f_*`.
- [I] Example and exercise are stated in homology. The pages read give no cohomology form.

## The product formula (Section 3.2)

- [P] Theorem 3.15 (p. 216): for CW complexes `X` and `Y` with `H^k(Y; R)` a finitely generated free `R`-module for all `k`, the cross product `H^*(X; R) (x)_R H^*(Y; R) -> H^*(X x Y; R)` is an isomorphism of rings. The text adds that Section 4.1 shows the CW hypothesis to be unnecessary and that the freeness hypothesis cannot always be dropped.

## Mapping to this repository

- [I] Row A5-383 of [the A_5 ledger](../../evidence/a5-exceptional-fibers/ledger.tsv), through the [a5-kernel-bundles record](../../evidence/a5-kernel-bundles/README.md), computes the cohomology of the mapping torus `M_-` of the antipodal map of `S^6`. Example 2.48 with `X = Y = S^6`, `f` the identity and `g` of degree -1 gives `H_0 = H_1 = Z`, `H_6 = Z/2` and zero otherwise.
- [I] The row uses cohomology. The derivation of p. 151 runs the same way for the cohomology of the pair `(Z, Y)` with arrows reversed: `... -> H^n(Z) -> H^n(Y) -> H^n(X) -> H^(n+1)(Z) -> ...` with middle map `f^* - g^*`. On `H^6(S^6)` it is `1 - (-1) = 2`, so `H^7(M_-) = Z/2`, and `H^0 = H^1 = Z`. The book does not state this form on the pages read.
- [I] The degree -1 of the antipodal map of `S^6` is a standard fact that stands on no page read here.
- [I] Theorem 3.15 with `Y = S^1`, whose integral cohomology is `Z` in degrees 0 and 1, gives `H^*(S^1 x M_-) = H^*(S^1) (x) H^*(M_-)`: `Z`, `Z^2`, `Z`, `Z/2`, `Z/2` in degrees 0, 1, 2, 7, 8. The torsion of `H^7(M_-)` causes no failure, because the freeness hypothesis falls on the circle factor alone.
- [I] Both statements apply to the compact models `M_-` and `S^1 x M_-`, which carry finite CW structures. That the unit sections have these homotopy types is the record's own argument.

## Relevance

- [I] Calibration-aware compilation on IBM hardware: none.
- [I] Cayley-Dickson structure: low. The book supplies two computing tools for the topology of the strata of the 32-dimensional algebra; it treats no Cayley-Dickson algebra on the pages read.
- [I] Factoring resource estimates: none.

## Boundaries

[I] Only the pages listed under the reading scope were opened. The K-theory form of the sequence is a separate statement; the note on [Hatcher's vector-bundle text](hatcher-2017-vector-bundles-k-theory.md) covers it.
