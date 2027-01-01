# Reconciliation: a surface linker, the causes of reversed peaks and the ZTF depth

Pull request 1665, tier T3: over 300 changed lines and paths under `ci/`. The brief of the second pass is [brief.md](brief.md); the
first pass read the same claims without the findings below.

| Pass | Reader | Head | Verdict |
|---|---|---|---|
| 1 | agy, gemini-4-neon-high | 8d9d6e833 | fix first |
| 2 | opencode, deepseek-v4.1-flash | ecf38291b | fix first |
| 2 | andorra, qwen4-35b | ecf38291b | fix first |
| 2 | vibe, mistral-5-0-flash | ecf38291b | no report: stopped after 768 s, the life of its sign-in token |
| 2 | opencode, iceman-free, for the vacant seat | ecf38291b | fix first |

The run of the first reader ended with exit 5: entries of other branches changed in the shared git configuration meanwhile.
Its worktree was unchanged, and the report was read.

## First pass

| # | Finding | Disposition |
|---|---|---|
| 1a | `known --closing=DATE` is ignored without a word | Fixed in 5997c0a21: both spellings count, an unknown option stops; test |
| 1b | an empty answer list or an empty day raises ValueError | Fixed in 5997c0a21: both stop as "names no day"; test |
| 1c | the closing rule does not read horizons.json.gz | Boundary: a stale catalog misses bodies, and that is the sb_ident answer; the ephemerides are of the bodies that answer lists |
| 2 | ccd3-001 is called fixed sky from one night of 0.93 in S | Fixed in 5997c0a21: every night gives up the flux other nights show at its place; S falls from 7.86 to 5.93, null cells 6.20 +- 0.29. The registered class stays |
| 3a | the far-trial class nearly equals the far shell | Fixed in 5997c0a21: RESULT.md says so and rests the cause on the searches with a null by shell |
| 3b | the third shell is a further cause | Fixed in 5997c0a21: named as a smaller share of the same cause |
| 3c | the order of classes hides four peaks with a star excess; 6 of 60 and not 2 | Fixed in 5997c0a21 |
| 3d | reversed peaks start near bright stars more often than moved stars allow | Fixed in 5997c0a21: in the reading, also under a null by shell |
| 4a | the joint bar links 41 on CCD 4 and not 42 | Fixed in 5997c0a21: dated correction |
| 4b | the orbits of three real pairs were promised and not read | Fixed in 5997c0a21: +0.052, +0.058, +0.049; joint +0.055 to +0.062 |
| 4c | rolled pairs share places and sector 45 surfaces with the first set | Fixed in 5997c0a21: stated; 39 against 35 on places not met before |
| 5a | the error of the target and null shares ignores places | Fixed in 5997c0a21: 0.0094 over 14 places |
| 5b | "18 scored usable bodies" is stale | Fixed in 5997c0a21 |
| 6 | sentences without a retained table (images and seeing of one night, JPL answer, timing, 0.99, PO175, half of all CCDs) | Fixed in 5997c0a21 for the night and PO175; Boundary for timing and the JPL answer, which are dated measurements, and for "about half", which is symmetry |
| 7 | the error of SL-3 holds the bar fixed | Fixed in 5997c0a21: stated with the gains at one sd more and fewer |
| 8 | planted and real pairs differ in range of distance and in linearized orbits | Boundary: the planted ones have fewer orbits to choose from, which can only raise their loss and lower the gain |
| 9 | the moved-star control has a spread of 1.42 and not 1 | Boundary: the text compares shares at 2 or more with moved stars and never with a normal law |
| 10 | a loss as a share of the squared scores beats the joint bar | Fixed in 5997c0a21: stated as chosen after the fact; a fresh test is open work |
| 11 | the null of V4 and V4-shell differ in edge handling and tracks; smallest_visible uses a normal bound | Boundary for the older code. Wrong for the tracks of `surface_link.py`, which is part of this change: see row 36 |

## Second pass

| # | Finding | Reader | Disposition |
|---|---|---|---|
| 12 | the loss of 17.41 exceeds 0.98 of the faint planted pairs and not 0.99 | deepseek, qwen | Fixed in bfb0531cc |
| 13 | "change in z is zero by construction" is false, the verdict table has +0.93 | deepseek | Refuted: that table compares two backgrounds, V2k30 and V4; the sentence compares one null with a null by shell. Its wording names the two since bfb0531cc |
| 14 | the bar written 8.03 is 8.035, and 8.03 links 41 | deepseek | Fixed in bfb0531cc |
| 15 | S of the two null cells uses the weight of a pixel and the stack that of a block | deepseek | Fixed in bfb0531cc: stated with both values; no class changes |
| 16 | one set of the control is 0.078 apart, over 0.05 | deepseek | Fixed in bfb0531cc: stated, with the shares without that place. The code read the shares over all sets together before any fresh body existed (46fa59d6c) |
| 17 | the control plants in null cells and not at targets | deepseek | Fixed in bfb0531cc: stated as a limit |
| 18 | two more places say 18 scored bodies | deepseek | Fixed in bfb0531cc for the gate record; Boundary for the README, whose sentence describes the earlier run |
| 19 | real and planted pairs are fitted on different orbit sets, and row 8 does not prove a direction | deepseek | Fixed in bfb0531cc: a limit of the record; row 8's argument is withdrawn |
| 20 | the error of RC-5 counts eight moved copies of a peak as eight peaks | qwen, deepseek | Fixed in bfb0531cc: each peak left out of both; 0.136 becomes 0.130, CCD 3 0.172 becomes 0.181; test |
| 21 | the far excess may come from other parts of the search by shell than its scale | deepseek | Fixed in bfb0531cc: on sector 45 the scale alone takes the far peaks from 87 to 17 and R to 7.438, where the search gives 14 and 7.436; test. Limited to that field after row 31 |
| 22 | the distance between nights in the fixed-sky step was chosen after the fact | deepseek | Fixed in bfb0531cc: 3, 12 and 24 arcsec give the same 5.93 |
| 23 | the error of a table of pairs counts the interaction twice | deepseek | Boundary: it makes the error larger by a small share |
| 24 | the threshold of 4 for fixed sky has no record | qwen | Refuted: it stands in the prediction of 91ee55acf, before any cell was read |
| 25 | no CCD 3 chance pairs were read with the joint bar | qwen | Refuted: SL-6 reads them, 2 against 2 |
| 26 | the variance of the fixed-sky step is a heuristic | qwen | Refuted: weight + weight^2 / other weight is the variance of a difference of two independent sums, as deepseek confirms |
| 27 | an option takes the next flag as its value | iceman | Fixed in bfb0531cc; test |
| 28 | "0.93 of S" reads as a share | iceman | Fixed in bfb0531cc |
| 29 | rolled pairs share the geometry of the first set; one place gives two fifths of the ZTF difference | iceman | Boundary: both are stated in the records |
| 30 | night of 51 images, JPL answer and timings have no retained table | deepseek, iceman | Boundary: dated measurements, stated as not kept |

## Advisor

Read e58788f8e and ruled "fix first". It confirmed the dispositions above, and asked for these changes:

| # | Ruling | Disposition |
|---|---|---|
| 31 | "too few peaks" does not explain R of CCD 4 under the scale alone | Fixed in the commit that files this row: the peak that sets R is listed, at rank 7, and its best trial changes shell; the sentence is limited to sector 45 |
| 32 | 6 of 60 highest peaks with a star excess needs the count that moved stars give | Fixed in the same commit: 1.4 of 60 |
| 33 | "no part in choosing the bars" stands above "not a wholly new set" | Fixed in the same commit |
| 34 | a docstring names the review | Fixed in the same commit |
| 35 | the checks are to run by hand on the final head, since the hosted ones do not start | Done; the pull request lists them |

## Hosted round

Codex read be10bbedf. Each finding is fixed in the commit that files these rows.

| # | Finding | Disposition |
|---|---|---|
| 36 | the scales by shell sample each path once, and the search samples it in each shell | Fixed: the scales come from the tracks of the search; test. The tables keep the earlier scales, which agree with the search to 0.001 in the median; stated as a limit |
| 37 | the star excess is a serial loop over all stars | Fixed: only stars in the box of a path are measured, 22 ms at most a call; the reading keeps its numbers |
| 38 | "none of the 97 targets" counts four closed ones | Fixed: 93 readable targets, four closed, 79 without a measured depth |

Open work that the readers proposed: the share of the squared scores as one bar, on fresh bodies and peaks; a null by shell with a
mask about bright stars, on a field that had no part. Neither is part of this change.
