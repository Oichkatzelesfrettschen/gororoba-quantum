# Review of the femtometer gap relabel and its rerun receipts

The change relabels the gap-ledger entry 'The femtometer comparisons' of
`docs/notes/topics/casimir-wormhole-zpe-reconciliation.md` from "clarified" to "resolved", and appends to the eight
steps of the plan `casimir-like-wormholes` receipts from a rerun of their acceptance checks at the relabel commit
c65fdf288. `workspace/review_tier.py` reads T2 (structured data) on heads a3e76884c and 37785ad84, and T3 on the
final head, which this record carries past 300 changed lines. `codex` (gpt-6.2-sol, medium, read-only sandbox,
connected apps and plugins off) reads head a3e76884c at medium and head beadf3ee9 at high. The adversarial seat,
`agy` on Gemini Neon, answers HTTP 429 (individual quota reached) and does not run. On the owner's ruling the seat
passes to substitute readers, one run each, all on head 37785ad84 under one brief:

| Reader | Outcome |
|---|---|
| `agy` claude-sonnet-5-5-high, sandboxed | report; a concurrent branch deletion in the shared checkout rewrites config tracking entries (exit 5) and leaves the work tree unchanged |
| `grok` 1.0.89, grok-4.7 high, on a sparse review copy | report |
| `opencode` opencode-go/glm-5.4 | not run: the monthly allowance reads 90 percent against a ceiling of 79 |
| `opencode` ollama-cloud/glm-5.4 | not run: no provider route to the model |
| `opencode` muse-ember-1.1-free | report |
| `opencode` deepseek-v4.1-flash-free | report; it reads the Muse report and repeats its findings, so the two count as one line of evidence |
| `opencode` subq-savant-1.4-free | report; it reads the Sonnet report and leans on it for claims 2 and 3 |
| `opencode` iceman-contributor-free (trains on requests; brief without private-repository text) | report; its harness denies the branch worktree, so it reads main and the run evidence and verifies neither the diff nor the receipts |
| `opencode` hy4-flash-free | report; it reads earlier reports |
| `vibe` zai-glm-5-3 | not run: the model requires a higher plan |
| `vibe` zai-glm-5-3-flash-vibe-free | no report in three runs: headless approval refuses every read in the first; a zero price cap stops the second after one call; the 80-turn cap ends the third, under smart approval, before its report |

codex, Sonnet and grok read the branch directly and confirm the one-word note diff, the receipt revision and its
ancestry, every evidence digest, and the rerun numbers against the run logs. Muse, DeepSeek, SubQ and hy4 reach the
branch through main, the run evidence and earlier reports, and confirm the numbers they can trace; iceman confirms
the run logs alone. No finding disputes the label, a digest or a rerun number.

## Findings and dispositions

1. The Lean command in the body puts a bare `PATH=<venv>` before the redirection, and names the lanes together
   (codex 1). **Fixed** at 37785ad84: the body sets `RUFF_VENV` and prepends its `bin`, and names the quantum
   checkout and the gororoba-math worktree separately.
2. The radial receipt's mutant shift lacks its metric (codex 2). **Fixed** at 37785ad84 and refined in item 6.
3. The threshold replay reads byte-equal while its check compares decoded text (codex 3). **Fixed** at
   37785ad84: the receipt and the body state that the record is ASCII with no carriage return, so the text match is
   byte equality. A scan at 37785ad84 counts 0 carriage returns and 0 non-ASCII bytes.
4. The plan-tracker, runner-image and Markdown-link checks at the final head have no retained log; the codex check
   reads a3e76884c (Muse 1, DeepSeek 1, SubQ 2). **Fixed**: the three checks run at the final head and their log
   stays with the run evidence; the pull-request body names that commit.
5. The radial receipt drops "both commands exit 0" and the explicit bit-for-bit match of the kernel digest (Sonnet 2,
   SubQ 1 and 3, hy4 2, grok claim 5), which item 13 of the
   [acceptance-rerun review](../cataldo-plan-acceptance-rerun/record.md) requires, and cites only the 2026-12-11
   prediction (Sonnet 2). **Fixed**: the receipt states that the map-scale check and the fingerprint exit 0, that the
   mutant values and the kernel digest match the 2026-12-11 run bit for bit, and names this rerun's prediction of
   2026-12-12T17:27:08Z. The kernel-digest sentence lands in 701146d33, after every external reader; the Advisor alone
   reads it, against `provenance.txt`, the prediction and the #1249 receipt.
6. The receipt attaches the shift to the metric "of _converged", which compares two grids at one map scale (Sonnet 1,
   SubQ 5, hy4 5). **Fixed** in bb503595e: the receipt names the expression, says the check applies it across map scales,
   and adds the shift relative to s^2, 1.6e-5.
7. The body says every documentary clause survives, uses two past-tense verbs, writes a negative determiner, and
   states a review the record does not yet file (Sonnet 4 and 5, SubQ 4 and 7, grok, hy4 1 and 3). **Fixed** in the body: present tense,
   the restored clauses named, "warning-free", and the review sentence points at this record.
8. The body says both catalog steps require one of the four labels; catalog-extensions requires one disposition per
   gap without listing them (grok). **Fixed** in the body.
9. The body names the two mutant values without their quantity or parity (iceman 3). **Fixed**: the growing mode's
   s^2 at map scale 4.0, even and odd.
10. The mutant probe, the prediction and the logs live outside the tree (Sonnet 3). **Boundary**: the run evidence
    stays in the ignored review directory, as in the acceptance-rerun review; the receipts state what it holds.
11. The Lean block omits the host's job-lease wrapper (Sonnet 5, SubQ 6, hy4 4). **Boundary**: the lease schedules the run and
    changes no command the gate executes.
12. iceman could read neither the worktree nor the item outputs (iceman 1 and 2). **Boundary** of its harness; the
    readers with access settle those claims.
13. The record leaves the Advisor stage undocumented while the index names it (codex high 1). **Fixed** by the
    Advisor section, which names the commit the Advisor reads and its verdict on each item.
14. The reader summary claims that every reader confirms the diff and ancestry, while iceman verifies neither and four
    readers reach the branch through retained material (codex high 2). **Fixed**: the summary separates the direct
    readers from the indirect ones.
15. The body states the tier and the checks without the commit they read (codex high 3). **Fixed**: the body names
    T2 at 37785ad84 and T3 at the final head, and the commit of each check.
16. The record and the body use past-tense verbs (codex high 4). **Fixed** in both.

## Owner decision and Advisor

T3 offers further readers through the question tool; the owner chooses no further reader. The Advisor reads
701146d33 last, with every reader finding and its disposition, and confirms items 1 to 12 and 14 to 16 as
dispositioned. It finds item 13 untrue until this section exists, the codex high head unnamed, the kernel-digest
sentence of item 5 without an external reader, and the index row without codex high. Each is **fixed** in the commit
that adds this section. No finding disputes the label, a digest or a rerun number.

## Conjectures

Sonnet and grok both observe that whole-file digests make a one-word label edit stale eight receipts whose producers
never read the label. grok ran the cheapest test: none of the six producers opens the note, and
`scripts/cataldo_engineering_budget.py`, which reads the note's growth table, belongs to a step whose newest receipt
cites no note digest. A heading-scoped digest in the plan-tracker reference grammar would have left six of the eight
receipts fresh. The plan tracker is outside this change; the proposal stays open.

SubQ observes that the tracker checks freshness, ancestry and digests but not the text a new receipt carries forward,
so a rerun can drop a clause an earlier review required, as item 5 shows, while every gate stays green. Falsifier: a
gate already compares successive receipt texts of a step. Cheapest test: search `scripts/plan_tracker.py` for a
receipt-text comparison, then diff the predecessor and the new radial receipt and expect the known deletions alone.
