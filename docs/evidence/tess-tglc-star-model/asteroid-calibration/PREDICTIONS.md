# Predictions of the asteroid calibration set

Every run recorded here is exploratory, and the retained tables are post hoc: prediction A2 is written after the
tables of A1 are seen, on the same extraction. The record is kept as written in an untracked working directory, so its
times are the author's and no commit attests them. The script names in it are those of that directory:
`asteroid_scores.tsv` and `result_tables.md` are the A1 outputs that `asteroid_scores.py tables` writes as
`asteroid-scores-a1.tsv` and `result-tables-a1.md`; the A1 files are not tracked. [RESULT.md](RESULT.md) holds the
measured values.

## A1 written 2026-12-25T00:31:07Z, before asteroid_scores.py ran (the fetch was running; no score of the new set seen)

Input: CCD 3 bodies of V 17 to 22, 25 to 60 arcsec/h, Horizons tracks, raw and star-subtracted sector 19 cubes, V4 background, 48 golden-angle offset places. The 120 bodies of the exploratory run (79 scored, flux 0.80) are a subset of this list, so the bright end is not fresh data.

Fixed rules, set before the run:
- flux: median over bins of F/W divided by the mean expectation (the estimator of the 0.80); the clipped weighted mean is a second column.
- paired set: bodies with predicted z > 5 in both image sets (predicted from V, weights and offset-place scatter, scale from even rows), never selected on observed z; rows with z <= 0 in either set are counted and left out.
- capped: more than half of a body's on-track bins at the Huber clip of 3.

| Claim | Brief | Mine | Counts against |
|---|---|---|---|
| flux scale, star-subtracted, median | 0.75 to 0.85 | 0.80 (0.77 to 0.83) | outside 0.75 to 0.85 |
| flux ratio at offset places | | 0.00 (within 0.05) | outside |
| V where half of bodies stay above z 5, star-subtracted | 21.3 to 22.0 | 21.0 to 21.6 | outside 21.3 to 22.0 (brief) |
| raw crossing minus star-subtracted crossing, mag | | -0.4 to 0.0 | raw deeper |
| pull mean, V over 20.5 | | within 0.7 of 0 | larger |
| pull sd, V under 19 | | over 2 (catalogue magnitude scatter) | under 2 |
| pull sd, V 21 to 22 | | 1.0 to 1.6 | outside |
| paired SE of mean ln z ratio, all | under 1 percent | 0.4 to 0.9 percent | 1 percent or more |
| paired SE, V over 20 | | 0.7 to 1.5 percent | outside |

### Outcomes of A1 (table stage run 2026-12-25 UTC; the table above is unchanged)

| Claim | Measured | Brief | Mine |
|---|---|---|---|
| flux scale, star-subtracted | 0.755 | holds | missed (below 0.77) |
| flux ratio at offset places | 0.000 | | holds |
| z 5 half magnitude, star-subtracted | 21.63 | holds | missed (above 21.6) |
| raw minus star-subtracted crossing | -0.35 | | holds |
| pull mean within 0.7, V over 20.5 | star -0.30 to -0.68, raw -0.60 to -0.79 | | missed for raw at V 21 to 21.5 |
| pull sd over 2, V under 19 | 0.11 to 0.77 | | missed: the clip saturates, so flux scatter hardly moves z |
| pull sd 1.0 to 1.6, V 21 to 22 | raw 1.46 to 1.51, star 1.81 to 1.83 | | missed for star |
| paired SE, all | 0.43 percent | holds | holds |
| paired SE, V over 20 | 0.51 percent | | missed (smaller than 0.7) |

## A2 written 2026-12-25T03:15:34Z, post hoc on the same extraction, after the A1 tables were seen

Change: subtract each track's offset-place flux (median over places) from its flux in both sets; put the offset-place mean score into z predicted as a per-bin shift before the clip; pull on uncapped bodies; Table 5 also with a jackknife over the 64 cores.
Predicted: raw scale 0.75 (0.73 to 0.77); raw and star ratios within 0.03 of each other in every V bin from 19.5 to 22, both falling with V; raw pull mean within 0.4 of 0 at V 20 to 22; paired SE under 1 percent with the core jackknife.
Counts against: raw ratio still 0.80 or more at V 21.5 to 22; pull mean beyond 0.4; core-jackknife SE of 1 percent or more.

### Outcomes of A2

raw scale 0.760 (holds); raw and star within 0.013 from V 19.5 to 22, both falling (holds); raw pull mean 0.00, 0.00, -0.40, -0.34 over V 20 to 22 (holds, -0.40 sits on the limit); core-jackknife SE 0.70 percent, V over 20 0.78 percent (holds).
