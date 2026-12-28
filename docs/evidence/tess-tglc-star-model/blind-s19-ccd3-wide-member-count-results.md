# Wide family member count: lattice planes against the continuum sizing (results)

Predictions: [PREDICTIONS-blind-s19-ccd3-wide-member-count.md](PREDICTIONS-blind-s19-ccd3-wide-member-count.md),
committed before the run. Script: [blind_s19_ccd3_wide_member_count.py](blind_s19_ccd3_wide_member_count.py). Retained
outputs: [narrow](blind-s19-ccd3-wide-member-count-narrow.json), [wide](blind-s19-ccd3-wide-member-count-wide.json) and
[wide, every axis integrated](blind-s19-ccd3-wide-member-count-wide-continuum.json). All three ran on the workstation
RTX 4090 Laptop GPU, 400,000 Halton points per plane, at commit 70dc6dc77.

## Result

On wide slabs 1 to 4 the lattice holds a single plane along its two weakest generator directions, the center plane
n = 0, and that plane carries 2.1 to 3.45 times the admitted points of the continuum integral. The sampled census counts
the lattice; the sizing integrates the continuum. Plane by plane the count reproduces the census on every slab, within
0.6 standard errors, and the continuum integral reproduces the sizing. The census count of admitted lattice points
(2.76e11) and of members tested in a later strip (2.05e11) therefore stand as the counts of the lattice the scorer would
build on slabs 1 to 5, and every wide cost estimate that cites them stands with them. Slab 6 lies outside both: its
prefilter model was NaN then, and sizing.json puts about 5.4e9 admitted points there. A later plane count gives 5.26e9
([slab 6 prefilter](blind-s19-ccd3-wide-pattern-census-results.md#slab-6-prefilter)). Whether that lattice covers the admitted
region is a separate question (the open item below).

| Slab | Planes spanned by axes 4 and 5 | Planes counted | Plane count | Census | Plane / census | Continuum | sizing.json | Plane / sizing |
|---|---|---|---|---|---|---|---|---|
| 1 | 1.39, 1.03 | 1 | 5.19e10 (2.7e9) | 5.35e10 | 0.970 | 1.93e10 (2.0e9) | 1.78e10 | 2.92 |
| 2 | 1.38, 1.05 | 1 | 1.137e11 (9.6e8) | 1.139e11 | 0.998 | 4.16e10 (7.1e8) | 4.14e10 | 2.74 |
| 3 | 1.35, 1.08 | 1 | 7.808e10 (4.2e8) | 7.811e10 | 1.000 | 2.255e10 (2.8e8) | 2.262e10 | 3.45 |
| 4 | 1.70, 1.68 | 1 | 2.645e10 (1.3e8) | 2.644e10 | 1.001 | 1.257e10 (1.6e8) | 1.255e10 | 2.11 |
| 5 | 2.99, 5.18 | 15 | 3.747e9 (1.8e7) | 3.756e9 | 0.998 | 3.62e9 (7.2e7) | 3.62e9 | 1.03 |

Parentheses hold one standard error. "Planes spanned" is the cube's extent along a lattice coordinate, twice the
half-width the script computes; an extent under 2 admits the integer 0 alone. Census: admitted draws over the inclusion
probability, from [the census wide run](blind-s19-ccd3-wide-pattern-census-wide.json). The four other lattice axes
span 46 to 17,800 planes on every slab.

## Mechanism

`cs.generators` steps each lattice axis so that the linearized sector 59 and 73 tracks move at most the lattice step in
pixels, and caps a step at the cube width along its direction. Axes 4 and 5 move the later-sector tracks so little that
the cap binds on slabs 1 to 4 (steps 1.37 to 2.00 in unit coordinates), so the lattice meets the cube in the one plane
through its center. The sector 19 admission does vary along those axes, and its admitted region is denser on the center
plane than across the cube: the plane's 4-dimensional admitted measure exceeds the continuum's average over the axes'
extent by the ratio in the last column. On slab 5 the two axes span 3 and 5.2 planes, 15 planes meet the cube, and the
lattice and the continuum agree to 3 percent. On the narrow family every axis spans 93 planes or more.

The generators read only the later-sector response. Along axes 4 and 5 the cube's farthest point lies at most 0.85 of a
step from the center plane, so in the linear model its later-sector tracks lie within 0.85 lattice steps in pixels of
the nearest center-plane point. The sector 19 admission is a different matter: a body off the plane whose own sector 19
track is admitted has its nearest lattice point on the plane, and that point can fail admission.

Twelve planes of slab 5 admit no sample: eight hold in-cube samples, among them (1, 0) and (-1, 0) with 95,122 and
95,026, and four corner planes, (±1, ±2), hold none. Their reported error is zero. Under independent uniform sampling the
rule of three would put each below 3 over 400,000 of the box volume (about 2.7e5 points), 3.2e6 for the twelve, 0.09
percent of the slab; the points are one fixed, unscrambled Halton sequence, so that figure is a heuristic scale, not a
bound, and an admitted sliver between the points can exceed it.

## Open item

- Sector 19 covering along the coarse axes (expected gap). The ratio of the continuum to the plane count is the area,
  in lattice units of axes 4 and 5, of the band where sector 19 admission holds: 0.29 to 0.48 on slabs 1 to 4, against
  a cube extent of 1.4 to 2.9. On slab 5 the planes next to the center admit nothing. The admitted region is thus a thin
  band about the center plane, and an admitted orbit off that plane has its nearest lattice point at fine coordinates
  where the plane's own admitted set can end. The count of a family that covers the band is unmeasured, and could be
  larger or smaller than the census count. The wide family was never built, so the covering check
  of `family_cmd` (test orbits drawn from the admitted continuum, each matched to its nearest family member) has not
  run on it. The cheapest check is that covering test on slab 3 alone. It counts the admitted continuum points whose
  nearest center-plane lattice point fails admission. A count above zero refutes the claim that the lattice covers the
  admitted region.

## Against the prediction

1. Control, continuum (within 3 standard errors of sizing.json on slabs 1 to 5): holds. The largest departure is slab 1,
   1.93e10 against 1.78e10, 0.8 standard errors.
2. Calibration, narrow (within 1 percent of 79,629,356): holds, 7.956e7, 0.09 percent low.
3. Slab 3 (two coarse axes of steps 1.59 and 2.00; within 10 percent of the census; at least twice the sizing): holds,
   7.808e10 against 7.811e10, 3.45 times the sizing.
4. Plane count over census in 0.9 to 1.1 on slabs 1 to 5: holds, 0.970 to 1.001.

The first run, at commit 6e54e6afa, mapped the Halton points of `cs.halton`, which already lie in [-1, 1], a second
time into [-3, 1], and failed both controls (narrow 4.98e6 against 79,629,356). The prediction record voids predictions
3 and 4 on a failed control; the repair at 70dc6dc77 changes that one line, and the run above is the first that passed
the controls.

## Replay

```sh
python3 blind_s19_ccd3_wide_member_count.py ROOT FIELD_NARROW --space narrow --out narrow.json
python3 blind_s19_ccd3_wide_member_count.py ROOT FIELD_WIDE --space wide --slabs 1,2,3,4,5 --out wide.json
python3 blind_s19_ccd3_wide_member_count.py ROOT FIELD_WIDE --space wide --slabs 1,2,3,4,5 --coarse-planes 0 \
    --out wide-continuum.json
```

ROOT is the strip root of the census; FIELD_NARROW and FIELD_WIDE are the field directories of the sizing run, which
hold `field19.npz` and the Horizons tables of each record. Each run took under 2 minutes through the eager TorchTracker
admission. With `--geometry LIB`, LIB holding `libgeometry.so` built from `wide-fused-unit/geometry.cu` as the fused
unit's docstring gives, the admission runs through that kernel: every count stays identical and the three runs take
1.3, 2.3 and 1.7 s on the RTX 4090 Laptop ([decomposition note](blind-s19-ccd3-wide-decomposition.md), "ALU rates and the
geometry profile").
