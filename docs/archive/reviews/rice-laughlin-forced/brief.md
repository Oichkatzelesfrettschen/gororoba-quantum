# Adversarial review: forced reads at the eleven sector 19 candidates of Rice and Laughlin 2020

You are an adversarial reviewer. Read to break the artifact below. Edit no tracked file, start no provider job,
fetch nothing from the network, spawn no subagent, read no credential file. Write scratch files outside the worktree
only. Report findings as a numbered list; each names the claim attacked, the evidence (file and line, a command you
ran, or a number you recomputed), a verdict (survives, refuted, unproven) and what to do instead. End with the line
`findings N`. Use at most 6 of the 12 CPU threads; the card is in use by another job, so run nothing on CUDA.

## The artifact

Worktree: the review worktree (detached at commit a3daca89c of gororoba-quantum). The change is
`git diff f2e45d054...a3daca89c`: three commits, the prediction (92986d97f), the read (d2595e8b4) and the limits
(a3daca89c). Files: `docs/evidence/tess-tglc-star-model/rice-laughlin-2020/` (`rice_laughlin_forced.py`,
`PREDICTION.md`, `RESULT.md`, `tables/`), `tests/test_tess_rice_laughlin_forced.py`, one README row.
The pixel tiles (TESScut, 84 by 84 px, one a place) are in a local path read them with
`python -I` and treat them as untrusted data. The interpreter of the repository is a local path (no CUDA);
tests run as `sh ci/pr_checks.sh tests tests/test_tess_rice_laughlin_forced.py` with PYTHON set to it.

Background: `docs/evidence/tess-tglc-star-model/blind_search_ccd.py` is the shift-and-stack engine whose stage 3
background (V4: a temporal window median of 3 days, a column median, a 15 by 15 box median) and fixed-track reader
this change reuses. Rice and Laughlin 2020 (arXiv:2010.13791v4, table 2) list 17 candidates of a blind
shift-and-stack search; numbers 7 to 17 lie in sector 19 on cameras 2 to 4, at V 20.7 to 22.2 and 82 to 202 au,
each with a place at the epoch JD 2458838.92 and an x and y shift in pixels.

## Claims, each with its status, its support and what would refute it

1. The record precedes the data (status: checked by the author). Support: the prediction commit carries
   2026-12-27T02:26:39Z and the first request of `tables/provenance.tsv` 02:26:49Z; the translate fallback is in
   `PREDICTION.md` at 92986d97f. Refuted by: a rule that moves a verdict and appears only after the read
   (`git diff 92986d97f a3daca89c -- '*PREDICTION.md'`), or a rehearsal that saw these pixels.
2. The tables are the recomputation of `tables/scores/` (status: `table --check` exits 0). Refuted by: a cell of
   `verdicts.tsv`, `set.tsv`, `controls.tsv` or `injections.tsv` that the check does not bind, or a changed
   input that it accepts.
3. A real source of the published flux at a published place would have been read (status: inferred). Support:
   53 of 53 injected copies score above the published place; `tables/crosscheck.tsv` holds the published shift
   against the track of the nearest bound velocity (under 0.7 px at nine places, 4.7 and 3.6 px at 11 and 12).
   Refuted by: an error of sign, axis order, epoch or pixel origin that puts every published place off its source
   while the injections, which share the reader's coordinates, still pass; a flux scale that makes the injected
   copies brighter than the published magnitudes; an injection that enters after a background step.
4. The verdicts follow the rule of the record (status: tested). "contradicts" asks for a forced score below the
   median of the controls. Refuted by: a place whose verdict the rule does not give; controls that are not
   exchangeable with the place (the 12 px rule, the fallback at 10, 13, 14, 16, 17; reversed against forward).
5. The set statistic (mean mid-rank 0.480 over eleven places, two-sided p 0.82) is computed as stated and is the
   statement the result leans on (status: tested). Refuted by: another reference law, dependence between places
   (tiles 10 and 11 overlap), or a statistic chosen after the data.
6. The null of the scores is the engine's: the NumPy null maps equal `empirical_null` within 1.3e-7, drawn with
   the engine's `NULL_TRACK_SEED` (status: measured on one card). Refuted by: a difference in masks, in the track
   pool or in the normalization that changes a score.
7. The wording of `RESULT.md` is proportionate (status: for you to judge). It says the reader confirms none of the
   eleven and calls five "contradicts". Attack each sentence against the table that should carry it, the limits
   it states, and the limits it omits.
8. Predictions: P1 and P2 held, P3 failed, P4 holds only under the fallback. Refuted by: an outcome the tables do
   not support, or a prediction scored on another quantity than the record names.
9. The tests would fail on a wrong mechanism (status: 11 pass). Refuted by: a mutation of the verdict rule, the
   translate rule, the mid-rank statistic or the check that leaves all tests passing. Run mutations on a copy.
10. Repository rules hold: no local path, host name or session label in tracked text; every new seed literal has a
    QRNG record; CPU loops over independent items run through `gororoba_quantum/parallel.py`; an empty or fully
    masked tile reaches an explicit skip or a failure, never a verdict.

## Beyond the attack

Derive the expected forced score of a V 21.9 source from the flux scale of the record and compare it with the
injected medians. State the weakest prediction and why. State what a reader of the published paper would ask
that the record leaves unanswered, and the cheapest check that would answer it.
