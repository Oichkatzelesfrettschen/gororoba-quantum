# Review of the acceptance-rerun receipts of the plan casimir-like-wormholes

The change appends receipts to eight steps of the plan `casimir-like-wormholes` from a rerun of their acceptance
checks at 5f73eec9a, and marks item 9 of the [A_5 relation bullet review](../cataldo-a5-nullity-relation/README.md)
fixed. Its tier, read by `workspace/review_tier.py`, is T2 on head 15648b637 (structured data, 252 changed lines)
and T3 on the final head (307 changed lines with this record). The standing pair read one brief at medium on head
15648b637: `codex` (gpt-6.2-sol, medium, read-only sandbox, connected apps and
plugins off) and `agy` (`gemini-4-neon-medium`, sandboxed), both limited to reading; both left the tree unchanged.
Both confirmed the receipt digests, the revision ancestry, every quoted number against the run logs, the 326-leaf
shooting match, the Lean digests and theorems at gororoba-math 53ebc0759, and the runner-image route.

## Findings and dispositions

Eight findings, four from each reader, map onto six items. The fixes are commits 4ff5ff4cb and 47105ca0f, after a
merge of main (90a89c59a) whose plan edits the receipts were appended over again; the Advisor's findings on the
repaired text (items 7 to 9) are fixed in 90f1a0cc1.

1. The Bronnikov mutant's growing mode is matched across the two grids at map scale 2.0 alone, while the step's
   acceptance asks each verdict to converge across two map scales (codex 1; `_bronnikov_item` of
   `scripts/cataldo_wormhole_stability.py`). **Fixed** by a measurement: a one-off check in the same runner image,
   its prediction written first, finds the mode converged across the two grids at map scale 4.0, s^2 = 0.6853076 for
   each parity against 0.6852963 at 2.0; the receipt states both. The script's own check stays at one scale.
2. The receipts left the documentary clauses of their acceptance implicit (codex 2, agy 2). **Fixed**: each receipt
   names what it read by inspection, the four prediction-before-result orders in git included (each an ancestor
   check). The inspection surfaced one entry of the note's gap ledger, the femtometer comparisons, labeled
   "clarified", outside the four dispositions the step names; the receipt states it, and the note keeps its bytes.
3. The run's numeric identity was unrecorded (codex 3, agy 3). **Fixed**: the receipts name the image tag and the
   stable fields of the `scripts/numerics_fingerprint.py` output taken in that image: glibc, the AVX-512 dispatch,
   the OpenBLAS cores and a digest of the default-configuration kernel digests (the file's own digest includes
   timings, so it is not cited).
4. The pytest duration used the pytest clock while the others are driver wall times, and "the audit marker selected"
   misread `-m "audit or not audit"` (codex 4, agy 3). **Fixed**: both clocks are labeled and the marker expression is
   described as running marked and unmarked tests.
5. The pull-request body said the steps cite seven test files; they cite four (agy 1). **Fixed** in the body.
6. The body's evidence section named only ignored paths, and the record and body narrated chronology (agy 4,
   codex 4). **Fixed**: the body names the two tracked files, and item 9 states the receipts' content.

7. The first repair said the radial-stability verdicts all converged, while the record's closure probe holds three
   unresolved rows (Advisor). **Fixed**: the receipt lists every verdict of the record with its count.
8. The first repair's "by inspection" sentences claimed label sets that the README rows break (a normalization
   error in the Standard-Model window, a fixed-c row that states it is no independent pre-registered test), claimed
   note text that was not reread, and rested ordering on ancestry alone (Advisor). **Fixed**: each receipt lists the
   rows and their exceptions, says the note text was not reread, and names each commit pair by its content
   (`git show --stat`: each prediction commit touches `prediction.md` alone).
9. The first repair cited the fingerprint file's digest and an observation time older than the check (Advisor).
   **Fixed**: stable fields, and `observed_at` at the time of the scale check.

Both readers offered the same hypothesis on the arithmetic: the exact 326-leaf match in the image, against 33
differing leaves in an earlier run outside it, points at the native arithmetic path. It stays a hypothesis; the
earlier run also used another producer revision, so the two observations do not separate the causes.

The Advisor read the reconciliation and the run evidence: the rerun evidence holds, and its findings on the repaired
text are items 7 to 9. Under T3 the pair reads the final head at high, and the Advisor reads last.
