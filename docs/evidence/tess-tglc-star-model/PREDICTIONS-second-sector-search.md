# Searching sector 45 and linking its list to that of sector 19

Recorded 2026-12-29T18:41Z. The images of sector 45 camera 1 CCD 3 are read and binned. No star model of the whole CCD and no
search of it exists yet. The [depth check](sector-45/DEPTH.md) read two bodies on their known paths.

## Questions

1. Does the blind search of a second sector find again the bodies that sector 19 found, without being told where?
2. Does the linker join each of them to itself, on two real lists?
3. How many pairs of real false peaks does chance link?

## Search

`blind_search_ccd.py --sector 45 --ccd 3`: star model, V4 background, the lattice of 30 to 104 au and the thresholds of
the sector 19 search of CCDs 3 and 4. The passes are forward, reverse and grid7. R is the largest reversed peak, and
R_s the largest of each distance shell. Three things differ from sector 19.

- **Margins.** The bodies move along rows here. The paths reach 96 rows and 32 columns from the middle of a core, so a
  core is cut with 104 rows and 40 columns about it. The 80 columns and 24 rows of sector 19 would cut nearly every
  path, and those turned would cut 0.1 to 14 percent of them.
- **Seed.** The null paths come from seed 17310, as recorded in
  [PREDICTIONS-second-sector.md](PREDICTIONS-second-sector.md).
- **Star list.** The stars come from the copy of Gaia DR3 at IRSA, since the service of ESA answered 503. On one tile of
  54,792 stars both hold the same stars at the same places.

[known-bodies.tsv](sector-45/known-bodies.tsv) holds the catalogued slow bodies to V 24: 29 on science pixels, 21 of
them beyond 29 au.

## Links

[sector_link_lists.py](sector_link_lists.py) takes the 250 highest peaks of each pass: sector 19 camera 1 CCD 3, CCD 4
and sector 45. It links every pair with the solver and the limits of [sector-linking](sector-linking/RESULT.md), at the
published scatter of 1.05 arcsec a day and at that of this search, 0.56. Links of two reversed lists are chance by
construction.

## What was seen first

- The scores of the depth check: 13.95 for VS2 and 10.43 for Chaos, 1.07 of those in sector 19.
- [A rehearsal](sector-45/rehearsal.txt) on false lists of sector 19 alone, the second put on the pixels of sector 45.
  It links 1 of 62,500 pairs from CCD 3 and 4 from CCD 4 at the published scatter, and 0 and 1 at
  that of this search. CCD 4 shares half its field with sector 45, and CCD 3 none.
- The bound of SS-6 is the 99.9 percent point of a Poisson count with twice the rehearsed total of 5, since the false
  peaks of another sector are other ones.

## Predictions

| Id | Statement | Refuted by |
|---|---|---|
| SS-1 | R of sector 45 lies in 6.5 to 8.5 | a value outside |
| SS-2 | 84922 (2003 VS2), 19521 Chaos and 470443 (2007 XV50) each give a forward peak above R within 2 px | any without one |
| SS-3 | No other catalogued body beyond 29 au stands above R | one that does |
| SS-4 | The shell thresholds recover at least 170 of the 192 planted bodies of factors 1, 1.5 and 2 | fewer |
| SS-5 | Each of the three bodies links to itself at the published scatter, VS2 and Chaos from CCD 4 and XV50 from CCD 3 | any that does not |
| SS-6 | Reversed with reversed, both CCDs together, link at most 21 of 125,000 pairs at the published scatter | more |
| SS-7 | Forward with forward, without pairs that hold a catalogued body, stay under the same 21 | more |
| SS-8 | The largest reversed peak of a core lies nearer a star of G under 10 than places on a grid of 8 px do, rank-sum p under 0.01 over the 20 highest cores | a larger p |

SS-8 repeats on a CCD that no read has touched what was seen after the fact on CCDs 3 and 4 of sector 19.

## What follows

- When SS-2 and SS-5 hold, the search and the linker work together on real lists for bright bodies. Three bodies give no
  measured share, and none of them is faint.
- A body of SS-2 or SS-5 that is missed gets its forced score and its place in the list before any reason is given.
- A linked pair of forward peaks without a catalogued body is a lead and no detection. It gets a third epoch or a stack
  along its orbit under a record of its own.
- When SS-6 fails, links of two such lists cannot be read without a third sector at any count.

## Limits

- XV50 moves from row 98 to row 15, near the edge of the CCD. Filter and background have fewer pixels there.
- The lists hold bright false peaks near stars. The reversed list has the same stars, so it shares that weakness.
- The chance count holds for lists of 250. It grows with the product of the lengths.

## Addendum: the balance of the two orbits

Recorded 2026-12-29T21:32Z, while the reversed pass runs and before any list of sector 45 is read. SS-1 to SS-8 stand as they were.

A peak's plain score T is made of the scores T1 and T2 of the two TESS orbits, with w the weight of the first:
T = sqrt(w) T1 + sqrt(1 - w) T2. The other combination, sqrt(1 - w) T1 - sqrt(w) T2, is near zero for a steady source, and
in pure noise it does not depend on T. Divided by T over the normalized score it is called B here. It tests the noise
scale of the search apart from the height of the peaks.

Exploratory, from the retained lists of sector 19, normalized score, 12,800 peaks a pass and CCD:

| List of CCD 3 | Mean of B | Standard deviation of B |
|---|---:|---:|
| reversed, all | +0.04 | 0.98 |
| reversed, 250 highest | +0.02 | 1.09 |
| forward, all | -0.07 | 0.99 |
| forward, 250 highest | -0.05 | 1.07 |

B is 0.59 for XV50, -0.21 for 2010 WD81, -1.32 for Chaos, 0.18 for VS2, 0.82 for 2003 UP292 and -1.32 for 2018 RW137.
The false peaks are as balanced as the bodies, so B does not sort one from the other, and no cut on it is planned.

| Id | Statement | Refuted by |
|---|---|---|
| SS-9 | The standard deviation of B over all reversed peaks of sector 45 lies in 0.90 to 1.10 | a value outside, which would put the noise scale in doubt |
| SS-10 | B of VS2, Chaos and XV50 lies within 3 of zero | any outside |
