# Velocity recovery on distinct TESS detector patches

The fitted velocity reduces typical error. The raw velocity gives the most
hits at the registered tolerance on both schedules. The [first
schedule](velocity_held.json) supplies the hypothesis for a limit on the
size of a fitted correction. The [second schedule](velocity_guarded.json)
tests it at 36 other positions. Both schedules reuse the same 335 TESS
exposures in Sector 19, camera 1, CCD 4.

| Outcome | First schedule | Second schedule |
|---|---:|---:|
| Sites with enough complete frames after binning | 32/36 | 32/36 |
| Sites with sufficient local support | 36/36 | 36/36 |
| Trials vetoed by a blank alarm | 12 | 4 |
| Trials below threshold after the veto | 0 | 2 |
| Detected trials | 132/144 | 138/144 |
| Raw velocity within tolerance | 132/132 | 136/138 |
| Issued velocity within tolerance | 127/132 | 135/138 |
| Represented sites with every issued velocity inside | 28/33 | 33/35 |
| Successes across the full schedule | 127/144 | 135/144 |
| Sites with all four scheduled trials successful | 28/36 | 32/36 |

The first experiment specifies 90% separately among detections, among
represented sites and across the schedule. Its site count falls two short
of 30. Its schedule falls three short of 130. The second experiment keeps
the three criteria and adds two strict comparisons. Its median error must
beat raw and its hit count must beat the previous fit rule on the same
detections. The last row gives an additional diagnostic. Counting every
missing trial as a site failure gives 88.89% on the second schedule.

## Measurement

The [replay](../../../../gororoba_quantum/tess/guarded_velocity.py) checks the
two grids against each other and five earlier grids, including bleed margins.
It inspects the first 432 frames of 1,155, keeps 56 bins and injects a source
into calibrated exposures before averaging and subtraction. Each site pairs
two motions at 35 and 58 au with separate phases and crosses each with two
Gaussian widths of 0.8 and 1 pixel. The flux is 29.12 electrons per second.
The mask stays fixed across the blank, zero-flux and positive trials.
This procedure measures recovery conditional on the observed masks.

A bin contributes only if every motion has support at every translation
and aperture, including the background window. The half-width is
2 + 5 + 7 = 14 pixels. The search requires at least 12 such bins.
Column medians and the variance floor still use the available field.
The robust search maximizes over eight motions and 25 translations.
The unclipped maximum supplies the starting trajectory. A fit on the
original exposures profiles static pixels and exposure levels with the
[earlier correlation model](velocity_refinement_protocol.json).
Unavailable or invalid fits return the raw estimate.

The [calibration record](pixel_localization.json) supplies 41 blank maxima.
An inclusive upper rank at most 0.05 requires beating the second largest.
A qualifying blank at the target vetoes the site. Complete sites with all 24 reference bins reuse
the pooled maxima. With different support, each control receives the
target mask and projected bank and must retain the same bins. The rank
step is 1/42. Reusing backgrounds and masks limits the interpretation
of these ranks as probabilities.

## What changes on the same 138 detections

The first run loses five raw successes after fitting. All five corrections
exceed the common velocity radius of 0.5568412831362575 pixel/day from
[velocity refinement](velocity_refinement.json). The second run keeps a fit
only if valid and its correction norm is at most that radius. The choice
uses the estimated correction alone. Injected truth enters the error score.

| Estimator | Hits | Median error in pixels/day |
|---|---:|---:|
| Raw | 136 | 0.14329 |
| Previous fit rule | 134 | 0.06675 |
| Limited correction | 135 | 0.06675 |

Five valid corrections exceed the limit. Only site 25 gains a hit against
the previous rule. Omitting that site erases the gain. Relative to raw,
site 19 gains two hits, site 12 loses two and site 14 loses one.
At site 14 a correction of only 0.14274 pixel/day moves an error of
0.44922 to 0.58424. Limiting the step cannot bound error relative to
an unknown truth. Holding the choices fixed and scoring at 0.50 gives
131 raw and 132 limited hits. At 0.60 the counts are 138 and 136.
The loss function changes which estimate wins.

Both subthreshold cases and all three velocity misses use the 58 au
motion. Direction and phase change with distance. A new factorial grid
must vary them separately. The measurements support a bright local test
on shared frames. Independent sectors, fainter fluxes, follow-up and orbit
association remain necessary for a population selection function.

## Reproduction

Use the repository CI environment. Set DATA to a new directory containing
the Sector 19 camera 1 CCD 4 full-frame files under ffi. Copy the retained
[heliocentric JPL Horizons response](tess-vectors.json) because a fresh
request changes the header and thus its digest. The comparison requires
exact bytes, including fitted floating-point parameters.

```sh
set -eu
PYTHON=${PYTHON:-python3}
: "${DATA:?set an absolute image root}"
D=docs/evidence/tess-tglc-star-model/survey-response
mkdir -p "$DATA/stage2/19"
test -e "$DATA/stage2/19/tess-vectors.json" || cp "$D/tess-vectors.json" "$DATA/stage2/19/"
export GOROROBA_WORKERS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1
"$PYTHON" -m pytest -q tests/test_tess_guarded_velocity.py
cd gororoba_quantum
for cohort in held guarded; do
    "$PYTHON" -B -W error -m tess.guarded_velocity "$cohort" --data "$DATA" --check
done
```

## Does the local path geometry change a decision?

A retrospective repeat replaces pooled controls with maxima computed
under each target's projected bank. It first recovers the original
maxima on their own banks, then reuses each control's score and weight
images. The original complete sites search 150, 175 or 200 distinct
rounded paths. Every one of the 32 complete sites per schedule changes
its control vector. The blank rank changes at 14 and 15 complete sites,
respectively. The second-highest score moves from 4.14193 to at most
4.20591 and 4.17707, respectively. All 288 classifications and all issued hit decisions
stay the same. This refutes the prediction of a changed eligibility
decision on the second grid. The test holds the backgrounds fixed.
It leaves sensitivity to the choice of backgrounds open.

Run the following in gororoba_quantum with the same inputs. Each check verifies the digest of
the complete record. Omit --check to emit it with the final newline.

```sh
"$PYTHON" -B -W error -m tess.guarded_velocity held --data "$DATA" --match-banks --check
"$PYTHON" -B -W error -m tess.guarded_velocity guarded --data "$DATA" --match-banks --check
```

| Schedule | SHA256 |
|---|---|
| First | `2ba0ce7caa506ffe444f318e735cf907c482e3aac91fc1f7258285aeca602f77` |
| Second | `2e11742795960c5991f12229be0b6869c24a901b05d71abed771dcbd1b4e748b` |
