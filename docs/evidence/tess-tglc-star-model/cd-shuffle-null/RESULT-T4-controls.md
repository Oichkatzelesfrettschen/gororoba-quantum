# Result: why the shuffled stacks give lower maxima (scored 2026-12-23)

Losing 45 images lowers the core maxima by 0.15, the size an estimate from the shorter time spread gives, and the new
order of the images lowers those of unit 9 by 0.20. For units 83, 121 and unsigned 37 the order term is unresolved. The
time axis, measured with all images, shifts them by -0.001 +- 0.019. Two of the three numbered predictions of
[PREDICTION-T4-controls.md](PREDICTION-T4-controls.md) fail, one holds; of
[PREDICTION-T4-axis.md](PREDICTION-T4-axis.md) the first fails and the second holds.

280 runs: revd37, revd121, cd127, cds127 and flip on the 56 off-diagonal cores of CCD 3, V4 background, one GPU. Every
core maximum is in [t4-controls-core-maxima.tsv](t4-controls-core-maxima.tsv); `python t4_controls_table.py score
t4-controls-core-maxima.tsv` prints every shift below. A shift is the mean over the cores of the paired difference of
core maxima, with its standard error; the readings are those of the first record.

## Predictions

| Prediction | Measured | Reading |
|---|---|---|
| 1. Lost images do not carry the shift | revd37 - R -0.007 +- 0.014, revd121 - R -0.151 +- 0.045 | fails: revd121 carries |
| 2. At least three of cd83, cds83, cd121, cds121 carry against revd121 | -0.090 +- 0.041, -0.086 +- 0.047, -0.052 +- 0.041, -0.084 +- 0.044 | fails: none carries, all four unresolved |
| 3. cd127 - revd121 reads below half size | +0.014 +- 0.048 | holds |
| Axis 1. flip - R above 0, at most +0.12 | -0.001 +- 0.019 | fails: the +0.062 +- 0.024 of the 8 diagonal cores does not repeat (difference 0.063 +- 0.031) |
| Axis 2. Unit 9 against flip carries | -0.201 +- 0.047 | holds |

cds127, without a prediction: -0.036 +- 0.042 against revd121, unresolved.

## Reading

- **What the order term holds.** Against the reversed pass without its lost images, a shuffle differs by the new order
  and by the time axis with its empty bins mirrored; the signed modes also cancel static residuals between paired bins.
  Two comparisons in the scores already read are free of the axis (exploratory). Unsigned unit 9 against flip: -0.212 +-
  0.055. Units 83 and 121 against unit 127, which reverses bins 0 to 127 and leaves the same positions empty on the same
  axis: -0.084 +- 0.040 unsigned and -0.049 +- 0.038 signed. The order term of units 83 and 121 stays unresolved there
  too.
- **Lost images.** The reversed pass without the 45 supported images that units 83, 121 and 127 lose runs 0.151 lower.
  The 3 images of unit 37 shift it by -0.007 +- 0.014. This is more than half of the shift of units 83 and 121 against
  the reversed pass (-0.204 to -0.241).
- **Order.** Unit 9 loses no supported image, and against the flipped pass it shares the time axis; its shift stays at
  -0.201. Unit 37, signed, carries against revd37 (-0.196 +- 0.048); unsigned it is unresolved (-0.088 +- 0.054), though
  it breaks as many short lags as unit 9.
- **Short lags.** Unit 127 loses the 45 images and keeps 98 percent of the pairs at most 0.5 days apart; after the lost
  images its unsigned shift is +0.014 +- 0.048. Units 9 and 37 keep 44 percent. This agrees with a reversed pass whose
  highest peaks rest on residuals that persist over a few bins. It does not prove it: units 37 (unsigned) and 121 keep
  44 and 45 percent, and their order terms are unresolved.
- **The two terms do not add up alike for every unit** (exploratory). Averaged over both signs the order term is -0.202
  +- 0.044 for unit 9 and -0.078 +- 0.035 for units 83 and 121. The cause is open.

## Where the lost-image term can come from

Two routes are measured and too small ([t4_bin_checks.py](t4_bin_checks.py), cores 0,1 and 5,2 without the bins unit 121
loses):

- The coverage rule asks for 94.5 images, half of 189 bins, and 100 images remain. Every sampled pair of track and start
  still passes.
- Hardly any tracks merge: 15,898 of 15,943 and 15,889 of 15,939 distinct tracks stay distinct.

Two routes stay open:

- **Neighboring tracks separate less** (estimate). The variance of the times of the scored images falls to 0.501 of its
  value without the 45 images and to 0.987 without the 3 of unit 37. If the number of independent tracks follows that
  variance, as the area of two velocity components would, a Gaussian maximum near 6 falls by about ln(1/0.501)/6 = 0.12
  and ln(1/0.987)/6 = 0.002. Measured are 0.151 +- 0.045 and 0.007 +- 0.014. The estimate leaves out the parallax and
  the empirical scale.
- **Peaks that rest on the lost images.** If the highest reversed peaks sit on residuals that persist over a run of
  bins, a third of the images takes some of them away. This route would also lower the order term of units that lose
  images, since such a peak is lost once only.

Check that separates them: the same images with each one shifted on the sky by its own large offset, which breaks every
persistent residual and keeps the tracks. The fall from 145 to 100 images in that null is the part of the first route.

## Bound on the unresolved shifts

The pooled order term of units 83 and 121 has a standard deviation of 0.26 between cores. If its true value is -0.078,
reading it as below half size with even odds needs a standard error of 0.011, about 560 cores, and with probability 0.8
about 1,140: nine and eighteen CCDs. More cores of this kind are not planned.

## Consequence for the search

The conclusion of [RESULT-T4-full.md](RESULT-T4-full.md) stands. A shuffle that loses a third of the images has a lower
maximum than the reversed pass, and so has unit 9, which loses none; p-values from either would come out too small. Unit
127 keeps the short lags but still loses 45 images, and it runs low against the full reversed pass (-0.138 +- 0.060,
-0.188 +- 0.053). No shuffle of this set extends the reversed null. The claim covers these units on this cube.
