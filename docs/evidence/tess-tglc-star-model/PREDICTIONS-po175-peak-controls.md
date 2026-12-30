# Planted causes as high as the sector 59 peak

[po175-map-null-results.md](po175-map-null-results.md) left the origin of the sector 59 peak (z 4.48, 1.0 px and 4.0 px from
the predicted track) open. Its star, jitter, outside and static plants never fired their flags on the real strip. This record precedes
every planted reading on real source-free maps other than the one center of that file, and every crop-filter map of CCD 59-1-3.
Script: [po175_peak_controls.py](po175_peak_controls.py).

## Why the earlier plants were missed

- The star and jitter plants read a score of 0.52, against 3.31 at the peak. They tested the plant and not the flag.
- The filter takes the median of every pixel out. A star of constant light leaves a mean of zero, so it cannot make a peak. A residual
  that makes one follows the star light and changes while the track passes.
- The unplanted map fired the gradient and shoulder flags already.

## Opened before this record

- Everything in the earlier results file, with the 430 crop maps of 59-1-4. The readings of the peak: correlation with the star light
  -0.003 and with its gradient -0.017, least score with a sixth of the bins left out 0.72 of the whole, reversed track -0.15, widths
  2.5 and 3.25 px, no higher point within 2 px.
- A dry run on synthetic strips with 26 sites. It fixed the site rule, the cause rule and the run time.
- Counts of known distant bodies by brightness (JPL small-body database).

## Sites

The candidates are the 430 crop maps of 59-1-4, each read at the peak's offset (1, 4) px and at (-1, -4) px. An additive recurrence orders the
860 sites. The first 150 where no flag fires before the plant are taken. The flags and their limits are those of the earlier record.

## Plants

Each cause is planted with the flux at which the read point has z 4.48 within 0.05, found by doubling and false position. A site
where no flux up to 348 e/s (256 times the brighter registered plant) gives that height counts as a site where the cause cannot make the peak.

| Cause | Plant | Reading that betrays it |
|---|---|---|
| star | flux on the track in proportion to the star light under it, from the map's own field | correlation with the star light |
| jitter | flux in proportion to the gradient of that light | correlation with the gradient |
| few stars | three passes of seven bins | least score with a sixth of the bins left out |
| outside | a moving source 2.5 px beyond the read point | highest point within 2 px, over the peak |
| static | pixels that brighten when the track passes and again when the reversed track does | reversed over forward score |
| row, column | a moving bar of 11 px along x or y | width along x or y |
| moving | a constant source on the track | none may fire |

## Rule

A site is like the peak when the cause reaches the height there and its own reading is no more telling than the peak's. A
cause is rejected when the upper end of the 95 percent Wilson interval of the share of such sites lies below 0.05: at most 2 of 150. The star residual falls with
star, jitter and few stars together; static structure falls with static, row and column together. Otherwise the cause stays undecided.

Chance maximum: the 430 maps of 59-1-4 and the 172 of 59-1-3 are pooled. It is rejected when the upper end of the chance in three
sectors lies below 0.05: at most 3 of 602 maps at z 4.48 or above. The two earlier maps count.

A rejection at 5 percent says that such maxima are rare, and not that a body is likelier. The rate of chance maxima is therefore set beside a bound on the
rate of unrelated bodies: the known distant bodies as bright as the median planted source, each at its perihelion brightness, spread over the sky, times 5 for the
crowding toward the ecliptic. If chance maxima outnumber such bodies by 10 or more, chance stays the likelier account whatever the
5 percent test says.

## Predictions

| ID | Quantity | Predicted | Against it |
|---|---|---|---|
| K-1 | share of sites quiet before the plant | 0.15 to 0.45 | outside |
| K-2 | star | rejected, median correlation 0.15 to 0.45 | undecided, or a median outside |
| K-3 | jitter | rejected | undecided |
| K-4 | few stars | rejected, since at most 15 of 150 sites reach the height | more sites reach it |
| K-5 | outside | rejected | undecided |
| K-6 | static, row, column | each rejected | any undecided |
| K-7 | moving source | no flag on 120 sites or more; every reading of the peak within its central 95 percent | fewer; a reading outside |
| K-8 | maps of 59-1-3 at z 4.48 or above | 0 to 2 | 3 or more: chance is no longer rejected |
| K-9 | pass rate of the rule on 59-1-3, crop filter | 0.01 to 0.09 | outside |
| K-10 | chance maxima per unrelated body in one map | 10 or more | fewer |

K-3 is the least certain: the gradient is spread more evenly along the track than the light.

## Limits stated in advance

- A cause that gives half of the height, with noise for the rest, is not tested.
- The plants carry the excess on the track alone, where it is read.
- Sites share sky and controls, so the Wilson interval at 150 is somewhat too narrow.

## Commands

`CALIB` and `WIDE` hold the inputs of po175_sector.py. `OUT` is blind-s19-ccd3/po175-peak-controls.

```sh
S=docs/evidence/tess-tglc-star-model
"$PYTHON" $S/po175_peak_controls.py plant --calib "$CALIB" --wide "$WIDE" --out "$OUT" --maps 150
"$PYTHON" $S/po175_peak_controls.py neighbor --calib "$CALIB" --wide "$WIDE" --out "$OUT"
"$PYTHON" $S/po175_peak_controls.py bodies --out "$OUT"
"$PYTHON" $S/po175_peak_controls.py judge --out "$OUT"
"$PYTHON" $S/po175_peak_controls.py check --out "$OUT"
```

## Addendum: sites the flux search gave up (written after the first run, before the second)

The first run rejects every cause. Its flux search breaks the rule above: the step limit was already spent when a crossing
appeared at the last doubling, so 23 row, 2 jitter and 1 star sites whose z passes 4.48 were counted as sites where the cause cannot make
the peak. Of the 7 row sites that were closed, 2 are like the peak, and 2 of 150 is the most the rule allows. The commit
"planted causes of the sector 59 peak, first run" keeps the tables.

The rule, sites, plants, limits and tolerance stay. The search now closes every crossing. Without one it also reads the fluxes a factor of the
square root of two beside the highest point, since z falls again for bright sparse plants.

| ID | Predicted for the second run | Against it |
|---|---|---|
| K-11 | row, and with it static structure, becomes undecided: 3 or more of 150 sites are like the peak | 2 or fewer |
| K-12 | star and jitter stay rejected | either becomes undecided |
| K-13 | the verdicts of outside, static and column stay, since every site of theirs was closed | any changes |

Read in the first run and not predicted: the peak's width along x, 2.5 px, equals the largest of the 150 moving sources (97.5th
percentile 2.25 px), so K-7 fails in its second part; K-10 fails with 6.0 chance maxima per body.

## Addendum: a height missed between two fluxes

A reviewer built a height that passes the goal between two sampled fluxes and is reported as never reaching it. Sites without a crossing count against a cause, so such a miss would favor rejection. The search now reads four fluxes per
doubling over the whole range, and halves every interval whose higher end plus its own change of z would reach the goal, down to 1/32 of a doubling. Sites with a crossing are read as before.

| ID | Predicted | Against it |
|---|---|---|
| K-14 | star and jitter reach the height on at most 60 of 150 sites each (42 and 39 before), and few stars on none | more; or few stars reach it, against the clipping bound |
| K-15 | every verdict stays | a verdict changes: the first count then rested on missed crossings |
