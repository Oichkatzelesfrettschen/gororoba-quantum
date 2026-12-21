# Results: the stage 3 candidate in TESS sectors 59 and 73

The candidate is neither confirmed nor excluded. No sector 59 peak above R59 reaches p73 at or below 0.001 in sector
73, which is X-2's noise prediction, and the sector 59 search recovers 11 of 16 injections at 0.72 e/s against the 12
that X-1 requires, so by the record's own rule the result is a bound only
([PREDICTIONS-blind-s19-candidate-cross-sector.md](PREDICTIONS-blind-s19-candidate-cross-sector.md)).

## Runs

- Data: [blind_s19_cross_data.py](blind_s19_cross_data.py) at 10fbe8c8f fetched the TESScut cutouts and built the dense
  family: 1,938,422 members, of which 1,938,365 hold the 1 px neighbour rule (57 fail), 1,290,942 reach the sector 73
  CCD 4 cutout and 558,391 the CCD 3 cutout. The probe's covering test of 3,000 orbits drawn from the family's envelope
  gives a nearest-member distance within 1 px for 58 percent, within 2 px for 99.7 percent, and at most 2.49 px (median
  0.92 px), so the trial set samples the family at about the kernel width. The sector 19 member at 33 au with
  zero offsets passes 0.096 px from (117, 1901) at the bin nearest t0.
- Search: [blind_s19_cross_search.py](blind_s19_cross_search.py) at 7ac78a766 on the compute workstation's GPU.
  Two defects surfaced on real data and were fixed before the sector 59 pass: three float64 copies of 1.9 million
  tracks overran 24 GB (the trials now merge int16 shift rows in member chunks, equal bit for bit to the old loop on the
  tests), and the cutout grid kept the orbit gap as all-NaN 3 h bins, so the orbit split fell after the first bin (the
  loader now drops those bins; the regression test fails before the fix and passes after).
- Inputs and outputs: [cross-sector/](blind-s19-candidate/cross-sector/) holds each directory's peaks, thresholds,
  injections, follow-ups, seeds, origin and provenance; [large-files.sha256](blind-s19-candidate/cross-sector/large-files.sha256)
  pins the cubes, times and family files that stay on the workstation.
- Seeds: the sector 73 random-track nulls take indices 1 (73-1-4, value 39523) and 10 (73-1-3, value 45280) of
  [draw-2026-12-21T032937Z.json](../anu_qrng/draw-2026-12-21T032937Z.json); index 0 seeds the CCD 3 null and indices 2
  to 9 the fast-mover permutations. The empirical random-path normalization of the search keeps stage 3's seed, as the
  record's method names it part of the detector.

## Sector 19 check (exploratory)

The same search on the sector 19 cutout puts the candidate at forward rank 1 at (117, 1901): normalized score 3.98,
orbit halves 2.21 and 2.36, against a reversed maximum of 3.27 over the same window (113,690 trials, 213 s). The run
before the empty-bin fix gave 3.64 with orbit 1 at 0 ([prior-uniform-bins](blind-s19-candidate/cross-sector/19-1-4/prior-uniform-bins/)).
The score sits below stage 3's 7.08. Hypothesis: the family's midpoints span only a few pixels in sector 19, so the
window centres on the candidate and its flux enters the random-path null and the reversed tracks; the
Gaussian kernel and the cutout background differ from stage 3's ePSF and mosaic as well. In sector 59 the midpoints
span columns 1290 to 1634, where the candidate's sector 19 flux plays no part.

## Sector 59 search

212,656 distinct trials over the dilated midpoints, 224 s. R59, the largest reversed score over the same trials and
pixels, is 5.0046.

| Rank | Score | Column, row | Orbit 1, orbit 2 | Reversed rank, score |
|---|---|---|---|---|
| 1 | 5.2624 | 1364, 1573 | 3.29, 2.00 | 1, 5.0046 |
| 2 | 5.1408 | 1569, 1560 | 2.84, 2.44 | 2, 4.9931 |
| 3 | 5.0639 | 1518, 1532 | 3.27, 2.03 | 3, 4.9269 |
| 4 | 5.0157 | 1305, 1583 | 2.41, 2.22 | 4, 4.9012 |

Four forward peaks clear R59 by at most 0.26, and the forward and reversed tails run side by side, as noise does.

## X-1: power

| Flux (e/s) | Recovered above R59 | Predicted |
|---|---|---|
| 0.72 | 11 of 16 | at least 12 of 16 |
| 0.36 | 1 of 16 | 2 to 12 of 16 |

X-1 fails at both fluxes. The 16 injections sit on evenly spaced members across the family, and the five misses at
0.72 e/s score 4.20 to 4.81. The injections into the sector 73 cubes that the record lists did not run; the follow-up's
power is therefore unmeasured.

## X-2: the sector 73 follow-up

For each peak above R59, the members whose sector 59 track passes within 1 px of the peak's track give their sector 73
tracks; the forced score along each is ranked against 1,000 random family-shaped tracks in the same cube.

| Peak | Sector 73 CCD 4 | Sector 73 CCD 3 |
|---|---|---|
| 1 | no member on the cutout | no member on the cutout |
| 2 | 15 members, smallest single p 0.068, p73 1.0 | no member on the cutout |
| 3 | nearest member only, p73 0.040 | no member on the cutout |
| 4 | no member on the cutout | nearest member only, p73 0.206 |

No peak reaches p73 at or below 0.001: X-2 holds. Peak 1, the strongest, has no sector 73 coverage at all, and peaks
3 and 4 rest on the single nearest member.

## Bound

Between 0.36 and 0.72 e/s the recovery rises from 1 of 16 to 11 of 16; a straight line through the two points crosses
one half near 0.61 e/s (two points, an interval rather than a fit). Stage 3's grid injections put the candidate at
about 0.5 to 0.65 e/s, where the same line gives a sector 59 recovery of about 0.3 to 0.57, before the Eddington
correction (WD81's matched-copy flux runs 1.57 times its photometric flux) lowers it further. A real body at the
candidate's flux would therefore have been missed in sector 59 at least 43 percent of the time, and a body found there still needed a
sector 73 member on silicon to confirm, so the non-detection multiplies the odds that the candidate is real by a
factor between about 0.43 and 1 (inference from two injection points).

## What would decide

- A joint stack: summing each member's normalized score over sectors 59 and 73 along its own tracks, with one trial
  factor for the family, gains up to about the square root of two in signal to noise over the sequential threshold and
  follow-up, which spends sector 73 on three peaks only.
- More sectors: a tess-point census of the family after sector 73 names the later sectors that hold it on silicon.
- Power in sector 73: injections into the 73-1-4 and 73-1-3 cubes measure what the follow-up can confirm.
