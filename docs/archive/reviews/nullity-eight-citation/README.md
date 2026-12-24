# Review record: citation of the Lean proof of statement 12 (pull request 1424)

Brief: [brief.md](brief.md). Tier T2 from the review-tier script: a ledger row and two named documents, 17 changed lines. The agy seat was
vacant (weekly quota at 0 %), as were the Zen free rows (free limit); DeepSeek filled the seat on the plan allowance, and grok is not run (wrong
arguments in its call). Raw reports stay in ignored files.

| Reader | Model, effort | Commit read | Outcome |
|---|---|---|---|
| opencode | opencode-go/iceman-contributor-free | 778ba521e | 1 finding; claims confirmed |
| opencode | opencode-go/beam-contributor#high | 778ba521e | no finding; claims confirmed |
| opencode, for agy | opencode-go/deepseek-v4.1-flash#high | db6eaed06 | 2 findings; claims 1 to 3 confirmed |

## Findings and dispositions

| # | Reader | Finding | Disposition |
|---|---|---|---|
| 1 | Iceman 1 | the third Lean value is the eigenspace of x -> conj(p) (p x), and the text names ker(R_p^2 + 1) | Fixed in db6eaed06: the text names both operators and the conjugation between them |
| 2 | DeepSeek 1 | the record of the earlier review (`a5-kernel-dimension-eight`) says that row A5-786 names no proof checker | Boundary: an archived review states the row it read |
| 3 | DeepSeek 2 | row A5-786 names one theorem for three values and the divisibility | Fixed with this record: the row names the four theorems |

## Checks

The digest at gororoba-math 4070f5249 was read by all three readers. `ledger.py --check`, `research_state.py --check` and the link check pass. No reader built the Lean file; the full Lean gate of gororoba-math passed on the same bytes.
