# Draft successor prediction: FS-4 v2 on a fresh sector

Status: draft; the parent files it. Class: hypothesis. Commit this record, and the sha256 of the predicted-score table below, before any injection or forced-score run on the fresh sector. Choose a sector whose scores no agent has read; the registered runs in the t4-fresh and t4-full directories stay unread here, and the parent reconciles the sector choice with that record.

## Inputs
- Sector census and the in-grid forced scorer (in_grid_forced_scores.py) on the fresh sector, one run per CCD, QRNG-seeded null positions as for sector 19.
- A flux-injection table per CCD in the layout of injections-flux.tsv (four copies per core: 2x at 40 au, 1x at 60 and 80 au, 0.5x at 33 au), flux unit 0.91 e/s. Injection scoring is the blind peak of sector 19; no forced score enters it.
- Frozen from sector 19, with no refit: unit 0.91 e/s (1.43 e/s units multiply by 0.91/1.43); the response is the mean of peak_score / factor over copies at factor 1 or more with a finite peak, at least 2 per core; core = ((column - 45) // 256, (row - 1) // 256); predicted_v2 = response x 10^(-0.4 (V - 21.271)); the band 0.6 to 1.5.

## Baselines scored on the same bodies
- v1 (registered): predicted_score = 13.72 x 10^(-0.4 (V - 21.271)), rounded to 0.1 in known-bodies.tsv. FS-4 reads forced_exact / predicted_score in 0.25 to 0.85 with p <= 0.01. Sector 19 CCD 4 deep ratios 0.346, 0.429, 0.351 hold that range (in-grid-forced-scores-results.md:60-72) and miss the v2 band. A v1 pass and a v2 miss are separate readings of one set of forced scores.
- Constant rescale: 0.388 x v1, the CCD 4 population factor (computed, replay.py).

## Scored set (fixed before any score is read)
Bodies with no FS-1 verdict (unrecovered), v1 predicted_score at or above 3.5, horizons_offset_px at most 10 (EXCLUDE_PX), a core response present, v1 predicted_score at most 15. The deep group (v1 at or above 7) is reported separately. Recovered bodies stay out because detection selects a positive noise draw.

## Predictions (arm A: injections as in sector 19)
- P-v2. Pool the scored set over the sector. With n >= 6: the slope through the origin beta = sum(p y) / sum(p^2), with SE = 1/sqrt(sum p^2) (forced scores carry unit null scale; hypothesis, checked against each body's null width), and the median of y / p both lie in 0.6 to 1.5. Reading: fails when the median lies outside 0.6 to 1.5 (the falsifier of the design agent's report), or beta + 2 SE < 0.6, or beta - 2 SE > 1.5; holds when the median is in the band and beta +- 1 SE is inside it; otherwise inconclusive; n < 6 is inconclusive. The median alone is noisy (sector 19 CCD 3, 6 bodies: 19 percent of bootstrap draws leave the band), so the record reports beta beside every median fail. Sector 19 under this rule (computed, draft_support.py): CCD 4 n 5, beta 1.085 +- 0.158, median 1.069; CCD 3 n 4, beta 1.184 +- 0.216, median 1.354.
- P-v1. beta for v1 lies in 0.3 to 0.7 (sector 19: CCD 4 0.386 +- 0.056, CCD 3 0.631 +- 0.114). Against: beta_v1 above 0.8, which reads as a sector-19-specific shortfall. A beta_v1 inside 0.6 to 1.5 leaves the band without power on that sector.
- P-core. The per-core term adds little over a constant rescale: rms error of v2 in score units stays above 0.8 x the rms error of 0.388 x v1 (sector 19: CCD 4 0.773 against 0.759, CCD 3 2.174 against 2.351), and the Pearson r between forced_exact / F(V) and the core response stays below 0.5 (sector 19: 0.25 on 9 bodies, 0.05 on 14). Against: rms ratio at or below 0.8 together with r at or above 0.5. If P-core holds, the claim narrows to an injection-calibrated absolute scale.

## Arm B (exploratory, no band)
Forced copies of known flux (1x and 2x of 0.91 e/s) on each scored body's own trial distance, offset 12 to 36 rows from its track, scored with the forced scorer. Report y / p_B per body next to arm A. Sector 19 matched-distance readings fix no band: 0.72, 0.71, 0.82 with the core term kept (matched_distance.py), 0.69, 0.70, 0.58 without it. Needs the workstation GPU under its lease: not run.

## What counts against v2
- P-v2 reads fails.
- Any change to the scored set, the response rule or the band after a forced score is read.
- A forced score used inside a core response.

## Held out of every fit
- Every body and core of the fresh sector: no fit runs on them; the table of predicted_v2 is hashed and committed before the forced run.
- The sector 19 sets (9 CCD 4 and 14 CCD 3 fit bodies, the anchors WD81, 470443, Chaos, 84922, and their 128 injected cores) calibrate the frozen constants and enter no fresh-sector score.
- The 0.91 e/s unit rests on WD81, a detected body: its own forced score is not a v2 test.

## Not run
Injections and forced scores on the fresh sector (workstation GPU, lease and QRNG draw), arm B, and the null-width check of the unit-scale hypothesis.
