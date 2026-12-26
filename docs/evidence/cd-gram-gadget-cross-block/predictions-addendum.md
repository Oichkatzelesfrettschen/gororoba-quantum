# Addendum: exploratory timing and first counts

Written 2026-12-26 UTC, before any producer of this record. Exploratory, outside any record: one host, nice 19, one
worker, the exact closure of the size-2 producer with its dimension cap of 64. The algebra counts are a sample of 60
gadgets per level drawn with a fixed exploratory seed, which a record would replace by an exhaustive run.

## Control

The induced path and cycle enumeration, a depth-first growth over bitsets, reproduces at n = 4 the brute-force count over
all subsets of the 16 units: 210 paths of 3, 4 and 5 units, 210 cycles of 4 and 35 of 6, 875 in all. A first version
grew paths from their least unit only and found 105, 105 and 70 paths, the defect the size-2 addendum records; the
version timed below grows a path from each endpoint and counts it once.

## Counts and times

| n | gadgets | largest | enumeration | algebra, 60 gadgets | dimensions seen in the sample |
|---|---|---|---|---|---|
| 4 | 875 | 6 units | 0.00 s | 0.04 s | 3, 6, 14 |
| 5 | 9261 | 6 units | 0.02 s | 0.94 s | 2 to 14, then 20, 34, 37, 49 |
| 6 | 69277 | 6 units | 0.14 s | 6.5 s | 2 to 14, then 16, 20, 36, 37, 40, 49, 55, 63 |

## Readings against the predictions

- C2 holds at n = 4 to 6 (no gadget above 6 units); n = 7 and 8 are not run.
- C3 holds in the sample: gadgets that span two blocks generate algebras of dimension 20 to 63, against 14 for every
  size-2 gadget. Dimension alone does not show so(8) or su(4) inside, so the universality reading needs the
  representation check of MATH-581 on these gadgets.
- C4 fails. Gadgets grow about eightfold per level, so n = 10 holds about 3 * 10^8; at the n = 6 cost of 0.11 s per
  closure, rising with the Walsh size, classification needs more than 3 * 10^7 core-seconds, far beyond one
  workstation run. The enumeration alone, about 0.14 s at n = 6, stays within a run.
