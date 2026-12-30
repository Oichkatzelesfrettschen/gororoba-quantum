# The blind search of sector 45 and its links to sector 19

[Predictions](../PREDICTIONS-second-sector-search.md), [reading](reading.txt), [thresholds](V4/thresholds.tsv),
[peaks above R](V4/admission.tsv), [links](links.txt), [linked pairs](linked.tsv).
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

- **Search and linker work together on real lists for bright bodies.** The three have V 19.7 to 21.4. None is faint, and three
  bodies give no share of bodies found.
- **Chance links are as rare as the rehearsal said.** It gave 5 for both CCDs, and the two reversed lists give 8, a number that chance alone explains. They gather on
  CCD 4, 7 against 1 on CCD 3. CCD 4 shares half its field with sector 45 and CCD 3 none.
- **The tighter scatter loses Chaos.** At 0.56 arcsec a day two of the three bodies link, with 1 of the 125,000 reversed pairs. The
  control had 86 percent of the same-body pairs at that scatter for sectors 59 and 73.
- **Bright stars do not explain the highest false peaks.** The nearness seen after the fact on CCDs 3 and 4 of sector 19 does not
  repeat on a CCD that no read had touched. Over all 64 cores the median is 16.2 px and p 0.011 (exploratory): a weak
  excess at most, too small to carry a mask.

## Two leads and no detection

- **A forward peak above R without a catalogued body:** column 323, row 169, score 7.434, 77.8 au, both orbits over their
  bars, B 0.28. The reversed tail expects 0.35 peaks as high on this CCD by chance. It links to none of the 250
  highest peaks of either sector 19 list. That rules little out, since CCD 4 covers half of this field and a body there could lie
  under the list.
- **A linked pair of forward peaks without a catalogued body:** (827, 446) on CCD 4 of sector 19, score 6.13, with (714, 978),
  score 5.84. Both lie under R. The three other pairings of the lists of CCD 4 and sector 45, which hold a reversed
  list, link 2, 4 and 7 pairs, so one such pair is what chance makes.

By the rule of the record each stays a lead until a third epoch or a stack along its orbit, under a record of its own.

## Limits

- The lists end at rank 250 and at V4 background and 15 px boxes. A faint body under the list is not counted as missed.
- XV50 lies 68 rows from the edge of the CCD, where filter and background have fewer pixels.
- R is the largest of one reversed pass. Its own scatter from pass to pass is not measured here.
- The links take two hours on five cores and do not run in CI. `sector_link_lists.py check` repeats them.
