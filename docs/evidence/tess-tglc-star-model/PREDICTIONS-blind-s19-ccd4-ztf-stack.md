# Prediction record: the CCD 4 core 0,7 peak in ground-based ZTF images

Written before any ZTF pixel is fetched for this field. The image metadata and the retained sector 19 tables were read for the design.

The peak of TESS sector 19 at CCD 4 raw (117, 1901), 33 au, snr 7.078, is neither confirmed nor excluded. JPL's identification service, asked again on 2026-12-26, lists no slow body near it (nearest 2019 BX15,
158 px). Two readings came after its record: the V4 pass of CCD 4 puts its place near 5.3 at 33 au, under the shell threshold of 6.376, and its cross-sector family spans 31.5 to 34.65 au, while one TESS
sector fixes a distance near 33 au to about 20 percent. The test is the one that identified the CCD 3 peak
([record](PREDICTIONS-blind-s19-ccd3-ztf-stack.md), [results](blind-s19-ccd3-ztf-stack-results.md)).

## What carries over

The family, the score, both nulls, the search radius, the cells, the injections, the discovery standard and the order of work are those of the CCD 3 record with its amendments, and the code is the same file with a third
field, `ccd4`. The family is every bound orbit from 20 to 60 au that follows this peak's track. The code's control, 2007 XV50, passed on the CCD 3 field and is not repeated.

- **Images.** 124 difference images on 54 nights hold the reference track, 115 on 53 nights the reversed one.
- **Seed.** Index 0 of [draw-2026-12-26T190001Z.json](../anu_qrng/draw-2026-12-26T190001Z.json).
- **Expected brightness.** The peak's 0.5 to 0.65 e/s are V 22.0 to 21.7 on the record's scale, r 21.75 to 21.45 with V - r = 0.25.

## Predictions

- **C-1 (power):** at least 58 of 64 bodies recovered at r = 21.4 and at least 32 of 64 at r = 21.8.
- **C-2 (the peak):** the target cell stays at or below the largest offset-null cell. The stage 3 tail expects 0.35 such peaks a CCD, and the V4 pass does not support this one. The same prediction failed for the CCD 3 peak.
- **Discovery standard, against C-2:** the five tests of the CCD 3 record. A cell above every offset cell that misses one is a follow-up target.
- **Bound:** with C-1 and C-2 holding, a body on the family as bright as the faintest magnitude with at least 58 of 64 recovered is excluded at that completeness.
- **Void:** C-1 failing at r = 21.4 leaves the test without a verdict on a body of the peak's brightness.

The target cell of the forward search is withheld until both nulls and the injections are committed, and it is opened once.

## Limits

A body fainter than about r = 21.8 can be missed. A body whose track differs from the peak's by more than 24 arcsec, or whose distance lies outside 20 to 60 au, is not searched.

## Amendment before any score

Written on 2026-12-26 while the forward search runs: no score, null or injection count of this field has been printed or stored. The text above stays as registered.

- **Brightness.** The 0.5 to 0.65 e/s are on the scale of the stage 3 injections, where 2010 WD81 (V 21.27) matches a 1.43 e/s copy. On that scale the peak is V 22.4 to 22.1, r 22.15 to 21.9, fainter by 0.41 mag than
  the value above, which uses the CCD 3 record's scale (0.95 e/s at V 21.3). 2018 PO175 came out 0.2 to 0.4 mag fainter than the latter scale gives, so the fainter value is the better expectation. Both rest on one body each.
- **Bound.** The bound is the faintest magnitude at which it and every brighter one have at least 58 of 64 recovered. It is stated whenever such a magnitude exists and C-2 holds, whether C-1 holds or not.
- **What the bound says of the peak.** At r = 22.2 or fainter it excludes the peak on both scales. At 21.8 it excludes the brighter scale alone and leaves the peak open. At 21.4 or brighter the test has no verdict on the peak.
- **Unretained numbers.** The V4 reading of 5.3 and the distance of 158 px come from working files; the retained [admission.tsv](blind-s19-ccd-stage3/admission.tsv) gives 156.74 px to 2019 BX15. No prediction uses them.
