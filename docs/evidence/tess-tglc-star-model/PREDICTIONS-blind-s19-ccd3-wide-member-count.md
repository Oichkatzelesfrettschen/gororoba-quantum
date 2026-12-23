# Wide family member count: lattice planes against the continuum sizing (predictions)

Committed before the run it governs. Script: [blind_s19_ccd3_wide_member_count.py](blind_s19_ccd3_wide_member_count.py).

## Question

The wide record's sizing ([blind-s19-ccd3-wide-sizing.json](blind-s19-ccd3-wide-sizing.json)) and the sampled census
([census results](blind-s19-ccd3-wide-pattern-census-results.md)) disagree on the sector 19 admitted lattice points of
the wide slabs, while they agree on the narrow family (sizing 79.61 M, census 79.51 M, family 79,629,356). Census
admitted points over the inclusion rate, against the sizing's `members_est`:

| Slab | Census | Sizing | Ratio |
|---|---|---|---|
| 1 | 5.35e10 | 1.78e10 | 3.01 |
| 2 | 1.14e11 | 4.14e10 | 2.75 |
| 3 | 7.81e10 | 2.26e10 | 3.45 |
| 4 | 2.64e10 | 1.25e10 | 2.11 |
| 5 | 3.76e9 | 3.62e9 | 1.04 |

## Mechanism under test

The census is a Horvitz-Thompson count of lattice points: a uniform draw in the padded box rounds to lattice point n with
probability |det G| over the box volume, since the rounding cell of every point inside the cube lies inside the box. The
sizing is a continuum integral, cube volume over |det G| times a continuum admitted fraction. The two agree when every
lattice axis spans many planes of the cube. The generators cap a step at the cube width along its direction when the
track barely moves along it (`cs.generators`), so a wide slab can carry axes that span one to three planes. Along such
an axis the lattice samples the admitted region only on its planes, through the center plane n = 0, and the planes'
cross-sections need not average to the continuum's.

## Inputs and method

- Strips and field of the census: the strip root `s19-wide` and the field directory `score/size-wide` of the
  workstation scratch, space `wide`, slabs 1 to 5, and space `narrow`, slab 0.
- An axis whose cube extent spans fewer than 8 lattice planes is coarse and enumerated plane by plane; the fine axes
  are integrated by 400,000 Halton points per plane over their bounding box in lattice coordinates. Deterministic: no
  seed.
- Exact admission (`cs.admit`) on every in-cube sample, with no affine prefilter.

## Predictions

1. Control, continuum: with `--coarse-planes 0` (every axis integrated) the estimate reproduces the sizing's
   `members_est` within 3 standard errors on each of slabs 1 to 5.
2. Calibration, narrow: at the default threshold the narrow slab estimate lies within 1 percent of 79,629,356.
3. Slab 3 carries the two coarse axes of steps 1.59 and 2.00, and its plane estimate lies within 10 percent of the census
   7.81e10, at least twice the sizing's 2.26e10.
4. On each of slabs 1 to 5 the plane estimate over the census lies in 0.9 to 1.1.

## What counts against

- A slab 3 estimate below 1.5 times the sizing refutes the coarse-axis mechanism: the cause then lies in the fine axes,
  the affine prefilter of the census, or the census itself.
- A failed control 1 or calibration 2 voids predictions 3 and 4 until the estimator is repaired.
- An estimate above the census by more than 10 percent on a slab points at the census prefilter dropping admitted
  points, and that slab's census count is then the one in question.
