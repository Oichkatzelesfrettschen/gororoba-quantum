# Review of the femtometer gap relabel and its rerun receipts

The change relabels the gap-ledger entry 'The femtometer comparisons' of
`docs/notes/topics/casimir-wormhole-zpe-reconciliation.md` from "clarified" to "resolved", and appends to the eight
steps of the plan `casimir-like-wormholes` receipts from a rerun of their acceptance checks at the relabel commit
c65fdf288. `workspace/review_tier.py` reads T2 (structured data) on heads a3e76884c and 37785ad84, and T3 on the
final head, which this record carries past 300 changed lines. `codex` (gpt-6.2-sol, medium, read-only sandbox,
connected apps and plugins off) read head a3e76884c. The adversarial seat, `agy` on Gemini Neon, returned HTTP 429
(individual quota reached) and did not run. On the owner's ruling the seat passed to substitute readers, one run each,
all on head 37785ad84 under one brief:

| Reader | Outcome |
|---|---|
| `agy` claude-sonnet-5-5-high, sandboxed | report; a concurrent branch deletion in the shared checkout rewrote config tracking entries (exit 5), the work tree unchanged |
| `grok` 1.0.89, grok-4.7 high, on a sparse review copy | report |
| `opencode` opencode-go/glm-5.4 | not run: the monthly allowance read 90 percent against a ceiling of 79 |
| `opencode` ollama-cloud/glm-5.4 | not run: no provider route to the model |
| `opencode` muse-ember-1.1-free | report |
| `opencode` deepseek-v4.1-flash-free | report; it read the Muse report and repeats its findings, so the two count as one line of evidence |
| `opencode` subq-savant-1.4-free | report; it read the Sonnet report and leans on it for claims 2 and 3 |
| `opencode` iceman-contributor-free (trains on requests; brief without private-repository text) | report; its harness denied the branch worktree, so it read main and the run evidence |
| `opencode` hy4-flash-free | report; it read earlier reports |
| `vibe` zai-glm-5-3 | not run: the model requires a higher plan |
| `vibe` zai-glm-5-3-flash-vibe-free | no report in three runs: headless approval refused every read; a zero price cap stopped the first call; the 80-turn cap ended a smart-approve run before its report |

Every reader confirmed the one-word note diff, the receipt revision and its ancestry, the evidence digests that it
could read, and the rerun numbers against the run logs. No finding disputes the label or a digest.

## Findings and dispositions

1. The Lean command in the body put a bare `PATH=<venv>` before the redirection, and the lanes were not named apart
   (codex 1). **Fixed** at 37785ad84: the body sets `RUFF_VENV` and prepends its `bin`, and names the quantum
   checkout and the gororoba-math worktree separately.
2. The radial receipt's mutant shift lacked its metric (codex 2). **Fixed** at 37785ad84 and refined in item 6.
3. The threshold replay was called byte-equal while its check compares decoded text (codex 3). **Fixed** at
   37785ad84: the receipt and the body state that the record is ASCII with no carriage return, so the text match is
   byte equality. A scan at 37785ad84 counts 0 carriage returns and 0 non-ASCII bytes.
4. The plan-tracker check at the final head had no retained log; the codex check ran at a3e76884c (Muse 1, DeepSeek
   1). **Fixed**: the check at 37785ad84 exits 0 with 150 records, the Markdown link check exits 0, and the log stays
   with the run evidence; the check at bb503595e exits 0 with 150 records.
5. The radial receipt dropped "both commands exit 0" (Sonnet 2, SubQ 1, hy4 2, grok claim 5), which item 13 of the
   [acceptance-rerun review](../cataldo-plan-acceptance-rerun/record.md) requires, and cited only the 2026-12-11
   prediction (Sonnet 2). **Fixed** in bb503595e: the receipt states that the map-scale check and the fingerprint exit
   0 and names this rerun's prediction of 2026-12-12T17:27:08Z.
6. The receipt attached the shift to the metric "of _converged", which compares two grids at one map scale (Sonnet 1,
   hy4 5). **Fixed** in bb503595e: the receipt names the expression, says the check applies it across map scales,
   and adds the shift relative to s^2, 1.6e-5.
7. The body said every documentary clause survives, used two past-tense verbs, wrote a negative determiner, and stated
   a review the record had not yet filed (Sonnet 4 and 5, grok, hy4 1 and 3). **Fixed** in the body: present tense,
   the restored clauses named, "warning-free", and the review sentence points at this record.
8. The body said both catalog steps require one of the four labels; catalog-extensions requires one disposition per
   gap without listing them (grok). **Fixed** in the body.
9. The body named the two mutant values without their quantity or parity (iceman 3). **Fixed**: the growing mode's
   s^2 at map scale 4.0, even and odd.
10. The mutant probe, the prediction and the logs live outside the tree (Sonnet 3). **Boundary**: the run evidence
    stays in the ignored review directory, as in the acceptance-rerun review; the receipts state what it holds.
11. The Lean block omits the host's job-lease wrapper (Sonnet 5, hy4 4). **Boundary**: the lease schedules the run and
    changes no command the gate executes.
12. iceman could read neither the worktree nor the item outputs (iceman 1 and 2). **Boundary** of its harness; the
    readers with access settle those claims.

## Conjecture

Sonnet and grok both observe that whole-file digests make a one-word label edit stale eight receipts whose producers
never read the label. grok ran the cheapest test: none of the six producers opens the note, and
`scripts/cataldo_engineering_budget.py`, which reads the note's growth table, belongs to a step whose newest receipt
cites no note digest. A heading-scoped digest in the plan-tracker reference grammar would have left six of the eight
receipts fresh. The plan tracker is outside this change; the proposal stays open.
