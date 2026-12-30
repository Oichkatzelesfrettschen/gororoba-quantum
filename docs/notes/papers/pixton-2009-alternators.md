# Pixton 2009: Alternators in the Cayley-Dickson algebras (Forum Mathematicum 21)

## Source copy and license

The [source PDF](https://doi.org/10.1515/FORUM.2009.042) remains external to the published library. It is the publisher's
PDF, page 1 of which prints "(c) de Gruyter 2009", with a library download stamp, and the Crossref record names no license,
so the registry records the file as external-only under `NOASSERTION`. The reading copy is the ignored
`docs/local_source_cache/pixton-2009-alternators.pdf`, and the owner's private documents repository holds the source file.
Attribution to Aaron Pixton applies to every statement marked [P] below.

Tag convention: [P] marks a statement of the paper; [I] marks repository interpretation. Printed page numbers are 853 to 869.

## Citation and provenance

- Author: Aaron Pixton. Title: "Alternators in the Cayley-Dickson algebras". Forum Mathematicum 21(5) (2009), 853-869.
  Received November 13, 2007; revised February 14, 2008 (p. 869).
- DOI [10.1515/FORUM.2009.042](https://doi.org/10.1515/FORUM.2009.042).
- Retained PDF: 17 pages, 228195 bytes, SHA-256 `46aac1f12eb17d653f2079911e6bb66f675d697d842ed332ac61dcb2dbf7a725`.
- Reading scope: all 17 pages in the text layer, which drops "not equal" signs and fraction bars; the readings below restore
  them from the proofs.

## Statements

- [P] The doubling is (a, b)(c, d) = (ac - d* b, da + b c*) (p. 855), the convention of `cd_core`. Alt(a) = {b : a(ab) = (aa)b}
  is the eigenspace of L_(a*) L_a for the eigenvalue |a|^2, and Ann(a) the one for 0 (Lemma 2.3).
- [P] Lemma 2.7: for a = b + alpha with alpha in C_n = span(1, i_n) and b orthogonal to it, Alt(a) = Alt(b). Proposition 2.8:
  every eigenspace has dimension a multiple of 4. Proposition 2.9: dim Alt(a) is neither 0 nor 2^n - 4.
- [P] Theorem 3.2 gives the characteristic polynomial of L_(a*) L_a for a = {b, c} = (b + c, i(c - b))/2, b and c orthogonal to
  C_(n-1), from those of b and c. Theorem 3.5 reads the change of each multiplicity off it.
- [P] Lemma 4.3 (proof): for every n >= 5 the least alternator dimension in A_n is 4, attained on a Zariski-open dense set.
- [P] Theorem 4.6: for every n >= 5 the dimensions 4, 8, ..., 2^n - 16, 2^n - 8 and 2^n all occur.
- [P] Theorem 6.1 (n >= 4): an eigenspace of L_(a*) L_a for an eigenvalue other than |a|^2 has dimension at most 2^n - 4n + 8.
- [P] Theorem 6.3: for n >= 7 the alternator dimensions are exactly 4, 8, ..., 2^n - 16, 2^n - 8 and 2^n. This settles
  Question 9.2 of Biss, Christensen, Dugger and Isaksen ([0905.2987](../0905.2987.md)) for n >= 7. The author expects the
  statement for all n >= 5 and calls n = 5 and n = 6 a finite check (p. 854).
- [P] Conjecture 7.1: for n >= 4 and an eigenvalue other than 0 and |a|^2, the dimension is at most 2^n - 8n + 20.

## Reading for this repository

- [I] Question 9.2 leaves one value open in each of A_5 and A_6, dimension 20 and dimension 52, since Theorem 4.6 realizes the
  others there and Proposition 2.9 excludes 28 and 60. gororoba-math `rocq/open/theories/AlternatorTraceExclusion.v` (sha256
  `d028ee5a489c497cda2e66123c252e1ce7c204815964b8c25641dee1b8812b9c` at commit `d95367e935ff5a78f8187e736e3373f760b741eb`) checks
  the integer core of that exclusion, alternator rank 4, from the trace; it says nothing on rank 12, the open value.
- [I] The [null-operand record](../../evidence/cd-null-operand-kernels/README.md) reads Lemma 4.3 as the generic kernel of an
  idempotent.
