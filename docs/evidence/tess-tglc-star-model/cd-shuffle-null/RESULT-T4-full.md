# Result: full T4 on the 56 fresh cores (scored 2026-12-22T16:22Z)

The cube holds 189 time bins; the 140 and the dropped-bin counts below are corrected in [ERRATUM-T4-bin-count.md](ERRATUM-T4-bin-count.md). The scores, means and verdicts do not use that number.

Records, all committed before any t4-full score was read: [AMENDMENT-T4-full.md](AMENDMENT-T4-full.md) (design and bands), [ERRATUM-T4-full.md](ERRATUM-T4-full.md) (pilot sd), [PREDICTION-T4-full-2adic.md](PREDICTION-T4-full-2adic.md) (mechanism). Script: [t4_full_analyze.py](t4_full_analyze.py). Runs: 448 (56 off-diagonal cores of CCD 3 V4, units 9, 37, 83 and 121, unsigned cdP and signed cdsP); core rows 0 to 3 on the RTX 4070 Ti, rows 4 to 7 on the RTX 4090; both halves exited 0. Reference: the rank-1 snr of each core in [peaks-reverse.tsv.gz](../blind-s19-ccd3/V4/peaks-reverse.tsv.gz).

| Family | Mean of k_c / 4 | Distance from 0.5 | Verdict | k_c histogram, 0 to 4 | Fraction below R_c per unit (9, 37, 83, 121) | Adjacent-core k_c correlation |
|---|---:|---:|---|---|---|---:|
| unsigned (cdP) | 0.714 | +4.5 sd | fails (H-u) | 4, 5, 6, 21, 20 | 0.714, 0.625, 0.786, 0.732 | -0.10 (84 pairs) |
| signed (cdsP) | 0.723 | +4.7 sd | fails (H-s) | 2, 6, 13, 10, 25 | 0.661, 0.750, 0.768, 0.714 | +0.06 (84 pairs) |

The sd is 0.0472 = sqrt(0.125 / 56), from k_c uniform on 0 to 4 over 56 cores; the hold band is 0.5 +- 0.094 and the fail band lies outside 0.5 +- 0.141. Under exchangeability each histogram bin holds 11.2 cores.

## Reading

- Both families fail on the high side: the shuffle-null core maxima run below the reversed-pass maximum at most cores, so neither family is exchangeable with the reversed pass on these four units.
- The 2-adic prediction holds on both of its counts. The unsigned mean is 0.714, at or above 0.594, and no unit's fraction falls below 0.366 (lowest 0.625). An XOR shuffle preserves 2-adic distance between bins rather than time lag; the modeled unsigned null widths are 0.87 to 0.93 of the forward width, and lower maxima follow.
- The signed family also runs lower. Its pilot value 0.562 on the 8 diagonal cores (sd 0.125 at n = 4) lies 1.3 sd from the full value; the record made no signed prediction, since its width model shares its input with the measured cancellation.
- The adjacent-core correlations (-0.10 and +0.06 over 84 pairs, standard error about 0.11) detect no dependence, and they cover adjacent pairs only, so they do not establish that shared input margins leave the 56-core sd unchanged. The k_c variances, 1.44 (unsigned) and 1.42 (signed) against 2 for a uniform k_c, point to a smaller sd rather than a larger one.
- Core rows split the result (exploratory, not pre-registered): rows 0 to 3 give 0.679 (cd) and 0.616 (cds), rows 4 to 7 give 0.750 and 0.830. A difference of two 28-core means has sd 0.094, so the splits are 0.8 sd (cd) and 2.3 sd (cds): the unsigned split lies within noise, and the signed one is a lead from an unplanned comparison. The halves ran on different cards, a deviation from AMENDMENT-T4-full.md, which planned the 448 runs one at a time on the RTX 4070 Ti, from two commits with the same scoring code. [CONTROL-T4-cross-card.md](CONTROL-T4-cross-card.md) reran four RTX 4090 runs on the RTX 4070 Ti: every printed statistic agrees, so on those runs the card does not move the scores.
- Every scored unit distorts time lag. Unit 127, whose modeled unsigned width is 0.999 of the forward width (PREDICTION-T4-full-2adic.md), preserves lag and was not scored, so the 2-adic mechanism and any other shuffle-specific cause predict the same direction on these four units.
- Two pipeline differences between the shuffle runs and the reversed pass offer other routes to lower maxima, and this run does not separate them from the 2-adic mechanism. First, cd_shuffle in blind_search_ccd.py zeroes each bin whose XOR partner lies at or past bin 140 (4 bins for unit 9, 12 for units 37, 83 and 121), while the reversed pass keeps all 140 bins. Second, the reversed pass reverses the cube before the background stage, while cdP and cdsP shuffle the score images after it. The per-unit fractions do not follow the dropped-bin count (unit 9: 0.714 with 4 bins dropped; unit 37: 0.625 with 12), which weighs against the first route alone, but four units cannot decide it. Correction: at the 189 bins of the cube units 9 and 37 drop 3 bins and units 83 and 121 drop 61. The two largest unsigned fractions, 0.786 and 0.732, belong to the units that drop 61, so the unsigned order no longer weighs against the first route. Unit 9 at 0.714 with no supported image lost, and the signed order (unit 37 at 0.750 above unit 121 at 0.714), still do.

## Consequence for the search

A family whose maxima run lower than the reversed pass would give p-values that are too small if used as a larger null. Neither family replaces or extends the reversed-pass null of CCD 3 V4; AMENDMENT-T4-full.md's scope-of-use count of 8,128 null core maxima per CCD does not apply.

## Open item

Mechanism separation: rerun the reversed pass with the same bins zeroed as each unit drops, a unit with the shuffle applied before the background stage, and unit 127, which the 2-adic mechanism predicts to stay near 0.5; the mechanism whose control moves the mean toward 0.5 carries the effect, and the core-row split enters each control as a stratum. Then the rescaling hypothesis: rescaling each unit's maxima by its modeled width ratio restores exchangeability. Falsifier: a rescaled mean outside the hold band on cores and units this run did not use. The check needs its own prediction record before any rescaled score is read; the present 448 runs have been read and cannot test it.
