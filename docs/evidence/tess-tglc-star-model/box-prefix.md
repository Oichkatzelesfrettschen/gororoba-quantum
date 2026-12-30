# Signed box search with cached interval sums

## Predictions before the run

The earlier synthetic study and an independent timing example were known.
This is a separate numerical test. Use 8192 samples, periods 140 through
267 cadences, sixteen phases and widths 9 and 31. Plant a deficit at period
192, phase index 4, width 31. Include a gap, unequal weights, five nuisance
columns, a duplicate and a nearly dependent column.

- Predict equal accepted sets, maximum score difference below 1e-8 and
  identical full order between sparse and prefix sums. The plant must
  rank first and miss first place if the sign is reversed.
- A full constant, an empty interval and a box wholly in the gap must be
  rejected. Check against separate dense least squares on selected boxes.
- Predict fewer endpoint reads than sparse row reads and a lower median
  scan time including prefix construction over five alternating paired
  runs. Keep a failed timing prediction. No claim of general speedup.
- On the public Lightkurve Pi Mensae 100-cadence TESS fixture, compare
  single-window scores at widths 3 and 7 to the same tolerance when the
  fixture is readable. This exercise cannot identify a periodic source.
