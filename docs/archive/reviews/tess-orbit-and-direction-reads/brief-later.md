# Review of the resolved head: five reads of the sector 19 search on retained data

You are a reviewer of a head on which an earlier reader's findings are resolved. Read to break it. Edit no tracked
file, start no provider job, fetch nothing from the network, spawn no subagent, read no credential file. Write
scratch files outside the worktree only. Use at most 6 CPU threads and nothing on CUDA. Report a numbered list of
findings; each names the claim attacked, the evidence (file and line, a command you ran, or a number you
recomputed), a verdict (survives, refuted, unproven) and what to do instead. End with one line, `VERDICT: proceed`
or `VERDICT: fix first`.

## The artifact

The working directory is a worktree of gororoba-quantum at commit b3c1264c6. The change is
`git diff 38f71ed24...b3c1264c6`. Everything is under `docs/evidence/tess-tglc-star-model/` (STAR below),
`docs/archive/reviews/tess-orbit-and-direction-reads/` and `tests/`. Tests of retained tables run as
`python3 -m pytest -p no:cacheprovider -q -m audit tests/FILE`; the others without `-m audit`.

Background: STAR/blind_search_ccd.py is a shift-and-stack engine for slow Solar System bodies in TESS full-frame
images. For each trial track it sums per-bin Huber scores (`score_images` of gororoba_quantum/tess/blind_search.py
divides each bin by the spread of its frame) and prints a robust score r, two orbit scores, the weight share of
orbit 1 and snr = (r - null_mean) / null_scale. A reversed pass (bins in reverse order) is the null of the search;
R is its largest peak on a CCD. "grid7" passes carry 256 injected sources.

The first reader's twelve findings and their dispositions are in
docs/archive/reviews/tess-orbit-and-direction-reads/reconciliation.md. Do not repeat them; attack the repairs and
what came after:

## Claims, each with its status, its support and what would refute it

1. The frame scaling gives a constant source an orbit contrast of e / r = -d / (1 + sqrt(1 - d^2)) at equal orbit
   weights, with d = (v_1 - v_2) / (v_1 + v_2) the variance asymmetry of the orbits (status: derived after the
   data; STAR/orbit-split-contrast/RESULT.md, "What the lists show"). Support: predicted -0.022, -0.041, -0.039
   against medians -0.022, -0.023, -0.048 of the injection peaks; a flux ratio of 0.982 between the orbits on 105
   injected copies. Refuted by: an error in the algebra (derive it from score_images yourself); a recomputation
   from tables/peaks-*.tsv and tables/noise-*.tsv that gives other numbers; an argument that the agreement on
   camera 3 CCD 2 (0.924 times 0.982 = 0.908) is a coincidence of two approximations (d is measured on the
   residual of a pixel, the scaling acts on a matched-filter score of a frame; Huber clip; unequal weights).
2. The gain of weighting orbits by their own variance is about d^2 / 8 in score (status: derived). Refuted by: a
   derivation that gives another power or coefficient.
3. The reversed neighbor (STAR/orbit-split-contrast/PREDICTION.md, third read and amendment;
   reversed_neighbor.py; tables/neighbor*.tsv). Claims: the record and its amendment precede the counts they
   predict; V1, V2 and V4 hold and V3 fails; a forward peak has a reversed peak within 10 px 3.5 to 5 times as
   often as a place drawn evenly while injection peaks and six known bodies do not; the weight for one peak is
   "about 6 to 1". Refuted by: counts that differ; a flaw in the even-place expectation (edges, the 200-peak
   lists a core, peaks merged within 3 px); a reason injections at lattice places understate the rate for real
   bodies; a reading of the amendment as made after a result was seen (`git log -p` of the record and the
   script); the 6 to 1 stated more firmly than a radius chosen with two of the peaks in view allows.
4. The four statistics at the forward peak (213, 1966) of camera 3 CCD 2 (contrast, neighbor, width, fit of the
   point-spread function) "lean to structure and decide nothing by a registered rule" (status: wording to judge;
   STAR/stamp-width/RESULT.md and the section on that peak in orbit-split-contrast/RESULT.md). Attack each
   sentence against the table that should carry it. Is the comparison with 470443 and with the peak at
   (1433, 1998) on camera 1 CCD 3 fair (another CCD, another point-spread function, brighter peaks)?
5. Record 23 (STAR/background-box-size/PREDICTION.md, record 23; RESULT.md, "The injections without a score, on
   long lists"; forced_injection_scores.py; tables/ and tables-ccd4/ forced-injections.tsv, paired-forced.tsv,
   missing-forced.tsv). Claims: the outcomes of (a) to (d) are scored as the record's words require; "a long list
   bounds a score from above and is no forced read" (0.38 chance peaks within 2 px for 2,000 peaks a core); the
   size rule's verdict does not come from the list cut. Refuted by: an outcome scored on another quantity; a fill
   the code accepts that it should refuse; a way the fills bias the paired gain toward one size.
6. The third read of the Rice and Laughlin places (STAR/rice-laughlin-2020/PREDICTION.md "Third read"; RESULT.md
   "Third read"; published_shift_direction.py; tables/direction/). Claims: the six predictions hold as scored; the
   rule word "confirms" at candidate 8 in the printed direction (score 2.981 against a largest control of 2.957,
   level 1/30) "is recorded as the rule gives it and is no detection"; "the data carry neither direction"; the
   table recomputes from the score files and `table --check` would refuse a tampered copy. Refuted by: a cell
   of direction.tsv that does not follow from tables/direction/scores/*.json; a prediction scored on another
   quantity; a tampered score file that `check_direction_inputs` accepts; a reason the statement about
   candidate 8 is too weak or too strong (best member 13 px from the printed shift; flux on the exact track
   +0.006 +- 0.032 e/s; injected median 5.81).
7. The tests would fail on a wrong mechanism (status: 73 pass; five audit classes recompute retained tables).
   Run mutations on a copy outside the worktree: Cells.within, share_if_even and the threshold rows of
   reversed_neighbor.py; filled() of forced_injection_scores.py; check_direction_inputs and direction_table of
   published_shift_direction.py; the thread map in core_cells of orbit_noise.py.
8. Repository rules: no local path, host name, session label or work-ledger id in tracked text; no new random
   seed; checked-in text is emoji-free American English.

## Beyond the attack

State the mathematics that is missing: for the reversed neighbor, the null law of the nearest-neighbor distance
between two clustered point sets and what a fair "even places" baseline is; for the frame scaling, the expected
contrast with the Huber clip. Name the weakest prediction of the head and why. Name what a skeptical reader of
the claim "forward and reversed peaks share places; sources do not" would ask first, and the cheapest check on
the retained tables that answers it. State what is missing.
