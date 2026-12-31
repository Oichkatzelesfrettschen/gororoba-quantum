# Prediction for the loss of score at the true motion

Recorded 2026-12-30T20:22Z, before the score surface of any planted body is computed. The losses of the four pairs
below are known.

## What the first record left

The planted bodies of [PREDICTIONS-faint-motion.md](PREDICTIONS-faint-motion.md) refute F-1 and F-2: at score 5.5 to
6.5 the root mean square of the error is 0.89 arcsec a day, under the 1.05 of the linker, and 0.9 percent are off by
2.8 or more. F-3 and F-4 hold. By that record cause C is left, something of the place of 2003 UP292.
[peak_trace.py](peak_trace.py) finds no such thing in the bins: the signal lies along the whole path, no bin stands
out, and the chi-square of ten segments is 6.6 for nine degrees of freedom. What it finds is flat ground. In sector 19
the score is 6.15 at the listed motion and 5.83 at the true one, 2.8 arcsec a day away.

The linker keeps one motion of each peak and gives it one scatter. The score surface holds more: how much each other
motion loses. For an orbit through both places the loss is the drop of the sum of the two squared scores from the two
peaks. The least loss over the orbits, found with the two surfaces, is:

| pair | peaks | least loss | at |
| --- | --- | --- | --- |
| 2003 VS2 | 12.63, 12.65 | 0.3 | 36.1 au |
| Chaos | 10.19, 10.61 | 9.7 | 41.0 au |
| 2003 UP292 | 6.15, 5.42 | 6.4 | 27.5 au, JPL 27.9 |
| the linked pair (827, 446), (714, 978) | 6.13, 5.84 | 17.3 | 55.7 au |

The pair that the linker accepts loses the most, and the body that it refuses loses less. That was seen first and
explained after, so it needs a test on other bodies.

## Method

The bodies planted before that were found at 5.5 to 6.5, 128 in sector 19 and 91 in sector 45, are planted again and
their surfaces are read at their true motions. Every body of one sector with every body of the other gives a sum of
two losses. The least loss of a pair is a minimum over orbits and the sums are not, so a real pair loses less than the
sums and the share of sums above a pair's loss is an upper limit of its chance.

## Predictions

- **U-1.** The median of the sums is under 8.
- **U-2.** 2003 UP292 is ordinary: at least 5 percent of the sums are as large as its loss.
- **U-3.** The linked pair is not: at most 1 percent of the sums are as large as its loss. Then it is struck as one
  body. Between 1 and 5 percent it is weakened, and above 5 percent the surfaces say nothing against it.
