# Prediction record: in-sector vetting of the CCD 3 peak at core 5,7

Written and pushed before the vetting run. The peak is the rank-1 forward snr peak of core 5,7 on sector 19 camera 1
CCD 3 under every background of [blind-s19-ccd3-variants-results.md](blind-s19-ccd3-variants-results.md): column 1433,
row 1998, 36.3 au, velocity (3.846817e-3, 2.959090e-4) au/day east and north, V4 snr 7.657 against S2 6.502. It is the
only uncatalogued position above its shell threshold under more than one background.

## Inputs

[blind_s19_ccd3_vet.py](blind_s19_ccd3_vet.py) `score` on the CCD 3 binned and stage 2 trees, V4 background (the
selected variant), with the work list of [blind_s19_ccd3_shape.py](blind_s19_ccd3_shape.py): the two admitted V4
forward peaks (core 5,7 and the catalogued 2007 XV50 at core 7,2, the positive control), the 256 grid7 injections and
the rank-1 reversed snr peak of each of the 64 cores. `known` then asks JPL sb_ident at the eight epochs of
`track.tsv`: the first bin, the midpoint bin of each of the six segments and the last bin.

## Checks

- VK, catalogued body. A body identifies the peak when it lies within 42 arcsec (2 px) of the track at an epoch and its
  sky rate is 0.7 to 1.3 times the track's. A body within 42 arcsec at another rate is a crossing and marks the segment
  of that epoch.
- VS, segments. The rule of [PREDICTIONS-blind-s19-ccd-stage3-vetting.md](PREDICTIONS-blind-s19-ccd-stage3-vetting.md):
  at least 5 of 6 segment scores above 0 and the largest positive one at most 40 percent of their sum. Calibration: p0,
  the share of the 64 reversed maxima that pass; p1, the share of recovered grid7 injections with peak score 6 to 9 that
  pass. The weight of a pass is p1 / p0.
- VF, stationary source. The stationary score (every bin at one pixel) at the six segment-midpoint pixels of the track,
  against its 99th percentile over the core's 256 by 256 pixels.
- VO, off-track structure. The robust score of the same velocity from the eight origins 10 px away in column, row or
  both.

## Predictions

- VK-1: no body identifies the peak. The mid-sector CCD 3 table holds no slow body within 279 px.
- VS-1: p1 at least 0.8.
- VS-2: p0 from 0.3 to 0.7. Both CCD 4 null controls passed the rule, so a low p0 is unlikely.
- VS-3: 2007 XV50 passes.
- VS-4: the peak passes.
- VF-1: every stationary score at the six midpoint pixels is below the core's 99th percentile.
- VO-1: the largest off-track robust score is below 0.6 times the peak's.

## Verdict rule

The peak is rejected as a new-object candidate when VK-1 fails (it is then a catalogued body), when VS-4 fails while
VS-1 holds, when VF-1 fails (a stationary source carries it) or when VO-1 fails (extended structure carries it); the
record names the failing check. Otherwise it survives in-sector vetting with the weight p1 / p0, and the orbit family and
the sector 59 and 73 stacks follow under their own prediction record. When p0 is above 0.8 a VS-4 pass carries no
weight, and the verdict rests on VK, VF and VO.

## Falsifiers of the predictions

VS-2 fails if p0 is above 0.7 (the rule passes most nulls, as on CCD 4) or below 0.3. VS-3 failing makes the rule
unreliable for a body of this snr, and VS-4 then decides nothing. Hypothesis behind VF-1 and VO-1: the peak's stamp is
narrower than the ePSF (0.94 of its width under V4), which a moving point source does not produce and a residual of a
fixed pattern can; VF-1 or VO-1 failing supports that reading.
