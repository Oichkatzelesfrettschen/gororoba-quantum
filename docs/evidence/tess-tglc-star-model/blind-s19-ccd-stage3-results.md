# Stage 3 blind search of sector 19 camera 1 CCD 4: results

Stage 3 reruns the full-CCD search of [blind-s19-ccd-results.md](blind-s19-ccd-results.md) with the detector of
[PREDICTIONS-blind-s19-ccd-stage3.md](PREDICTIONS-blind-s19-ccd-stage3.md): the stage 2 window residual less its top 30
temporal singular vectors per core (`V2k30`), the stage 2 matched filter and robust score, the fused Triton stack, and
peaks on the score normalized by an empirical random-path null. All four passes (reverse, forward, flux, grid) ran at
commit 333e93a1e over the 64 cores. Evidence: [blind-s19-ccd-stage3/](blind-s19-ccd-stage3/).

## Result

Stage 3 recovers 19521 Chaos on the blind trial grid, which stage 2 missed; this counts as a regression, not a blind
find, since the detector was chosen after stage 2's 12.69 miss was seen (S3-3). It finds no new object at the discovery
standard the prediction record sets. One uncatalogued peak clears the threshold by 0.065 and stays a candidate below that standard (below).

## Predictions

| Prediction | Measured | Verdict |
|---|---|---|
| S3-1: R3 between 5.5 and 9 | R3 = 7.013, core 1,2 at 305, 526, 30 au | holds |
| S3-2: flux recovery 2x at least 90, 1x at least 70, 0.5x at least 20 percent | 64/64, 77/128 (60 percent), 36/64 (56 percent) | 2x and 0.5x hold; 1x misses (60 against 70) |
| S3-2 falsifier: 1x at or below 54 percent | 60 percent | not met: the detector gains over stage 2 |
| S3-3: VS2, WD81 and Chaos above R3 (regression) | 17.52, 10.77, 10.03 | holds |
| S3-4: RW137 and 143991 below R3 | 5.47; no peak within 2 px | holds |
| S3-5: per-core reversed maxima vary less than stage 2's | coefficient of variation 0.049 against 0.061 | holds |
| G-1 ([grid record](PREDICTIONS-blind-s19-ccd-stage3-grid.md)): at each factor, 80 au recovers at most what 33 au does | 2x 16/16 against 15/16; 1x 14/32 against 30/32; 0.5x 1/16 against 9/16 | misses at 2x by one track (an edge track, column 85); holds at 1x and 0.5x |
| G-2: 2x at least 80 percent in every distance cell | 15/16 to 16/16 | holds |
| G-3: 1x between 40 and 90 percent | 100/128 (78 percent) | holds |
| G-4: 0.5x at most 30 percent | 14/64 (22 percent) | holds |
| Grid falsifier: under 10 points between 33 and 80 au at each factor | 50 points at 1x and at 0.5x | not met: distance sets completeness |
| SV-1 ([vetting record](PREDICTIONS-blind-s19-ccd-stage3-vetting.md)): VS2, WD81, Chaos segment-consistent | all three, 6 of 6 segments positive | holds |
| SV-2: the candidate is not segment-consistent | 6 of 6 positive, largest share 0.26 | misses |
| SV-3: at least one null control is not segment-consistent | both nulls 6 of 6, shares 0.27 and 0.28 | misses: the rule has no power here, so SV-2 decides nothing |

WD81 scores 10.77 on the normalized scale, beside Han et al.'s local S/N of 10.1 on the same body and sector
(arXiv 2611.18452, Table 2); stage 2's 14.62 sat at about 7.1 on its own core's empirical scale.

## Crossed flux grid

Recovered tracks per cell, threshold R3 (`injections-grid.tsv`); 1x is 1.43 e/s, about 1.57 times WD81's photometric
flux (0.91 e/s measured on its own track in this cube).

| Factor | 33 au | 45 au | 60 au | 80 au |
|---|---|---|---|---|
| 2x | 15/16 | 16/16 | 16/16 | 16/16 |
| 1x | 30/32 | 30/32 | 26/32 | 14/32 |
| 0.5x | 9/16 | 3/16 | 1/16 | 1/16 |

Median normalized score at 2x falls from 18.2 (33 au) to 11.5 (80 au). The stage 2 flux pass, which shares the window
median but has no temporal modes, recovers 1x at 60 au 38/64 and at 80 au 31/64; stage 3 recovers 49/64 and 28/64.
Stage 3 gains at 60 au; at 80 au the change, 31 to 28 of 64, lies inside binomial scatter (about 4 tracks). Two
mechanisms predict the fall with distance, and these data do not separate them (hypothesis): a slow track stays on a
pixel for more bins, so a temporal mode absorbs more of it; and beyond about 55 au a body lingers within 3 px across
the 1.5 to 5 day window, so the window median subtracts part of it (`tno2-forced-recovery.md`), in both stages. The
amplitude a copy at 80 au returns under the stage 2 and stage 3 backgrounds separates the two.

## Candidate

| Core | Column, row | Distance | v east, north (au/day) | snr | robust | Orbit split | tail expected |
|---|---|---|---|---|---|---|---|
| 0,7 | 117, 1901 | 33 au | 3.498e-3, 1.35e-4 | 7.078 | 6.44 | 4.12, 4.96 against 2.20, 2.35 | 0.35 |

The nearest catalogued body is 157 px away. The peak passes the orbit split and the segment test, and both null
controls pass the segment test as well. It sits in the corner core, 72 px from the left edge of the science area,
beside the one 2x grid miss (core 0,3, column 85); in stage 2 the same pixel ranks 74th in core 0,7 at a robust 8.00
(36.3 au), and that core's three strongest stage 2 peaks lie within 60 px of it. Three facts keep it below a discovery:

- With R3 the largest of 64 reversed maxima, a forward null peak clears it with probability about one half.
- 50 of the 64 reversed per-core maxima lie at 30 or 33 au, where the trial grid is densest (the track count grows
  about as the inverse cube of the distance), and the candidate lies there at 0.84 of the escape speed.
- No second sector supplies it; Han et al. list nothing else on camera 1-4 of sector 19, though their search admits
  only links across sectors.

A predicted position in sectors 59 or 73 needs an orbit that one 25-day arc does not fix; the candidate's row stays in
`admission.tsv` for a multi-sector search to test.

The admission table holds one more forward peak above R3 ([admission.tsv](blind-s19-ccd-stage3/admission.tsv) row 6;
[admit-summary.txt](blind-s19-ccd-stage3/admit-summary.txt) counts five): core 2,2 at 731, 717, snr 7.048 at 48.3 au,
5.23 px from the 17.52 recovery of 84922 (2003 VS2) in the same core. It fails the orbit split (orbit 2 scores 1.83
against 2.00 needed) and stays unvetted; its position beside VS2 marks it as a VS2 response on another trial
(inference from the 5.23 px separation, untested by a forced fit).

## Mechanisms found

- **The threshold is set by the nearest distance shells.** The reversed per-shell maxima (lower bounds, from each
  pixel's best trial) fall from 7.01 at 30 au to 5.3 to 6.3 beyond 58 au. A threshold per distance shell, from shell-wise
  reversed maxima the fused kernel can keep, would admit slower bodies at the same false-alarm rate.
- **The null tail is smooth, not transient.** Both null peaks spread over all six segments like real bodies, so the
  tail comes from structure that persists across the sector; a point-source shape test, not a time test, is the next
  discriminator.
- **A detected anchor scores above copies of its own flux.** WD81's median amplitude is 0.91 e/s while copies need
  1.43 e/s to match its score, in stage 1 (1x copies 7.1 to 12.8 against 13.72) and stage 2 alike; a body found because
  it was detected carries a positive noise draw.

## Deviations from the records

- The empirical null draws its 24 tracks with ANU QRNG seed 31426 (`NULL_TRACK_SEED`), not the seed 0 the record
  names, and leaves a pixel NaN below 64 pooled samples (bb5c2e52f). Two earlier seed-0 passes ran and were stopped:
  4 cores before the pooled buffer, and about 30 reversed cores at c2f62cbd6. Their outputs went to the trash unread,
  and only their timing and memory log lines were read.
- The grid pass and the vetting run postdate the stage 3 record and carry their own records, committed before they ran.
- `admit3` prints stage 2's NU-1 and KA-3 lines, which belong to the stage 2 record; stage 3 scores S3-1 to S3-5 here.

## Speed

20 to 35 s per core and pass on the RTX 4090 Laptop GPU with at most 8.1 GiB reserved, against 76 to 148 s for stage 2: one
pooled partial-sum buffer (c2f62cbd6) replaced chunk buffers of varying size that left 44 GiB reserved for 6.3 GiB
allocated. The four passes took 1 h 53 min.
