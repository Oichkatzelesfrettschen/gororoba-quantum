# Results: the CCD 4 core 6,7 peak near 80 au reads noise in ZTF

Record: [PREDICTIONS-blind-s19-ccd4-far-ztf-stack.md](PREDICTIONS-blind-s19-ccd4-far-ztf-stack.md), with three amendments. Code: [blind_s19_ccd3_ztf_stack.py](blind_s19_ccd3_ztf_stack.py), fields `far` and `far7`. The nulls, the reversed cells and the injections of both tracks were committed with both home cells withheld (498a14b42); each home cell was then opened once.

No source stands on either track of the peak at raw (1629, 1859). Of 128 bodies planted on the two families at r = 21.8, 127 clear the bar. Both registered predictions hold.

## Outcome

| Item | Prediction | Measured | Verdict |
|---|---|---|---|
| F-1 (power) | at least 58 of 64 at r = 21.4 and 45 of 64 at r = 21.8 exceed the larger offset bar, 8.568 | 64 and 64 at 21.4; 63 and 64 at 21.8 (tracks `far` and `far7`) | holds |
| F-2 (77.8 au track) | noise | S = 7.70, tail p 0.11 | holds |
| F-2 (85.6 au track) | noise | S = 8.04, tail p 0.06 | holds |

The bars over both tracks are 8.568 (160 offset cells) and 8.848 (162 reversed cells). Both home cells stand in the upper quarter of their nulls (quartiles 6.6, 6.9 and 7.4 on `far`; 6.6, 7.0 and 7.4 on `far7`) and below the top. The best trial of `far` is also 2.26 times as wide as a point source; that of `far7` has the width of one (1.08).

## What the test excludes

- **Brightness.** The TESS flux of the peak gives r near 21.3, or 21.9 if the choice of the largest peak raised the flux by three quarters. The injections cover all but the last tenth of a magnitude of that range.
- **Tracks.** The families hold orbits between 77 and 99 au and between 72 and 97 au that stay near the two retained tracks. The tracks lie 113 arcsec apart at the ends of the 100 days; a body between them is not tested.
- **Method.** The injected bodies carry the same assumed star image and ride the same kind of path as the trials, so they measure the search and not a fault shared by both. The same stack reads the CCD 4 core 0,7 body at 12.86 against a bar of 9.02.

## The night that held 88 percent of the weight

The first null of this field read 58.91. One night of 166 images in 3.1 hours carried 88 percent of the weight, and S over its map spread 5.45 times as wide as its weights say. After each night is weighted by its measured spread the null falls to 8.38, level with the other fields. The change was made after the first null was read and before either home cell.
Whether the shared reference image causes the excess is a hypothesis; a reference built from other nights would decide it.

## Retained files

[far-ztf-stack/](blind-s19-ccd4/far-ztf-stack/) holds the frame lists, the manifests (URL, size and sha256), the withheld and opened cell tables, the injected bodies, and the printed readings before and after the opening.
