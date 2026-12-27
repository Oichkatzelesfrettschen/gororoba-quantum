# Later review, second pass: recovery at one false-alarm threshold, and the code of the fifth and sixth reads

You are a reviewer. Read to break the change. Edit no tracked file, start no provider job, fetch nothing from the
network, spawn no subagent, read no credential file. Write scratch files outside the worktree only. Use at most 6
CPU threads and nothing on CUDA. Report a numbered list of findings; each names the claim attacked, the evidence
(file and line, a command you ran, or a number you recomputed), a verdict (survives, refuted, unproven) and what to
do instead. End with one line, `VERDICT: proceed` or `VERDICT: fix first`.

## The artifact

The working directory is a worktree of gororoba-quantum at commit 89eebefb0. The change under review is
`git diff 8e61fca89...89eebefb0` plus two commands of an earlier commit that no reader has attacked. STAR is
docs/evidence/tess-tglc-star-model, BB is STAR/background-box-size, OS is STAR/orbit-split-contrast. Run tests as
`python3 -m pytest -p no:cacheprovider -q tests/test_tess_completeness.py tests/test_tess_segment_split.py
tests/test_tess_frame_spread.py tests/test_tess_forced_track_scores.py`, and with `-m audit` from the tests
directory for the tests that read retained tables.

Background: STAR/blind_search_ccd.py is a shift-and-stack search for slow Solar System bodies in TESS full-frame
images of sector 19. A track's score is robust = sum u / sqrt(kappa sum w) over 194 bins with u the Huber-clipped
matched-filter score of a bin divided by the spread s_t of its frame, and snr = (robust - null_mean) / null_scale.
A reversed pass (bins backwards) is the null; each of 64 cores of a CCD gives its largest reversed peak. BB
compares background box sizes of 15, 9 and 7 px on 256 injected sources a CCD (16 at each of four flux factors
0.55 to 0.85 and four distances 33 to 80 au, zero velocity) on three CCDs. The sector has six segments (the thirds
of its two orbits); segment 3 is the last third of the first orbit, where scattered light of the Earth raises the
spread of a frame to 5 to 24 medians.

## What earlier readers found and what became of it

docs/archive/reviews/tess-forced-injected-tracks/reconciliation.md holds the findings of nine readers and of the
last reviewer with their dispositions. Read it for context; its rows are settled unless you find the fix wrong.

## Claims, each with its status, its support and what would refute it

1. Record 25 precedes its read (status: BB/PREDICTION.md, commit 9f0a0198f at 19:13:28Z; BB/completeness.py first
   appears in commit 3bb21bd63). The record lists the counts in view when it was written. Refuted by: a count the
   record calls unseen that an earlier commit of the branch prints (the totals at T of camera 3 CCD 2, any count
   by distance, a forced count at T), or a rule of the record that the script reads differently.
2. The threshold T is record 19's (status: control C1 reproduces threshold-law.tsv, six of six rows;
   `median_threshold` in BB/completeness.py against `threshold_law` in BB/background_box_size.py). Refuted by:
   a difference in the law or in the rule of "found" (`bbs.above` with its rounding window; the forced read with
   none), or an error in the statement "one false peak above T on half the CCDs, 0.69 a CCD".
3. The outcomes of record 25 are scored as its words require (status: the outcome table of the section "Recovery
   by flux and distance at one false-alarm threshold" of BB/RESULT.md: C1, C2, (a), (c), (e), (f) hold, (b) fails
   on its third clause, (d) fails with the opposite sign). Refuted by: an outcome that the tables
   completeness*.tsv of BB/tables, BB/tables-ccd4, BB/tables-cam3-ccd2 score otherwise; (c) and (f) read more
   kindly than their letter.
4. The error of T (status: derived in the result from the asymptotic covariance of a Gumbel fit: variance of the
   location 1.109 b^2 / n, of the scale 0.608 b^2 / n, covariance 0.257 b^2 / n, so T = location + 4.525 b at
   n = 64 has a standard error of 0.50 b; a count moves 5.5 for each 0.1 of threshold). Refuted by: an error in
   those constants or in the propagation; a better error from the data (a bootstrap of the 64 maxima is yours to
   run); a reason the gains of 9 and 7 px over 15 px are smaller or larger in units of that error than the
   result states (2.4 and 1.9 on CCD 4, 1.5 and 1.2 on CCD 3, under 1 on camera 3 CCD 2; 2.7 and 2.4 for the sum
   of three CCDs taken as independent).
5. The reading "the CCDs differ far more than the boxes do; the difference is in the score before the null and
   not in the null" (status: measured: found shares at the faintest factor of 0.72, 0.27 and 0.06; median forced
   scores 9.2, 7.4, 6.0 at null scales 1.40, 1.38, 1.42). Refuted by: a unit of the injected flux that differs
   between CCDs (see `prepare_core` in STAR/blind_search_ccd.py: the injection is factor * unit / sum of
   `centre_kernel` of that CCD's point-spread grid), which would make the ladder of flux unequal across CCDs.
6. The reading "the nearest distance is found least, and the trial grid is not the cause" (status: measured, each
   CCD within 1.4 binomial errors, same sign on three; the forced reads show the same order). Refuted by: a cause
   in how the injection or the forced read treats a 33 au track (the injected pixel near a core edge: all
   column-85 injections are 33 au tracks; coverage; the first and last bins without weight).
7. The code of the fifth and sixth reads is right before their inputs exist (status: OS/segment_split.py commands
   `share` and `drop`, BB/forced_track_scores.py command `segments`, tests in tests/test_tess_segment_split.py
   and tests/test_tess_forced_track_scores.py; the records are the sections "Fifth read" and "Sixth read" of
   OS/PREDICTION.md). The inputs, tables segment-scores of three CCDs, come from card passes still running.
   Refuted by: a statistic the code computes differently from its record (the share q = u_3 / sum u_k; the
   retained snr without segment 3 with kappa from `kappa()`; D = median ln(r' / r) - ln(spread' / spread); the
   jackknife over cores); a sign or segment-order error for the reversed pass, where segment k is real-time
   segment 7 - k; a test that would pass on a wrong formula. Name the line.

## Beyond the attack

A. Which sentence of the record 25 section is most likely wrong, and what measurement decides it?
B. The result decides no default size. Given the six readings of the section "Which size", state what further
   evidence, if any, a careful reader needs before 9 by 9 replaces 15 by 15, and what would count against it.
