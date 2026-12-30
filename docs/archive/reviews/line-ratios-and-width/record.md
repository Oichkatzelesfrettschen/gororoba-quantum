# Gas velocity spread and line ratios of five MaNGA galaxies

The T3 brief challenges six claims: what lights the gas of 10215-6101, the shock test there, the reading of 10215-1902, the three galaxies without
a reading, the control, and that no verdict changes.

## First independent pass

Gemini Neon high reads a77b98921 and reruns the checks. Its worktree remains clean. Verdict: fix first.

| Finding | Disposition and evidence |
|---|---|
| 1, "lit mostly by young stars" rests on a cut that favors bright gas and fails for the gas against the stars | Fixed. The diagram and the light are recorded for each side; the claim is limited to the gas that moves with the stars. |
| 2, the split admits sizes at which no separation passes | Fixed. Such a split gives no reading, with a test. |
| 2, errors count twice the independent points that noise_area.py gives | Fixed for the comparison of two regions, where it holds. Refuted for the correlation of two maps, where the product of the autocorrelations enters: one point per beam. A test sums both. R-4 now fails, since the test cannot be made. |
| 2, [O I] over H-alpha is 0.7 dex higher against the stars | Confirmed by a separate reading of the maps; recorded in the script and stated as exploratory. |
| 3, the approaching gas of 10215-1902 is wider | Confirmed the same way; recorded in the script and stated as exploratory. |
| 3, the stellar width lacks its correction and mask | Fixed. The quantity is dropped. |
| 3, the equivalent-width mask is not read; 6.95 is rounded to 6.9 | Fixed, with a test of the mask. |
| 4, 5 and 6 | Confirmed by the reader; no change asked. |
| Tests accept a wrong error, a wrong curve and never read a file | Fixed. Tests for the error, for points beside each curve and for the reader of the maps. |

## Second independent pass

DeepSeek V4.1 Flash high reads be27de30d, the head that resolves the first pass, with the table above. Its worktree remains clean. Verdict: fix first.

| Finding | Disposition and evidence |
|---|---|
| 1, the brief gives 7 of 29 where the record gives 4 | The brief was stale. The count is 7 again after finding 4. |
| 2, the figures of the whole field do not carry the claim on the gas with the stars | Confirmed; the text gives the figures of each side. |
| 3, "too few beams in every one of the five" contradicts the 2.9 beams of 10215-6101 | Fixed. The sentence names both reasons. |
| 4, a wrong error count passes every test, and 4 of 29 rises exceed the nominal rate | Fixed. A test derives both counts from the autocorrelation on the spaxel grid and holds the beams per spaxel. The rises are real gradients with radius and no false-alarm rate, as the prediction's rivals state. |
| 5, the exploratory [O I] and approaching-gas figures have no record | Fixed. Both are in the records with their selection. |
| 6, the equivalent width over all H-alpha spaxels skips its mask | Fixed: 5.0 Å for 4.8. |
| 6, the prediction still says one point per beam | Boundary. The text before the run stays; the amendment states the change. |
