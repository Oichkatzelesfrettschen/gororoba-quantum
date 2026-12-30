# Gas velocity spread and line ratios of five MaNGA galaxies

The T3 brief challenges six claims: what lights the gas of 10215-6101, the shock test there, the reading of 10215-1902, the three galaxies without
a reading, the control, and that no verdict changes.

## First independent pass

Gemini Neon high reads a77b98921 and reruns the checks. Its worktree remains clean. Verdict: fix first.

| Finding | Disposition and evidence |
|---|---|
| 1, "lit mostly by young stars" rests on a cut that favors bright gas and fails for the gas against the stars | Fixed. The diagram and the light are recorded for each side; the claim is limited to the gas that moves with the stars. |
| 2, the split admits sizes at which no separation passes | Fixed. Such a split gives no reading, with a test. |
| 2, errors count twice the independent points that noise_area.py gives | Fixed for the comparison of two regions, where it holds. Refuted for the correlation of two maps, where the product of the autocorrelations enters: one point per beam. A test sums both. With it the test of R-4 cannot be made. |
| 2, [O I] over H-alpha is 0.7 dex higher against the stars | Confirmed by a separate reading of the maps; recorded in the script and stated as exploratory. |
| 3, the approaching gas of 10215-1902 is wider | Confirmed the same way; recorded in the script and stated as exploratory. |
| 3, the stellar width lacks its correction and mask | Fixed. The quantity is dropped. |
| 3, the equivalent-width mask is not read; 6.95 is rounded to 6.9 | Fixed, with a test of the mask. |
| 4, 5 and 6 | Confirmed by the reader; no change asked. |
| Tests accept a wrong error, a wrong curve and never read a file | Fixed. Tests for the error, for points beside each curve, for the reader of the maps and, after the Advisor's ruling, for every selection of `galaxy()` on a built field. |

## Second independent pass

DeepSeek V4.1 Flash high reads be27de30d, the head that resolves the first pass, with the table above. Its worktree remains clean. Verdict: fix first.

| Finding | Disposition and evidence |
|---|---|
| 1, the brief gives 7 of 29 where the record gives 4 | The brief was stale. The count is 7 again after finding 4. |
| 2, the figures of the whole field do not carry the claim on the gas with the stars | Confirmed; the text gives the figures of each side. |
| 3, "too few beams in every one of the five" contradicts the 2.9 beams of 10215-6101 | Fixed. The sentence names both reasons. |
| 4, a wrong error count passes every test, and 4 of 29 rises exceed the nominal rate | Fixed. A test derives both counts from the autocorrelation on the spaxel grid and holds the beams per spaxel. The rises fit the rival the prediction names, gradients with radius: the first reader found that holding the radius fixed lowers the correlation in 6 of 7. The README takes them as no proof of a shock. |
| 5, the exploratory [O I] and approaching-gas figures have no record | Fixed. Both are in the records with their selection. |
| 6, the equivalent width over all H-alpha spaxels skips its mask | Fixed: 5.0 Å for 4.8. |
| 6, the prediction still says one point per beam | Boundary. The text before the run stays; the amendment states the change. |

## Third independent pass

Mistral 5 Flash at max reads 5fe961ef3, the head that resolves the second pass. A first run on be27de30d was stopped before its report. Its worktree remains clean. Verdict: proceed.

| Finding | Disposition and evidence |
|---|---|
| F1, the [O I] difference has no bound, and no separation could pass there | Fixed in the text. |
| F2, this record calls the rises of the control real gradients without a check | Fixed above. |
| F3, the point count of the correlation assumes independent noise of the two maps | Boundary, stated in the README. The control galaxies share the same coupling. |
| F4, one sentence can be read as a change of verdict | Fixed. |
| Claims 1 to 6 | Confirmed by the reader. |

## Advisor ruling

The Advisor reads 58e00da24 with the three passes. Ruling: the claims as fixed stand, except the [O I] sentence.

| Item | Disposition and evidence |
|---|---|
| The 0.7 dex of [O I] equals the gap between the detection floors of the two sides | Confirmed and fixed. Without the cut 0.43 dex remain; the spaxels without H-alpha show a residue at that wavelength, and with it taken off 0.30 with an error of 0.29. The hint is withdrawn. |
| No test calls `galaxy()`, though two readers asked | Fixed. |
| "Four times the beams" has no derivation | Fixed: about 23 beams a side for the separation seen. |
| R-4 held as registered | Fixed. The table states both. |
| The count of points for the correlation decides nothing | Stated in the README. |
| The text of the pull request is stale | Fixed. |
| The first reader's run ended with a warning of a changed tree | The state file lists only the settings of other sessions' worktrees. |

## Validation

- `line_ratios.py open --check` and `five --check`: passed.
- `pytest tests/gororoba_quantum/test_line_ratios.py`: 11 passed.
- ruff, mypy, the spelling check and the Markdown links: passed.
- The full test suite and `ci/gates.json`: not run.
