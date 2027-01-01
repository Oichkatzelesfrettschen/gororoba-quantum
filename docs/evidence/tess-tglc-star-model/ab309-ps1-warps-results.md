# (2015 AB309) is in Pan-STARRS exposures of 2010 to 2013, on the orbit that ZTF gave it

[Prediction](PREDICTIONS-ab309-ps1-warps.md), code [ab309_ps1_warps.py](ab309_ps1_warps.py), tables [ab309-ps1-warps/](ab309-ps1-warps/),
text [report.txt](ab309-ps1-warps/report.txt).

The source that a ZTF stack found in images of 2018 and 2019 ([result](ab309-ztf-region-results.md)) is the lost body. Carried back to
October 2010 to November 2013, its orbits reach S 9.95 in 36 Pan-STARRS exposures of 16 nights, where the largest of 160 control cells is 5.08. The
catalogued orbit, 87 arcsec away in 2010, 24 in 2012 and 7 in late 2013, reads 0.05. The published places, of January 2015 to February 2016, had
left both open.

| Id | Prediction | Measured | Verdict |
|---|---|---|---|
| PW-1 | at least 72 of 80 planted bodies of r 22.27 above the largest early control cell | 78 of 80, median S 15.7 | holds |
| PW-2 | early home cell S 8 to 20, above every control cell, both halves at 2.5 or more | 9.95 against 5.08; halves 8.51 and 5.20 | holds |
| PW-3 | catalogued orbit under 4, early | 0.05 | holds |
| PW-4 | late home cell above every late control cell | 4.955 against 4.974 | fails |
| PW-5 | r 22.27 within 0.4, early | 22.85 | fails |

- **All three filters carry it.** On the orbit that the whole early set picks, g, r and i read 3.3, 6.4 and 7.0.
- **Both surveys pick the same orbit** (read after the home cell). The family is 19 arcsec in radius in October 2010, and the orbit that the early set picks
  lies 1.6 arcsec from the one that ZTF scores highest, 1.0 in 2011 and 0.2 in 2013.
- **The brightness misses for the filter's sake** (read after the home cell). The filter takes a star for a Gaussian of the header's
  width. On bright stars of the same exposures it keeps 0.72 of the flux within 3 arcsec, so 0.36 mag are missing and the body is near r 22.5.
  The planted bodies are such Gaussians: one of r 22.8 stands for a real body of r 22.44, and 78 of 80 of those pass too.
- **The late set is short.** It holds 16 exposures in one filter on 4 nights, and 27 of 80 planted bodies of r 22.8 pass its bar. Its home
  cell would rank second among 144.

## What was changed on the way

The first run gave no early control cell: the references of four exposures hold one pixel or none at the place. The
[amendment](PREDICTIONS-ab309-ps1-warps.md) leaves such an exposure out; no early number had been read. Nulls and planted bodies were
committed (95e5a5a74) before the home cell was opened, and the opening run wrote them again byte for byte.

## Limits

- 21 of 57 early exposures are out, by a gap at the place or for want of two references there. The plan took four references by date, without knowing
  which of them cover the place.
- The family holds 3,516 orbits within 3 arcsec of the best ZTF track, which carry to 19 arcsec in 2010; the control cells carry the same family.
- Early and late share the telescope of the published places, on other nights.
- The peak of TESS sector 19 that led to the ZTF family is not tested here on its own.
- No single exposure shows the body at a level that would measure its place, so no astrometry is offered.
