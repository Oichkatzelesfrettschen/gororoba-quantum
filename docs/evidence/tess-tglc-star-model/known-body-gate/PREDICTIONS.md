# Predictions: known bodies and the factors of a score

Each record below was written with its UTC time before its run, in a scratch directory of the workspace; names in
parentheses are scratch outputs. The runs are exploratory. Records K6, K7 and K9 were rerun by
[score_factors.py](score_factors.py) with fixed positions in place of drawn ones; [RESULT.md](RESULT.md) gives those
numbers, and the outcomes below give the first runs. K4, K5 and K8 have no script in this directory.

## K1 written 2026-12-24T20:07:16Z, before any uncertainty was queried

Observation (retained forced scores, fixed exclusion): of 27 in-grid catalogued bodies on sector 19 camera 1 CCDs 3 and 4, the 20 with V over 22 give a flux-weighted combined z of 1.27. Scaled by flux from 2010 WD81 (10.9 at V 21.27) and 470443 (8.1 at V 21.35) they should give about 9.
Question: are the faint bodies lost in our pipeline, or are their catalogued positions off by more than the 3 x 3 pixel window of the forced score (21 arcsec a pixel)?
Input: JPL Horizons 3-sigma sky uncertainty (quantity 36, geocentric, 2019-12-11 12:00) and the JPL condition code of each body.
Predicted: at least 6 of the 20 have a 3-sigma uncertainty over 20 arcsec. The bodies under 10 arcsec carry a combined z of at least half of their flux expectation; the others are near 0.
Counts against (pipeline loss): the bodies under 10 arcsec still give less than half of their expectation. Then the loss is ours and the flux chain is the next thing to open.
Expectation: 9.5 per unit WD81 flux (mean of the two bodies), z = 9.5 f, combined with flux weights: 9.5 sqrt(sum f^2).

Outcome, 2026-12-24T20:09:11Z (k1.txt): held. 10 of the 20 have a 3-sigma uncertainty from 450 arcsec up to a formal value without meaning (arcs of 1 to 384 days); the other 10 lie under 4 arcsec. Position known: z 4.83 against 6.18 expected, ratio 0.78 (0.14 to 1.26). Lost: z -1.61 against 7.38. Not predicted: the three bodies at V 21.5 to 21.9, all on CCD 4 with background V2k30, reach 0.49 of their expectation (0.39 to 0.62).

Correction of the K1 outcome, 2026-12-24: the smallest error of the lost group is 828 arcsec, not 450. The ratio 0.49 of the three CCD 4 bodies used an expectation from two detected bodies; on the scale of fs4-v2-scale-calibration.md (0.388 of the first prediction) the three stand at 0.89, 0.90 and 1.11, and the statement of a shortfall is withdrawn.

## K2 written 2026-12-24T20:13:42Z, before the run: does the V2k30 background take the missing half of the CCD 4 bodies?

Input: CCD 3 cube, the 7 in-grid bodies with a 3-sigma error under 4 arcsec, each on its exact track, under V2k30, V4 and V4k3 with the same code (CoreScorer of in_grid_forced_scores.py). p from the same track placed at every other position of its core.
Seen beforehand: the blind peak of 470443 is 8.997 under V2k30 and 8.353 under V4.
Predicted: the flux-weighted mean score under V2k30 is 0.85 to 1.1 of V4. Then V2k30 does not explain the ratio 0.49 of the three CCD 4 bodies.
Counts against: a ratio under 0.7, which would name the background as the cause.
Check of the code: V4 returns the retained forced_exact values within 0.35 (its null draws use another seed).

Outcome of K2, 2026-12-24T20:47:57Z (background_sum.txt): held. V2k30 over V4: 1.041, bootstrap 0.86 to 1.24, seven bodies. V4 replays the retained scores exactly. This is CCD 3; the CCD 4 places are not tested.

## K3 written 2026-12-24T20:52:41Z, before the run: the two bright known bodies below the 30 au floor

Input: CCD 3 cube, V4, exact catalog tracks of 523746 (2014 UT114), V 20.67 at 15.0 au, and 248835 (2006 SX368), V 21.55 at 15.3 au; window margins widened to hold their motion. No search, a forced score on the known track, p from the same track at other places of the core.
Predicted: 523746 scores 8 or more. 248835 scores 4 or more. Both with p under 0.01.
Counts against: 523746 under 5. Then the fast motion or the background removes it, and lowering the floor alone does not recover it.

## K4 written at the same time: the background of the cross-sector strips

Fact read in the code: the strips of sectors 59 and 73 are calibrated images without the Gaia star model, cleaned with V2k30 and filtered with a Gaussian kernel. The one-sector search subtracts a star model and uses V4.
Input: 16 test orbits at 0.91 e/s (the retained selection), each injected into the strips; the score of the body's own exact track in each sector, normalized leave-one-out over the 1,000 retained offsets; backgrounds V2k30, V2k10, V2k0 and V4 on the same strips.
Predicted: V4 raises the median exact-track score per sector by a factor of 1.2 to 1.6 over V2k30.
Counts against: a factor under 1.1 in both sectors. Then the missing star model or the sectors themselves carry the loss, and the background swap (MATH-474) does not repair the cross-sector search.
Class: exploratory; MATH-474 owns the change.

Outcome of K3, 2026-12-24T21:15Z (near.tsv): 523746 holds, 13.00 on its catalog track, p 0.0001. 248835 has no score: it moves 217 px and lies at the top edge of the CCD, so too few bins remain. That half is untested, not failed.
Interim reading of K4 on 9 of 16 orbits: V4 over V2k30 is 0.95 (0.83 to 1.12) in sector 59 and 1.03 (0.71 to 1.39) in sector 73. The falsifier (under 1.1 in both) is met so far.

## K5 written 2026-12-24T21:24:56Z, before the run: does the missing star model carry the loss?

Input: sector 19 CCD 3, the same binned images before (flux.npy) and after (mosaic.npy) the subtraction of the Gaia star model, both in e/s. 6 bodies of 0.91 e/s in each of 6 cores (0,1 1,4 2,6 4,3 5,1 7,5), at 36 to 48 au, random subpixel phase, Gaussian of 0.8 px, the same bodies in both. Score on the exact rounded track, leave-one-out over 1,000 places of the same core. Backgrounds V2k30 and V4.
Predicted: the star-subtracted images give at least 1.5 times the score of the raw ones under V2k30.
Counts against: under 1.15. Then the star model matters little and the weak scores of sectors 59 (3.7) and 73 (1.8) belong to those sectors or strips.
Second reading: raw images of sector 19 under V2k30 near 3.7 would put sector 59 on the same footing as sector 19 without a star model.

Outcome of K4, 2026-12-24T21:38:58Z (strips_sum.txt): refuted. V4 over V2k30: 0.92 (0.78 to 1.10) in sector 59 and 0.91 (0.65 to 1.19) in sector 73, 16 orbits. V2k0 is no valid name in the engine, so V2k0 and V2k10 were not run.
Outcome of K5, 2026-12-24T21:38:58Z (starmodel_sum.txt): held. Star model over raw: 1.50 (1.31 to 1.76) under V2k30, 1.47 (1.30 to 1.62) under V4; 36 bodies, 6 cores. Raw sector 19 scores 6.27, sector 59 3.82, sector 73 2.07.

Correction: an earlier summary gave the missing star model as the cause of the low two-sector score. K5 carries 1.50 of a gap of 2.46 (sector 59) and of 4.55 (sector 73).
Correction 2026-12-24T21:59:39Z: K4 imported blind_search_ccd.py from the shared checkout of gororoba-quantum, not from the pinned archive.

## K6 written 2026-12-24T21:59:39Z, before the run: which factor of the score is low in which sector?

Identity, exact by construction for an injected body of A e/s: Z = Z0 * c * v * r * h / (s * sqrt(kappa)).
Z0 = A sqrt(sum over all bins of sum(k^2 / d^2)), d the bin-to-bin noise of a pixel. c = share of bins used, as a square root. v = sqrt(W / W0) on the used bins, the price of a variance above d^2. r = kept share of the signal after the background, including the pixel phase. h = effect of the frame scale and the clip. s = width of the null.
Known from budget.py before writing: Z0 at 0.91 e/s is about 16 raw in sector 19 and 9 to 12 in the strips; sector 73 has 156 of 215 bins, 2,188 of 10,358 frames flagged for stray light.
Input: sector 19 as in K5 (6 cores, 36 bodies); two tiles of 150 px in each of the four strips, 6 bodies a tile with the motions of the retained test orbits; injection into the raw images, before the star model; V2k30 and V4.
Predicted: in sector 73 the product c * r is at most 0.7 of its value in sector 19 under V2k30.
Counts against: c * r above 0.85 of sector 19. Then sector 73 is weak through variance or null width.

## K7 written 2026-12-24T21:59:39Z, before the run: the star model on the strips

Same input. Fitted per tile with gpu_residual on Gaia DR3 cones. Saturation mask from the 3 h means (60,000 e/s), since the strips keep no frame maxima.
Predicted: star model over raw, V2k30, between 1.3 and 1.8 in both sectors.
Counts against: under 1.15 in either sector.
Change to K6 and K7 before any score was read: the retained orbits lie in strips 59-1-4 and 73-1-3 only, so each gets four tiles in place of two; the motions are those of six test orbits that move under 95 px.
Change to K6 and K7 before any score was read: the first strips run failed on an index error, because the retained tracks hold the filled bins only. Empty bins are now dropped first, so c counts the filled bins; the loss of 59 of 215 bins in sector 73 enters Z0.

## K8 written 2026-12-24T22:20:59Z, before the run: catalogued asteroids as test bodies

Reason: a forced score on a known track does not need a slow body. CCD 3 holds 1,900 to 2,900 catalogued bodies between V 18 and 21 at 25 to 60 arcsec an hour, with orbits good to a pixel. They test the star model, the noise and the flux scale. They cannot test how much of a slow body the background removes.
Input: CCD 3, raw and star-subtracted, V4; 600 bodies drawn at random with V 18 to 20.5 and 25 to 60 arcsec an hour, 2-body tracks from the retained elements, a Gaussian of 0.8 px smeared over the 3 h of a bin; amplitude by inverse-variance weights with a Huber clip; null from the same track at 24 offsets of 14 to 40 px.
Expected flux: 10^(0.4 (20.44 - V + 0.75)) e/s (TESS zero point 20.44; V - T of 0.75 for an asteroid, uncertain by 0.1).
Predicted: (a) median measured over expected flux 0.8 to 1.2 on star-subtracted images; (b) star model over raw between 1.2 and 1.7 in median z; (c) scatter of the null z within 0.8 to 1.3.
Counts against: (a) outside 0.6 to 1.5, then tracks, trail or scale are wrong and the bodies calibrate nothing; (b) under 1.1, then the gain of 1.50 on injected bodies does not carry to real ones.

Outcome of K6, 2026-12-24T22:44:52Z (factors_sum.txt): held. c * r in sector 73 under V2k30 is 0.130 against 0.313 in sector 19, a ratio of 0.42. V2k30 keeps 0.16 of a body there, 0.28 in sector 59, 0.34 to 0.38 in sector 19. V4 keeps 0.76 to 0.86 everywhere but pays with v 0.47 (sector 73) and 0.65 (sector 59) against 0.93.
Outcome of K7, 2026-12-24T22:44:52Z: refuted. Star model over raw, V2k30: 1.12 (1.00 to 1.22) in sector 59, falsifier 1.15 met; 1.27 (1.17 to 1.49) in sector 73. V4: 0.92 and 0.99.
Difference to sector 19: the strips are fitted in tiles of 140 px and cleaned in the same tiles; the modes of V2k30 come from fewer pixels.

## K9 written 2026-12-24T22:44:52Z, before the run: a gentler background for the strips

Input: the same 8 tiles, star-subtracted, the same bodies. Variants V2k30 (now in use), V4k3, V4k10 (V4 less 3 or 10 temporal modes). Chosen on tiles 0 and 2 of each strip by the mean score, confirmed on tiles 1 and 3.
Predicted: the chosen variant scores at least 1.2 times V2k30 on the confirmation tiles of sector 73.
Counts against: under 1.05 there. Then the varying light cannot be separated from a slow body by a few modes, and sector 73 stays weak.

K8, first run, 2026-12-24T22:54:16Z: void. The retained elements belong to a later epoch; propagated by two bodies they miss the catalog place of an asteroid by 1,408 arcsec in the median. The scores (z -0.06, scatter 1.0) are those of empty sky and serve as a null.
Change before the second run: 120 of the 600 bodies with V under 20, tracks from JPL Horizons as seen from TESS (500@-95) every 12 h, joined by a cubic spline. Predictions stay.

Outcome of K9 (first run): refuted. On the confirmation tiles of sector 73 V2k30 scores 2.79 and 3.31, V4k10 2.63 and 3.05, V4k3 2.23 and 2.58; no variant passes V2k30.
Outcome of K8, second run: (a) the median measured flux is 0.80 of the expected one on raw images (0.70 to 0.89) and 0.78 on star-subtracted ones, at the lower edge of the predicted range and inside the falsifier; at offset places it is 0.00 to 0.02. (b) Star model over raw in z: median 1.11 (0.92 to 1.42), below the predicted 1.2 and above the falsifier 1.1; 1.21 for the 35 bodies beyond V 19.5, 1.02 for the 21 brighter than 19, whose bins reach the clip of the score. (c) Null scatter 1.09 and 1.21: holds. 79 of 120 bodies have more than 60 bins on the images.

## K11 written 2026-12-25T01:05Z, before the run: the gate on a known-bad real input

Input: CCD 3, V4, every catalog position moved by 6 columns and 4 rows (no body on any track), against the retained V4 scores.
Predicted: verdict worse (exit 1), with the fall of all bodies as a reason.
Counts against: undecided or better. Then eight bodies cannot even show the loss of every body.
Two attempts stopped before a verdict: a position rounded past a core edge, then a run that ended without a message; one body's score of the first was read. The scorer was changed in between (a window that crosses a core edge is skipped).

Outcome of K11, 2026-12-25T03:18Z: held. On the eight usable bodies scored in both runs the gate reads worse: all fall by 4.64 in z, the six faint ones by 1.79; the largest z on a moved position is 1.10. The exit status 1 comes as well from the coverage rule, since one lost body leaves its core by the move. On real data this shows the loss of every scored body (248835 has no score) and no smaller loss.

## K12 written 2026-12-25T11:20:10Z, before any CCD 4 score of the gate: V2k30 against V4 over CCDs 3 and 4

Input: CCD 3 (retained score files of V4 and V2k30) and CCD 4 of sector 19 camera 1, each CCD with the null-track seed
of its retained search passes (CCD3_NULL_TRACK_SEED, NULL_TRACK_SEED). The bodies of bodies.tsv: 9 usable and 8 lost
on CCD 3, 9 usable and 2 lost on CCD 4; (2018 RW137) has no error estimate and is left out. The CCD 4 work directory is
the rebuilt one (190 bins).

Verdict command (the primary one), from the directory of known_body_scores.py:

    "$PYTHON" known_body_scores.py judge --before known-body-gate/scores-ccd3-V4.npz known-body-gate/scores-ccd4-V4.npz \
        --after known-body-gate/scores-ccd3-V2k30.npz known-body-gate/scores-ccd4-V2k30.npz

The second command adds the blind finds read from the retained peak tables: V4 and V2k30 of CCD 3 on both sides, the
V2k30 stage 3 tables of CCD 4 on the after side. CCD 4 has no V4 search, so its bodies enter no find on either side.

Seen beforehand: the CCD 3 verdict (undecided, mean change 1.42 in z at the smallest); the retained CCD 4 forced scores
under V2k30 of in-grid-forced-scores (2010 WD81 10.92, 84922 16.66, 19521 9.99, 2018 RW137 4.64, 143991 3.35,
2010 VE253 2.78, 757460 2.77, the others under 1.3) and the replay of 2010 WD81 on the rebuilt directory (10.9246). No
V4 score of a CCD 4 body and no CCD 4 score of the gate has been read.

Predicted: (a) every usable CCD 4 body has a score in both runs, 17 usable bodies are scored in both runs over the two
CCDs, and the controls of both runs hold. (b) The verdict is undecided. (c) The smallest visible mean change of all
bodies lies between 0.4 and 1.2 in z. (d) Among the finds of CCD 3 the two runs lose and gain none.
Counts against: (a) a skipped usable CCD 4 body or a failed control; after a failed control the command gives no
verdict, and (b) to (d) stay untested. (b) better or worse. (c) a value outside 0.4 to 1.2. (d) a lost or new find.

Outcome of K12, 2026-12-25T11:53Z ([verdict.txt](verdict.txt)): held. (a) All nine usable CCD 4 bodies have a score in
both runs, 17 usable bodies are scored in both, and the controls hold. (b) Undecided. (c) The smallest visible mean
change of all bodies is 1.09 in z. (d) Both runs find 470443 alone among the CCD 3 bodies.

Note of 2026-12-25T17:01Z: the V4 search of CCD 4 now exists, and the gate reads its peak tables on the before side
([blind-s19-ccd4-v4-results.md](../blind-s19-ccd4-v4-results.md)).

Note of 2026-12-25T19:32Z: the input of K12 names (2018 RW137) as left out, which held when K12 was written. K13
classes it usable from the MPC orbit covariance, so the body list now holds 10 usable bodies on CCD 4.

## K13 written 2026-12-25T16:41:48Z, before the CCD 4 scores with (2018 RW137)

Input: the MPC orbit covariance of (2018 RW137) gives a 3-sigma error of 0.39 arcsec or less over sector 19
([mpc-uncertainty.tsv](mpc-uncertainty.tsv)), so the body enters CCD 4 as usable. CCD 4 is scored again in full under
V4 and V2k30 with the retained seed constants.

Seen beforehand: the V2k30 forced score 4.64 of in-grid-forced-scores, the blind peaks 5.470 (V2k30) and 5.249 (V4),
and the verdict of K12. No gate score of this body has been read.

Predicted: (a) every other key of both new CCD 4 score files equals the retained one. (b) The body scores between 3.5
and 6.5 under V4 and between 3 and 6 under V2k30, with z between 2.5 and 8 in both. (c) 18 usable bodies are scored in
both runs, 8 of them bright, and the controls hold. (d) The verdict stays undecided, the mean change of all bodies lies
between +0.6 and +1.1, and the body enters no blind find.
Counts against: (a) any differing key, which stops the change. (b) a score or z outside its range. (c) a skipped body
or a failed control. (d) better or worse, a mean outside its range, or a find of the body.

Outcome of K13, 2026-12-25T19:08Z ([verdict.txt](verdict.txt)): held. (a) The 20 other keys of both CCD 4 score files equal the retained
ones. (b) The body scores 4.55 (z 4.36) under V4 and 5.08 (z 5.41) under V2k30. (c) 18 usable bodies are scored in both
runs, 8 of them bright, and the controls hold. (d) Undecided, mean change +0.89, and the body enters no blind find.
A first attempt under the CI interpreter, which lacks torch, ended before any score; the scores come from the
workstation's GPU interpreter.

## K14 written 2026-12-31T23:42:14Z, before the CCD 3 scores of (2018 PO175)

Input: JPL lists (2018 PO175) since 2026-12-22. It stands on CCD 3 at (1431.5, 1998.1), V 22.0 at 39.4 au
([added-bodies.tsv](added-bodies.tsv), JPL Horizons read on 2026-12-31). JPL gives no position error, so the largest gap
of its track from the ZTF stack over 100 days, 1.80 arcsec, stands as the bound, and the body enters as usable. It is
scored alone under V4 and V2k30, and the retained scores of the other bodies stay as they are. As a control
470443 (2007 XV50) is scored again beside it.

Seen beforehand: the blind peaks of the body, 7.66 (V4) and 8.50 (V2k30), whose track lies within 6.1 arcsec of that of JPL.

Predicted: (a) 470443 repeats its retained scores. (b) The body scores 6.4 to 7.7 under V4 and 7.0 to 8.5 under V2k30, at
or below its blind peaks, which are the highest of many trials. (c) 19 usable bodies are scored in both runs, 9 of them
bright, the controls hold, and both runs find the body. (d) The verdict stays undecided.
Counts against: (a) a differing score. (b) a score outside its range. (c) a skipped body, a failed control or a missed
find. (d) better or worse.

The body is in this list because the blind search found it. Its score raises the mean of the bright bodies for that
reason, and it says nothing of how many bodies the search misses.

Correction of 2026-12-31T23:59Z, after a first run. The place (1431.5, 1998.1) of the input is wrong: it was taken from the
center of the Earth and not from TESS, 1.4 px from the right one. On it the body scored 3.41 (V4) and 0.41 (V2k30), while
470443 repeated its scores. [known_bodies_ccd.py](../known_bodies_ccd.py), which placed the other bodies, gives 470443 its
retained place to 0.01 px and (2018 PO175) the place (1432.89, 1998.03). The second run reads that place; the
predictions stand as written.

Outcome of K14, 2027-01-01T00:16Z ([verdict.txt](verdict.txt)): held, on the second run. (a) 470443 repeats its scores under V4 and
to 2e-11 under V2k30. (b) The body scores 7.38 (z 7.68) under V4 and 7.39 (z 9.31) under V2k30. (c) 19 usable bodies are
scored in both runs, 9 of them bright, the controls hold, and both runs find it. (d) Undecided.
