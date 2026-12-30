# The forced cross-sector read between its members, and its midpoint rank: results

[Predictions](PREDICTIONS-blind-s19-cross-between.md), [tables](blind-s19-cam3-ccd2/between-members/),
[summary](blind-s19-cam3-ccd2/between-members/summary.txt), `blind_s19_cross_between.py report OUT --check`.

The 16 points come from seed 10456, index 2 of `docs/evidence/anu_qrng/draw-2026-12-28T194132Z.json`.

On stand-ins whose members lie within 0.13 px of each track drawn between them, the read loses nothing measurable for a
body between members. The real sector 20 family is looser, with a median of 0.24 px and up to 1 px in the worst bin, and is
[measured apart](blind-s19-cross-gaps-results.md): it loses nothing in the sum over bodies either. The midpoint rank is fair in both time directions on five of the six stand-ins. All four predictions hold.

| Stand-in | Median gap, px | Score between over score on the member, median (range) | Found of 16, between and on members: 0.26, 0.40, 0.50 e/s |
|---|---:|---:|---|
| `anchor-row5` | 0.066 | 1.000 (0.989 to 1.009) | 7, 7; 15, 15; 16, 16 |
| `anchor-row85` | 0.066 | 0.999 (0.988 to 1.010) | 10, 10; 16, 16; 16, 16 |
| `sector20-row5` | 0.072 | 1.000 (0.954 to 1.044) | 7, 7; 13, 13; 15, 15 |
| `sector20-row85` | 0.072 | 0.999 (0.962 to 1.015) | 6, 6; 12, 12; 16, 16 |
| `sector20-dense-row85` | 0.044 | 1.001 (0.982 to 1.020) | 6, 6; 12, 12; 16, 16 |

| Id | Verdict |
|---|---|
| BM-1, each median ratio between 0.97 and 1.03 | holds, 0.999 to 1.001 |
| BM-2, the two arms differ by at most 10 of 240 | holds, 183 and 183 |
| BM-3, 0 to 15 of 96 displaced ranks at or below 0.05 in each direction | holds, 7 forward and 9 reversed, where 4.8 is expected |
| BM-4, own-place median rank between 0.05 and 0.95 in at least 11 of 12 reads | holds, 11; the twelfth is `anchor-row135` forward, 0.999, the pixels the peak was selected on |

## Reading

- The grid of a stand-in is dense enough that an orbit between its members stays within 0.13 px of one of them, where
  the matched filter loses under 1 percent. At such gaps a flux limit needs no correction.
- Both arms of a pair share pixels, place and flux, so their equal counts are expected at such gaps. They say nothing
  about how often a body is found: that rate depends on the place and the flux, as the rehearsal showed.
- BM-3 finds no unfair rank within its band. Its counts, 7 and 9, both lie above the 4.8 expected, and a band of 0 to 15
  does not exclude an excess of about twofold. The low ranks of the subtraction control on the sector 20 cutout are
  therefore not shown to come from the rank, and a small part of them is not excluded.

## Limits

- The real sector 20 family is no regular grid, and a body there can lie up to 1 px from a member (median 0.24,
  [cutout results](blind-s19-cam3-ccd2-cross-sector-results.md)). Those are distances in the worst bin, while the 0.13 px here is a
  root mean square over the bins. An earlier form of this record compared the two and gave the loss at 1 px as 32 percent
  by a formula for a steady offset. [Injections](blind-s19-cross-gaps-results.md) on the 34 loosest of 3,000 orbits, up to 1.05 px from a
  member, show none in their sum.
- The stand-ins are two regions of one CCD read with three bundles, so the counts are correlated and BM-3 tests about
  two fields, not 96 places.
