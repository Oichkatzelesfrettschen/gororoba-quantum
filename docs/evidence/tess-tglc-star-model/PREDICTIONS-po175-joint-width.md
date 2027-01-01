# The blur width of eight known bodies in sectors 59 and 86

[PREDICTIONS-po175-body-width.md](PREDICTIONS-po175-body-width.md) fixes a test of five known bodies in sector 86 and expects it to end undecided: one stack of them fixes the width to about 0.15 px either way. This record judges the same five together with three bodies of sector 59, which nearly halves that error. It is written before any of the eight is read.
Script: [po175_joint_width.py](po175_joint_width.py).

The expected answer is "undecided" three times in five and "stands" (real bodies are not wide enough to spoil the joint score of height and width) twice in five. A blur of 0.5 px would most likely also end "undecided".

## What stays and what is new

- The question, the limit of 0.075 px, the reading of height and width and the weights are those of the earlier record. The limit is the added width at which the joint score passes as many empty maps as the map rule (0.085 px), less 0.01 px for motion.
- New are three bodies of sector 59 (camera 1, CCD 4, the detector of sector 86) on rows 1 to 859, where no body has been read.
- **A body is judged only where its place is known.** JPL gives the 3-sigma error of each place ([orbit-uncertainty.tsv](blind-s19-ccd3/po175-joint-width/orbit-uncertainty.tsv)); a body needs 2.1 arcsec, a tenth of a pixel, or better. All five of sector 86 pass.
- **The height rule.** A width is compared with the quarter of the planted stacks nearest in height. Unless an eighth of them are higher and an eighth lower, the verdict is "undecided". The planted stars reach 2.8 times the listed light in sector 59 and twice in sector 86.
- **The rest must not contradict.** 2003 VS2 holds 71 percent of the summed squares of the light. If the whole stack stands and the stack without it reverses, or the other way round, the verdict is "undecided". The height rule does not apply to the stack without it, so it cannot silence such a contradiction.

| Body of sector 59 | V | Light, e/s | Star near it: core, px | Planted height, median (95 percent) |
|---|---:|---:|---:|---|
| 84922 (2003 VS2) | 19.7 | 3.10 | 0.78 | 16.9 (12.8 to 22.3) |
| 470443 (2007 XV50) | 21.4 | 0.65 | 0.70 | 4.0 (2.5 to 6.4) |
| 757460 (2003 UP292) | 22.0 | 0.36 | 0.79 | 3.2 (2.0 to 4.8) |

- Twelve slow bodies of the JPL list stay on these rows and on columns 45 to 2092 all sector. The three hold 89 percent of the summed squares of their light. 2011 UH413 holds 10 percent and has eight observations and no error estimate; 2015 AB309 holds 1 percent and may be 2,355 arcsec away. Both are left out.
- [known-bodies-59.tsv](blind-s19-ccd3/po175-joint-width/known-bodies-59.tsv) is the JPL list and [known-body-paths-59.tsv](blind-s19-ccd3/po175-joint-width/known-body-paths-59.tsv) holds the places seen from TESS. 2007 XV50 stands in both sectors and counts once in each.

## What the unread rows lose

Rows 1 to 859 of sector 59 also hold 1,967 places for a second test of the joint score along the path of 2018 PO175 in that sector: of 2,496 centers of its search grid, those whose maps stay 5 px clear of every listed body ([reserve.json](blind-s19-ccd3/po175-joint-width/reserve.json)). The read touches 480 of them, 24 percent: 45 by the boxes of the three bodies and the rest by the planted stars of 2003 VS2. The other 1,487 stay unread.

- **Planted stars of 2003 VS2** stand at the 36 nearest free places around it, on the unread rows, as those of sector 86 stand around their bodies. They are read in the same run. On sector 86, the same stars on rows 1 to 1469 came out 0.03 px wider than on the old rows at equal height (1.4 to 2.4 standard errors, [controls.json](blind-s19-ccd3/po175-joint-width/controls.json)), which is too much beside a limit of 0.075 px.
- **Planted stars of the two fainter bodies** stand on rows 1492 to 1739, read before. They hold 4 percent of the weight, and local ones would raise the 480 places to 1,081. On sector 86 their stars too came out wider on the low rows, by 0.02 to 0.06 px (2007 XV50) and 0.04 to 0.16 px (2003 UP292) with errors of 0.03 to 0.08 px. At their weight that moves the stack by less than 0.01 px. Their readings alone are descriptive and carry the whole shift.
- **The star near each body** is the one measured in sector 86 at the same place of the same detector. Its size in sector 59 is unknown on the unread rows, and this is the largest risk of the test: a core wrong by 0.04 px moves the width by about 0.02 px. On rows 1492 to 1739 ([stars-old.json](blind-s19-ccd3/po175-joint-width/stars-old.json)) the median cores of the two sectors differ by 0.01 to 0.04 px in the quarters of the columns, from 6 to 23 stars each. The share of light in the core agrees within 0.07, but for columns 45 to 556, where it is 0.62 in sector 59 and 0.73 in sector 86.
- **After the verdict** the command `stars` fits the stars in the boxes already opened. It changes no verdict. The results page names every body whose core is off by 0.04 px and by two standard errors, from five stars or more.
- **Neighbors.** The listed path of 2011 UH413 (1.05 e/s) passes 46 px from 2003 VS2, that of 2000 YD2 (0.07 e/s) 32 px, and that of 2015 AB309 (0.28 e/s) about 60 px from 2007 XV50. The planted stars carry no such neighbor. If 2011 UH413 or 2015 AB309 lies closer than listed, its light enters a reading.

## Opened before this record

- **Two widths of real bodies in sector 19**, by a fit to a stamp and on another scale than the widths here ([table](blind-s19-ccd3-variants-results.md)): 2007 XV50 at 0.56 px beside a star of 0.64 px, and 2018 PO175, then an unnamed candidate, at 0.21 or 0.49 px by the background beside a star of 0.52 px.
- **An exploratory run on sectors 19 and 45** ([po175_width_explore.py](po175_width_explore.py), [exploratory.json](blind-s19-ccd3/po175-joint-width/exploratory.json)), on fields read before. Ten readings in one stack give an excess of 0.000 px (-0.153 to 0.063), and eight without 2003 VS2 give -0.040 px (-0.114 to 0.050).
- **The rehearsal** on rows read before ([rehearsal.json](blind-s19-ccd3/po175-joint-width/rehearsal.json)).
- **Planted stars on sector 86**, at empty places read before: those of the three bodies of sector 59, on rows 1 to 1469 and 1470 to 1717. Three of the 90 boxes on the low rows overlap the outer margin of the box of 2007 XV50, by up to 11 rows ([controls.json](blind-s19-ccd3/po175-joint-width/controls.json)). The body's path lies outside all of them, and only widths and heights of planted stars were printed.

The exploratory run changed this test in three ways:

1. 2011 UH413 was not found in sector 45 (height 1.7 where 7.7 was expected). The rule on known places followed, and with it the loss of 2011 UH413 and 2015 AB309 here. The exploratory stacks leave out 2011 UH413 for the same reason.
2. The stack of ten was 13 percent higher than the planted stars it was compared with, since those ended at 1.4 times the listed light. The height rule followed, and planted stars of 2.8 times the light.
3. The stacks were 1.06 to 1.54 times as high as planted stars of the listed light, 1.36 times for all ten. The predicted heights below allow for it.

Earlier versions of this record gave 1,650 and 2,329 places for the later test. The first left wider gaps around the listed bodies, and the second used the path of 2018 PO175 in sector 86. The first version (commit 522e688b1) had all planted stars of sector 59 on the old rows, a height rule of a tenth, and that rule also on the stack without 2003 VS2. An adversarial review and the run on sector 86 changed these. An earlier version of the code planted the neighbors beside each star; that went with the rule on known places.

| Planted stacks of all eight | Height, median (95 percent) | Excess, px (95 percent) | Stands | Undecided | Reverses |
|---|---|---|---:|---:|---:|
| listed light | 18.6 (14.8 to 25.1) | -0.01 (-0.08 to 0.07) | 61% | 39% | 0% |
| 1.4 times the light | 22.5 (18.0 to 29.5) | -0.01 (-0.09 to 0.08) | 54% | 46% | 0% |
| twice the light | 26.2 (21.7 to 33.8) | 0.00 (-0.07 to 0.08) | 27% | 73% | 0% |
| listed light, blurred by 0.5 px | 15.7 (12.3 to 21.3) | 0.08 (0.01 to 0.17) | 1% | 93% | 6% |

Each row is 360 stacks that reuse 36 places. The shares are those of the whole stack, before the stack without 2003 VS2 is asked. At twice the light the height rule alone calls 24 percent undecided. All rows are in rehearsal.json.

## Predictions

| ID | Quantity | Predicted | Against it |
|---|---|---|---|
| J-1 | height of the stack of eight | 12.9 to 34 | outside: the light or the paths are wrong |
| J-2 | excess of the stack of eight, px | -0.09 to 0.08 | outside; above: real bodies are wider than stars |
| J-3 | excess without 2003 VS2, px | -0.14 to 0.11 | outside |
| J-4 | height of 2003 VS2 alone | 11.1 to 32 | outside |
| J-5 | excess of 2003 VS2 alone, px | -0.09 to 0.07 | outside |
| J-6 | verdict | undecided, 3 in 5; stands, 2 in 5 | reverses, or no reading |

J-1 and J-4 start from planted stars of the listed light (`all/as_planted` and `alone/59:84922 (2003 VS2)/as_planted` of rehearsal.json). Their lower ends are multiplied by 0.87, the height of the 2003 VS2 stars on the low rows of sector 86 over that on the old rows; for the whole stack that is a cautious bound, since only these stars change rows. Their upper ends are multiplied by the ratios of the exploratory run, 1.36 for the stack of ten and 1.43 for 2003 VS2 in sector 45. J-2 is the range at 1.4 times the light (`all/light_1.4`), J-3 that of `without_2003_VS2/as_planted`, and J-5 that of `alone/59:84922 (2003 VS2)/as_planted`. J-6 lies between the rows of 1.4 and 2 times the light, where a height 1.36 times the listed one falls. J-2, J-3 and J-5 suppose that real bodies are as wide as stars, so each fails about once in 20 without any excess. Every other reading is descriptive.

## What the read can and cannot settle

- The interval of the stack is about 0.08 px either way. "Stands" therefore needs an excess near zero or below, and an excess of 0.15 px gives "reverses" in about half of such reads.
- A true blur of 0.5 px adds about 0.08 px, right at the limit. The read cannot tell it from none with any confidence.
- The answer is mostly that of 2003 VS2, a body brighter than any the joint score is meant to find.
- The record of the five bodies alone keeps its own predictions. They are scored on the same read of sector 86 by its own command.

## The one read

- `read` checks the header facts of the strip, marks the sector as opened, then reads the planted stars of 2003 VS2 and the three boxes, once. The bodies of sector 86 are read by the command of their own record. `judge` needs both.
- A body whose map keeps under half of its bins, or whose filter fails, has no finite sums and leaves the stack; its planted stars leave theirs. The judgment takes no choice.
- The sums are written in one piece at the end. A run that ends between the mark and the sums has shown nothing: its mark is moved to the trash by hand, the read is repeated with the same code, and the results page says so. If the repeat ends the same way, one change of the code is allowed: the box that stops it gives no finite sums, as a failed filter does, so a body there leaves the stack and a planted place is lost. Once the sums exist, only the judgment can be repeated. They are copied off the host before the judgment runs.
- The whole sequence of commands runs first on made-up strips with the real headers.
- The strip of sector 59 was fetched and binned before this record was finished (77,965,341,408 bytes by its provenance.json, 201 bins). Its header facts were checked and no pixel value was printed or plotted.

## Commands

`OLD59` is rows 1492 to 1739 and `LOW59` rows 1 to 859 of sector 59 camera 1 CCD 4, columns 45 to 2092 (tess_ffi_strips.py); `OLD`, `LOW`, `HIGH` and `CALIB` are the strips and the directory of the earlier record, and `WORK` is a scratch directory.

```sh
S=docs/evidence/tess-tglc-star-model
"$PYTHON" $S/po175_width_explore.py stars --old59 "$OLD59" --old86 "$OLD"
"$PYTHON" $S/po175_width_explore.py controls --low86 "$LOW" --old86 "$OLD" --work "$WORK"
"$PYTHON" $S/po175_width_explore.py reserve --calib "$CALIB" --low59 "$LOW59"
"$PYTHON" $S/po175_joint_width.py rehearse --strip "$OLD59"
"$PYTHON" $S/po175_body_width.py read --strip "$LOW" --band low
"$PYTHON" $S/po175_body_width.py read --strip "$HIGH" --band high
"$PYTHON" $S/po175_body_width.py judge
"$PYTHON" $S/po175_joint_width.py read --strip "$LOW59"
"$PYTHON" $S/po175_joint_width.py judge
"$PYTHON" $S/po175_joint_width.py stars --strip "$LOW59"
"$PYTHON" $S/po175_joint_width.py check
```
