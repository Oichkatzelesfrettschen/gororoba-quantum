# Adversarial review: four reads of the sector 19 blind search on retained data

You are an adversarial reviewer. Read to break the artifact below. Edit no tracked file, start no provider job,
fetch nothing from the network, spawn no subagent, read no credential file. Write scratch files outside the worktree
only. Report findings as a numbered list; each names the claim attacked, the evidence (file and line, a command you
ran, or a number you recomputed), a verdict (survives, refuted, unproven) and what to do instead. End with the line
`findings N`. Use at most 6 of the 12 CPU threads; the card is in use by other jobs, so run nothing on CUDA.

## The artifact

Worktree: the review worktree (detached at commit 2aae04dff of gororoba-quantum). The change is `git diff 38f71ed24...2aae04dff`,
eleven commits. The interpreter of the repository is the interpreter of the repository (no CUDA); tests run as
`sh ci/pr_checks.sh tests PATH...` with PYTHON set to it, and tests that read retained tables as
`cd tests && $PYTHON -B -m pytest -q -m audit FILE`. Everything is under `docs/evidence/tess-tglc-star-model/`
(called STAR below) and `tests/`.

Background: STAR/blind_search_ccd.py is a shift-and-stack engine for slow Solar System bodies in TESS full-frame
images. For each trial track it sums a per-bin Huber score u with weight W, prints a robust score
r = U / sqrt(kappa W), the per-orbit scores o_1 and o_2, the weight share s of orbit 1, and
snr = (r - null_mean) / null_scale from an empirical null of 24 trial tracks a pixel. A reversed pass (bins run
backwards) is the null of the search; R is its largest peak on a CCD. "grid7" passes carry 256 injected sources.

Four parts, each with a prediction record committed before its read:

A. STAR/orbit-split-contrast/ (orbit_contrast.py, orbit_noise.py, PREDICTION.md, RESULT.md, tables/),
   tests/test_tess_orbit_contrast.py. Complete.
B. STAR/stamp-width/ (stamp_width.py, PREDICTION.md, RESULT.md, tables/), the generalization of
   STAR/blind_s19_ccd3_shape.py, tests/test_tess_stamp_width.py. Complete.
C. STAR/background-box-size/forced_injection_scores.py and record 23 at the end of
   STAR/background-box-size/PREDICTION.md, tests/test_tess_forced_injection_scores.py. The code and the record are
   final; its card runs are under way and its result is not in this commit.
D. STAR/rice-laughlin-2020/published_shift_direction.py, the section "Third read" of
   STAR/rice-laughlin-2020/PREDICTION.md, tables/direction/geometry.tsv, the class PublishedShiftDirection of
   tests/test_tess_rice_laughlin_forced.py. The code and the record are final; its twelve card runs are under way and
   its result is not in this commit.

## Claims, each with its status, its support and what would refute it

1. Each record precedes its read (status: checked by the author against commit times and job logs). A: record
   8328c9023, amendment d24497459 (written after `extract` stopped on a missing file and before any contrast was
   computed), second read f758cdca2. B: 9f068ce48. C: c22ffaa73. D: f91e99f09. Refuted by: a rule, band or cut that
   moves an outcome and appears only after the read (`git log -p` of the PREDICTION files), or a result file
   committed with or before its record.
2. A, the derivation: r = sqrt(s) o_1 + sqrt(1 - s) o_2 and the contrast c = sqrt(1 - s) o_1 - sqrt(s) o_2 is
   orthogonal to r and blind to a constant source under Gaussian bins (status: derived; the identity is checked on
   every retained row to 0.002). Refuted by: an error in the algebra, in the sign convention of the reversed pass
   (RESULT.md flips it: e = -c there), or in the reading of the columns of the peak lists.
3. A, the unit: the first form of the result read failed bands as a non-normal contrast; the correction says the
   unit of c is robust / snr of a row, 1.28 to 1.41 (status: an approximation that RESULT.md states, exact where
   null_mean is zero). Refuted by: a better unit that changes the scaled standard deviations (noise peaks 1.02 to
   1.12, injections 0.86 to 0.97) or the leans by more than a tenth; an argument that the scaled contrast of a
   maximum of the search is not expected to be unit normal for a reason the result omits (selection over trials and
   pixels, the Huber clip, the share s far from one half).
4. A, the leans: noise peaks lean to the sector's first orbit on two CCDs (+0.21 to +0.28 scaled, both passes) and
   injections to the second on all three (-0.19 to -0.44) (status: exploratory, read after the table, labeled so).
   Refuted by: a computation from tables/peaks-*.tsv that gives other values; a selection effect that produces the
   lean of the injections with no physical deficit (the injection peak is the largest listed peak within 2 px).
5. A, the second read: d = (v_1 - v_2) / (v_1 + v_2) per pixel, medians +0.044, +0.082, +0.078; N2 fails, the
   hypothesis "lean = d q" fails, and a per-orbit variance is worth about d^2 / 2 in score (status: measured on
   five cores a CCD; the arithmetic is the author's). Refuted by: an error in the gain formula; a bias of the
   statistic that the odd-even control does not catch (the control fails on one core of camera 1 CCD 4, and the
   result leaves that CCD unscored); a wrong scoring of N1 to N3 against the record.
6. B: the shape step on another CCD changes nothing for camera 1 CCD 3 (a task without setup runs as before), the
   "recovered" group stamps an injection's peak on its trial track, and stamp_width.py applies the rule of the
   record (status: tested; tables recompute under `stamp_width.py table tables --check`). Refuted by: a path where
   the defaults differ from the earlier behavior; a candidate whose verdict the rule does not give; quantile, AUC or
   share computed otherwise than the docstrings say.
7. B, the outcome: no forward peak is source-like, (213, 1966) is undecided, and the width separates nulls from
   recovered injections with probability 0.75 at snr 6 to 8 against 0.87 at snr 10 and more (status: measured; the
   band split is exploratory). Refuted by: other values from tables/stamps-cam3-ccd2.tsv; a scoring of S1 to S6 the
   record does not support (S3 is called a miss by 0.003; S6 is split into a clause that holds and a bound that
   fails).
8. A and B together: RESULT.md of B says the two statistics lean opposite ways for (213, 1966), about 2 to 1 and
   about 4 to 1, and that the peak stays open (status: inference from sets chosen after the fact, labeled so).
   Attack the wording: is "stays open" the proportionate statement, and is either ratio stated more firmly than
   its sets allow?
9. C: `long` runs the engine's own search with lists of 2,000 peaks a core, so the first 200 rows of a long list are
   the retained list; `table` and `filled` refuse a long list that does not return a retained score to 0.00055 or
   that fills a gap from inside the first 200 (status: tested on fixtures; the author's check of the first two sizes
   of CCD 3 found 61 retained scores returned, 11 gaps, 6 filled, none inside the list). Refuted by: a reason the
   greedy merge of local peaks (3 px) makes the first 200 of a long list differ from the list cut at 200; a case
   `filled` accepts that it should refuse; a prediction of record 23 that cannot fail.
10. D: the driver calls the frozen reader once a sign on a square centered on the published place, with one side
    from geometry (140 px), and the record's P10 to P15 are fixed before the runs (status: tested for geometry and
    table logic). Refuted by: a way the "printed" and "mirror" runs differ beyond the sign; a prediction that cannot
    fail; a statement of what the read cannot show that is missing.
11. The tests would fail on a wrong mechanism (status: 6, 6, 5 and 4 tests pass; the audit tests recompute the
    retained tables). Refuted by: a mutation of contrast(), null_scale(), kolmogorov_smirnov(), asymmetry(),
    verdict(), quantile(), auc(), filled() or room() that leaves every test passing. Run mutations on a copy.
12. Repository rules hold: no local path, host name, session label or work-ledger id in tracked text; no new
    random seed (the scripts take no random input; the direction driver imports the reader's recorded seed); a CPU
    loop over independent items that takes over 100 ms runs through gororoba_quantum/parallel.py or is indexed;
    checked-in text is emoji-free American English.

## Beyond the attack

Derive, from first principles, what the standard deviation of the scaled contrast of a maximum of the search should
be when the null of r is wider than a unit normal by the measured 1.3 to 1.4, and say whether 1.02 to 1.12 for noise
and 0.86 to 0.97 for injections is what that derivation gives. Name the weakest prediction of the four records and
why. Name the cheapest check on retained data that would explain why injected sources of constant flux read a tenth
short in the first orbit on camera 3 CCD 2. State what is missing.
