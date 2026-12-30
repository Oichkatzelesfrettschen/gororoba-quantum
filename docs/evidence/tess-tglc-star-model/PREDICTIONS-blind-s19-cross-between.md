# The forced cross-sector read between its members, and its midpoint rank: predictions

Recorded 2026-12-29T07:21Z, before any injection between members and before any midpoint rank on a stand-in was computed.

## Question

The injections of `blind_s19_cross_search.py` follow members' exact tracks. How much does the read lose for a body whose
orbit lies between them? And is the rank of a member's midpoint score among the same track's far places, which was
chosen after a first read of the sector 20 cutout, fair on pixels that hold no candidate, in both time directions?

## Inputs

The six stand-ins of [the rehearsal](blind-s19-cam3-ccd2/sector20-rehearsal/README.md): `anchor-row5`, `anchor-row85`,
`anchor-row135`, `sector20-row5`, `sector20-row85` and `sector20-dense-row85`. The tool is
`blind_s19_cross_between.py`.

- `between`, on the five stand-ins off the peak's own rows, at 0.26, 0.40 and 0.50 e/s: 16 orbits drawn inside the grid
  of members with the seed `qrng:docs/evidence/anu_qrng/draw-2026-12-28T194132Z.json#2`, at the 16 registered places.
  Each has a partner in a second copy of the cube: the same flux at the same place on the nearest member's track.
- `midpoint`, on all six: 16 spaced members without flux, forward and time reversed, ranked from below at the family's own
  place and at one registered place each.

Known before: the member-track counts of the rehearsal (24, 49 and 57 of 80 at the three fluxes over these five stand-ins),
the distance of the drawn tracks from their nearest member on three stand-ins (medians 0.045 to 0.072 px, largest 0.123),
and the time of a read. A matched filter of sigma 0.8 px loses 1 - exp(-d^2 / 2.56) of its score at a distance d: 0.2
percent at 0.07 px, 2 percent at 0.24 px and 32 percent at 1 px.

## Predictions

| Id | Statement | Refuted by |
|---|---|---|
| BM-1 | On each of the five stand-ins the median ratio of the two scores of a pair, over its 48 pairs, lies between 0.97 and 1.03 | a median outside that range |
| BM-2 | Over all 240 pairs the reads at p at or below 0.01 differ by at most 10 between the two arms | a larger difference |
| BM-3 | Of the 96 displaced midpoint ranks of each time direction, 0 to 15 lie at or below 0.05, where a fair rank expects 4.8 | 16 or more in either direction |
| BM-4 | At the family's own place the median rank of the 16 members lies between 0.05 and 0.95 in at least 11 of the 12 reads (six stand-ins, two directions) | 10 or fewer |

BM-3 and BM-4 together decide whether the midpoint rank counts as exchangeable in both directions. If BM-1 fails, the
flux limits of the sector 20 read grow by the ratio found.

## Limits

- The stand-ins share pixels and columns: two regions of one CCD, three bundles. Their counts are correlated.
- The 16 members of a read share most pixels, so its 16 ranks are close to one reading.
- The tracks between members are linear in the four grid terms, not integrated orbits.
- The real sector 20 family is not a regular grid. A body there can lie farther from a member than these do, and the
  loss at such a distance comes from the formula above alone.
- `anchor-row135` holds the pixels the peak was selected on, so its own-place forward rank is expected to be high.
