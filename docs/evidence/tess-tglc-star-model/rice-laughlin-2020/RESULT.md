# Forced reads at the sector 19 candidates of Rice and Laughlin 2020

The reader confirms none of the eleven candidates. It calls five "contradicts" (11, 12, 13, 14, 15), six
"undecided" (7, 8, 9, 10, 16, 17) and none "cannot reach". At all eleven, every injected copy of the
published flux scores above the published place (53 injections), and 51 of the 53 also score above every
uninjected control but the forward one at their own translate. The published places rank like their controls: mean mid-rank 0.480 over eleven
candidates, two-sided p 0.82. The second statement lies outside the verdict rule and moves no verdict.

The record is [PREDICTION.md](PREDICTION.md); `python rice_laughlin_forced.py table tables --check`
recomputes the tables below from `tables/scores/`. The rows of `tables/published.tsv` are the sector 19
rows of table 2 of Rice and Laughlin 2020, arXiv:2010.13791v4.

## Verdicts

S is the forced score, K the number of controls, b the controls at or above S.

| Number | au | V | S | control median / max | b / K | level | reach | injected median | verdict |
|---|---|---|---|---|---|---|---|---|---|
| 7 | 106.7 | 20.74 | 3.24 | 3.22 / 4.30 | 4 / 9 | 1/2 | 1.00 | 13.70 | undecided |
| 8 | 107.1 | 22.02 | 1.84 | 1.69 / 2.46 | 3 / 9 | 2/5 | 0.75 | 5.67 | undecided |
| 9 | 201.7 | 21.77 | 2.22 | 1.90 / 4.01 | 4 / 13 | 5/14 | 1.00 | 7.24 | undecided |
| 10 | 91.5 | 21.89 | 3.19 | 3.15 / 4.05 | 4 / 11 | 5/12 | 1.00 | 7.39 | undecided |
| 11 | 162.1 | 21.92 | 2.02 | 2.34 / 3.11 | 10 / 13 | 11/14 | 1.00 | 6.47 | contradicts |
| 12 | 126.0 | 21.85 | 1.85 | 2.44 / 4.58 | 12 / 13 | 13/14 | 0.83 | 7.25 | contradicts |
| 13 | 98.0 | 21.96 | 2.69 | 2.78 / 3.23 | 6 / 11 | 7/12 | 1.00 | 6.73 | contradicts |
| 14 | 81.8 | 22.23 | 3.28 | 3.61 / 4.05 | 3 / 5 | 2/3 | 1.00 | 5.56 | contradicts |
| 15 | 119.9 | 21.91 | 2.27 | 2.72 / 3.34 | 9 / 11 | 5/6 | 1.00 | 7.50 | contradicts |
| 16 | 91.7 | 22.04 | 3.11 | 2.81 / 3.97 | 4 / 11 | 5/12 | 1.00 | 7.00 | undecided |
| 17 | 85.6 | 22.20 | 3.13 | 2.74 / 3.88 | 3 / 11 | 1/3 | 1.00 | 6.28 | undecided |

The PCA rows whose place or distance differ: 8 scores 1.28 (level 11/12), 9 scores 0.67 (level 1), 10
scores 4.13 (level 1/14, above all its controls), 14 scores 3.27 (level 1/2). No PCA row carries a
verdict or a reach.

## Predictions

| | Prediction | Measured | Outcome |
|---|---|---|---|
| P1 | at most two "confirms"; four or more count against | none | held |
| P2 | two-sided p above 0.05 | p = 0.82, mean mid-rank 0.480 | held |
| P3 | candidates 9 and 11 "cannot reach"; reach 0.8 at either counts against | reach 1.00 at both | failed |
| P4 | reach 0.8 or more at 10, 13, 14, 16, 17 | 1.00 at all five | held |

P3 fails: the three-day window of V4 leaves a source of 0.8 to 1.0 px per day detectable at the published
flux, with injected medians 7.2 (candidate 9) and 6.5 (candidate 11) against control maxima 4.0 and 3.1.

## Reading the verdicts

- "contradicts" asks for S below the median of the controls, which a place without a source meets about
  half the time. The injected scores carry the depth: at candidate 7 the four copies score 13.0 to 13.9
  and the published place 3.24. The rule calls 7 "undecided" because S exceeds the control median by less than 0.03.
- The reading rests on the stated epoch of the published places (JD 2458838.92) and on their distances. A
  place that holds at another time puts the source outside the 2 px family. No alternative epoch was read.
  The next discriminating check is a predicted read at the authors' own frame times or astrometry.
- The family holds bound velocities. At candidates 11 and 12 the nearest bound velocity misses the
  published shift by 4.7 and 3.6 px (other poly rows: under 0.7 px), so their published motion lies
  outside the family at the published distance, or the published shift follows another convention.
- The sign of the published shift against the physical track is -1 at nine candidates and +1 at 14 and 17.
- Candidate 14 has two forward translates and five controls, under the three translates the fallback rule
  aims for: its smallest level is 1/6. The fallback (translate rule on the track of the published velocity)
  holds at 10, 13, 14, 16 and 17, and the family rule at the others (`tables/crosscheck.tsv`).
- The published magnitudes come from the authors' calibration, and the TESS band is not V. A verdict
  concerns a source of that flux, not a different one.

## Run

Each candidate took 51 to 125 s on an RTX 4070 Ti, with at most 2.0 GiB of card memory reserved. The NumPy
null maps differ from `empirical_null` on the card by at most 1.3e-7, with equal masks. No control was
dropped for coverage, no tile holds a pixel off the science area, and the published places had coverage in
every member.

## Provenance

- MAST TESScut, sector 19: eleven 84 x 84 px tiles, 163,137,858 or 163,137,860 bytes each, 1,794,516,456
  bytes in all, fetched 2026-12-27T02:26:49Z to 02:29:01Z. Bytes, sha256, query and times:
  `tables/provenance.tsv`. The first request follows the prediction commit (02:26:39Z). The time printed
  inside the prediction record reads one minute later than its own commit; the commit time governs.
- ESA Gaia archive, `gaiadr3.gaia_source`, one cone of radius 0.67 deg per tile:
  `tables/cones.tsv`. The service answered some requests with HTTP 503, and the cones were requested
  again.
- JPL Horizons, TESS (-95) heliocentric ICRF vectors, hourly over BTJD 1815 to 1842: 84,898 bytes, sha256
  `9f78be211951e6ce30a568b83ab4db5d820f06eb43115b5ad36c1f0e79ece064`, fetched 2026-12-27T02:26:16Z.
