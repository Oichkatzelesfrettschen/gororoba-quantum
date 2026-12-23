# Wide cross-sector family: sampled pattern-class census predictions

Written 2026-12-23T05:02:34.662Z, before any run of [blind_s19_ccd3_pattern_census.py](blind_s19_ccd3_pattern_census.py) on a real family.
The record answers the amendment "Amendments before any score: family size" of
[PREDICTIONS-blind-s19-ccd3-cross-sector-wide.md](PREDICTIONS-blind-s19-ccd3-cross-sector-wide.md): the wide family
(about 1.0e11 admitted members, about 3.3e10 tested in both sectors) is scored only by a pattern-stack scorer, and a
projected wall time above 7 days on the GPUs available returns the wide record to the owner before any score.

## Quantity and bound

A pattern-stack scorer computes one correlation image per distinct shift-normalized pattern (the rule of
[the narrow census](blind-s19-ccd3-narrow-census-results.md)): the per-bin rounded offset from the member's first
covered bin. One image of a strip of A pixels over its bins costs about A / 1,000 member gathers of the 1,000
realizations, so the break-even class size is k* = A / 1,000 (about 90 for a 90,000-pixel strip). The cost of a class of
size k under the best mix of images and gathers is at least min(k, k*) >= k k* / (k + k*), which is convex in k, so by
Jensen's inequality over a uniformly chosen member the gain over gathers alone is at most

R <= (K_w + k*) / k*,  K_w = sum_c k_c^2 / N,

the class size a uniformly chosen member sees. A per-member neighborhood image (t0 +- 64 px) would lower k* to about 18
(inference); the record reports R at both k* = A / 1,000 and k* = (2 x 64 + 1)^2 / 1,000 = 16.6.

The 7-day stop on two GPUs allows 1.2e6 s against the gather route's 5.7e7 s (1.7e-6 s a member a realization, 3.3e10
members, 1,000 realizations), so a pattern-stack route needs R >= 48.

## Estimator

Per slab, draws uniform in the unit cube widened by half a lattice cell, rounded to the slab lattice, hit each lattice
point of the cube with probability q = |det G| / volume; draws outside the cube, the affine prefilter, the sector 19
admission or both later sectors are dropped as enumerate_slab drops them, so the distinct survivors are an
independent-inclusion sample with pi = 1 - (1 - q)^M. Horvitz-Thompson weights 1 / pi give unbiased estimates of N and of
sum_c k_c (k_c - 1); K_w is their ratio plus one, with a Poisson bootstrap over sampled classes for its 95 percent
interval. Synthetic check (classes of known sizes, Bernoulli sampling, before this record): true K_w 3.00 read as 2.93
(interval 2.64 to 3.22) at p = 0.01, true 200.5 read as 202.6 (191.8 to 214.9).

Seeds: draw docs/evidence/anu_qrng/draw-2026-12-23T045805Z.json, index 0 (narrow sampling), 1 (narrow bootstrap),
2 (wide sampling), 3 (wide bootstrap).

## Run 1: calibration on the narrow family

Inputs: the narrow family directory (79,629,356 members, one slab, strips 59-1-4 and 73-1-3) at inclusion rate 2e-3,
with `--family`, which also hashes every family member to give the exact K_w.

Pass: every sampled point lies in the family's key set (sampled_in_family_keys equals the sampled members and the
generators equal the family's), n_hat lies within 5 percent of 79,629,356, and the exact K_w of each strip lies inside the
sampled 95 percent interval. Against: any of the three fails, and the wide run does not start until the cause is found.

## Run 2: the wide family

Inputs: the four wide strips, the wide record's field and Horizons tables, rate 2e-4 a lattice point for slabs 2 to 6
and 2e-5 for slab 1 (slab 0, 7 and 8 have no admitted member or are infeasible, sizing.json), the GPU memory fraction
of the scorer.

Prediction: K_w per strip lies between 1.5 and 30. Mechanism (inference): position_half 1.0 px against a lattice step
of 0.7 px adds two translation-like axes with a few points each, so classes grow by a small factor over the narrow
family, whose class histograms put most members in classes under 10. Then R < 2 on every strip at k* = A / 1,000 and
R < 3 at k* = 16.6, far below 48: the projected wall time exceeds 7 days and the wide record returns to the owner
before any score, as its stop condition states.

Against: a strip with the upper end of its K_w interval at or above 48 k* - k* (4,300 for a 90,000-pixel strip, 780 at
k* = 16.6) keeps the pattern-stack route open on that strip, and the scorer is built and timed before any decision.

Runtime ceiling: one timed slab at a tenth of the rate first; the full wide run gets a deadline of three times the
projection from that unit and at most 2 hours.

Label: exploratory measurement of a cost; it tests no detection claim.


## Amendment before the calibration run (2026-12-23T05:12:29.498Z)

Written after the smoke unit (narrow family, rate 2e-4, draw indices 4 and 5, no `--family`: 15,750 sampled members
against 15,926 expected, K_w 4.2 and 4.8 from 5 and 6 sampled pairs) and before the calibration or any wide run.

- Population. The gather cost and the R >= 48 line count members tested in both later sectors (3.3e10), while the family
  rule keeps members tested in either. Each strip now reports K_w over both populations; the decision lines of run 2
  read the both-sector K_w, and the either-sector K_w is reported beside it.
- Calibration checks added: the exact pass's largest class and distinct class count per strip match the retained shift
  census (largest 107 and 270; distinct 48,754,919 and 39,808,723 for 59-1-4 and 73-1-3), since the exact K_w shares
  the sampled pass's pattern rule. A generator mismatch reports its largest difference, and the key-set check decides.
  An exact K_w outside the sampled interval on one strip (about one run in ten for two strips by chance) is redrawn with
  fresh draw indices before it counts against the sampler.
- Slabs run one at a time (`--slabs`), each printing q and its draw count before drawing, with a draw ceiling, so slab
  0 (no Halton admit, unknown cell count) runs only after its draw count is read.

## Amendment before the wide run (2026-12-23T06:33:19.980Z)

Written while the calibration's exact pass runs and before any wide run, after three host-memory failures of the
calibration at the 2 GB line below which the workstation's heavy-job lease does not apply (the lease was held by other
sessions' gates): the exact pass keeps its hashes on the GPU, membership uses binary search on the mapped keys, and
tracks come back 4,096 members a batch.

- The wide run keeps its rates (2e-4 a lattice point for slabs 2 to 6, 2e-5 for slab 1) and adds `--on-device`, which
  computes the sampled moments and the bootstrap terms on the GPU. A same-seed rerun of the narrow sample (draw index 0,
  `--on-device`, no `--family`) must reproduce the calibration's sampled K_w per strip to 1e-9 relative before the wide
  run counts; tests/test_tess_blind_s19_ccd3_pattern_census.py matches the two paths on a fixed family.
- Slab 0 is excluded: its generators give q = 5.6e-156 (draw ceiling refused it before any draw, indices 9 and 10), and
  sizing.json records 0 of 400,000 Halton points admitted there. A pattern class that spans slabs is counted, since the
  wide run pools slabs 1 to 6 in one process.
- Timed unit: slab 3 alone at 2e-5 (indices 15 and 16), then the full run with indices 2 and 3 and a deadline of three
  times the projection from the unit, at most 2 hours.
- Seed correction (2026-12-23T06:58:01.762Z): the first draw holds 16 values (indices 0 to 15), so the timed unit takes indices 0 and 1 of docs/evidence/anu_qrng/draw-2026-12-23T065801Z.json; the full wide run keeps indices 2 and 3 of the first draw.
- Rates and memory (2026-12-23T07:02:51.563Z): the first full launch (indices 2 and 3) stopped in slab 1 before any
  member was hashed, because the 1.13e9 draws of slab 1 kept every prefilter pass on the host; admission now runs per
  draw chunk on the GPU and keeps admitted points alone. From the slab 3 unit (19.5 M draws and 1.38 M members in 91 s)
  the recorded rates project past the 2-hour ceiling, so the wide run takes 1e-4 for slabs 2 to 6 and 1e-5 for slab 1,
  with draw indices 0 and 1 of docs/evidence/anu_qrng/draw-2026-12-23T065801Z.json replaced by indices 2 and 3 of it
  (the stopped launch consumed 2 and 3 of the first draw). The decision lines do not change.
- Host memory (2026-12-23T07:18:11.073Z): at 1e-4 slab 2 alone admits about 1.2e7 lattice points (580 MB of coordinates and 580 MB of parameters before the deduplicating copy), past the 2 GB line, and the workstation lease stayed with another session's gate. Two launches on indices 2 and 3 of the second draw stopped in slab 2 with no member hashed. The wide run takes 2e-5 for slabs 2 to 6 and 1e-5 for slab 1 on indices 4 and 5 of that draw; the slab 3 unit at 2e-5 already held 56 to 519 sampled pairs per strip, and the decision lines do not change.
