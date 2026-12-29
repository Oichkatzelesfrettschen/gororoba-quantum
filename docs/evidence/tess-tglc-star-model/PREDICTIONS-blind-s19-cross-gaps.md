# The sector 20 read at the gaps of its real orbit family: predictions

Recorded 2026-12-29T11:40Z, before any injection named here.

## Question

The forced read of the camera 3 CCD 2 peak in sector 20 follows 84 orbits. A body whose orbit lies between them may stand up
to about 1 px from the nearest. [An earlier test](blind-s19-cross-between-results.md) used denser grids and left this loss to
a formula, exp(-d^2 / 2.56), which keeps 98 percent of the score at 0.24 px and 68 percent at 1 px. How much does the read
lose, and does the [flux limit](blind-s19-cam3-ccd2-cross-sector-results.md) of 0.50 e/s need a correction?

## Known before, from the tracks alone

- The 0.24 px and 1 px are gaps in the bin where two tracks are farthest apart. The 0.13 px of the earlier test is a root mean
  square over the bins, so that record compares two measures.
- The formula takes one distance for the whole track. The read takes the best of 83 shift sequences and 9 offsets, and the
  largest gap lasts a few bins.
- On 300 orbits of an exploratory draw (a typed seed, 0) the response of the read, as defined in `blind_s19_cross_gaps.py`,
  is 0.999 of that on the nearest member in the median, 0.955 at the 5th percentile and 0.939 at least.
- With every member within 1 px removed from a stand-in, the tracks give a response of 0.985 to 0.990 of the full family's.

## Runs

`blind_s19_cross_gaps.py`, the seed `qrng:docs/evidence/anu_qrng/draw-2026-12-28T194132Z.json#3` (36741):

- `tracks`: 3,000 orbits drawn evenly from the family's unit cube.
- `bodies` at 0.26, 0.40 and 0.50 e/s on the sector 20 cutout: the first 48 of them, three at each of the 16 registered
  places, each beside the nearest member's track at the same place and flux.
- `thinned` at 0.50 e/s on `sector20-row5`, `sector20-row85` and `sector20-dense-row85`: 16 members each, read with the whole
  family and with what is left once each member within 0.25, 0.5, 0.75 and 1 px is removed.

## Predictions

| Id | Statement | Refuted by |
|---|---|---|
| GL-1 | At each flux the median ratio of the two scores of a pair on the cutout lies between 0.97 and 1.03 | a median outside |
| GL-2 | Over the 144 pairs the reads at p at or below 0.01 differ by at most 10 between the two arms | a larger difference |
| GL-3 | With each member within 1 px removed, the median of the 48 scores is at least 0.95 of the full family's | a lower median; the formula gives 0.68 |
| GL-4 | Over the 3,000 orbits the ratio of the responses has its median between 0.99 and 1.01 and its 5th percentile at or above 0.94 | either outside |

Decision: the flux limit needs no correction if GL-1 and GL-2 hold and the summed scores of the pairs at 0.50 e/s have a ratio
of at least 0.97. Otherwise it is divided by that ratio.

## Limits

- The 16 places and the pixels are those of the earlier injections, so the recovery rate is not an independent one.
- The cutout has been read at these places without and with injections. The statements compare two injected arms, and no read of
  the family's own place is made.
- The thinned arm removes a ball about each body, which is harsher than a loose family with the same nearest gap.

## Second record: the flux that the read recovers

Recorded 2026-12-29T12:20Z, after the runs above were read and before any injection above 0.50 e/s.

The cutout's record excludes a body at a flux that 12 of 16 injections recover, and found 12 of 16 at 0.50 e/s on members'
tracks. The 48 orbits above are recovered 31 times at 0.50 e/s and 23 times at 0.40, below that three in four. The same 48
orbits at the same places are therefore injected at 0.60, 0.70 and 0.80 e/s (`bodies`).

| Id | Statement | Refuted by |
|---|---|---|
| GL-5 | At 0.70 e/s at least 36 of the 48 orbits are recovered at p at or below 0.01 | 35 or fewer |

The flux limit of the read becomes the least of the injected fluxes from which on at least 36 of 48 are recovered. The 48 share 16
places, three to a place, so they weigh as fewer than 48.

## Third record: the loosest orbits, and a thinning that no pixel step undoes

Recorded 2026-12-29T12:37Z, after a reviewer read the runs above and before any injection named here.

The reviewer found three weaknesses. None of the 48 orbits lies more than 0.424 px from a member. A member removed for a 1 px gap can leave
a near copy one pixel aside, which the 3 x 3 pixels of the read take up. And a ratio of scores hides a loss under the
score that a place has without a body. The answer is measured by gains, the score less that of the same place without a body,
summed over the bodies:

- `places`, and `bodies --tail` at 0.50 e/s: the 34 of the 3,000 orbits that lie at least 0.5 px from every member, each beside its
  nearest member.
- `shifted` at 0.50 e/s on the three stand-ins: 16 members not used before, and a member is removed when any of its 3 x 3 pixel
  steps lies within the gap.

Known before, from the tracks alone: the 34 orbits keep 1.014 of the response on their nearest members, where the formula gives
0.86 in the median. With each member and its steps within 1 px removed, 0.961 to 0.972 of the response is left on the members
used before, where the formula gives 0.68.

| Id | Statement | Refuted by |
|---|---|---|
| GL-6 | The summed gain of the 34 loosest orbits is at least 0.93 of that on their nearest members | a lower share |
| GL-7 | With each member and its steps within 1 px removed, the summed gain of the 48 bodies is at least 0.90 of the full family's | a lower share |
