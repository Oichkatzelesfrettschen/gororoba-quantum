# Signed motion and detector controls

## Design

Keep the original bank and add a square lattice outside the escape
disk through 22 arcseconds per day in the tangent plane. Use two
pixels of displacement over the full baseline per lattice step.
Keep all distances, rounding, time support and two-pixel path rules
of the [paired measurements](RESULT.md). Predict a path in the
planted shell at every one of the 64 fast 80 au locations for each
of east, west, north and south at 18 arcseconds per day. Challenge
the result with (13, −11) arcseconds per day at 83 au on the same
sites. A missing path refutes the corresponding coverage claim.
Compare extending distance alone to 200 au with the old speed cut.

Measure image response on the first fast 80 au site in each group
of 16 cores in each field, in increasing row-major core order.
Use both signs of eastward motion on those same eight sites.
Keep the other three injections per core on the original schedule.
Run the full five-pixel core search with the combined bank. Count
the highest listed peak within two pixels at the frozen historical
cuts, with the full path test. Predict at least one strict eastward
hit. Missing listings count as misses. Compare unplanted images.
The changed trials invalidate a discovery interpretation of those
cuts. The other sites supply geometry only.

## A directional selection effect

At 80 au the original speed cap is about 7 arcseconds per day.
The [linear model](RESULT.md#why-motion-can-change-the-inferred-distance)
requires a trial velocity of μ + u(1/D − 1/d) in radians per day,
with transverse observer velocity u in au per day. A positive
east component of u lets a closer trial compensate westward motion.
An eastward track needs a larger D for the same compensation. The
old ladder ends at 103.57 au. The exact projected paths distinguish
a ladder boundary from a velocity constraint.

Each [row](reach.tsv) tests the same core and site on the measured
time grid. Columns after bins give the **first** passing distance
in au, zero for absent. Test the original distances, their outermost
shell alone, additional distances through the first geometric step
at or above 200 au, then the added velocities in the original outer
shell. Keep the escape cut for the distance extension. Each column
tests reach before deduplication. The outer shell contains both
planted distances. The same 64 sites enter each row below.

| East, north (arcseconds/day) | Distance (au) | Original | Original outer shell | Added distances alone | Added speeds in outer shell |
|---|---:|---:|---:|---:|---:|
| −18, 0 | 80 | 60 | 0 | 0 | 64 |
| +18, 0 | 80 | 0 | 0 | 50 | 64 |
| 0, −18 | 80 | 0 | 0 | 1 | 64 |
| 0, +18 | 80 | 4 | 0 | 0 | 64 |
| +13, −11 | 83 | 0 | 0 | 10 | 64 |

The first westward matches fall at 43.92–53.15 au. The first
eastward matches with the longer ladder split between 113.92 au
(47) and 125.32 au (3). All 320 added-speed cases admit 77.81 au.
The two-pixel test uses every eligible epoch with one common
integer offset. The old distance grid suffices for these examples
once the speed restriction changes. This finite check gives no
guarantee between points or beyond 22 arcseconds per day.

## Scored trajectories

The [paired blind searches](images.tsv) append 4,344 distinct paths
to 15,929 or 15,930 per core. Rate zero labels the unplanted forward
pass. A missing nearby peak carries NaN and zero comparison bins.
The combination uses the old path first on an exact integer tie.
The score includes the combined list in its empirical normalization.

| Field | West strict | East strict | Blank hits | Wrong shell among strict |
|---|---:|---:|---:|---:|
| Camera 1 CCD 4 | 1/4 | 2/4 | 0/4 | 0/3 |
| Camera 3 CCD 2 | 4/4 | 4/4 | 0/4 | 3/8 |

All three wrong-shell winners move west. They score 8.2991,
8.1824 and 11.6773 at trial distances 58.46, 53.15 and 64.31 au.
The corresponding outer-shell lists at the same sites have peaks
of 8.1561, 7.9982 and 11.3876 within two pixels of the midpoint.
Their differences of 0.1430, 0.1842 and 0.2897 are score margins.
A separate epoch can distinguish paths that predict different
future positions. A larger maximum alone cannot establish distance.
The eight cores sample specific grid locations. Keep the survey
defaults and the historical conditional cuts of 7.5205 and 7.1591
separate from the new trial count.

## Why the phase test fails

The [original phase comparison](../spatial-phase.md) standardizes
each time series before spreading spatial Fourier phases. After
spreading and restoring missing values, each simulated pixel can
have a different time variance. Refit the mean and population RMS
per pixel on both images, using the saved first phase realization.
Set missing and constant samples to zero. Compare every fourth pixel
on both axes at every eighth epoch. At each epoch mark absolute
values strictly above that image's 99.9th percentile. Count horizontal
and vertical marked pairs four pixels apart without wrapping. Divide
the total by twice the number of marks. This measure tests spatial
association with nearly equal marginal counts.

| Field | Sky median percentile | Phase median percentile | Sky pair fraction | Phase pair fraction |
|---|---:|---:|---:|---:|
| 13 | 2.760 | 2.641 | 0.060678 | 0.001584 |
| 14 | 2.346 | 2.253 | 0.085710 | 0.003327 |
| 32 | 2.380 | 2.504 | 0.031331 | 0.002814 |

The marginal gap shrinks and reverses on field 32. Pair fractions
still differ by factors of 11 to 38. [Rechecking](neighbors.tsv)
two pixels over on both axes and four epochs later gives factors
of 17 to 45 rounded to integers. Omitting the five highest-energy
sampled sky frames from both series and refitting preserves a gap
above tenfold at both offsets in every field. Power concentrated
in a few frames cannot fully explain it. Common Fourier phases
preserve second moments before remasking. They fail to reproduce
the spatial clustering of extremes. These exploratory contrasts
reuse the same skies and first draws. They cannot validate a
replacement background.

## Joint decision

The [rank implementation](../../../../../gororoba_quantum/tess/selection.py)
needs one maximum per exchangeable complete null CCD. At minimum
the four widths produce 70 single or simultaneous rules and 60
ordered cascades. With two selectable banks and four shells the
control tensor has 64 × 4 × 2 × 130 = 66,560 entries before any
additional eligible statistics. Include every choice used for
selection and train on disjoint fields. The rank for peak z is
(1 + number of control maxima ≥ z)/(1 + number of controls).
With 19 controls only a strict record reaches 5%. This gives marginal
complete-null control under exchangeability. Even for independent
continuous controls, the probability that the largest of 19 exceeds
the population 95th percentile is only 1 − 0.95¹⁹, about 62%.
It takes 59 for at least 95% confidence under that stronger rule.
These are different operating guarantees.

The four diagnostic tracks, the one reversal and the eight sampled
cores supply zero qualifying complete controls. Preserve the 5%
decision as unavailable. A credible replacement must reproduce
spatial extremes on withheld backgrounds as well as orbit structure,
then pass the full selection on independent null realizations.
Real movers in mixed fields require a separate contamination test.

## Execution

Use the [original inputs and environment](RESULT.md#replay). Set
ROOT to the parent of c13, c14, c32 and the corresponding sim
directories with the saved first phase mosaics. Use fresh output paths.
The geometry and pair checks use CPU workers. Each search requires
one exclusive GPU. Keep the two searches sequential.

```sh
set -eu
PYTHON=${PYTHON:-python3}
export GOROROBA_WORKERS=3 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
export GLIBC_TUNABLES=glibc.rtld.optional_static_tls=4096 TRITON_DEFAULT_FP_FUSION=0
"$PYTHON" -B -Werror signed_reach.py "$ROOT" reach.tsv
"$PYTHON" -B -Werror phase_neighbors.py "$ROOT" > neighbors.tsv
for field in 14 32
do
    "$PYTHON" -B -Werror signed_reach.py "$ROOT" "field$field" --search "$field" > "image$field.log"
done
head -1 velocity/images.tsv > images.tsv
awk '/^(14|32)\t/' image14.log image32.log >> images.tsv
cmp images.tsv velocity/images.tsv
cmp reach.tsv velocity/reach.tsv
cmp neighbors.tsv velocity/neighbors.tsv
```

CPython 3.14.10, NumPy 2.5.4 and native x86-64-v4 dispatch with
OpenBLAS 0.3.34.106.0 give the following single-run measurements.
The two searches take 260 seconds together. One camera 3 core profile
attributes 0.52 seconds to Astropy's sky projection and distortion
routines. The geometry run stops checking each column after its
first witness. Three workers reproduce the exhaustive output.

For both pixel samples together, keeping two mappings per worker
takes 10.94 seconds serial and 6.61 seconds with three workers.
Reading 16 epochs per mapping and reducing in strips of 32 rows
takes 11.50 and 6.36 seconds. Peak resident memory of the largest
child falls from 7,145,452 to 1,094,736 KiB. File-backed pages
count in this measure. All four tables agree byte for byte.
