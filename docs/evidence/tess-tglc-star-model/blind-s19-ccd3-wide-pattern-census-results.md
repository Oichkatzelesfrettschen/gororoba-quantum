# Wide cross-sector family: sampled pattern-class census results

Predictions: [PREDICTIONS-blind-s19-ccd3-wide-pattern-census.md](PREDICTIONS-blind-s19-ccd3-wide-pattern-census.md),
committed before the calibration and before every wide run, with five amendments and corrections, each written before the
run it governs.
Script: [blind_s19_ccd3_pattern_census.py](blind_s19_ccd3_pattern_census.py). Retained outputs:
[calibration](blind-s19-ccd3-wide-pattern-census-calibration.json), [slab 3 timing
unit](blind-s19-ccd3-wide-pattern-census-unit.json), [device parity](blind-s19-ccd3-wide-pattern-census-device-parity.json)
and [wide run](blind-s19-ccd3-wide-pattern-census-wide.json). All four ran on the workstation RTX 4090 Laptop GPU under a
2 GB host-memory scope. [blind-s19-ccd3-wide-sizing.json](blind-s19-ccd3-wide-sizing.json) is the wide record's sizing
output (cube volume over |det G| times a Halton admitted fraction, 400,000 points a slab); the scratch step that wrote it is
not retained.

## Verdict

The wide record's stop condition holds: no mix of one correlation image per shift-normalized pattern and per-member
gathers brings the wide score inside 7 days on two GPUs, so the wide record returns to the owner before any score. A
scorer of another decomposition (per-bin partial sums, say, which the narrow census left unmeasured) lies outside this
bound. The verdict covers slabs 1 to 5, the slabs the census sampled and the slabs the scorer of that run built (its
prefilter model was NaN in slab 6 and dropped it as well).

- The members tested in both later sectors number 8.86e10 (sector 59 strips) and 8.86e10
  (sector 73 strips). The record's 3.3e10 came from sizing.json, so the merged gather route costs 2.03e7 s
  (2.29e-7 s a member a realization, 1,000 realizations), about 117 days on two GPUs of equal rate.
  Inside 7 days the merged unit would have to fall 16.8 times, to 13.6 ns. Of its 229 ns the gather takes 144 ns,
  and the tracks, leave-one-out and maxima take 79 to 85 ns a member a realization on slabs 2 to 4; a pattern stack
  shares none of the latter, so no gain over the gather alone reaches the line.
- Over members tested in both sectors, the largest gain any mix of per-pattern images and gathers can reach is
  1.143 with strip-wide images. With per-member
  (2 x 64 + 1)^2 neighborhood images it is 7.92 on the best strip (73-1-4), and 8.30 at the
  upper end of its K_w interval. Applied to the gather term alone, the pattern-stack unit is then at least
  85 + 144 / 8.30 = 102 ns and its wall time at least 52 days on two GPUs, 7.5 times over the line.

## Correction of the cost unit

Corrected on 2026-12-23. The figures above first used 1.7086e-6 s a member a realization, the merged scorer timed at 11
columns (10 shifts and the data column) on 17,108 members, which spreads the per-member track cost over 11 columns
where the null spreads it over 1,001. Timed at 1,001 columns on the wide strips the merged scorer costs 2.21e-7 to
2.29e-7 s, of which 144 ns is the gather ([the fused scorer record](blind-s19-ccd3-wide-fused-scorer.md)). The
figures now use 2.29e-7 s and apply the gain bound to the gather term alone; the first figures were 1.51e8 s, 876 days,
a needed gain of 125, at least 105 days, and K_w lines of 2,063. The stop condition for a pattern-stack scorer holds on
slabs 1 to 5 at a margin of 7.5 times: the per-member terms outside the gather already exceed the 13.6 ns a 7-day wall
allows, so no K_w reaches the line. A fused route that removes those terms lies outside the bound; its timing units are
in that record.

## Calibration on the narrow family (pass)

The narrow family holds 79,629,356 members. The generator check compares two calls of the same cs.generators, so it
detects drift between the family build and the sample, not a wrong generator; the independent evidence is the exact pass
against the retained census. Inclusion rate 2e-3, draw docs/evidence/anu_qrng/draw-2026-12-23T045805Z.json
indices 0 and 1. Every check the record names passes:

- Sampled set: 158,865 sampled members, all in the family's key set, with generators equal to the family's to the bit.
  n_hat = 79,511,913 (0.15 percent below the family).
- Exact pass against the retained shift census: 48,754,919 and 39,808,723 distinct classes, largest 107 and 270, for
  59-1-4 and 73-1-3. These equal the counts of [the narrow census](blind-s19-ccd3-narrow-census-results.md).
- Exact K_w inside the sampled 95 percent interval: 59-1-4 has exact 3.450 against sampled 3.621 (3.363 to 3.912); 73-1-3
  has exact 5.298 against sampled 5.335 (5.013 to 5.606).

A same-seed rerun with the moments on the device ([device parity](blind-s19-ccd3-wide-pattern-census-device-parity.json))
reproduces the sampled K_w of both strips: 3.6211934619712065 against 3.6211934619712074 for 59-1-4, and
5.335050725567765 against 5.335050725567766 for 73-1-3. The calibration run, exact pass included, took 1,904 s.

## Wide run

Rates, as amended before the run: 1e-5 for slab 1 and 2e-5 for slabs 2 to 6, on draw
docs/evidence/anu_qrng/draw-2026-12-23T065801Z.json indices 4 and 5. Slab 0 is excluded: q = 5.6e-156, and 0 of 400,000
Halton points admit there. The run took 355 s and sampled 3,899,661 members.

| Slab | Rate | q | Draws | Prefilter passes | Admitted | Members | Members (estimate) |
|---|---|---|---|---|---|---|---|
| 1 | 1e-5 | 1.766e-14 | 566,378,582 | 6,386,297 | 534,921 | 206,638 | 2.07e10 |
| 2 | 2e-5 | 2.827e-13 | 70,749,205 | 5,769,682 | 2,277,698 | 1,804,402 | 9.02e10 |
| 3 | 2e-5 | 1.025e-12 | 19,519,401 | 3,139,327 | 1,562,266 | 1,381,759 | 6.91e10 |
| 4 | 2e-5 | 2.132e-12 | 9,382,425 | 1,056,781 | 528,696 | 453,263 | 2.27e10 |
| 5 | 2e-5 | 6.090e-12 | 3,284,279 | 301,516 | 75,113 | 53,599 | 2.68e9 |
| 6 | 2e-5 | 8.355e-13 | 23,938,611 | 0 | 0 | 0 | 0 |

| Strip | Pixels | Sampled | N (estimate) | K_w (95%) | Sampled, both sectors | N, both | K_w, both (95%) | Pairs, both | R strip | R box |
|---|---|---|---|---|---|---|---|---|---|---|
| 59-1-3 | 280,466 | 123,250 | 6.16e9 | 6.68 (2.62 to 10.74) | 37,940 | 1.90e9 | 6.27 (1.00 to 14.18) | 2 | 1.022 | 1.38 |
| 59-1-4 | 507,904 | 2,076,137 | 1.04e11 | 43.77 (40.83 to 46.42) | 1,733,745 | 8.67e10 | 43.05 (39.99 to 46.34) | 729 | 1.085 | 3.59 |
| 73-1-3 | 815,104 | 1,180,222 | 5.90e10 | 56.41 (52.51 to 60.57) | 743,906 | 3.72e10 | 66.60 (60.01 to 72.66) | 488 | 1.082 | 5.00 |
| 73-1-4 | 804,864 | 2,291,737 | 1.25e11 | 199.33 (190.79 to 209.23) | 1,027,779 | 5.14e10 | 115.23 (109.78 to 121.56) | 1174 | 1.143 | 7.92 |

The 95 percent interval is a Poisson bootstrap over the sampled classes with two or more members. A large class that the
sample caught once or not at all enters no draw, so the interval bounds the K_w of the classes seen, and its upper end
rests on few pairs where few were sampled (2 for 59-1-3 in both sectors). The decision carries a margin against that
limitation: at the measured unit no K_w reaches the line, since the terms outside the gather exceed the 13.6 ns budget
(at the first unit the line was K_w = 2,063, 17 times the largest upper end). A sample with no
class of two members reports no upper end.

R strip and R box are the bound (K_w + k*) / k* over members tested in both sectors. The bound follows from Jensen's
inequality on the per-member cost k* / (k + k*), which is convex in k; the prediction record attributes the convexity to
the class cost k k* / (k + k*), which is concave, and the bound itself is unchanged. k* is the strip's pixel count divided
by 1,000 for strip images, and 16.6 for neighborhood images.

## Against the prediction

- K_w (prediction 1.5 to 30). Missed on three of four strips: the both-sector K_w reads 6.3, 43.1, 66.6 and 115.2. The
  largest sampled class still holds at most 4 members. Large K_w arises because a sampled pair stands for (1 / p)^2
  member pairs. The mechanism the record gave (translation-like axes with a few points each) understates how often wide
  members share a rounded shape.
- Gain bound (prediction R < 2 for strip images, R < 3 for neighborhood images). The strip prediction holds (at most
  1.14). The neighborhood prediction misses (up to 7.9).
- Decision (against condition: a strip whose upper K_w reaches 4,300, or 780 with neighborhood images). Not met; the
  largest upper end is 121.6, 6.4 times under the pre-registered 780. The stop condition holds as predicted.
  The 780 line rests on the record's member count and the 1.7086e-6 s unit; at the census count and the measured unit
  no K_w reaches the line (see the correction).

## Open items

- Family size. The census estimates 8.9e10 members tested in both sectors and 2.05e11 in either, against sizing.json's
  3.34e10 and 1.03e11. On the narrow family the two agree (sizing 79.61 M, census 79.51 M, family 79,629,356). Per wide
  slab the census count of sector 19 admitted lattice points (admitted draws over the rate) departs from sizing's
  members_est by a factor that varies from slab to slab:

  | Slab | Census | sizing.json | Ratio |
  |---|---|---|---|
  | 1 | 5.35e10 | 1.78e10 | 3.01 |
  | 2 | 1.14e11 | 4.14e10 | 2.75 |
  | 3 | 7.81e10 | 2.26e10 | 3.45 |
  | 4 | 2.64e10 | 1.25e10 | 2.11 |
  | 5 | 3.76e9 | 3.62e9 | 1.04 |

  Hypothesis: the wide lattice is coarse along two axes (generator steps of 1.59 and 2.00 in slab 3, in a cube of width
  2), so neither cube volume over |det G| nor a continuum admitted fraction counts its points; the census samples the
  lattice points themselves. The check that separates the two: count the slab 3 lattice points along those axes and
  their admitted fraction against the continuum fraction. Settled by [the member count](blind-s19-ccd3-wide-member-count-results.md):
  on slabs 1 to 4 the lattice holds one center plane of those axes, the plane count equals the census to 3 percent on every
  slab, and the census count stands.
- Slab 6 (55 to 80 au) went unsampled, not empty. The affine prefilter model of blind_s19_ccd3_cross_score.py was NaN
  there at the run's commit: the slab center has no feasible radial velocity, and only 46,125 of 100,000 Halton points of
  the slab have finite parameters. So every prefilter comparison failed. A Halton check (exploratory, output not retained) admits 961 of 100,000 points in slab 6. enumerate_slab
  and family_cmd use the same model, so a wide family build would have dropped slab 6 without a message; sizing.json's Halton points
  of slab 6 reach no sector 73 strip (0 of 3,822 admitted). If the slab held 3 / 3,822 of its 5.4e9 estimated admitted
  points in both sectors (the 95 percent rule-of-three bound), all in one class, the both-sector K_w of 73-1-4 would read
  at most about 460, under the 2,063 the neighborhood bound needed at the first unit, and at the measured unit no K_w
  reaches the line; that bound rests on the continuum sizing, which the family-size item questions, and the verdict
  stays scoped to slabs 1 to 5. The census refuses a slab whose model is not finite, at first through its own
  require_finite_model and now through the scorer's prefilter_model, which raises before it; the retained wide output
  predates both. The scorer's fix, after which the model is finite in slab 6, and the slab's
  count are in "Slab 6 prefilter" below.

## Replay

Each output names its seeds; the commit and arguments that produced it follow. S is the wide record's scratch root (the
strip cubes and score/ beside them), and every run adds `--seed` and `--boot-seed` as the Seeds table gives them.

| Output | Commit | Arguments |
|---|---|---|
| calibration | 2df6fb22a | `S S/score/size-narrow OUT --space narrow --rate 2e-3 --family` the narrow family build |
| device parity | f5512173c | the calibration's arguments and `--on-device` |
| slab 3 unit | 2ee0d3bb1 | `S S/score/size-wide OUT --space wide --rate 2e-5 --slabs 3 --on-device` |
| wide | 5226cd422 | `S S/score/size-wide OUT --space wide --rate 2e-5 --slab-rate 1=1e-5 --slabs 1,2,3,4,5,6 --on-device` |

The retained wide output holds no slab 6 point, so its replay names `--slabs 1,2,3,4,5`. The scorer's prefilter model is
finite in slab 6 since the section below, so the census accepts that slab, and a run that names it samples new points.

## Slab 6 prefilter

### Prediction, 2026-12-25, before the run on the retained strips

The affine prefilter of blind_s19_ccd3_cross_score.py now takes an infeasible slab center with zero radial velocity, as
the lattice generators do. The run is `blind_s19_ccd3_prefilter_check.py S S/score/size-wide OUT` with 200,000 Halton
points a slab.
- Slab 6 has an infeasible center, a finite model, and no admitted point beyond the 1.5 px prefilter radius.
- Its largest affine error over admitted points stays below the 0.5 px slack. The lost radial response is about 0.06
  px: at most 6.6e-3 au/day over 12.5 days changes a distance of 55 au by 0.15 percent, on a parallax of about 38 px.
- No admitted slab 6 point is tested in sector 73, as in blind-s19-ccd3-wide-sizing.json (0 of 3,822).
- An admitted point beyond the radius, or a non-finite model, rejects the change. A slab 6 point tested in sector 73
  reopens the scope of the verdict above, which covers slabs 1 to 5.

### Prediction for the lattice count, 2026-12-25T07:58:32Z, before its run

[blind_s19_ccd3_wide_member_count.py](blind_s19_ccd3_wide_member_count.py) counts the admitted lattice points of slab 6
plane by plane: `S S/score/size-wide --space wide --slabs 6 --samples 200000 --out OUT`. It reads the generators and the
admission test, and no prefilter. The lattice spans 2.06 and 7.47 planes along generator axes 3 and 4, 21 planes in all.
- Along axis 3 the center plane holds the cube but for its corners, as on slabs 1 to 4, so the count exceeds the
  continuum estimate (5.37e9 in blind-s19-ccd3-wide-sizing.json) or equals it: 4.8e9 to 1.33e10, a ratio of 0.9 to 2.5.
- The planes at -1 and 1 along axis 3 hold under 1 percent of the count.
- A count outside that range rejects the single-plane reading for slab 6.

### Result

The prefilter keeps each of the 1,893 sampled admitted points of slab 6, as predicted. The slab holds an estimated 5.3e9
admitted lattice points that a wide family build would have dropped without a message. That count lies in its registered
range, and the excess over the continuum that the prediction's reasoning allows for does not appear: the ratio is 0.98
to the sizing's 5.37e9 and 0.99 to the check's own 5.32e9, with a standard error of 0.01. The continuum over the count
is the size of the admitted region along the coarse axes in lattice steps: about 1.02 on slab 6, against 0.29 to 0.48 on
slabs 1 to 4. Inference, unchecked by a run: the region is about one step wide along axis 3, so its one plane counts it
without excess. The registered upper end, 1.33e10, is 2.5 times 5.32e9; 2.5 times the 5.37e9 that the prediction names is
1.34e10.

| Item | Predicted | Measured |
|---|---|---|
| Slab 6 center, model | infeasible, finite | infeasible, finite |
| Admitted points beyond the 1.5 px radius | 0 | 0 of 1,893 (largest reach 1.064 px); 0 on every other slab |
| Largest affine error | below 0.5 px | 0.082 px; 0.026 to 0.053 px on slabs 1 to 5 |
| Admitted slab 6 points tested in sector 73 | 0 | 0 of 1,893, beside 0 of 3,822 in blind-s19-ccd3-wide-sizing.json; 262 are tested in sector 59 |
| Admitted lattice points of slab 6 | 4.8e9 to 1.33e10 | 5.26e9 (standard error 0.06e9), 0.98 of the 5.37e9 in blind-s19-ccd3-wide-sizing.json |
| Members the family build would keep in slab 6 (tested in sector 59 or 73) | not predicted | 7.3e8 (standard error 0.4e8), an estimate: 5.26e9 times 262 / 1,893; no family was built |
| Share of the planes at -1 and 1 along axis 3 | under 1 percent | 0: neither plane holds a sample inside the cube |

- Outputs: [the prefilter check](blind-s19-ccd3-wide-prefilter-check.json) and
  [the lattice count](blind-s19-ccd3-wide-member-count-slab6.json), both on the CPU path.
- With 0 of 1,893 and 0 of 3,822 points in both later sectors, slab 6 adds no member to the two-sector score that these
  samples can see. Both are Halton samples of one cube, and the step that wrote the sizing is not
  retained, so they may share points and count as one line of evidence. The rule-of-three bound of the slab 6 item above
  stands on the larger set.
- The verdict above keeps its scope of slabs 1 to 5. The wide record is closed, and no wide score has run.
- Slab 0 (15 to 20 au) has a second defect that changes no result. A corner probe lies so far off a strip that the pixel
  polynomial grows past any use. On the CPU path of this check it overflows, the generators are not finite, and the slab
  has no lattice count (`generators_finite` is false). The earlier GPU runs read finite and meaningless values from the same
  probe: 1.8e155 cells in blind-s19-ccd3-wide-sizing.json, and q = 5.6e-156 in the census. The slab admits 0 of 200,000
  points here and 0 of 400,000 in the sizing. Generators that are not finite now stop the family build of a slab with
  admitted points, the member count and the census, and the check counts such points as lost. Finite and meaningless
  generators stay possible, and the census's draw ceiling is the test that refused them.

## Seeds

Every seed is one value of an ANU QRNG draw under docs/evidence/anu_qrng/, used once for one question; each row is a
`reserved` row of docs/evidence/qrng_seeds/allocations.json that names this record, since each value reached the
script on the command line or through a test constant.

| Draw | Index | Value | Use |
|---|---|---|---|
| draw-2026-12-23T045805Z.json | 0 | 54220 | calibration sample (with index 1); the device-parity rerun reproduces the same sample |
| draw-2026-12-23T045805Z.json | 1 | 2677 | calibration bootstrap |
| draw-2026-12-23T045805Z.json | 2 | 54704 | first wide launch, stopped before any output |
| draw-2026-12-23T045805Z.json | 3 | 1819 | first wide launch bootstrap, unused |
| draw-2026-12-23T045805Z.json | 4 | 24457 | smoke run on the narrow family at 2e-4 |
| draw-2026-12-23T045805Z.json | 5 | 6060 | smoke run bootstrap |
| draw-2026-12-23T045805Z.json | 6 | 23947 | Bernoulli interval test |
| draw-2026-12-23T045805Z.json | 7 | 41676 | run that failed at argument parsing, nothing drawn |
| draw-2026-12-23T045805Z.json | 8 | 60302 | bootstrap of that run, unused |
| draw-2026-12-23T045805Z.json | 9 | 8796 | slab 0 probe, refused by the draw ceiling before drawing |
| draw-2026-12-23T045805Z.json | 10 | 6121 | bootstrap of that probe, unused |
| draw-2026-12-23T045805Z.json | 11 | 39598 | zero-survivor probe at rate 1e-9 |
| draw-2026-12-23T045805Z.json | 12 | 31138 | bootstrap of that probe |
| draw-2026-12-23T045805Z.json | 13 | 6719 | memory diagnostic run |
| draw-2026-12-23T045805Z.json | 14 | 36551 | bootstrap of that run |
| draw-2026-12-23T045805Z.json | 15 | 30673 | host-device bootstrap parity test |
| draw-2026-12-23T065801Z.json | 0 | 35517 | slab 3 timing unit |
| draw-2026-12-23T065801Z.json | 1 | 53366 | slab 3 timing unit bootstrap |
| draw-2026-12-23T065801Z.json | 2 | 9103 | two wide launches at 1e-4, both stopped by host memory in slab 2 before any output |
| draw-2026-12-23T065801Z.json | 3 | 36157 | bootstrap of those launches, unused |
| draw-2026-12-23T065801Z.json | 4 | 19751 | wide run |
| draw-2026-12-23T065801Z.json | 5 | 30631 | wide run bootstrap |
| draw-2026-12-23T065801Z.json | 6 | 29343 | pairless-interval test, whose bootstrap draws nothing |

Label: exploratory measurement of a cost; it tests no detection claim.
