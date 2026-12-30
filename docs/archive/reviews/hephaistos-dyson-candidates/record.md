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

## Last local seat

The Advisor timed out three times on 2026-12-30 and then refused the session, so the fallback list filled the seat. Its earlier routes gave no
report: a spent pool, a free limit, a reader that ruled on no row and a time limit. DeepSeek v4.1 Flash at high effort read 4672fbb3d and answered "fix first".
It let all 12 dispositions stand and reproduced the three tables from a fresh fetch.

| # | Finding | Disposition |
|---|---|---|
| 1 | the planted rotation reads as an excess dip, which the page leaves out | Fixed: the page gives the amplitude at which that starts, and a test asserts it |
| 2 | the running median is a serial loop of 0.73 s | Fixed: it groups windows of one length and takes 72 ms, with a test against the median of each window |
| 3 | the periodogram maximum over all controls passes the tests | Fixed: the bound parts 0.215 from 0.286 |
| 4 | "0.1 to 13 d" is wider than the criterion of 12.5 d | Fixed |
| 5 | J has an uncatalogued source, and the text says catalogued | Fixed |
| 6 | hosted round: the estimators independent of the candidates stand in an evidence script | Fixed: tess.aperture_variability holds them, and the three tables replay byte for byte |
| 7 | hosted round: a depth limit stands where the target dips below every eligible control | Fixed: the cells of F sector 98 and I sector 8 read "no limit", and a test covers both sides of the rule |

## Replays

The plane-fit fetch reproduces both variability tables byte for byte and yields the diagnostics.
