# Gas velocity spread and line ratios of five MaNGA galaxies

The T3 brief challenges six claims: what lights the gas of 10215-6101, the shock test there, the reading of 10215-1902, the three galaxies without
a reading, the control, and that no verdict changes.

## First independent pass

Gemini Neon high reads a77b98921 and reruns the checks. Its worktree remains clean. Verdict: fix first.

| Finding | Disposition and evidence |
|---|---|
| 1, "lit mostly by young stars" rests on a cut that favors bright gas and fails for the gas against the stars | Fixed. The diagram and the light are recorded for each side; the claim is limited to the gas that moves with the stars. |
| 2, the split admits sizes at which no separation passes | Fixed. Such a split gives no reading, with a test. |
| 2, errors count twice the independent points that noise_area.py gives | Fixed. One point per two beams, with values worked by hand in a test. R-4 now fails, since the test cannot be made. |
| 2, [O I] over H-alpha is 0.7 dex higher against the stars | Confirmed by a separate reading of the maps; stated as exploratory. |
| 3, the approaching gas of 10215-1902 is wider | Confirmed the same way; stated as exploratory. |
| 3, the stellar width lacks its correction and mask | Fixed. The quantity is dropped. |
| 3, the equivalent-width mask is not read; 6.95 is rounded to 6.9 | Fixed, with a test of the mask. |
| 4, 5 and 6 | Confirmed by the reader; no change asked. |
| Tests accept a wrong error, a wrong curve and never read a file | Fixed. Tests for the error, for points beside each curve and for the reader of the maps. |
