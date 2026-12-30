# Which transit ranks survive a change of survey?

## Predictions before the first run

The results of the [strap study](strap-or-scatter-results.md) and the
[common shift check](https://github.com/Oichkatzelesfrettschen/gororoba-quantum/pull/1628)
were already known. The far square is a retrospective noise check only.
The following tests concern constructed surveys and artificial transits.

1. With reversed survey coverage, the selection model should reverse the naive
   host ordering and lower the expected Brier loss for detections in the new survey.
2. At 5 percent empirical false positives in a held-out synthetic panel,
   the combined score should recover more injected transits than a flat white
   search, a feature prior with white noise, or whitening alone. A tie fails.
   Also report the actual error rates using thresholds frozen on a separate panel.
3. Whitening should lower the false alarms from shared column excursions at the
   white search's frozen numerical threshold. A wrong phase should score lower
   on average for injections. A signal confined to the nuisance space must vanish.

Use disjoint survey, calibration and test identities. Each search takes the
maximum over eight phases at one fixed period. Retain failures. No adjustment
on test labels and no inference of occurrence in real stars.

Before running the additional crowding test, predict that a comparison
aperture receiving 75 percent of the target dip will lower recovery at the
clean whitening threshold. This arm deliberately violates the noise model.

After the ranking run, before a second implementation check, predict that
a full 96-dimensional whitening and a rotation of the three nuisance columns
agree with the separable weights to 1e-9, that the opposite sign misses the
correct phase of a noiseless deficit, and that a constant template is rejected.
A fully missing epoch should have unit likelihood factor under a missed event.
