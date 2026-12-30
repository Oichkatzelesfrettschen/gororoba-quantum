# The blind search of sector 45 and its links to sector 19

[Predictions](../PREDICTIONS-second-sector-search.md), [reading](reading.txt), [thresholds](V4/thresholds.tsv),
[peaks above R](V4/admission.tsv), [links](links.txt), [linked pairs](linked.tsv),
[the leads](leads.txt).
`second_sector_search_read.py report --check` replays the reading from these tables.

**The search finds all three bodies again without being told where, and the linker joins each to itself.** 84922 (2003
VS2), 19521 Chaos and 470443 (2007 XV50) stand above every reversed peak of sector 45 camera 1 CCD 3, 710 days after
sector 19. No other catalogued body does.

| Id | Statement | Verdict |
|---|---|---|
| SS-1 | R in 6.5 to 8.5 | holds, 7.145; sector 19 has 7.167 on CCD 3 and 7.268 on CCD 4 |
| SS-2 | Three bodies above R within 2 px | holds: 12.649 at 0.60 px, 10.610 at 0.32 px, 7.645 at 0.20 px |
| SS-3 | No other catalogued body beyond 29 au above R | holds |
| SS-4 | At least 170 of 192 planted bodies | holds, 190 |
| SS-5 | Each of the three links to itself | holds |
| SS-6 | At most 21 of 125,000 pairs of reversed peaks link | holds, 8 |
| SS-7 | At most 21 links of forward peaks without a catalogued body | holds, 1 |
| SS-8 | High reversed peaks lie near stars of G under 10 | **fails**, median 17.5 px against 20.5 for grid places, p 0.25 |
| SS-9 | Standard deviation of B over the reversed peaks in 0.90 to 1.10 | holds, 0.989 |
| SS-10 | B of the three bodies within 3 of zero | holds: 0.59, -0.20, -0.90 |

## What each outcome carries

- **Search and linker work together on real lists for bright bodies.** The three have V 19.7 to 21.4, and three bodies give no
  share of bodies found.
- **A fainter body does not link.** 757460 (2003 UP292), V 21.9, is rank 32 of the CCD 4 list and rank 726 of sector 45, below the
  250 that are linked. Its two peaks, tried after the fact, miss with chi-square 7.6 against the bar of 4. One body is
  no rate, and the control on planted bodies stays the measure of that loss.
- **Chance links are as rare as the rehearsal said.** It gave 5 for both CCDs and the two reversed lists give 8, which chance alone
  explains. That is 4 of 62,500 over two years, where the [control](../sector-linking/RESULT.md) has 0 over one month and 16
  and 25 over three and four years. CCD 4 has 7 and shares half its field with sector 45; CCD 3 has 1 and shares none,
  though bodies on it move into this field in between, as XV50 did.
- **The tighter scatter loses Chaos.** At 0.56 arcsec a day two of the three bodies link, with 1 of the 125,000 reversed
  pairs. The control kept 86 percent of the same-body pairs at that scatter for sectors 59 and 73.
- **The test of bright stars does not reject, and longer lists do show an excess.** Twenty places are few: the 20 highest
  cores give 17.5 px against 20.5 for the grid. After the fact the 150 highest reversed places, 20 px or more apart, lie
  16.1 px from a star of G under 10 (p 1e-5) and the 150 highest forward places 14.9 px (p 1e-9). So false peaks do
  gather somewhat near bright stars on this crowded field, and the highest ones are not shown to do so more than
  others. The nearness on sector 19 that led to SS-8 was read in an exploratory pass that is not retained.
- **SS-9 and SS-10 test the noise scale and no more.** Noise alone gives a B within 3 of zero in 997 of 1,000 cases, and B does
  not sort bodies from false peaks.

## Two leads and no detection

- **A forward peak above R without a catalogued body:** column 323, row 169, score 7.434, 77.8 au, both orbits over their
  bars, B 0.28. Chance gives 0.16 to 0.36 reversed peaks as high on this CCD, by the length of the tail that is fitted.
  That count takes reversed peaks to stand for forward ones, and the highest forward places lie somewhat nearer
  bright stars than the reversed do (12.3 against 19.2 px, 20 places each). The path passes 1.3 px from a star of
  G 8.9 (1.6 px in the bins with weight; an earlier reading by the ends of the path gave 1.8), as 22 percent of a sample of 200 other forward peaks do. XV50 has its peak 101 px away, and the two paths stay 87 px
  or more apart, far beyond the 11 px of the filter.
- **Sector 19 speaks against that peak and does not settle it.** It links to none of the 250 highest peaks of either list
  there. [All places its orbits allow](../one-sector-set/RESULT.md) cover 0.6 percent of CCD 4 and hold no peak above 5.35,
  which 0.69 to 0.94 of bodies of the likely brightness would pass; 0.96 of the orbits lie on that CCD. A projection at the trial distance alone
  tells nothing: it puts the three bodies and 2003 UP292 144 to 1,375 px from their true places.
- **A linked pair of forward peaks without a catalogued body:** (827, 446) on CCD 4 of sector 19, score 6.13, with (714, 978),
  score 5.84. Both lie under R. The three other pairings of the lists of CCD 4 and sector 45, which hold a reversed
  list, link 2, 4 and 7 pairs, so one such pair is what chance makes. The first peak is place ccd4-029 of the
  [ZTF stacks](../ztf-second-stage-results.md), which show nothing on its track: S 6.374, 0.54 sd under the mean of 80 null
  cells. [A second stack along the orbits that join the two peaks](../ztf-linked-pair/RESULT.md) shows no source either,
  where 62 of 64 planted bodies of r 21.8 and 59 of 64 of r 22.2 pass its bar.
  2003 UP292, with the same score on the same CCD, has V 21.9 in sector 19, which is r 21.4 to 21.7 for an assumed
  V - r of 0.2 to 0.5. At 0.56 arcsec a day the pair does not link, chi-square 7.4, but neither does Chaos.

Three more forward peaks pass the threshold of their own distance shell and not R: (1752, 1871) at 7.10, (1353, 1772) at
6.89 and (1401, 1830) at 6.73, all in shell 3. The threshold of a shell is the highest of its reversed peaks, so chance gives about one
forward peak over it in each shell. SS-3 and the leads read R alone, as the record says.

The search begins at 30 au. Eight catalogued bodies on this CCD are nearer than 29 au, five of them with a predicted score
above R, and none of the eight passes it. The scores found run at 0.2 to 0.8 of the predicted ones. SS-3 leaves them out by its own words.

By the rule of the record each lead stays one until a third epoch or a stack along its orbit, under a record of its own.
The pair has had its stack; the peak at (323, 169) has not.

## Limits

- The lists end at rank 250 and at V4 background and 15 px boxes. A faint body under the list is not counted as missed.
- XV50 lies 68 rows from the edge of the CCD, where filter and background have fewer pixels.
- B divides by the clipped score in the `other` column, which is the one the two orbit scores add up to; the record calls it
  the plain score.
- The record puts XV50 at rows 98 to 15. Its path runs from row 109 to row 23 over the whole sector.
- [admit-summary.txt](V4/admit-summary.txt) is the output of the engine, whose prediction labels are those of sector 19.
- R is the largest of one reversed pass. Its own scatter from pass to pass is not measured here.
- The links take two hours on five cores and do not run in CI. `sector_link_lists.py check` repeats them.
