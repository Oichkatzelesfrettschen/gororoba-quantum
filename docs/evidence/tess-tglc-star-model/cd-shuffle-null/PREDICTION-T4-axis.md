# Prediction: the time axis as a third term (written 2026-12-23T06:20:00Z, before any flip score of the 56 cores exists)

[PREDICTION-T4-controls.md](PREDICTION-T4-controls.md) splits the shift of a shuffle against the reversed pass into
lost images and reordering, and leaves the time axis out as too small to run. The mode flip, which puts the finished
images of the reversed pass on the forward time axis, was run on the 8 diagonal cores as an implementation check. Its
core maximum exceeds the reversed one by +0.062 on average (standard error 0.024, largest single difference 0.156), and
the best start pixel is the same at 6 of 8 cores. The shuffles use the forward axis too, so the reordering term of the
first record also holds the difference of the two axes.

State at writing: the scores of the 224 control runs, of the 448 shuffle runs and of the reversed pass are read. The 56
off-diagonal flip runs do not exist.

## Run and statistic

Mode flip, V4 background, CCD 3, the 56 off-diagonal cores. Shifts, errors and readings follow the first record. Unit 9
loses no supported image, so its shift against flip holds the reordering alone, on one axis and with every image.

## Predictions

1. The shift of flip against the reversed pass lies above 0 and at or below +0.12. Against: a value outside.
2. The mean of cd9 and cds9 at each core against flip reads "carries". Against: another reading.

The first scores behind prediction 2 are read already (unit 9 against the reversed pass: -0.202 +- 0.044), so it tests
whether the axis can take that shift away, not whether the shift exists. For units 83, 121 and 127 the axis term is not
measured with their lost images; subtracting the flip shift from their reordering term assumes that the two terms add.
