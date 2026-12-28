# Later review: the forced reads after the first reader's findings, and the spread of a frame in time

You are a reviewer. Read to break the change. Edit no tracked file, start no provider job, fetch nothing from the
network, spawn no subagent, read no credential file. Write scratch files outside the worktree only. Use at most 6
CPU threads and nothing on CUDA. Report a numbered list of findings; each names the claim attacked, the evidence
(file and line, a command you ran, or a number you recomputed), a verdict (survives, refuted, unproven) and what to
do instead. End with one line, `VERDICT: proceed` or `VERDICT: fix first`.

## The artifact

The working directory is a worktree of gororoba-quantum at commit 8e61fca89. The change under review is
`git diff db3b19685...8e61fca89` (the whole pull request is `git diff origin/main...8e61fca89`). STAR is
docs/evidence/tess-tglc-star-model, BB is STAR/background-box-size, OS is STAR/orbit-split-contrast. Run tests as
`python3 -m pytest -p no:cacheprovider -q tests/test_tess_forced_track_scores.py tests/test_tess_segment_split.py
tests/test_tess_frame_spread.py`, and the tests that read retained tables with `-m audit` from the tests directory.

Background: STAR/blind_search_ccd.py is a shift-and-stack search for slow Solar System bodies in TESS full-frame
images of sector 19. For a 256 px core it builds per-bin images f (matched-filter flux times weight), w (weight,
one pixel variance for the sector) and u = psi(z / s_t) sqrt(w), with z = f / sqrt(w), s_t the 1.4826 MAD of z over
the frame of bin t and psi the Huber function at 1.345. A track's score is robust = sum u / sqrt(kappa sum w) and
snr = (robust - null_mean) / null_scale, the null from 24 random tracks a pixel. A reversed pass (bins backwards) is
the null of the search; R is its largest peak. BB compares background box sizes of 15, 9 and 7 px by the net gain:
by core, the mean over injected sources of ln(score_a / score_b) less ln(R_a / R_b). The sector has 194 bins, two
orbits, six segments (the thirds of each orbit); segment 3 is the last third of the first orbit.

## What earlier readers found and what became of it

A first reader attacked commit db3b19685 and seven more read it for derivation, analyzers and what is missing.
Resolved in this head: tests of `injected_shifts` and `frame_of`; tests that kill ten surviving mutants; the
result no longer says the null term has no peak list in it nor that the listed-peak excess cancels from the gain;
the size rule on forced reads is stated (9 by 9 on two CCDs); the displaced reads are all 96 px away; the fourth
read's statistic X' is stated as one on raw flux and none on the score; recovery at the operating threshold is
given beside the gain. Left as boundaries: one registered record line of 123 columns keeps its bytes; the
completeness of the search by flux and distance at a fixed false-alarm rate, a search with inverse-variance weights
by bin, and a registered stamp veto are work outside this change.

## Claims, each with its status, its support and what would refute it

1. The net gain is the sum of four terms and the tables carry them (status: measured;
   BB/forced_track_scores.py `terms`, tables forced-track-terms.tsv of BB/tables, BB/tables-ccd4 and
   BB/tables-cam3-ccd2, and the test `test_the_terms_of_the_snr_recombine_to_the_net_gain`). The section "The
   injections on their own tracks" of BB/RESULT.md reads them as: the smaller box lowers the flux over its error by
   8 to 12 percent and the null scale by 10 to 11 percent, so the snr rises 7 to 8 percent, and the reversed
   maxima rise 4 to 5 percent. Refuted by: a term whose sign or pairing differs between `terms` and `gains`; a
   mean over a different set of rows than the gain's; a reading in RESULT.md that the table does not carry.
2. The excess of a listed peak over the forced read differs between sizes (status: measured;
   forced-track-excess.tsv: +0.0041, +0.0054, +0.0033 in ln, t 2.7, 4.1, 5.6 over cores) and RESULT.md gives its
   size as d / (2 mu) for a maximum over d dimensions. Refuted by: an error in `excess`; a selection that makes
   the excess differ with no difference in the maximization (which rows have a listed peak at each size).
3. RESULT.md decides no default size (status: text). It states that the registered rule on forced reads takes
   9 by 9 on two CCDs and that recovery at the CCD-wide R is 159 to 188 of the injections on camera 1 CCD 3 and
   67 to 67 on CCD 4. Refuted by: a sentence that still reads the gain as a detection gain, or a number in "What
   follows" that the retained recovery tables do not give.
4. The new tests would fail on a wrong mechanism (status: 38 tests pass, 3 audit tests pass). Refuted by: a
   mutant of forced_track_scores.py, segment_split.py or frame_spread.py that changes a published number and
   passes every test. Name the mutant and the line.
5. The spread of a frame in time (status: exploratory, five cores, no record precedes it; OS/frame_spread.py,
   OS/tables/frame-spread*.tsv, the section "The spread of a frame in time" of OS/RESULT.md). Claims: s_t ramps to
   5 to 25 medians over the last 9 to 13 bins of the first orbit; the clipped score keeps a spread of 0.845 to
   0.859 in every segment; for a source of constant flux in white noise of spread s_t the present score has signal
   sum(1 / s_t) over noise sqrt(N), so inverse-variance weights gain 1.4 to 3.7 percent, dropping the hot bins
   gains 0.3 to 1.9 percent and dropping the third segment loses 1 to 6 percent; the clipped score at a pixel is
   correlated between bins (0.21 to 0.40 at lag 1). Refuted by: `thirds` cutting the sector differently from
   `segment_split.py` or the engine; an error in `ratios` or in the derivation of signal and noise from u as
   defined above; a reason the lag correlation is an artifact of `measure` (the every-fourth-pixel sample, the
   normalization by a * a, bins without weight); a statement in the section that five cores cannot carry.
6. The sixth read's error method was amended before its pass (status: OS/PREDICTION.md; the amendment at
   18:11Z replaces a seeded bootstrap with a jackknife over cores; the pass that feeds the read began at 18:06Z and
   its first table of segment scores did not exist at 18:11Z). Refuted by: a rule or band of the fifth or sixth
   read that changed after a table of segment scores existed (`git log -p` of OS/PREDICTION.md against the
   commit times of OS/tables*/segment-*.tsv).

## Beyond the attack

A. Name the weakest sentence of "What follows" in BB/RESULT.md and of the section on the frame spread: the one a
   single further measurement is most likely to overturn, with that measurement.
B. The lag correlation of 0.2 to 0.4 is offered as a candidate cause of the null scale of 1.4. Derive what null
   scale a correlation profile of 0.25, 0.22, 0.16, 0.06 at lags 1, 2, 4, 8 predicts for a track that stays on one
   pixel for k bins, and say whether 1.4 is in reach.
C. What does the change still claim that no check guards?
