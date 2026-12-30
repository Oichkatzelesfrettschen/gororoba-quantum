# Reconciliation: the blind search of sector 45 and its links

Target: the change that adds the search and its links ([results](../../../evidence/tess-tglc-star-model/sector-45/RESULT.md)).
Both outside readers recomputed the ten verdicts without the reader's functions and got the committed values.

## First reader (agy, gemini-4-neon-high)

| Finding | Disposition |
|---|---|
| The path of the peak at (323, 169) passes 1.75 px from a star of G 8.9 | Survives as a fact, refuted as an argument: 22 percent of 200 other forward peaks pass as near |
| Its chance count of 0.35 changes by more than a factor of two with the estimator | Survives: 0.16 to 0.36, by the length of the fitted tail, printed in leads.txt |
| Its orbit was on CCD 4 of sector 19, where no peak matches, and the text excuses the missing link by the coverage | Survives: stated, and computed in second_sector_leads.py |
| The first peak of the linked pair is ZTF place ccd4-029, already stacked and empty | Survives: stated with its limits |
| "Bright stars do not explain the highest false peaks" rests on 20 places, and longer lists show an excess | Survives: reworded, with the longer lists; places within 20 px of a higher one are left out of them |
| The sector 19 comparison behind SS-8 is not in the tree | Survives: said to be an exploratory pass that is not retained |
| B divides by the clipped score and the record says plain | Survives: said under Limits; the record keeps its words |
| known_path() serves the table of CCD 3 for every CCD of sector 45 | Survives: refused, with a test |
| The count of self-linked bodies does not ask for forward peaks | Survives: fixed; the output is the same |
| The 15 px box of the V4 background reaches past the margin at the longest paths | Survives: said beside the constant |
| The record gives XV50 rows 98 to 15; it moves from 109 to 23 | Survives: said under Limits |
| CCD 3 shares sky with sector 45 once motion is counted | Survives: stated |
| SS-3 does not say that 29 au is the distance from TESS | Boundary: 2003 UP292 is the one body between the two readings, scores 5.42 and leaves the verdict as it is |
| admit-summary.txt prints the predictions of sector 19 | Boundary: the file is the engine's own output, and RESULT.md cites none of those lines |
| 2003 UP292 is in both tables and does not link | Survives: stated, with chi-square 7.6 |
| Three forward peaks pass their shell threshold and not R | Survives: named |

## Second reader (opencode, deepseek-v4.1-flash high)

| Finding | Disposition |
|---|---|
| The ZTF depth from metadata is withdrawn, and ccd4-029 is not among the nine injected places | Survives: the depth is called unmeasured, and the shares at the nine places are given |
| 22 percent is of a sample, not of all forward peaks | Survives: called a sample of 200 |
| The place in sector 19 is checked against the 250 highest peaks alone | Survives: the whole table is read, three peaks in the box, the highest 4.75 |
| Eight bodies nearer than 29 au go unsaid, five of them bright | Survives: stated |
| SS-3 reads bodies off the science pixels too | Survives: filtered; the verdict is the same |
| The linked pair fails at the scatter of this search | Survives: stated, beside Chaos, which fails too |
| The margin test tries five cores | Survives: all 64 cores |
| The index calls the sample of SS-8 the 20 highest peaks | Survives: reworded |
| Two stars print as G 10.000, and stars off the CCD are listed | Refuted: the cut is on the unrounded magnitude, and a star beside the CCD can be the nearest one |
| wcs.txt ends in a blank | Refuted: a header card has 80 characters, and its reader needs them |
| The rate of chance links is lower than that of the control | Survives: stated with the time between the sectors |
