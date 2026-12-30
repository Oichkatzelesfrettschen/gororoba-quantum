# Predictions: what carries the offset excess after the orbit gap of sector 59

Committed with [post_gap_patches.py](post_gap_patches.py) before `post_gap_patches.py measure` runs on sector 59 of
2010 WD81. That run writes one table, `patches-59.npz`, and prints its replay of the retained table and its support
counts only; `post_gap_patches.py read` opens the table afterwards.

## What is already read

The retained arrays of sector 59 are spent. They show, with the bins numbered from the first bin after the 1.44 day
orbit gap:

- The median over the 84 offset tracks of the bin amplitude is -36.6, -33.5, -24.8 and -19.5 (units of 1e-6) in bins
  0 to 3, against a magnitude near 0.1 from bin 12 on. It decays with a time constant of 0.32 days.
- In bins 0 to 3 the bin S/N has a median near -35 over the offset tracks and a spread near 29. The reverse track
  reads -67, -97, -63. The spread loses its correlation between tracks 3 pixels apart (0.83, 0.52, 0.22 at 1, 2 and 3
  pixels; 0.60, 0.13, -0.08 in bins 20 to 29), and the loading of the leading component has correlation 0.07 with
  the pixel offset.
- The four bins before the gap hold 2e-5 of the component's squares.
- The component survives the four-sample rule, a 3.0 day longest lag and the flux kernel
  ([bin-order-results.md](bin-order-results.md)).

The annulus, core and response of single bins, every background window other than those three, and the frames
themselves are unread: [annulus_residual.py](annulus_residual.py) kept one median per track.

## Derivation

A bin's patch is the frame less the median of its background frames, pixel by pixel. The amplitude is
A = sum_i L_i p_i with sum_i L_i = 0, since the fit carries an intercept.

1. **The excess is in the frames after the gap.** A level that differs between the two orbits enters the median of a
   bin on either side of the gap alike: the four bins before the gap have 28 background frames before and 28 after
   the gap, as bin 0 has. Those bins show no excess, so the background median does not carry it. The frames of bins
   0 to 9 themselves differ from all others, and as background of other bins they are at most 10 of 56 samples,
   which a median passes over.
2. **The part common to all tracks is convex across the field.** For a residual field that is stationary over the
   square, the mean of A over positions is the field mean times sum_i L_i, which is zero. A field of star-scale
   residuals therefore gives a spread between tracks and no common part. A surface that is convex over the whole
   square gives the same sign at every position, negative for a bowl. The spread with its 3 pixel correlation length
   is a second, star-scale part of the same frames.

## Statistics

Windows: `both-1.5` (the retained rule, replayed at a relative difference of 1e-6 or the run stops), `both-0.5`
(background lags from 0.5 days), `left-1.5` and `right-1.5` (background frames before the bin alone, after it
alone). Bin sets: early = bins 0 to 3; mirror = the four bins before the gap; later = bins 20 to 29.

For a quantity q, S(q) is the sum over the early bins of the median of q over the 84 offset tracks. A is the bin
amplitude in `both-1.5` unless a window is named.

- Smooth share: S(A_s) / S(A), where A_s is the amplitude of the quadratic surface that inverse-variance least squares
  fits to the annulus pixels (farther than 3 pixels from the track) and that is continued over the core.
- Kernel leak: A_s of a unit point source under the same weights, the share of a compact source that A_s keeps.
- Level share: S(h (core median - annulus median)) / S(A), the amplitude of a patch that is flat on the core and
  flat on the annulus.
- Frame share: S over the early bins of the amplitude that the quadratic surface of the whole 140 pixel square (the
  frame less its background median, inverse-variance weights) has at the forward position under equal pixel
  weights, over S(A).

## Predictions

| Id | Claim | Holds when | Counts against |
|---|---|---|---|
| PG-1 | The excess stays under each other window | S(A in the window) / S(A) lies in 0.7 to 1.4, for each of `both-0.5`, `left-1.5`, `right-1.5` | a share outside the band: below it, the background window carries the excess; above it, a level across the gap adds to it |
| PG-2 | The standard window is quiet outside the ten bins | the mirror and the later bins each hold at most 0.1 of S(A) in magnitude | either above 0.1 (this replays the retained array and is a control of the new run, not a new test) |
| PG-3 | A smooth surface carries the common part | the smooth share lies in 0.6 to 1.4 | at or below 0.3: a structure inside the patch carries it and step 2 of the derivation fails; between 0.3 and 0.6 or above 1.4: mixed, no single carrier |
| PG-4 | The patch is lower on the core than on the annulus | the level share is above 0.3 | at or below 0.3 |
| PG-5 | The surface spans the square | the frame share lies in 0.3 to 3.0 | outside the band, or negative: the smooth part lives on scales between the patch and the square |
| PG-6 | The smooth part decays as the amplitude does | the exponential through bins 1 to 9 of the medians of A_s has a time constant of 0.2 to 0.5 days | outside the band; scored only if PG-3 holds |

Power checks, each a "no test" and not a failure:

- A window of PG-1 needs fits on at least half of the track and bin pairs that `both-1.5` fits in the early bins.
  `both-0.5` needs in addition a median gain of at least 4 finite background samples on the core pixels, before and
  after the bin together: the frames it adds lie within 1.5 days, where the 3 pixel exclusion about the track can
  blank them.
- PG-3 needs a kernel leak of at most 0.3 in magnitude and a smooth share of at most 0.1 in the later bins. A larger
  leak means the continued surface also keeps compact sources; a smooth amplitude in quiet bins means the statistic
  responds to the fit and not to the gap.

Expected values, for the record and outside the bands: PG-1 near 0.9 for `both-0.5` (its added frames carry the
excess at a fifth of its size or less and are 8 of about 64 samples) and near 1.0 for the one-sided windows; PG-3
near 1.

## Reported without a prediction

The medians of the frame and of the background median on core and annulus, per bin; the mirror and later sums of the
one-sided windows (the later side of a bin before the gap holds the ten excess frames among its 28); the residual
of the square's surface fit; the forward and reverse tracks.

## Hypothesis

hypothesis: scattered light that fades over the first day of the orbit leaves a convex surface that the per-frame
star model does not remove; an intercept and a slope pass the estimator, a curvature does not. A curvature term in
the patch fit would then remove the offset bias. The table does not test the physical cause, and the remedy is a
separate prediction for fields that no run has read.
