# The sector 59 peak, the sector 86 rate and three MaNGA galaxies

The T3 brief challenges eight claims: the ZTF exclusion of a body behind the TESS sector 59 peak and its brightness range, the planted
causes and the chance count, the false-pass rate of the map rule in sector 86 and the layout calculation of it, the readings a map
discards, the summed spectra of three MaNGA galaxies, and the archive search for deeper cubes.

## First independent pass

Gemini Neon high reads c3f36c7c4 and reruns the checks. Its worktree remains clean. Verdict: fix first.

| Finding | Disposition and evidence |
|---|---|
| 1a, the scatter of the time bins is divided by the square of the controls' spread, so a cut on z alone separates the samples | Fixed in 5afe92f04, rerun in bebb58c54. The claim is withdrawn; the repaired area is 0.57 to 0.60, inside the band. A test holds the scatter free of the spread. |
| 1b, the controls' mean stays in the scores, and pairs reuse planted sources | Fixed in 5afe92f04. |
| 1c, the real blur may be broader than the planted 0.80 px | Refuted. 54 isolated stars have a core of sigma 0.71 px (`star-blur.json`). Plants at 0.69 px are added, and the width separates more strongly there. |
| 2a, the chi-square limit entered after the spectra were seen and fails 7 of 8 H-alpha controls | Fixed in b0f10858d. The README states it, and gives reasons that stand without the limit. |
| 2b, the T of 10215-6101 in [O III] is set aside | Fixed in b0f10858d. `side-spectra-systemic.json` records how the axis follows the systemic velocity allowed. |
| 2c, the sky share also fires on bright controls | Fixed in b0f10858d. The README calls it a poor test and rests on `side-spectra-channels.json`. |
| 3a, the site rule prefers scores below zero; 3b, unreachable sites count toward 150 | Boundary. The committed rule stands; the split by sign and the intervals over the reaching sites are stated. |
| 3c, few stars meet the clipping bound and not the background filter | Fixed in bebb58c54. |
| 3d, chance is rejected by the rule and named as what remains | Fixed in bebb58c54. Both are stated. |
| 4a, a wrong strip size; 4b, 22 filter boxes overlap the target box; 4c, controls lose bins at the edge of the core | Fixed in b0f10858d. Without the 22 the rate is 30 of 505. |
| 5a, parallax inside 30 au | Fixed after the second pass (finding 2 there). |
| 5b, colors, flux and blur in the range of r | Fixed in bebb58c54 and 7aa4988b3: r 20.8 to 21.55, recorded in `verdict.json`. |
| 5c, the manifest may list images the archive lacks | Fixed in b0f10858d. The stage refuses such a manifest; the retained one lists none. |
| 6a, MAST timed out for 10217-1902 | Boundary, stated in the README. |
| 6b, a control covers only the instruments at its own place | Fixed in b0f10858d. |
| 6c, a literature sentence without a record | Fixed in b0f10858d. The sentence is removed. |
| 6d, a box in right ascension fails across 0 degrees | Boundary. Every target and control lies far from it. |
| Sentences beyond their tables | Fixed in bebb58c54. |

## Second independent pass

DeepSeek V4.1 Flash high reads bebb58c54, the head that resolves the first pass, with the table above. Its worktree remains clean.
Verdict: fix first.

| Finding | Disposition and evidence |
|---|---|
| 1, the README says the spectra decide none while the rule gives T for 10215-6101 in [O III] | Fixed in 7aa4988b3. The headline names the T and why it is not used. |
| 2, planted bodies share the distance of 2018 PO175, so a parallax fault cancels in them | Confirmed and fixed. At 55.3 au the first stack recovers 12 of 30 bodies of r 21.7 (`parallax.json`, Z-4 fails). Searched over five distances it recovers 30 of 30 at 35.7 and at 55.3 au, and the target reads 5.43 against a bar of 6.75 (`every-distance.json`). |
| 3, few stars, star and jitter are rejected by sites without a crossing | Boundary for the committed rule; the table and text now name the sites where no flux reaches the height. |
| 4, "real stars" at 0.69 px against 0.71 recorded, and pairs of unlike height | Fixed in 7aa4988b3. The label is corrected. On pairs within 0.1 the width gives 0.21 and 0.28. |
| 5, instruments without a positive control count as searched | Fixed in 7aa4988b3. The headline is limited to the instruments a control confirms. |
| 6, the range of r has no record | Fixed. `brightness()` derives it from the retained plants and star blur. |
| 7, 48 over 1,204 is the rate with no control above and not its share | Fixed in 7aa4988b3. |
| 8, the effective count is capped at the number of maps | Boundary. The reported interval is the wider one. |
| 9, remaining claims | Confirmed by the reader; no change asked. |
| 10, criteria that moved after data were seen | Boundary. Each is dated in an amendment; the README states that H-alpha of 10215-6101 reads T without the chi-square limit. |
| 11, summary of the sentences above | Fixed with findings 1, 4, 5, 6 and 7. |
