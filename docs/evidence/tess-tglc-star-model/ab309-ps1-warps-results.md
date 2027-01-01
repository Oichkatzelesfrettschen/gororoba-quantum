# (2015 AB309) is in Pan-STARRS exposures of 2010 to 2013, on the orbit that ZTF gave it

[Prediction](PREDICTIONS-ab309-ps1-warps.md), code [ab309_ps1_warps.py](ab309_ps1_warps.py), tables [ab309-ps1-warps/](ab309-ps1-warps/),
text [report.txt](ab309-ps1-warps/report.txt).

The source that a ZTF stack found in images of 2018 and 2019 ([result](ab309-ztf-region-results.md)) is the lost body. Carried back to
October 2010 to November 2013, its orbits reach S 9.95 in Pan-STARRS exposures, of which 19 on 10 nights hold the place, where the largest of 160 control cells is 5.08. The
catalogued orbit, one track 89 arcsec away in 2010, 56 in 2011 and 7 in late 2013, reads 0.05. The published places, of January 2015 to February 2016, had
left both open.

| Id | Prediction | Measured | Verdict |
|---|---|---|---|
| PW-1 | at least 72 of 80 planted bodies of r 22.27 above the largest early control cell | 78 of 80, median S 15.7 | holds |
| PW-2 | early home cell S 8 to 20, above every control cell, both halves at 2.5 or more | 9.95 against 5.08; halves 8.51 and 5.20 | holds |
| PW-3 | catalogued orbit under 4, early | 0.05 | holds, a weak test |
| PW-4 | late home cell above every late control cell | 4.955 against 4.974 | fails |
| PW-5 | r 22.27 within 0.4, early | 22.85 | fails |
| PW-6 | with any one night left out, the home cell above all 160 control cells | 16 of 16; closest 7.34 against 4.84 | holds |
| PW-7 | eight nights and the other eight, each 2.5 or more | 8.44 and 5.34 | holds |
| PW-8 | stacked flux peaks within 0.5 arcsec, width 0.8 to 1.25 of a star's | 0.13 arcsec; 1.48 against 1.26 arcsec, 1.17 | holds |
| PW-9 | 160 mixed cells, each night at the offset of another cell, at 6.5 or less | largest 4.56 | holds |

PW-6 to PW-9 were written after the home cell was read and before their numbers existed.

- **All three filters carry it.** On the orbit that the whole early set picks, g, r and i read 3.3, 6.4 and 7.0. Under the assumed colors they give r 23.22, 22.83
  and 22.70, with errors of 0.33, 0.17 and 0.15 from S: one brightness fits (chi-square 2.2 for 2).
- **The catalogued orbit is no rival.** Its error ellipse is hundreds of arcsec long, so one track of it misses the body in most cases, whatever the ZTF source is.
  PW-3 is a weak prediction. The evidence is the ZTF orbit against its control cells.
- **Both surveys pick nearby orbits** (read after the home cell). The orbit that the early set picks lies 1.5 arcsec in 2010, 1.0 in 2011 and 0.2 in 2013
  from the one that ZTF scores highest ([table](ab309-ps1-warps/apart.tsv)). 20 of the 3,516 orbits lie as close on all three dates. Half of the family is within 3.7 arcsec in 2010, so 2010 alone says little.
- **Its width agrees with a real star** (an inference). The star of PW-8 is the filter's Gaussian. If a real star were a wider Gaussian that loses a factor 0.72 in that filter, it would
  be 1.18 times as wide after it, and the stack is 1.17 times as wide.
- **One night is strong.** The two exposures of 2011-11-30 (MJD 55895) read 7.17 on the picked orbit, where the mean flux gives 5.24. One flux fits the ten nights (chi-square 12.8 for 9). Six of the 16 nights give no score there, as the place falls
  into a gap or onto a star; the other ten are all above zero.
- **The filter explains most of the missing brightness** (read after the home cell). The filter takes a star for a Gaussian of the header's
  width. On bright sources of the same exposures, galaxies not told apart, it keeps 0.72 of the flux within 3 arcsec, so up to 0.36 mag are missing and the body is near r 22.5.
  In 2010 to 2013 it was farther from the Sun than in 2018 and 2019, 31.1 against 30.7 au, which is 0.06 mag. About 0.16 mag stay open, with an error of 0.11 from S alone.
  The planted bodies are such Gaussians: one of r 22.8 stands for a real body of r 22.44, and 78 of 80 of those pass too.
- **The late set is short.** It holds 16 exposures in one filter on 4 nights, and 27 of 80 planted bodies of r 22.8 pass its bar. Its home
  cell ranks second among 145; 16 further control cells fall under the weight floor.

## What was changed on the way

The first run gave no early control cell: the references of four exposures hold one pixel or none at the place. The
[amendment](PREDICTIONS-ab309-ps1-warps.md) leaves such an exposure out; no early number had been read. Nulls and planted bodies were
committed (95e5a5a74) before the home cell was opened, and the opening run wrote them again byte for byte. The first opening asked no least weight of the home
cell, as it does of a control cell; a reader found it. With that floor every number of the home cell is the same.

## Limits

- The halves of PW-2 split at the median date of the planned exposures, inside one night; PW-7 splits by whole nights.
- 21 of 57 early exposures are out, for want of two references anywhere near. Of the 36 used, 17 have a gap or a star at the place itself. The plan took four references by date, without knowing
  which of them cover the place.
- The mixed cells of PW-9 are turns of one assignment of offsets to nights and share single nights, so they are fewer than 160 independent trials.
- Every null shares the family and the fetched squares. A reversed or permuted track of the body leaves those squares, so none was read.
- The family holds 3,516 orbits within 3 arcsec of the best ZTF track, which carry to 19 arcsec in 2010; the control cells carry the same family.
- Early and late share the telescope of the published places, on other nights.
- The peak of TESS sector 19 that led to the ZTF family is not tested here on its own.
- No single exposure here shows the body at a level that would measure its place. [Subaru exposures of 2016](ab309-hsc-frames-results.md), read later, do.
