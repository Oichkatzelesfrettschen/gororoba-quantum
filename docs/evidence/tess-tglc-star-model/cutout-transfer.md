# The temporal background changes the response of a spatial median

At the eight sites fixed in the [prediction](PREDICTIONS-selection-calibration.md#cutout-transfer-at-two-distances),
the 7 pixel median retains at least as large a fraction of an added slow source at 80 au as at 40 au.
The earlier 30-mode filter loses more than 40 percent of its response between the two distances
at every site. Both filters operate on narrow crops of real TESS images without a new star model.
The test changes the motion of a fixed one electron per second Gaussian. Real bodies may have
different fluxes, rates and point responses.

| Filter | Sector 59 at 40 au | At 80 au | Paired ratio | Sector 73 at 40 au | At 80 au | Paired ratio |
|---|---:|---:|---:|---:|---:|---:|
| V2k30 | 0.415 | 0.212 | 0.511 | 0.232 | 0.087 | 0.367 |
| 5 | 0.694 | 0.736 | 1.061 | 0.669 | 0.685 | 1.024 |
| 7 | 0.830 | 0.896 | 1.071 | 0.825 | 0.869 | 1.046 |
| 9 | 0.900 | 0.958 | 1.053 | 0.896 | 0.928 | 1.032 |
| 15 | 0.982 | 0.986 | 1.004 | 0.970 | 0.984 | 1.014 |

Each column gives the median of four sites. Pair within site before taking the ratio column's
median. The registered 7 pixel ratios exceed 0.90 in both sectors. The 5 pixel ratio shows why
relative response alone can mislead. The filter loses over a quarter of the input at both
distances in the median. The 15 pixel filter keeps more of the signal. Detection also depends
on the variation of the filtered background. Leave the survey default unchanged.

## Mechanism and intervention

Let X be the observed cube, K the added signal and T the per-pixel median of the comparison
times. The temporal residual R(X) equals X minus T(X). Its response is

    R(X + K) - R(X) = K - [T(X + K) - T(X)].

Write B for the spatial box median. The final response subtracts a second term,
B(R(X + K)) minus B(R(X)). The spatial median sees the change in the temporal background
around the source. A slowly moving source can therefore reduce the amount the box subtracts.
A ratio above one measures relative retention. Both absolute responses can remain below one.

The following check uses the same images after inspecting the ratios. Keep K intact.
Set the bracketed term to zero beyond a radius measured from the fractional track center,
then repeat the 7 pixel filter. A 10 pixel radius reproduces both ratios to five decimal places.
A 5 pixel radius gives 1.07045 and 1.04590. A 2 pixel radius gives 1.02019 and 0.98410.
The decrease at 2 pixels occurs at all eight sites. A pixel three columns away from the center
can still influence the 7 by 7 median after its temporal change is set to zero. The difference
between the two masks measures sensitivity to changes in that annulus. The median is nonlinear.
The difference cannot assign an additive amount of light to those pixels. A new temporal fit
with the predicted source masked and a measured point response on held-out sites would test
whether the effect carries over to a practical filter.

## Replay

Use the [scorer](cutout_transfer.py) on the retained 59-1-4 and 73-1-3 directories and the
narrow family's cached observer vectors. The strip coordinates use one-based science pixels.
Each pair occupies a common bounding rectangle with a 12 pixel margin. The usable bin sets
agree between distances. Each sector 59 site keeps 163 of 201 nonempty bins out of 212.
Each sector 73 site keeps 104 of 156 out of 215. Shared exclusions can still bias the sampled
phases. The ratio requires a positive 40 au denominator. A finite negative 80 au response
would count against retention. The comparison reproduces
the [paired responses](cutout-transfer.tsv) and the [intervention](cutout-transfer-radius.tsv).

```sh
set -eu
PYTHON=${PYTHON:-python3}
export GLIBC_TUNABLES=glibc.rtld.optional_static_tls=4096
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 GOROROBA_WORKERS=2
evidence=docs/evidence/tess-tglc-star-model
"$PYTHON" -Werror "$evidence/cutout_transfer.py" "$STRIPS" "$FAMILY" --diagnose > paired.tsv
awk 'NR == 1 || !/7-radius/' paired.tsv | cmp - "$evidence/cutout-transfer.tsv"
awk 'NR == 1 || /7-radius/' paired.tsv | cmp - "$evidence/cutout-transfer-radius.tsv"
```

The byte comparison applies to the recorded Python 3.14.7, NumPy 2.5.4, SciPy 1.18.1
and Astropy 8.0.3 environment. A different numerical library can change last digits.
