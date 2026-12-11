# Review of the acceptance-rerun receipts of the plan casimir-like-wormholes

The change appends receipts to eight steps of the plan `casimir-like-wormholes` from a rerun of their acceptance
checks at 5f73eec9a, and marks item 9 of the [A_5 relation bullet review](../cataldo-a5-nullity-relation/README.md)
fixed. Its tier, read by `workspace/review_tier.py`, is T2: structured data, 252 changed lines in two files. The
standing pair read one brief on head 15648b637: `codex` (gpt-6.2-sol, medium, read-only sandbox, connected apps and
plugins off) and `agy` (`gemini-4-neon-medium`, sandboxed), both limited to reading; both left the tree unchanged.
Both confirmed the receipt digests, the revision ancestry, every quoted number against the run logs, the 326-leaf
shooting match, the Lean digests and theorems at gororoba-math 53ebc0759, and the runner-image route.

## Findings and dispositions

Eight findings, four from each reader, map onto six items. The fixes are commits 4ff5ff4cb and 47105ca0f, after a
merge of main (90a89c59a) whose plan edits the receipts were appended over again.

1. The Bronnikov mutant's growing mode is matched across the two grids at map scale 2.0 alone, while the step's
   acceptance asks each verdict to converge across two map scales (codex 1; `_bronnikov_item` of
   `scripts/cataldo_wormhole_stability.py`). **Fixed** by a measurement: a one-off check in the same runner image,
   its prediction written first, finds the mode converged across the two grids at map scale 4.0, s^2 = 0.6853076 for
   even and odd parity against 0.6852963 at 2.0; the receipt states both. The script's own check stays at one scale.
2. The receipts left the documentary clauses of their acceptance implicit (codex 2, agy 2). **Fixed**: each receipt
   names what it read by inspection, the four prediction-before-result orders in git included (each an ancestor
   check). The inspection surfaced one entry of the note's gap ledger, the femtometer comparisons, labeled
   "clarified", outside the four dispositions the step names; the receipt states it, and the note keeps its bytes.
3. The run's numeric identity was unrecorded (codex 3, agy 3). **Fixed**: the receipts name the image tag and the
   sha256 of the `scripts/numerics_fingerprint.py` output taken in that image (glibc 2.43, AVX-512 dispatch).
4. The pytest duration used the pytest clock while the others are driver wall times, and "the audit marker selected"
   misread `-m "audit or not audit"` (codex 4, agy 3). **Fixed**: both clocks are labeled and the marker expression is
   described as running marked and unmarked tests.
5. The pull-request body said the steps cite seven test files; they cite four (agy 1). **Fixed** in the body.
6. The body's evidence section named only ignored paths, and the record and body narrated chronology (agy 4,
   codex 4). **Fixed**: the body names the two tracked files, and item 9 states the receipts' content.

Both readers offered the same hypothesis on the arithmetic: the exact 326-leaf match in the image, against 33
differing leaves in an earlier run outside it, points at the native arithmetic path. It stays a hypothesis; the
earlier run also used another producer revision, so the two observations do not separate the causes.
