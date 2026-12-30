# The sector 59 peak, the sector 86 rate and three MaNGA galaxies

The T3 brief challenges eight claims: the ZTF exclusion of a body behind the TESS sector 59 peak and its brightness range, the planted
causes and the chance count, the false-pass rate of the map rule in sector 86 and the layout calculation of it, the readings a map
discards, the summed spectra of three MaNGA galaxies, and the archive search for deeper cubes.

## First independent pass

Gemini Neon high reads c3f36c7c4 and reruns the checks. Its worktree remains clean. Verdict: fix first.

| Finding | Disposition and evidence |
|---|---|
| 1a, the scatter of the time bins is divided by the square of the controls' spread, so a cut on z alone separates the samples | Fixed in 5afe92f04, rerun in bebb58c54. The claim is withdrawn; the repaired area is 0.57 to 0.60, inside the band. A test holds the scatter free of the spread. |
| 1b, a bin of zero weight divides by zero | Fixed in 1469722b8. The reading refuses such a map; the retained tables hold none. |
| 1b, the controls' mean stays in the scores, and pairs reuse planted sources | Fixed in 5afe92f04. |
| 1c, the real blur may be broader than the planted 0.80 px | Refuted. 54 isolated stars have a core of sigma 0.71 px (`star-blur.json`). Plants at 0.69 px are added, and the width separates more strongly there. |
| 2a, the chi-square limit entered after the spectra were seen and fails 7 of 8 H-alpha controls | Fixed in b0f10858d. The README states it, and gives reasons that stand without the limit. |
| 2a, the list of controls admits a D from failed stars | Boundary. The list was fixed before the fits; the README names the eighth control, whose stars fail. |
| 2b, the T of 10215-6101 in [O III] is set aside | Fixed in b0f10858d. `side-spectra-systemic.json` records how the axis follows the systemic velocity allowed. |
| 2c, the sky share also fires on bright controls | Fixed in b0f10858d. The README calls it a poor test and rests on `side-spectra-channels.json`. |
| 3a, the site rule prefers scores below zero; 3b, unreachable sites count toward 150 | Boundary. The committed rule stands; the split by sign and the intervals over the reaching sites are stated. |
| 3c, few stars meet the clipping bound and not the background filter | Fixed in bebb58c54. |
| 3d, chance is rejected by the rule and named as what remains | Fixed in bebb58c54. Both are stated. |
| 4a, a wrong strip size; 4b, 22 filter boxes overlap the target box; 4c, controls lose bins at the edge of the core | Fixed in b0f10858d. Without the 22 the rate is 30 of 505. |
| 5a, parallax inside 30 au | Fixed after the second pass (finding 2 there). |
| 5b, colors, flux and blur in the range of r | Fixed in bebb58c54 and 7aa4988b3: r 20.8 to 21.55, recorded in `verdict.json`. |
| 5c, the manifest may list images the archive lacks | Fixed in b0f10858d. The stage refuses such a manifest; the retained one lists none. |
| 6a, MAST timed out for 10217-1902 | Open and stated. Asked again on 2026-12-30, two runs of three attempts: the target and the control both time out. |
| 6b, northern archives were not searched | Fixed for ING, which answers now and lists no integral-field frame of the three (control 79 SAURON frames). GTC and Calar Alto still give no usable answer and stay named as not searched. |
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

## Advisor ruling

The Advisor reads 98fc74904 with both passes. Ruling: the three answers stand, and four items precede the hosted round.

| Item | Disposition and evidence |
|---|---|
| The first table holds fewer rows than the report; the MAST timeout is a failed query | Fixed. Rows added above, and the failed query asked again. |
| The pull-request text carries sentences the passes withdrew | Fixed in the text of the pull request. |
| Planting and search share one parallax function, and bodies stand on trial distances | Fixed. The function agrees with Horizons places from TESS and Palomar within 0.08 of 10.5 arcsec, and 60 of 60 bodies between the trials are recovered (`between.json`, Z-7 and Z-8). A test on built input follows the sway. |
| This record lacks the ruling, the validation and its row in the index | Fixed here. |
| The sector 86 rate without the 22 overlapping boxes needs its interval | Fixed: 30 of 505, 4.2 to 8.4 percent. |
| The faint end of r leaves out the core factor | Stated as the safe bound. |
| The width claim holds for sources that move with 2018 PO175 | Fixed in the text. |
| One seed feeds two records | Fixed. The ledger row names the reuse. |

## Hosted round

Codex reads 6b63a1e6d and reports five findings, all confirmed.

| Finding | Disposition and evidence |
|---|---|
| The flux search can step over a narrow maximum of z, and a missed site counts against the cause | Fixed in cc996319e. The search reads four fluxes per doubling and halves the intervals that could hide a maximum. The full run finds jitter on 40 sites for 39; star, few stars and the bar along x keep 42, 0 and 31, and every verdict stays (K-14, K-15). |
| The errors of the summed spectra ignore the variance of each channel | Fixed in cc996319e, rerun in d4a773a04. No verdict changes (W-10, W-11). |
| The fits over systemic velocities run one after another | Fixed in cc996319e through `parallel.py`. |
| A target place without coverage would read as an exclusion | Fixed in cc996319e. The verdict needs 80 percent coverage; the target place has 94 percent. |
| A test reads the retained JSON and not the search over distance | Fixed in cc996319e. The test plants bodies at both ends and runs the search. |

## Validation

- The `check` commands of `po175_sector86_null.py`, `po175_peak_controls.py`, `po175_peak_shape.py` and `po175_ztf_sector59.py` on their retained directories: passed.
- `pytest` on the five new test files and `tests/ci/test_seed_provenance.py`: passed.
- ruff, mypy and the spelling check on the changed files: passed.
- The full test suite and `ci/gates.json`: not run.
