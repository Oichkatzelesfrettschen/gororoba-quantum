# Review record: registration of Hodgkin's equivariant Künneth theorem (gororoba-quantum PR 1407)

Tier T2 from `workspace/review_tier.py`: a structured-data file and index files a script may read. The pair read on
one [brief](brief.md); agy read eb8cd18c5 and the opencode reader read 0c7e337a6, after the fix of finding 1. The
owner chose a Sonnet counsel seat as the last local read; it read 17ebe2dc9 with the held source file beside the tree,
and its fixes landed in the commit that files this record. Raw reports stay in ignored files.

| Reader | Model, effort | Commit read | Outcome |
|---|---|---|---|
| agy | gemini-4-neon-low | eb8cd18c5 | accept, 1 finding; tree unchanged |
| opencode | opencode/deepseek-v4.1-flash-free#high | 0c7e337a6 | revise, 2 findings; the two Savant rows answered "Model unavailable" |
| counsel (Claude subagent, Sonnet) | sonnet | 17ebe2dc9 | rulings on 3 findings, 4 new points |

The counsel packet has sha256 3fad404cd5f5f013abc84a826a4328190e6ee4d52e1739cb5b97dc63469043a2. A counsel is a
different reviewer from the Advisor, and the Sonnet seat is a weaker model than the acting session.

## Findings and dispositions

| # | Reader | Finding | Disposition |
|---|---|---|---|
| 1 | agy | The basis clause of rows A5-381, A5-385, A5-394 and A5-396 still read "docs/SOURCES.json registers none" | Fixed in 0c7e337a6; counsel: confirmed |
| 2 | opencode | The rows changed in basis and `updated`, against claim 5 of the brief | Boundary: the change is the fix of finding 1, and the pull-request body states it; counsel: confirmed |
| 3 | opencode | The note credited all four rows with the Koszul and Tor computation and with Corollary 2; row A5-381 alone names the computation | Fixed in 17ebe2dc9; counsel: confirmed, with the same wording left in the methods table (finding 4) |
| 4 | counsel | The nullity-8 record takes `K^*(G_2)` from a second paper, Hodgkin 1967, which the registration does not cover; the clauses of A5-394 and A5-396, the note and the methods table read as if one paper covered both | Fixed: the two clauses, the note and the methods row name the 1975 paper for the Stiefel step and the 1967 paper as unregistered |
| 5 | counsel | The lists of unregistered premises left out stable-range cancellation (Husemoller), and A5-396 lacked "none of the others" | Fixed in the note, the methods row and the clause |
| 6 | counsel | One reading-scope sentence claimed a check against images of pages that were not opened as images | Fixed: those pages are stated as read in the transcription only |
| 7 | counsel | The note lacked the reading-copy sentence and the attribution sentence of its neighbors | Fixed |

The counsel also compared the note with the held file: the statements of Theorems 1 and 2, Corollaries 1 and 2 and
Theorem 8.1, their pages, the imprint-page facts, and the digest, size and page count of the registry entry agree.

## Hosted round

Not yet run when this record was filed; its result is in the pull request's review thread.
