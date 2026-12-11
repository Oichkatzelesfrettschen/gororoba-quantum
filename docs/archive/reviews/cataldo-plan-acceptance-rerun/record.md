# Review of the acceptance-rerun receipts of the plan casimir-like-wormholes

The change appends receipts to eight steps of the plan `casimir-like-wormholes` from a rerun of their acceptance
checks at 5f73eec9a, and marks item 9 of the [A_5 relation bullet review](../cataldo-a5-nullity-relation/README.md)
fixed. `workspace/review_tier.py` reads T2 on head 15648b637 (structured data, 252 changed lines) and T3 on the
final head, which this record and the repairs carry past 300 changed lines. The standing pair read one brief at
medium on head 15648b637 and a second brief at high on head dad889162: `codex` (gpt-6.2-sol, read-only sandbox,
connected apps and plugins off) and `agy` (`gemini-4-neon-medium`, then `gemini-4-neon-high`, sandboxed), each
limited to reading; every run left the tree unchanged. The Advisor read the first repair between the two rounds.
In both rounds both readers confirmed the receipt digests, the revision ancestry, every quoted number against the run
logs, the 326-leaf shooting match, the Lean digests and theorems at gororoba-math 53ebc0759, and the runner-image
route.

## Findings and dispositions

Medium round: eight findings, four from each reader, on six items (1 to 6). Advisor: three items (7 to 9). High
round: eleven findings, six from codex and five from agy, on seven items (10 to 16). Every item is fixed; items 10
and 15 keep a stated boundary.

1. The Bronnikov mutant's growing mode is matched across the two grids at map scale 2.0 alone, while the step's
   acceptance asks each verdict to converge across two map scales (codex 1; `_bronnikov_item` of
   `scripts/cataldo_wormhole_stability.py`). **Fixed** by a measurement: a one-off check in the same runner image,
   its prediction written first, finds the mode converged across the two grids at map scale 4.0, s^2 = 0.6853076 in
   each parity against 0.6852963 at 2.0. The script's own check stays at one scale.
2. The receipts left the documentary clauses of their acceptance implicit (codex 2, agy 2). **Fixed**: each receipt
   names what it read by inspection, including the four prediction-before-result orders in git.
3. The run's numeric identity was unrecorded (codex 3, agy 3). **Fixed**: the receipts name the image tag and ID and
   the stable fields of the `scripts/numerics_fingerprint.py` output taken in that image.
4. The pytest duration used the pytest clock while the others are driver wall times, and "the audit marker selected"
   misread `-m "audit or not audit"` (codex 4, agy 3). **Fixed**: both clocks are labeled and the expression is
   described as running the marked and the unmarked tests. The "CachyOS under WSL2" label, absent from the logs, is
   removed from the body.
5. The pull-request body said the steps cite seven test files; they cite four (agy 1). **Fixed** in the body.
6. The body's evidence section named only ignored paths, its validation abbreviated the commands, and the record and
   body narrated chronology (agy 4, codex 4). **Fixed**: the body names the tracked files and lists the exact
   commands, and item 9 states the receipts' content.
7. The first repair said the radial-stability verdicts all converged, while the closure probe holds three unresolved
   rows (Advisor). **Fixed**: the receipt lists every verdict with its count.
8. The first repair's "by inspection" sentences claimed label sets that the README rows break, claimed note text that
   was not reread, and rested the prediction order on ancestry alone (Advisor). **Fixed**: the receipts list the rows
   and their exceptions, and each prediction commit is checked by `git show --stat` to touch `prediction.md` alone.
9. The first repair cited the digest of the whole fingerprint file, which holds per-kernel timings, and an
   observation time older than the check (Advisor). **Fixed**: stable fields, and the time of the logged repeat.
10. The exotic-source and correction-term receipts said the note's outcome text was not reread, while their
    acceptance asks for the outcome in the note and the record (codex 1). **Fixed**: the receipts quote the note's
    outcome sentences. The femtometer gap label "clarified" stays as a boundary (below).
11. The catalog-extensions receipt omitted the addendum-6 repair of the addendum-5 control R + 1e-20, which had formed
    its shift at 15 digits, where it rounds away; named only three of the note entries; and left "one disposition per
    gap" implicit (codex 2, agy 1). **Fixed**: the receipt names the repair, the four entries that carry addendum-5
    rows, the two gap additions and every gap label. "Rotating bodies" carries no computed row (tag [P]) and stays
    out of the list.
12. The exotic-source-bounds receipt said each prediction reads held or carries its deviation, while the P1
    critical-Casimir row notes a misnamed quantity and the README tests no high-frequency limit of P5 (codex 3).
    **Fixed**: the receipt names both rows and the bounds.json samples that carry the limit.
13. The mutant scale check and the fingerprint had no retained invocation record (codex 4, agy 3). **Fixed**: a logged
    repeat records the revision, a clean tracked tree, the image ID, both commands and both exit statuses, and
    reproduces the mutant values and the kernel digest bit for bit.
14. The model-independent receipt cited the open remainder and left the obstruction to a variational bound implicit
    (codex 5). **Fixed**: the receipt names the indefinite finite-part form and the null-cone position of the complex
    pair.
15. Item 9 read "Fixed" without its boundaries, and the stability receipt merged two distinct unresolved verdicts
    (codex 1, codex 6, agy 4). **Fixed**: item 9 names two boundaries, the unresolved closure-probe rows and the
    femtometer label, and the receipt gives stiff:4 and stiff:10 their own reasons.
16. The record quoted a line count of the wrong head, said the body named two tracked files, and the body used past
    tense and negative determiners (agy 2, agy 4, codex 6). **Fixed**: the record states the tier reading without a
    count, and the body is rewritten in the present tense.

## The arithmetic hypothesis

Both readers of the medium round offered the same hypothesis: the exact 326-leaf match in the image, against 33
differing leaves in an earlier run outside it, points at the native arithmetic path. At high, agy reads the producer
diff between the two runs' revisions (276b810c4 to 5f73eec9a) as numerically inert, and codex reads the two runs as
confounded. The diff splits `_search_item` into `_search_row`, which returns the same row and the spectra it read,
with the same operations, and leaves the shooting code untouched; on that reading the arithmetic environment is the
remaining difference. It stays a hypothesis until one retained shooting row is replayed at fixed revision with one
dispatch setting changed; that probe is not run here.

## Advisor

The Advisor read the reconciliation and the run evidence after the medium round: the rerun evidence holds, and its
findings on the first repair are items 7 to 9. Under T3 the Advisor reads this record last, after the high round.
