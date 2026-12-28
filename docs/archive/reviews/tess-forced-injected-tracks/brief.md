# Adversarial review: forced scores of injected sources on their own tracks

You are a reviewer. Read to break the change. Edit no tracked file, start no provider job, fetch nothing from the
network, spawn no subagent, read no credential file. Write scratch files outside the worktree only. Use at most 6
CPU threads and nothing on CUDA. Report a numbered list of findings; each names the claim attacked, the evidence
(file and line, a command you ran, or a number you recomputed), a verdict (survives, refuted, unproven) and what to
do instead. End with one line, `VERDICT: proceed` or `VERDICT: fix first`.

## The artifact

The working directory is a worktree of gororoba-quantum at commit db3b19685. The change is
`git diff origin/main...db3b19685`: under docs/evidence/tess-tglc-star-model/background-box-size/ (BB below) the
script forced_track_scores.py, record 24 of PREDICTION.md, the section "The injections on their own tracks" of
RESULT.md and the tables forced-track*.tsv of tables/, tables-ccd4/ and tables-cam3-ccd2/; and
tests/test_tess_forced_track_scores.py. Run tests as
`python3 -m pytest -p no:cacheprovider -q tests/test_tess_forced_track_scores.py` and with `-m audit`.

Background: docs/evidence/tess-tglc-star-model/blind_search_ccd.py is a shift-and-stack search for slow Solar
System bodies in TESS full-frame images. `prepare_core` builds, for one 256 px core, the per-bin images u (Huber
score), f (matched-filter flux times weight) and w (weight) and the list of trial tracks; in mode grid7 it first
injects four faint sources a core, each at a raw pixel at the mid time and a distance of 33 to 80 au with zero
velocity (lines 1476 to 1560). The search prints, for each local peak, snr = (robust - null_mean) / null_scale,
with robust = sum u / sqrt(kappa sum w) and the null maps of `empirical_null`. A study in BB compares background
box sizes (15, 9 and 7 px) by the "net gain": by core, the mean over injections of ln(score_a / score_b) less
ln(R_a / R_b), R the largest reversed-pass peak of the core. Until this change the score was a listed peak near
the injected place.

## Claims, each with its status, its support and what would refute it

1. The driver reads the score the search would give at the injected pixel on the injected track (status: measured
   by control K1: 294 printed peaks of retained core files reproduced to 0.0001, forced-track-controls.tsv).
   Refuted by: a difference between `injected_shifts` / `frame_of` and what `prepare_core` injects (pixel
   origin, sign or axis order of the shifts, rounding, the reference time); a way K1 passes while the injected
   read is wrong (K1 uses trial tracks of the search, the injected read uses a track the driver builds itself);
   `track_sums` differing from `GpuStack.stack` (lines 495 to 527 of the engine) at an edge.
2. The statistic of record 24 is fixed before the read and selects on neither size (status: stated in the
   record; the floor of 3.0 acts on the mean of the two forced scores). Refuted by: a way the floor, the
   positivity condition or the null term biases the gain toward one size; a difference between the statistic
   in the record and in `gains`.
3. Record 24 precedes its read (status: the record's commit 64f6ae846 at 15:31:36Z; the run began at 15:32Z from
   a worktree at that commit; a debugging run on two cores printed time, coverage and two control differences).
   Refuted by: `git log -p` showing the statistic, a band or the code path of the read changed after the run.
4. The outcomes are scored as the record's words require (status: RESULT.md table). Recompute each cell from
   forced-track-gain.tsv, forced-track-summary.tsv and forced-tracks.tsv. Part (d) is scored "fails on its second
   half: one cell"; (b) holds with t of 1.68, 2.22 and 1.98.
5. "The gain of the smaller box is a property of the score at a source, with no peak list in it" (status:
   inference from +0.039, +0.033, +0.027 against +0.042, +0.036, +0.030). Refuted by: a mechanism that makes a
   forced read at a known track favor a small box without any gain for a blind search (the null term still
   comes from reversed peak lists; the forced snr uses the null maps of each size; the injected flux is the
   same at each size); the three CCDs not being independent draws.
6. "A listed peak overstates the score at the source by a quarter of a unit" and the reading of the injection at
   (173, 473) (status: measured). Refuted by numbers that differ, or by another cause than the maximum over
   tracks (for example a half-pixel offset between the injected place and the read).
7. The displaced reads are a fair null (status: mean +0.01 to +0.13, spread 0.99 to 1.09; positive in all nine
   sets, "recorded and not explained"). Attack: is a positive mean a sign that the injected source leaks into
   a pixel 64 px away (wings, background box), or that the null maps are biased? Is K2's band too loose?
8. The tests would fail on a wrong mechanism. Run mutations on a copy outside the worktree: the axis order in
   `track_sums`, the segments, `score`, `displaced`, the floor and the null term in `gains`, the duplicate
   check of `table`.
9. Repository rules: no local path, host name, session label or work-ledger id in tracked text; lines within 120
   columns; no new random seed; emoji-free American English.

10. The fourth read of docs/evidence/tess-tglc-star-model/orbit-split-contrast/ (PREDICTION.md and RESULT.md,
    "Fourth read"; segment_split.py; tables/segment-split.tsv; tests/test_tess_segment_split.py): the six segment
    fluxes of a forced read have one distribution at a source and at an empty place (KS 0.052 to 0.093), their
    variance is 2.6 to 6.6 times the stated one, the published agreement rule would drop 19 to 56 percent of
    injected sources, and the last third of the first orbit carries the excess. The record's commit is 1f14c0318;
    the read followed it. F1, F2 by its letter, F3 and F4 are scored as failed. Refuted by: an error in `split`
    or in the segments of `track_sums`; a reading of the record's words that scores an outcome otherwise; a
    cause of the excess inside the read (the null scale used as error scale, the cut into thirds). The forced
    table was rewritten with exponents after its flux columns were found rounded to zero: check that no snr
    column changed (`forced_track_scores.py gain TABLES --check` in each table folder).

## Beyond the attack

Derive the expected difference between a peak score and a forced score for a source of snr 6 (the maximum of a
correlated field over tracks and pixels near the source). Name the weakest prediction of the record. State what
is missing.
