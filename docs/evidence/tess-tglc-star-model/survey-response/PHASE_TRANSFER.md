# Bright TESS trajectory recovery on Sector 19 camera 1 CCD 4

Both assignments of subpixel phase recover 130 of 144 scheduled velocities.
The same total hides six changed decisions. Requiring both velocity and
path accuracy leaves 129 successes in the [original assignment](phase-fixed.json)
and 130 in the [exchanged assignment](phase-swapped.json).

## Experiment

The [replay](../../../../gororoba_quantum/tess/phase_transfer.py) uses the
[guarded velocity experiment](GUARDED_VELOCITY.md) in Sector 19, camera 1,
CCD 4. The original prediction calls for more accurate paths at fixed
detections when removing only score clipping, separately for each phase
assignment. The design and threshold precede the measurements in a local
run log. The published records preserve those measurements. Replaying
them checks reproducibility. The joint criterion and omission calculations
are retrospective.

The grid starts at (150, 150) and ends at (1950, 1950), spaced by 100
pixels on each axis. Exclude patches overlapping the seven previous grids,
including bleed margins. Select 36 evenly spaced ranks in column then row
order, rounding to the nearest integer with ties to even. Each position
gets four separate injections before binning and subtraction, with both
motions and both Gaussian widths (0.8 and 1 pixel) at 29.12 electrons/s.

The 35 and 58 au motions first receive offsets (0.31, −0.19) and
(−0.14, 0.43) pixels respectively. The second assignment exchanges them.
The offsets change the source location within a pixel. Distance and
velocity direction still vary together. The two assignments share the
335 exposures, masks, sites, blank scores and calibration controls.
An unplanted alarm vetoes a site. The 41 controls give rank steps of
1/42 under the inclusive rule. Pooled controls apply on complete support.
Other sites transfer the mask and projected bank to the controls.

## Which measurements clear their thresholds?

| Measurement | Original | Exchanged |
|---|---:|---:|
| Scheduled trials | 144 | 144 |
| Unavailable at sites 0 and 4 | 8 | 8 |
| Detected | 136 | 136 |
| Raw velocity hits | 132 | 133 |
| Guarded velocity hits | 130 | 130 |
| Represented sites with all issued velocities inside | 30/34 | 30/34 |
| All four scheduled velocities inside at a site | 30/36 | 30/36 |
| Clipped peak path hits | 79 | 65 |
| Unclipped peak path hits at the same frame scale | 129 | 135 |
| Gains and losses from removing clipping | 52 and 2 | 70 and 0 |
| Raw filter path hits | 133 | 135 |
| Issued path hits | 132 | 135 |
| Both issued velocity and path inside | 129 | 130 |

The velocity cutoff is 0.5568412831362575 pixel/day. The endpoint
displacement error divided by elapsed time measures mean velocity error.
A constant position offset cancels in that difference. The path check
requires a radial error at most 1.5 pixels at the reference time and
each contributing native exposure. Each detection uses 78 to 144 exposures.
At site 21, motion index 1, width 1.0, the original assignment gives
0.448 pixel/day and a maximum error of 1.681 pixels. This case separates
the two criteria.

Of the 136 paired detections, 127 pass the guarded velocity check both
times, three pass only under each assignment and three fail twice. The
scheduled 90% test requires 130 hits. Each assignment reaches it exactly.
The represented-site criterion requires 31 of 34 and fails both times.
The result of removing any single site from the scheduled velocity test
follows by arithmetic. At most four hits disappear, leaving at least
126 of 140, exactly 90%. One additional miss on the full grid would
reverse the scheduled decision.

## What does clipping change?

Selection uses the robust score in both assignments. At fixed detections
the [path audit](../../../../gororoba_quantum/tess/phase_transfer.py)
compares the clipped winner to a winner with the same frame scale and an
infinite clipping threshold. The raw filter also removes frame scaling.
When every bin clips positive, the score equals 1.345 times the sum of
square roots of the weights divided by the square root of their sum.
Brightness information above the clip disappears at fixed weights.
Different weight distributions can still yield distinct scores.
The two original-assignment losses occur at sites 20 and 26.

A retrospective split tests whether full saturation alone flags the
benefit. In 26 of 52 original gains and 37 of 70 exchanged gains,
the winning clipped path falls short of the positive clip in at least
one bin. Restricting the second pass to fully saturated winners would
miss those gains on these images. The
[earlier faint experiment](INDEPENDENT_CONTROLS.md) also limits transfer
to faint sources. These conditional comparisons leave the false-alarm
rate of a different detector and survey population completeness open.

## Where do the alternatives lose accuracy?

Among the gains without full saturation, the clipped winner reaches
90.28% to 99.98% of its own ceiling in the original assignment and
94.10% to 99.99% in the exchange. That ratio also depends on the
weights. It does not measure the fraction of bins that clip.

Dropping frame scaling from the unclipped filter recovers seven paths
and loses three in the original assignment. The exchange gains one
and loses one. Both original clipping losses at sites 20 and 26 pass
with the raw filter. The issued paths recover all seven misses in the original assignment
and the single miss in the exchange. Compared with raw paths,
the issued paths lose one at site 21 and preserve the other decisions.

The guarded fit loses two original and three exchanged velocity hits
relative to the raw filter and gains zero. The guard bounds the magnitude
of a correction. It cannot guarantee that the correction points toward
the true motion. The four trials per site share pixels. A population
claim requires separate sites and observing conditions.

## Reproduction

Use the pinned CI environment and the input layout in
[the guarded velocity replay](GUARDED_VELOCITY.md#reproduction).
The retained vectors and frame metadata bind the observer geometry.
The output includes the measured floating-point values. The CLI check
requires exact bytes, including the absence of a trailing newline.
The test suite independently recounts both schedules without image files.

```sh
set -eu
PYTHON=${PYTHON:-python3}
: "${DATA:?set an absolute image root}"
export GOROROBA_WORKERS=2 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
"$PYTHON" -B -m pytest -W error -q tests/test_tess_phase_transfer.py tests/test_tess_guarded_velocity.py
cd gororoba_quantum
for assignment in fixed swapped; do
    "$PYTHON" -B -W error -m tess.phase_transfer "$assignment" --data "$DATA" --check
done
```
