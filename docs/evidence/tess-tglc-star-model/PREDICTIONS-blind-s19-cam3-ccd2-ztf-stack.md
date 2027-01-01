# Predictions: the camera 3 CCD 2 peak near 78 au in ground-based ZTF images

Written 2027-01-01T17:00:40Z, before any ZTF image of this field was fetched. Seen before: the count of public images at the place. The peak at raw (213, 1966) of sector 19 camera 3 CCD 2
stands above the reversed maximum at all four box sizes, and two reads of a sector 20 cutout left it undecided below 0.70 e/s
([results](blind-s19-cam3-ccd2-cross-sector-results.md)). The planted ladder puts it at 0.26 to 0.40 e/s. Code:
[blind_s19_ccd3_ztf_stack.py](blind_s19_ccd3_ztf_stack.py), field `cam3`.

## Test

The stack, the 80 offset cells, the 81 reversed cells, the planted bodies, the night weights and the five tests are those of the
[far peak's record](PREDICTIONS-blind-s19-ccd4-far-ztf-stack.md), for one track: 77.812 au, velocity -3.172789e-4 east and 6.345577e-4 north au/day, the same at all four box sizes.
Trial distances run from 45 to 130 au. The window is 50 days to either side of BTJD 1828.6. Seed: 26807, value 9 of
`docs/evidence/anu_qrng/draw-2026-12-28T194132Z.json`. The home cell stays withheld until the nulls and the planted bodies are committed.

With 20.44 as the TESS zero point and an r - T of 0.25 to 0.5, the peak would have r 21.7 to 22.4.

## Predictions

| Id | Prediction | What counts against it |
|---|---|---|
| C3-1 (power) | at least 50 of 64 bodies at r 21.8 and 20 of 64 at 22.2 exceed the largest offset cell | fewer |
| C3-2 (the peak) | noise: the home cell stays at or below the largest offset cell | the discovery standard, or a follow-up target |

C3-2 rests on the peak's own record: the last third of one orbit carries it, and its reversed core holds an equal peak 6.7 px away. If C3-1 holds at r 21.8, a
home cell at noise excludes the bright half of the range (0.40 e/s); the faint half stays open by the share that C3-1 measures at 22.2.
