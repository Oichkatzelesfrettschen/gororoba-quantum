# Review reconciliation: label order and zero-product graph of the archive note

The brief is [brief.md](brief.md). The opencode readers had it with the findings of the first reader and their disposition, the first six rows
below. Readers, in order:
- gemini-4-neon-high read commit df87cf526 (verdict: fix first);
- opencode-go/beam-contributor and opencode-go/iceman-contributor-free read commit e3dffaaf7 (verdicts: proceed; fix first).

| Finding | Source | Disposition |
|---|---|---|
| The sign conditions of the script accept a rule in which both demands lose their minus, and a negated sign table | gemini 1 | Fixed: `zero_types` adds the products of the units, and a test names two known zero products and flips one sign. |
| Powers of two lack a base case, and [cd-box-kite-strut-counts](../../../evidence/cd-box-kite-strut-counts/README.md) already proves the recursion by strut | gemini 2, 4 | Fixed: the separate statement is gone. The text cites that record and derives the shares and the limit 5/8 from it. |
| The test holds a multiset of empty cells and not the struts | gemini 2 | Fixed: the test lists every strut of dimension 16, 32 and 64. |
| Two sign identities fail for a vertex and its exchange, and the symmetry of the relation is not stated | gemini 3 | Fixed: both cells are excluded first, with their reason, and the script checks that they hold no zero product. |
| Letters collide with other sections of the note | gemini 5 | Fixed with the removed statement; h is defined in the first sentence. |
| "Cell by cell" covers the exchange and not the triangle counts | gemini 6 | Fixed: the text says that the function multiplies the elements of every cell. The triangle count rests on the proof. |
| The proof passes from signs of dimension 2h to signs of dimension h without the doubling rule | iceman 1 | Fixed: the three lifted signs are stated with the doubling, and the script checks them in every cell. |
| The survey note states that the edge total is unproved | iceman 2 | No change: the survey records its own state, and this note names it and gives the proof. |
| A quarter of the triangles holds when exchanged vertices count as vertices | iceman 3 | No change: the text defines the vertices as ordered pairs. |
| Label order, digests, limit 5/8 and controls | gemini 6 to 8, iceman 4 to 6, beam 1 to 7 | No findings. |

## Validation

- `python3 -m pytest -q tests/scripts/test_chatgpt_archive_lattice_checks.py`: 3 passed.
- ruff 0.17.4 check and format, mypy 2.4.1, `ci/check_us_spelling.py origin/main`, `scripts/check_markdown_links.py`: exit 0.

## Advisor round

The Advisor read commit c24557c2b, rechecked the derivation of statement 1 by hand and found it consistent. No other reader has read the commits
after e3dffaaf7.

| Finding | Disposition |
|---|---|
| The number of recalled verdicts comes from a matcher that takes ordinary words for check names | Fixed: a plain word counts only as a whole entry. The number moves from 116 to 117, and the published results read at a source from 48 to 50. |
| The agreement of 78 percent is measured against adjudicated verdicts, the 69 percent against raw ones | Fixed: the raw figure for the 742 claims is 72 percent. |
| The record leaves out which brief the later readers had | Fixed above. |
| 137 claims have one reader, so the counts of the note can still change | Fixed: their second read is in, and the note holds the final counts. One claim that the reader skipped is recomputed instead. |
