# Results: the CCD 4 core 6,7 peak near 80 au reads noise in ZTF

Record: [PREDICTIONS-blind-s19-ccd4-far-ztf-stack.md](PREDICTIONS-blind-s19-ccd4-far-ztf-stack.md), with its amendments. Code: [blind_s19_ccd3_ztf_stack.py](blind_s19_ccd3_ztf_stack.py), fields `far` and `far7`. The nulls, the reversed cells and the injections of both tracks were committed with both home cells withheld (498a14b42); each home cell was then opened once.

Neither track of the peak at raw (1629, 1859) clears the null: S = 7.70 and 8.04 against a shared bar of 8.568. Of the bodies planted on each family at r = 21.8, 63 and 64 of 64 clear that bar. Both registered predictions hold.

## Outcome

| Item | Prediction | Measured | Verdict |
|---|---|---|---|
| F-1 (power) | at least 58 of 64 at r = 21.4 and 45 of 64 at r = 21.8 exceed the larger offset bar, 8.568 | 64 and 64 at 21.4; 63 and 64 at 21.8 (tracks `far` and `far7`) | holds |
| F-2 (77.8 au track) | noise | S = 7.70, tail p 0.11 | holds |
| F-2 (85.6 au track) | noise | S = 8.04, tail p 0.06 | holds |

The bars over both tracks are 8.568 (160 offset cells) and 8.848 (162 reversed cells). Both home cells stand in the upper quarter of their nulls (quartiles 6.6, 6.9 and 7.4 on `far`; 6.6, 7.0 and 7.4 on `far7`) and below the top. The best trial of `far` is also 2.26 times as wide as a point source; that of `far7` has the width of one (1.08).

## What the test excludes

A steady source of r = 21.8 or brighter on the bound orbits of the two families, at the recovered shares above. The two tracks share all 264 images, so their counts are not independent. Against the reversed bar, 8.848, 63 of 64 clear on each track at r = 21.8.

- **Brightness.** The TESS flux of the peak gives r near 21.3, or 21.9 if the choice of the largest peak raised the flux by three quarters. The scale rests on one body ([r = 22.04 +- 0.12](blind-s19-ccd4-ztf-stack-results.md)), on its color between r and the TESS band, on an assumed g - r of 0.65 and on a source that does not vary between TESS and ZTF. The faint end of that range, and the error of its scale, lie beyond r = 21.8.
- **Loss.** The injected bodies read a median S of 17.16 and 17.29 at r = 21.4 and 12.13 and 12.46 at r = 21.8, 23 to 26 percent below the value expected from the weights. The field of the core 0,7 body has the same median, 12.46, at r = 21.8, and 14.79 there on the injected orbit itself, so the search grid is part of the loss.
  That check on the injected orbit, and the magnitudes 21.0 and 22.2, were not run here. Injected bodies share maps, and a neighbor's track can raise a cell.
- **Tracks.** The best trials of the cells lie between 76.6 and 99.0 au and between 71.8 and 96.2 au. The trials reach 24 arcsec and 1.90 arcsec a day on each axis from the two retained tracks. A body between the tracks, which lie 113 arcsec apart at the ends of the 100 days, or on an unbound orbit, is not tested.
- **Method.** The injected bodies carry the same assumed star image as the search. The core 0,7 body was found at 12.86 against 9.02 without night weights. Read after the opening on its own trial, it gives 12.56 without and 10.56 with them ([night-weight-control.txt](blind-s19-ccd4/far-ztf-stack/night-weight-control.txt)); the null of its field was not run with them, and its nights spread at most 1.32, so this does not test a night like the one of 5.45.

## The night that held 88 percent of the weight

The first nulls of `far` reached 58.91 over the offset cells and 61.30 over the reversed ones, with the reversed home cell at 41.42. One night of 166 images in 3.1 hours carried 88 percent of the weight, and S over its map spread 5.45 times as wide as its weights say. A mask on bright places and a cut on single images were tried and dropped.
The rule kept divides each night's numerator and weight by the square of its measured spread where that exceeds 1; the largest cells of `far` fall to 8.385 and 8.713. It was fixed after those nulls were read and before either forward home cell. Whether the shared reference image causes the excess is a hypothesis; a reference built from other nights would decide it.

## Retained files

[far-ztf-stack/](blind-s19-ccd4/far-ztf-stack/) holds the frame lists, the manifests (URL, size and sha256), the withheld and opened cell tables, the injected bodies, and the printed readings before and after the opening.
