# Belenos default mitigation: what the retained runs show

Written before [retained.py](retained.py) ran. The counts and policies it reads were already retained and partly read,
so every number here is **exploratory**.

## Prediction, 2026-12-27

Read already, so no test: every retained request on meshes 14a96ca6 and 29dc6ef8 omits the `mitigations` key except
off-cone job-01, and among `qpu:belenos` results a mode held with zero clicks appears only where the key was omitted.

1. **Mesh error.** Outside the two brightest ideal modes of each served mesh, the errors of 2026-11-28 and 2026-12-22
   correlate above 0.99, and December's are 0.55 to 0.70 times November's (the unscripted computation of 2026-12-23 read
   0.997 and 0.996, slopes 0.61 and 0.62).
2. **October.** Unread as an error pattern. Guess: it correlates with November's above 0.9.
3. **Policy contrast.** In each retained pair of jobs that differ in the key alone, the light outside the two brightest
   ideal modes, default over `[]`, lies between 1/1.3 and 1.3. The source predicts this: DetectorBalancing with
   unit-efficiency threshold detectors is the identity on one-click states. **Falsifier:** a ratio outside that band
   in a pair whose same-policy control lies inside it.

**Stop rule.** If prediction 3 holds on every retained pair, the retained runs answer the question of the job and no job
is written.
