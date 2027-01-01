# Reconciliation: (2015 AB309) in Pan-STARRS exposures and the camera 3 ZTF stack

Pull request 1677, tier T3: over 300 changed lines and paths under `ci/`. The brief of the second pass is [brief.md](brief.md); the first pass read
claims 1 to 6 and 9 without the findings below.

| Pass | Reader | Head | Verdict |
|---|---|---|---|
| 1 | agy, gemini-4-neon-high | 6a2898ae6 | fix first |
| 2 | opencode, deepseek-v4.1-flash | 3fca67bf0 | fix first |
| - | the Advisor | b0e3c6b2b | fix the head checks, the vacant seats and two dispositions first |
| 3 | vibe, mistral-5-0-flash | d6bd7079e | proceed |
| 3 | andorra, qwen4-35b | d6bd7079e | proceed |
| 4 | hosted Codex | 500a88bbe | four findings |

The run of the first reader ended with exit 5: an entry of another branch changed in the shared git configuration meanwhile. Its worktree was unchanged, and
the report was read.

## First pass

| # | Finding of the first reader (agy Neon high, 6a2898ae6) | Disposition |
|---|---|---|
| 1 | the home cell skips the weight floor of its control cells | Fixed in fdf6c17bd; the opening run repeated, every number the same |
| 2 | the halves split at planned exposures, inside one night | Fixed: PW-7 splits by nights (8.44, 5.34); the first split is named in the limits |
| 3 | 1.6 against 19 arcsec overstates the agreement of the orbits | Fixed: 20 of 3,516 on three dates, half of the family within 3.7 arcsec |
| 4 | one catalogued track against a searched family is no fair contrast | Fixed: stated, PW-3 named weak, README reworded |
| 5 | HSCLA covers more than 2014; agent string; timings without a log | Fixed: read on the archive's own pages on 2027-01-01; worded |
| 6a | no cut of galaxies in the star ratio | Fixed in words: an upper value |
| 6b | the ratio subtracts unequal skies | Fixed: 0.719 becomes 0.720 |
| 6c | peak of 3 by 3 pixels | Boundary: it lowers the loss, which is given as rough |
| 6d | a serial loop | Boundary: one minute, run once |
| 6e | two exposures without a star | Boundary: the line says 34 |
| 7 | import, comment, one more cell in the rank, tests | Fixed; `wcs_world2pix` is exact on undistorted cells (the reader agrees); planted bodies without coverage count as missed on purpose |
| - | cheapest further test: one night left out, and the stacked width | Run as PW-6 and PW-8, written first: both hold. The weight of each exposure stands in at-place.tsv. Boundary: no star catalog was asked at the 36 places; pixels where the references show a star are out |

## Second pass

| # | Finding of the second reader (OpenCode, DeepSeek V4.1 Flash high, 3fca67bf0) | Disposition |
|---|---|---|
| 1 | the star of PW-8 is narrower than the stars measured in the same exposures | Fixed in words: a real star would read 1.18, the stack reads 1.17 |
| 2 | 36 used exposures, of which 13 carry no weight at the picked orbit | Fixed: 19 exposures on 10 nights, counted one by one |
| 3 | the distances between orbits have no retained command | Fixed: stage `apart`, apart.tsv |
| 4 | 16 late control cells under the floor are not named | Fixed |
| 5 | saturation and absolute scale of the star ratio | Boundary: the ratio needs no absolute scale; the limit at 16.5 lies two magnitudes under saturation |
| 6 | the tests of `cam3` and `asked` are thin | Boundary: the reader proves the claim by reading; the retained reports of the earlier fields are gated |
| 7 | timings and states of outside services have no log | Boundary: the file says so |
| - | no null but fixed offsets; stack a reversed or permuted track | Boundary: a reversed or permuted track leaves the fetched squares; stated in the limits. PW-9 mixes control cells alone (largest 4.56) and does not answer it |

## Third pass

| # | Finding beside the second reader, on d6bd7079e | Disposition |
|---|---|---|
| vibe 1 | no star catalog at the places that reach | Boundary: named above; a fixed star cannot follow the track over ten nights |
| vibe 2, andorra 3 | the brief dates PW-9 to the commit of PW-6 to PW-8 | Refuted for the record, which states each time; true of the brief |
| andorra 1 | this table said 23 exposures | Fixed: 19 |
| andorra 4 | the mixed cells are not independent | Fixed in the limits |
| andorra, unasked | does one brightness fit g, r and i | Answered from home.tsv: chi-square 2.2 for 2 |
| andorra, cheapest | each night at another night's track | Boundary: the squares hold the place of their own night alone |

## The Advisor

| # | Finding | Disposition |
|---|---|---|
| 1 | tests and checks ran three commits before the head | Fixed: run again on d6bd7079e, 52 pass and every check passes |
| 2 | the two seats beside the second reader were vacant | Fixed: the third pass |
| 3 | two dispositions claimed more than was run | Fixed: weights by night and exposure; both rows reworded |
| 4 | 23 exposures is no count by exposure | Fixed: 19 |
| 5 | the change of distance is a second cause of the brightness | Fixed: 0.06 mag; 0.16 mag stay open |
| 6 | the width of a real star is an inference | Fixed: labeled |

## The hosted round

| # | Finding | Disposition |
|---|---|---|
| 1 | `stars_stage` runs its exposures one after another | Fixed: `star_ratio` through `parallel.ordered_map`; the same table byte for byte |
| 2 | the test images take a seed of no draw | Fixed: value 10 of the draw of 2026-12-28, in the ledger of seeds |
| 3 | the color test plants and reads through one factor, which cancels | Fixed: fluxes of g, r and i written into the image; a table of reversed or of zero colors fails the test |
| 4 | six downloads can pass the byte limit together | Fixed: the stated size is taken from the limit under a lock before the download; tests for the limit and for a short file |
