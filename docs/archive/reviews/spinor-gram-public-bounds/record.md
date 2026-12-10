# Review record: spinor-gram-public-bounds

The change corrects public text to the bounds the retained records carry. A post hoc review of the private results rows
that cite docs/evidence/spinor-moment-inequality/record.json and docs/evidence/cd-left-gram-spectrum/record.json found
the same wording in the spinor README, two research_state claims and the family-381 paper note.

- Tier: T2 by `workspace/review_tier.py` (three files, one of them structured data).
- Readers: `codex` (gpt-6.2-sol, medium) and `agy` (gemini-4-neon-medium) on one brief with four claims, then an
  `agy` (gemini-4-neon-low) confirmation pass on the revised commit.

| # | Reader | Finding | Verdict | Outcome |
|---|---|---|---|---|
| 1 | codex | The gram claim reads the top block as four-dimensional to rounding from means alone | survives in part | the claim states the mean spreads over 16 and 8 draws and the per-draw bound 5e-13 that nonnegativity gives; the per-draw gap stays unresolved, so the claim states mean gaps |
| 2 | codex | The density bound names no metric | survives | the README and the claim say "in maximum absolute entry" |
| 3 | agy | The commit body was one unwrapped line | survives | the branch was republished as one commit with a wrapped body, before any pull request |
| 4 | agy, round 2 | none | - | - |

Both readers confirmed the four claims of the brief: every added number bounds its recorded value from above, the 1e-9
tolerance is the producer's, the r = 4 equality spinor has four Schmidt coefficients of 0.5 across code space and D, and
the JSON changes only the two statements.

A last grep before the hosted round found the same per-draw reading in docs/evidence/cd-left-gram-spectrum/README.md
("exactly four-dimensional"); the README now matches the corrected claim.

## Advisor

The Advisor read the draft last. It confirmed the 5e-13 bound (16 x 2.99e-14 and 8 x 3.22e-14) and the Schmidt rank,
and asked for the README grep above, validation on the final head, inbound links for this record and the 1208 and 1209
records, and one hosted Codex round through `scripts/codex_review_request.sh`. Each is done.
