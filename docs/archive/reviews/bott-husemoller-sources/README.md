# Review record: registration of Bott 1959 and Husemoller 1994 (gororoba-quantum PR 1411)

Tier T3 from `workspace/review_tier.py`, by the two lines added to `ci/us_spelling_allow.txt`; before that commit the
change read as T2 and the pair read it at that tier. The T3 readers read the whole change on one [brief](brief.md).
The owner chose a panel of a Sonnet seat and grok as the last local read for T3 pull requests; both read c8a8665d2 on
one packet, and their fixes landed before this record was filed. Raw reports stay in ignored files.

| Reader | Model, effort | Commit read | Outcome |
|---|---|---|---|
| agy | gemini-helium-medium | 7da1f8e8d | accept, 1 wording remark; tree unchanged |
| opencode | opencode/nemotron-3.5-lightning-free | 7da1f8e8d | accept, no finding |
| agy | gemini-helium-medium | 7488107cd | accept, 2 remarks |
| opencode | opencode/nemotron-3.5-lightning-free | 7488107cd | accept, no finding |
| agy | gemini-4-neon-high | d7d6fdd84 | revise, 2 findings; the launcher exited 5 on a branch-tracking change another worktree made |
| opencode | opencode-go/deepseek-v4.1-flash#high | d7d6fdd84 | accept, no finding |
| counsel (Claude subagent, Sonnet) | sonnet | c8a8665d2 | rulings on 8 findings, 3 new points |
| counsel (grok) | launcher default (`workspace/grok-review.sh`) | c8a8665d2 | rulings on 8 findings, 3 new points |

The counsel packet has sha256 7aadb5012b83b59d49ac61517a946f97b35dc845bcf89865b2e9473538c08eb6. A counsel is a
different reviewer from the Advisor, and the Sonnet seat is a weaker model than the acting session.

## Findings and dispositions

| # | Reader | Finding | Disposition |
|---|---|---|---|
| 1 | agy | The Bott note labeled sequences (1.3) and (1.4) by group family, though they end at `Sp(2n)` and `SO(8n)` | Fixed in 7488107cd; both counsels: confirmed |
| 2 | agy | Statements that Husemoller is unregistered remain only in archived records | The Sonnet counsel falsified "only": row A5-383 still read "registers none" (finding 9); archived records keep their text |
| 3 | agy | Row A5-396 names cancellation, so its citation stands; its real equality is geometric | No change; both counsels: confirmed |
| 4 | acting session | The spelling gate counted the title "Fibre Bundles" and the note slug as nine British variants | Fixed in d7d6fdd84 by two `text` lines; agy and the Sonnet counsel read the checker and confirmed the lines pass only the exact title and slug |
| 5 | acting session | `sh ci/pr_checks.sh contracts` failed two or three tests locally on the 10 s per-test budget under host load, with no assertion failure | Boundary: the hosted run decides; both counsels: confirmed, the load cause a hypothesis |
| 6 | agy (T3) | The Husemoller note and the methods table counted row A5-396 among the rows where cancellation gives triviality; there the inequality fails (`11 > 2 * 4`) | Fixed in c8a8665d2; both counsels: confirmed |
| 7 | agy (T3) | The basis clause of A5-385 ended "and none of the others" with all three standard references registered | Fixed in c8a8665d2, for A5-381 as well; both counsels: confirmed |
| 8 | opencode (T3) | No finding | Both counsels: falsified, since findings 6 and 7 stood in the commit that reader read |
| 9 | Sonnet counsel | Row A5-383 said the registry "registers none", and A5-394 disagreed with A5-396 about one directory | Fixed in 692e02419 |
| 10 | Sonnet counsel | The note said the rows take the stable isomorphism from a vanishing K-class; row A5-381 has a nonzero complex class and takes it from the splitting `E_R + R^12 = R^28` | Fixed in 692e02419 in the note and the methods table |
| 11 | both counsels | The basis clauses say the record cites each source by edition and page; its Husemoller entry gave no page | Fixed in 692e02419: the record cites Chapter 9, Theorem 1.5, p. 112 |
| 12 | grok | The Bott note gives `|nu| = 2n + 2` for sequence (1.2); the page reads `2n + 1` | Refuted: a 400 dpi render of printed p. 314 shows `2n+2` on the arrow of (1.2); `2n+1` is the label of the second arrow of (1.3) |
| 13 | grok | The record's Bott bullet read as if the paper stated the stable range of `U(6)` | Fixed in the commit that files this record: the bullet separates the paper's statement from the standard stable range |

The Sonnet counsel also compared both notes with the held files: every quoted statement, its page, the inequality
conversions, the three numeric instances, and the digest, size and page count of each registry entry agree.

## Hosted round

Not yet run when this record was filed; its result is in the pull request's review thread.
