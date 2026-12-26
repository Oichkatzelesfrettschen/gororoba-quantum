# In-sector vetting of the CCD 3 peak at core 5,7: results

Later identification (2026-12-26): the peak is the trans-Neptunian object 2018 PO175 ([ZTF stack results](blind-s19-ccd3-ztf-stack-results.md)), which the JPL answers retained here, from 2026-12-21, do not list.

The peak at core 5,7 of sector 19 camera 1 CCD 3 (column 1433, row 1998, 36.3 au) survives in-sector vetting under the
rule of [its prediction record](PREDICTIONS-blind-s19-ccd3-candidate-vetting.md). No catalogued body matches it, no
stationary source or off-track structure carries it, and it passes the segment rule. That rule also passes 59 of the 64
null maxima, so the pass carries no weight. In-sector vetting therefore rules out a known body and two kinds of
artifact, and leaves the reality of the source to the sector 59 and 73 stacks.

## Run

[blind_s19_ccd3_vet.py](blind_s19_ccd3_vet.py) `score` at 984bcc19b on the build host (6 workers, 18 minutes), on
the CCD 3 binned and stage 2 trees whose `mosaic.npy`, `grids.npy`, `time.npy` and `bins.json` match the
workstation tree of [blind-s19-ccd3-variants-results.md](blind-s19-ccd3-variants-results.md) by sha256 (`mosaic.npy`
7a8aae2f...). `known` asked JPL sb_ident at the eight epochs of `track.tsv`. Outputs:
[segments.tsv](blind-s19-ccd3/vetting/segments.tsv), [controls.tsv](blind-s19-ccd3/vetting/controls.tsv),
[track.tsv](blind-s19-ccd3/vetting/track.tsv), [known.tsv](blind-s19-ccd3/vetting/known.tsv),
[summary.txt](blind-s19-ccd3/vetting/summary.txt) and `sb-ident.json.gz`, the sb_ident answers.

After the adversarial review, `score` at 65f7bb9b2 ran again on the same inputs (numpy 2.5.5, scipy 1.18.1, astropy
8.0.3, torch 2.15.0) and reproduced `segments.tsv`, `controls.tsv` and `track.tsv` byte for byte; it adds
[track-bins.tsv](blind-s19-ccd3/vetting/track-bins.tsv), every bin's pixel, sky position, weight, per-bin score and
stationary score, and a summary line over those bins. `known` at the same commit asks sb_ident for comets beside
asteroids and, for each body within 120 arcsec of the track at an epoch, JPL Horizons positions seen from TESS
(500@-95) at the bins within a day of that epoch: [crossings.tsv](blind-s19-ccd3/vetting/crossings.tsv), with the
answers in `horizons.json.gz`. The comet query is a post-review addition, not part of VK-1, and returns no comet.

## Predictions against outcomes

| Prediction | Outcome | Verdict |
|---|---|---|
| VK-1: no catalogued body identifies the peak | 63 bodies within 0.25 degree over the eight epochs, every one moving 9.0 to 13.4 times the track's 3.0 to 3.3 arcsec/h; the nearest is 56.4 arcsec away (2010 GV78, epoch 0) | holds |
| VS-1: p1 at least 0.8 | 253 of 253 recovered grid7 injections pass; 12 of 12 with peak score 6 to 9 | holds |
| VS-2: p0 from 0.3 to 0.7 | 59 of 64 null maxima pass, p0 = 0.92 | fails: the rule passes nulls as on CCD 4 |
| VS-3: 2007 XV50 passes | 6 of 6 positive, largest share 0.259 | holds |
| VS-4: the peak passes | segments +5.97, +3.76, +3.62, +3.58, +5.55, +1.31; 6 of 6, largest share 0.251 | holds, weight p1 / p0 = 1.08 |
| VF-1: stationary scores at the six midpoint pixels below the core's 99th percentile | largest 0.819 against 2.077 (over all 145 weighted track bins, exploratory: 1.990) | holds |
| VO-1: largest off-track robust score below 0.6 times the peak's | 1.091 against 0.6 x 10.001 | holds |

By the verdict rule the peak survives. With p0 above 0.8 its segment pass carries no weight, so the survival rests on
VK, VF and VO. Those checks reject a catalogued body and extended structure as the carrier. VF-1 samples six of the
track's pixels; a stationary source between them would add to about one segment's bins, which the segment profile and
the per-bin scores below would show. None of these checks separates a faint moving body from a noise maximum. The one
in-sector check that could still have refuted the peak, the stability of the null that normalizes its snr, leaves the
excess intact ([blind-s19-ccd3-null-scale-results.md](blind-s19-ccd3-null-scale-results.md)), so the decision passes
to the sector 59 and 73 stacks.

The five nulls that fail the rule do so narrowly: cores 0,0 and 1,7 have share 0.408 and 0.409 against the limit of
0.40, and cores 0,2, 2,2 and 4,0 have 4 of 6 segments positive. Most noise maxima spread their score over the six
segments as evenly as a steady source does, so the rule's false-pass rate on this CCD is 92 percent.

## Exploratory checks

These ran after the outcomes above were read, so none of them was predicted.

- Robust-score rank. The robust score sums the clipped per-bin scores along the track, as the segment rule does. Under
  it the peak scores 10.001, and 2 of the 64 reversed null maxima score at or above that (median 8.436, largest
  10.627). Under the search's snr statistic none of the 64 reaches the peak, as admission recorded. The two statistics
  rank this peak differently, and the robust statistic gives it no excess over the nulls.
- Per-bin profile ([track-bins.tsv](blind-s19-ccd3/vetting/track-bins.tsv), bins 15 to 172). Along the V4 track 145 bins
  carry weight. Their per-bin score has median 0.995 and largest 1.596 (the clip is 1.6), and no bin exceeds 2; the
  largest stationary score at any of those pixels is 1.990, below the core's 99th percentile of 2.077. The score is spread over the arc rather than carried by a few bins, which a faint steady
  source produces and a single transient does not.
- 2010 GV78 (V 21.9, a main-belt body moving 32 arcsec/h). Its geocentric path passes within 3.6 arcsec of the track
  about 2 hours before the first bin. JPL Horizons seen from TESS (COMMAND 833016, CENTER 500@-95, astrometric RA and
  Dec) puts it 1.12 px from the track at the centre of bin 0 (BTJD 1816.152) and 4.37 px away at bin 1
  ([crossings.tsv](blind-s19-ccd3/vetting/crossings.tsv)). Bins 0 to 14 carry no weight at the track's pixels: a
  recomputation of the core with bin 0 removed returns the same robust score and segments to the last digit. The
  crossing contributes nothing.
- 2014 OP114 (V 21.4, 40 arcsec/h), from the post-review query: 99.5 arcsec from the track at the last epoch, it reaches
  1.96 px at bin 188, the last bin, and bins after 172 carry no weight there. It contributes nothing either. The table
  covers bodies near the track at the eight epochs; a body crossing between epochs (up to 5.5 days apart, while a
  main-belt body crosses the 0.25 degree box in about a day) would show as a few high per-bin scores, which the
  profile above does not contain.

## Next checks

- Stacks along the orbit family in sectors 59 and 73 under
  [their prediction record](PREDICTIONS-blind-s19-ccd3-cross-sector.md), which fixes the 216-member family's footprint
  before any pixel is fetched.
- The segment rule as written carries no weight on either CCD. A rule calibrated on its null false-pass rate (a share
  limit or a minimum segment score set from the 64 nulls) would need its own prediction record and a fresh CCD.
