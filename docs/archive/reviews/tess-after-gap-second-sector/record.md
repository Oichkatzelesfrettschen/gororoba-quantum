# Review of the second sector and of the source that meets the star model

Tier T3. The brief asks for the numbers against the records, controls that hold for a wrong reason, other causes of a correlation at zero
shift, the width argument, the choice of tiles, the second plant run and the loss on single tracks.

## First reader: Gemini Neon high, at 3cff2854b

| # | Finding | Disposition |
|---|---|---|
| 1 | "4 or more" errors rests on rounded numbers | Fixed in 4b5c9a2b7: the comparison is made anew |
| 2 | SS-5 shows one split | Fixed in 4b5c9a2b7 |
| 3 | 3.06 e/s has no retained array, and the check mixes amplitude and variance | Fixed in 4b5c9a2b7: `weights-read.npz` is kept and the two are apart |
| 4 | under scaled errors an eighth track falls under 0.90 | Fixed in 4b5c9a2b7 |
| 5 | the peak of the moved control lies in its own null | Fixed in 4b5c9a2b7: `margins` reads it without the peak, 2.5 and 2.3 sigma. The registered value stays |
| 6 | the null is narrow and mixes column shifts with others | Fixed in 4b5c9a2b7: `margins` |
| 7 | the column correlation of the read square is largely a gradient | Fixed in 4b5c9a2b7: 0.60 less a parabola |
| 8 | the known widths are read without noise, and mixtures are left out | Fixed in 4b5c9a2b7: patterns laid into the real residuals, with a mixture |
| 9 | SS-5 mixes two tiles | Fixed in 4b5c9a2b7: stated |
| 10 | PB-0 mixes units and does not refuse a verdict | Fixed in 4b5c9a2b7 |
| 11 | no planted track passes the star at 0.4 that the page uses as a control, and the wings of the brightest star explain the loss | Fixed in 4b5c9a2b7: the sentence is withdrawn, `leverage` and `tail` measure the cause |
| 12 | a flat field remainder is a known property | Fixed in 4b5c9a2b7: stated |

## Second pass: DeepSeek V4.1 Flash high and Mistral 5 Flash, at 4b5c9a2b7

| # | Finding | Disposition |
|---|---|---|
| 1 | 2.8 and 5.9 leave out the error of the data (both) | Refuted: the scatter over laid-in patterns is that of one measurement, and a second error would count it twice. The page says so |
| 2 | the halves reach 0.9965 | Fixed in 152f04f41 |
| 3 | the offset of the brightest star does not recompute | Fixed: -14.2, now in `tail.json`. The first value ignored the bend of the path |
| 4 | the digests of the plan and cone are those of the first study | Refuted: they were compared with the inputs of this study. The page names the other list |
| 5 | the registered null of the moved control holds its peak (both) | Boundary: registered. The page gives both values in the table |
| 6 | the headline gives the favorable null | Fixed: 6.8 and 9.5 stand beside 8.7 and 17 |
| 7 | no weaker plant | Boundary: Limits |
| 8 | another effect fixed to the detector may return | Fixed: the hypothesis names any effect fixed to single pixels. A star residual is not one: the star models of the two sectors do not correlate, and the return is weakest where star light is strong |
| 9 | mixtures with half a pixel are not excluded | Fixed |
| 10 | the move wraps around the square | Boundary: stated. The moved map serves as noise |
| 11 | the change of the control after the run is not stated, and the first run cannot be replayed (both) | Fixed: stated, and its two control tables are kept |
| 12 | the leverage stands beside the loss (DeepSeek) | Fixed: the linear fit predicts the part left without a free parameter |
| 13 | the saturation limit is left out of the leverage | Refuted for this field: the limit is 80,000 e/s, and the brightest pixel of the far square holds 18,981 with the model and the highest level of `maps-far-59.npz` |
| 14 | the minimum under scaled errors and the map correlation stand in no record (Mistral) | Fixed: the minima are in `tail.json`, and the correlation is withdrawn |
| 15 | two null values of `margins.json` are equal (Mistral) | Refuted: they agree by chance in four digits, from other maps and shifts |

## Last local reader: the Advisor, at 152f04f41

| # | Finding | Disposition |
|---|---|---|
| 1 | the Andorra seat was left out | Fixed: the next section |
| 2 | 0.20 and 0.35 average over both sectors, and the question is on sector 59 | Fixed with this record: 0.05 to 0.10 and 0.18 to 0.27 of sector 59, on the page, in the README and in the request |
| 3 | "the published TGLC fit" and "an ordinary property of a CCD" have no opened source | Fixed: the default of this repository, and an expectation |
| 4 | the bound of row 13 above came from a reader | Fixed: read from the retained map |
| 5 | two input lists use one name for two tiles | Fixed: `far-original` |
| 6 | the loop of `leverage` is serial | Fixed: it runs through the pool, and every array is equal to the bit |

## Beside the second pass: Andorra Code on Qwen 4 35B, at 9b64bdc18

It ran after the Advisor, since the seat had been left out, and answered "proceed".

| # | Finding | Disposition |
|---|---|---|
| 1 | one ratio of `sensitivity.json` reads 6.339 in place of 6.34 in its environment | Fixed with this section: the page names the environment |
| 2 | "accounts for most of the loss" is stronger than two readings of one fit | Fixed with this section: the page calls them one line of evidence and says how the bins are cut |

## Hosted round: Codex, at 10bde7f7b

| # | Finding | Disposition |
|---|---|---|
| 1 | the block jackknife of `ring_errors` runs serially | Fixed in the commit that adds this section: it runs through `parallel.py`, and `explore.json` is reproduced. The patch means of `tail`, 175 ms in a loop, are one array operation now, and `tail.json` is reproduced |
