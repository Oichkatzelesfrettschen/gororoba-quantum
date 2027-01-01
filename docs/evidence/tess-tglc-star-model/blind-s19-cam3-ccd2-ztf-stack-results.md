# The camera 3 CCD 2 peak near 78 au is not seen in ZTF images to r 21.4

[Prediction](PREDICTIONS-blind-s19-cam3-ccd2-ztf-stack.md), code [blind_s19_ccd3_ztf_stack.py](blind_s19_ccd3_ztf_stack.py), field `cam3`, tables
[blind-s19-cam3-ccd2-ztf-stack/](blind-s19-cam3-ccd2-ztf-stack/), text [before](blind-s19-cam3-ccd2-ztf-stack/before-opening.txt) and
[after opening](blind-s19-cam3-ccd2-ztf-stack/opened.txt).

The home cell reads 6.22, under the median of 80 offset cells (6.25) and their largest (6.89). By the written tests it is noise.

| Id | Prediction | Measured | Verdict |
|---|---|---|---|
| C3-1 | at least 50 of 64 planted bodies of r 21.8 and 20 of 64 of r 22.2 above the largest offset cell | 17 and 1 | fails |
| C3-2 | noise | 6.22 against 6.89, tail p 0.57 | holds |

- **What is excluded.** 61 of 64 planted bodies of r 21.4 pass. The peak's own range is r 21.7 to 22.4, so the stack tests none of it well: 17 of 64 at 21.8. The
  prediction tied the exclusion of the bright half to C3-1, and C3-1 fails. The peak stays undecided.
- **Why it is shallow.** The track meets 117 images on 34 nights and 85 enter the stack. The [far peak](blind-s19-ccd4-far-ztf-stack-results.md) of camera 1 had planted
  bodies of r 21.8 near S 12; here they are near 6.5.
- The planted bodies and nulls were committed (6603c25b2) before the cell was opened.
