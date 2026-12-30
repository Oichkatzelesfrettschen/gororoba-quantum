# Review of the Hephaistos candidates F and I in TESS

## Brief

Three claims: the class of F and I carries no evidence against a background galaxy within a few arcseconds; the plane-fit pass finds no periodogram peak
beyond the controls below 12.5 d; each excess dip or flare pair has the stated reading. Each reader gets the page, the script, the tables and the falsifier of each claim.

## First pass

Gemini Neon high answered "fix first".

| # | Finding (first reader) | Disposition |
|---|---|---|
| 1 | two British spellings | Fixed in 367a7504d |
| 2 | sector 8 of I unmentioned; 57 of 58 pairs of sector 72 follow a moving source | Fixed in cd4721959, f82c52a9b and 9edc13c8d |
| 3 | span and statistic of the sector 45 pairs | Fixed in f82c52a9b |
| 4 | controls: missing pixels, bright stars, windows in samples, serial run | Fixed in cd4721959. Boundary: a flare inside one 30-minute cadence makes no pair |
| 5 | statements wider than their sources | Fixed in 367a7504d |
| 6 | hypothesis: controls matched on W3 signal | Boundary: needs a new sample |

## Second pass

The T3 reader of the free order and Mistral 5 Flash read 9edc13c8d. The fixes stand in 2bbb2d82b and e7c43524e.

| # | Finding | Disposition |
|---|---|---|
| 1 | the tests leave mutants of the plane fit alive | Fixed: ten mutants fail, among them a flat sky, a nansum and all controls eligible |
| 2 | two premises of the readers on the periodogram | Refuted: Lomb-Scargle reads the bins ahead of the running median, and the second peak of I sector 8 is the flank of its 13 d peak |
| 3 | the inputs of the plane-fit run have no digests | Fixed: tess-inputs-planefit.tsv, taken from the cutouts on disk |
| 4 | quoted diagnostics have no retained file | Fixed: `diagnose` and tess-diagnostics.tsv |
| 5 | the rotation and dip limits read wider than their search | Fixed: the page names the range, the criterion and a planted 5 d signal |
| 6 | the two passes differ without a comparison | Fixed |

## Replays

The plane-fit fetch reproduces both variability tables byte for byte and yields the diagnostics.
