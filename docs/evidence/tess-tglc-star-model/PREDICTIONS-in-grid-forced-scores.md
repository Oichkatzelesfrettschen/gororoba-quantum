# Prediction record: forced scores of the in-grid catalogued bodies (P1, second half)

Committed before any forced score is computed. Phase P1 of the [search limits inventory](search-limits-inventory.md)
asks for forced scores of the 27 catalogued bodies that lie inside the trial grid; the
[floor-edge audit](floor-edge-audit-results.md) holds its first half.

## Inputs

- Bodies: the rows of [known-bodies-by-limit.tsv](search-limits/known-bodies-by-limit.tsv) with `inside_grid` true and
  `on_science` true, 15 on CCD 3 and 12 on CCD 4; 4 are recovered (470443 on CCD 3; (2010 WD81), 19521 Chaos and
  84922 on CCD 4).
- Data: the retained sector 19 camera 1 binned cubes on the workstation, CCD 3 under the V4 background and CCD 4 under
  the stage 3 background, with the stage 3 matched filter and per-pixel empirical null of the search.
- Tracks: the exact track is the body's pixel position at each bin from its JPL elements
  ([sb-ident-elements-ccd3.json.gz](search-limits/sb-ident-elements-ccd3.json.gz) and the CCD 4 file) through the
  Kepler propagation of [known_bodies_by_limit.py](search-limits/known_bodies_by_limit.py); the nearest trial is the
  grid trial whose track has the smallest largest miss to the exact track (the census's `mismatch_px`, 0.008 to 0.13
  px for these bodies).
- Score: the stage 3 snr of a track, the per-pixel normalized stack at the track's t0 pixel, the largest over the 3 x 3
  pixels about it.
- Null: each body's exact shift pattern placed at 1,000 random t0 pixels on the same CCD's science area, each at least
  10 px from every catalogued body's track, drawn with
  `qrng:docs/evidence/anu_qrng/draw-2026-12-21T200802Z.json#512` (CCD 3) and `#513` (CCD 4); a body's p is
  (1 + number of null scores at or above its score) / 1,001.
- Thresholds: R_s of the body's shell under CCD 3 V4 (6.047, 6.502, 6.615, 7.167); R = 7.013 on CCD 4 stage 3.

## Predictions and falsifiers

- FS-1, control: the nearest-trial score of each recovered body lies within 10 percent of its retained peak (470443
  8.353 under V4; WD81 10.766, Chaos 10.030, 84922 17.518 in CCD 4 stage 3). Falsifier: any of the four outside, which
  means the forced scorer does not reproduce the stage 3 statistic; every later prediction then stands untested.
- FS-2, grid loss: the exact-track score and the nearest-trial score differ by at most 0.5 for every body, since the
  misses lie below 0.13 px and the stack shifts by whole pixels. Falsifier: one body above 0.5, which makes the grid
  spacing a limit inside the grid.
- FS-3, consistency: every unrecovered body scores below its R at the nearest trial. Falsifier: one at or above R,
  a loss between the stack and the retained peak tables that the inventory does not list.
- FS-4, depth: the three unrecovered bodies with a predicted score of 7 or more (143991 9.7, (2018 RW137) 10.8, 757460
  7.9; the stage 2 formula 13.72 x 10^(-0.4 (V - 21.271))) score 0.25 to 0.85 times the prediction at the exact track,
  the range the four recovered bodies span (0.28 to 0.79), each at p at or below 0.01; of the bodies predicted at 2.5
  or less, at most 3 reach p at or below 0.01. Falsifier: one of the three at p above 0.05, which points at its flux or
  its track rather than the depth; or 4 or more faint bodies at p at or below 0.01, which puts the depth deeper than
  the stage 2 formula states.

## Reading

FS-1 gates the rest. FS-2 and FS-3 test the search between the stack and the tables; FS-4 tests the flux scale that
sets which catalogued bodies the search can see. Each body's row reports V, the predicted score, both forced scores,
the difference, p, its R and the verdict of each prediction it enters.

## Amendments before any score

Committed after a review of the record and before any forced score, null draw or real-data run.

- Null exclusion: a random t0 pixel is admitted when the null track lies at least 10 px from the track of every body of
  the slow tables ([blind-s19-ccd3/known-bodies.tsv](blind-s19-ccd3/known-bodies.tsv), 29 bodies, and
  [blind-s19-ccd/known-bodies.tsv](blind-s19-ccd/known-bodies.tsv), 24) at every bin, the tables the search and the
  floor-edge audit exclude. The full census is not the exclusion set, since its 5,808 on-science CCD 3 bodies, mostly
  main-belt tracks hundreds of pixels long, would leave little or no admissible area. The results report the admitted
  area.
- FS-1, control, replaced: each recovered body's retained peak trial (its `delta_au`, `v_east_au_day` and
  `v_north_au_day` in the peak table) force-scored at its retained pixel reproduces the table value to 0.01.
  Falsifier: any of the four off by more than 0.01, which means the forced scorer does not reproduce the stage 3
  statistic; every later prediction then stands untested. The nearest-trial score of each recovered body against its
  retained peak is reported as a measurement, since the retained peak is the largest over trials and pixels and the
  nearest trial is one fixed trial.
- A body whose track lacks the search's minimum coverage is reported as untested and enters no count.
- FS-4: one of the three bodies predicted at 7 or more with p above 0.01 and at or below 0.05 reads inconclusive for
  that body, neither holding nor falsifying.
- (2018 RW137) has a retained stage 3 peak of 5.470 (rank 27 in its core), so its scores replay a value the search
  already holds.

## Shell 1 stamps

Committed before the stamps run. The floor-edge audit found 3 uncatalogued V4 shell 1 cores at or above R_1 (5,0 with
two rows, 4,7 and 0,1; margins 0.09 to 0.15), no excess under exchangeable passes. [blind_s19_ccd3_shell_stamps.py](blind_s19_ccd3_shell_stamps.py)
stamps each row on its trial track in the forward cube with the shape step of the variant passes.

- ST-1: every row is null-like (sigma above 0.69 px), as 63 of the 64 reversed per-core maxima are (98.4 percent,
  blind-s19-ccd3 shape probe under V4), against 72.7 percent of recovered injections. Falsifier: a row with sigma at
  or below 0.69 px and a centroid offset under 1 px, which sends that peak to orbit vetting as a candidate; one such
  row among four is also the chance a reversed maximum has of being point-like (about 0.06), so it alone does not
  establish a source.
