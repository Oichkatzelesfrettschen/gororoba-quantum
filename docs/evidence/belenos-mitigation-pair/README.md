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

4. **Weight of each mode** (added after predictions 1 to 3 ran, before this read). Balancing is a factor on each
   mode, whatever state the chip is in, so the three off-cone jobs of 2026-11-28 read it through their lost routing.
   On mesh 29dc6ef8 the share of each mode that holds 0.005 or more, the two default jobs over the `[]` job, lies
   between 1/1.3 and 1.3 on modes 22 and 23. **Falsifier:** either mode outside that band while the two default jobs
   agree with each other inside it.

5. **What the weight is** (post hoc: seen in the weights of mesh 500c4fab, where the default over `[]` ratios follow
   one over the `t_out` of the calibration read at submission). Test on data not yet set against `t_out`: on mesh
   29dc6ef8, and in the two paired jobs of 2026-10-21, the logarithm of the default over `[]` share of a mode falls
   on `c - k log t_out` with `k` between 0.7 and 1.3. **Falsifier:** `k` outside that band by more than two standard
   errors.

6. **October's packets** (post hoc). On 2026-10-18 `t_out` reads about 5 on modes 0 to 11 and 200 to 400 on modes 12
   to 23, so a division by it turns one click on a low mode into about fifty. Prediction, before the counts were set
   against it: in belenos_mesh job-16, each count of 16 or more on modes 0, 1, 5 and 9, multiplied by `t_out` and
   scaled back to the job's samples, lies between 0.6 n and 1.4 n for a whole number n of clicks, mostly n = 1.
   **Falsifier:** the median of those values lies outside 0.6 to 2.4, or under 80 % of them fall in such a window.

**Stop rule.** If prediction 3 holds on every retained pair, the retained runs answer the question of the job and no job
is written.
