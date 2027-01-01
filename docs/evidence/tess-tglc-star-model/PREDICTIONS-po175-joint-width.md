# The blur width of eight known bodies in sectors 59 and 86

[PREDICTIONS-po175-body-width.md](PREDICTIONS-po175-body-width.md) fixes a test of five known bodies in sector 86 and expects it to end undecided: one stack of them fixes the width to about 0.15 px either way. This record judges the same five together with three bodies of sector 59, which halves that error. It is written before any of the eight is read.
Script: [po175_joint_width.py](po175_joint_width.py).

The expected answer is even odds between "stands" (real bodies are not wide enough to spoil the joint score of height and width) and "undecided". A blur of 0.5 px would most likely also end "undecided".

## What stays and what is new

- The question, the limit of 0.075 px, the reading of height and width and the weights are those of the earlier record. The limit is the added width at which the joint score passes as many empty maps as the map rule (0.085 px), less 0.01 px for motion.
- New are three bodies of sector 59 (camera 1, CCD 4, the detector of sector 86) on rows 1 to 859, where no body has been read.
- **A body is judged only where its place is known.** JPL gives the 3-sigma error of each place ([orbit-uncertainty.tsv](blind-s19-ccd3/po175-joint-width/orbit-uncertainty.tsv)); a body needs 2.1 arcsec, a tenth of a pixel, or better. All five of sector 86 pass.
- **The height rule.** A stack whose height differs by more than a tenth from that of the planted stars it is compared with is "undecided", since its width would be an extrapolation.
- **The rest must not contradict.** 2003 VS2 holds 71 percent of the summed squares of the light. If the whole stack stands and the stack without it reverses, or the other way round, the verdict is "undecided".

| Body of sector 59 | V | Light, e/s | Star near it: core, px | Planted height, median (95 percent) |
|---|---:|---:|---:|---|
| 84922 (2003 VS2) | 19.7 | 3.10 | 0.78 | 16.9 (12.8 to 22.3) |
| 470443 (2007 XV50) | 21.4 | 0.65 | 0.70 | 4.0 (2.5 to 6.4) |
| 757460 (2003 UP292) | 22.0 | 0.36 | 0.79 | 3.2 (2.0 to 4.8) |

- Twelve slow bodies of the JPL list stay on these rows all sector. The three hold 89 percent of the summed squares of their light. 2011 UH413 holds 10 percent and has eight observations and no error estimate; 2015 AB309 holds 1 percent and may be 2,355 arcsec away. Both are left out.
- [known-bodies-59.tsv](blind-s19-ccd3/po175-joint-width/known-bodies-59.tsv) is the JPL list and [known-body-paths-59.tsv](blind-s19-ccd3/po175-joint-width/known-body-paths-59.tsv) holds the places seen from TESS. 2007 XV50 stands in both sectors and counts once in each.

## What the unread rows lose

Rows 1 to 859 of sector 59 also hold 1,650 places without a known body, kept for a second test of the joint score. This test reads the boxes around the three bodies there and nothing else.

- **Planted stars** of the sector 59 bodies stand on rows 1492 to 1739, read before. Noise of another kind on the unread rows would not show.
- **The star near each body** is the one measured in sector 86 at the same place of the same detector. Its size in sector 59 is not checked.
- **Neighbors.** The listed path of 2011 UH413 (1.05 e/s) passes 46 px from 2003 VS2, and that of 2000 YD2 (0.07 e/s) 32 px. The planted stars carry no such neighbor. If 2011 UH413 lies closer than listed, its light enters the reading of 2003 VS2.

## Opened before this record

- **Two widths of real bodies in sector 19**, by a fit to a stamp and on another scale than the widths here ([table](blind-s19-ccd3-variants-results.md)): 2007 XV50 at 0.56 px beside a star of 0.64 px, and 2018 PO175, then an unnamed candidate, at 0.21 or 0.49 px by the background beside a star of 0.52 px.
- **An exploratory run on sectors 19 and 45** ([po175_width_explore.py](po175_width_explore.py), [exploratory.json](blind-s19-ccd3/po175-joint-width/exploratory.json)), on fields read before. Ten readings in one stack give an excess of 0.000 px (-0.153 to 0.063), and eight without 2003 VS2 give -0.040 px (-0.114 to 0.050).
- **The rehearsal** on rows read before ([rehearsal.json](blind-s19-ccd3/po175-joint-width/rehearsal.json)).

The exploratory run changed this test in three ways:

1. 2011 UH413 was not found in sector 45 (height 1.7 where 7.7 was expected). The rule on known places followed, and with it the loss of 2011 UH413 and 2015 AB309 here. The exploratory stacks leave out 2011 UH413 for the same reason.
2. The stack of ten was 12 percent higher than its planted stars, so its width is an extrapolation. The height rule followed; by it that stack would be "undecided".
3. The stacks were 1.36 times as high as planted stars of the listed light. The predicted heights below allow for it.

| Planted stacks of all eight | Height, median (95 percent) | Excess, px (95 percent) | Stands | Undecided | Reverses |
|---|---|---|---:|---:|---:|
| listed light | 18.6 (14.8 to 25.1) | -0.01 (-0.08 to 0.07) | 62% | 38% | 0% |
| 1.4 times the light | 22.5 (18.0 to 29.5) | 0.00 (-0.08 to 0.08) | 51% | 49% | 0% |
| twice the light | 26.2 (21.7 to 33.8) | 0.02 (-0.05 to 0.10) | 21% | 79% | 0% |
| listed light, blurred by 0.5 px | 15.7 (12.3 to 21.3) | 0.08 (0.01 to 0.17) | 1% | 93% | 6% |

Each row is 360 stacks that reuse 36 places. The shares are those of the whole stack, before the stack without 2003 VS2 is asked. All four rows are in rehearsal.json.

## Predictions

| ID | Quantity | Predicted | Against it |
|---|---|---|---|
| J-1 | height of the stack of eight | 14.8 to 34 | outside: the light or the paths are wrong |
| J-2 | excess of the stack of eight, px | -0.08 to 0.08 | outside; above: real bodies are wider than stars |
| J-3 | excess without 2003 VS2, px | -0.14 to 0.12 | outside |
| J-4 | height of 2003 VS2 alone | 12.8 to 32 | outside |
| J-5 | excess of 2003 VS2 alone, px | -0.09 to 0.08 | outside |
| J-6 | verdict | stands, 1 in 2; undecided, 1 in 2 | reverses, or no reading |

The lower ends of J-1 and J-4 are those of planted stars of the listed light. The upper ends are raised by the largest ratio seen in the exploratory run, 1.36 for a stack and 1.43 for 2003 VS2. J-2, J-3 and J-5 suppose that real bodies are as wide as stars, so each fails about once in 20 without any excess. Every other reading is descriptive.

## What the read can and cannot settle

- The interval of the stack is about 0.075 px either way. "Stands" therefore needs an excess near zero or below, and an excess of 0.15 px gives "reverses" in about half of such reads.
- A true blur of 0.5 px adds about 0.08 px, right at the limit. The read cannot tell it from none with any confidence.
- The answer is mostly that of 2003 VS2, a body brighter than any the joint score is meant to find.
- The record of the five bodies alone keeps its own predictions. They are scored on the same read of sector 86 by its own command.

## The one read

- `read` checks the header facts of the strip, marks the sector as opened, then reads the three boxes once. The bodies of sector 86 are read by the command of their own record. `judge` needs both.
- A body whose map keeps under half of its bins, or whose filter fails, has no finite sums and leaves the stack; its planted stars leave theirs. The judgment takes no choice.
- The strip of sector 59 was fetched and binned before this record was finished (77,965,341,408 bytes, 201 bins). Its header facts were checked and no pixel value was printed or plotted.

## Commands

`OLD59` is rows 1492 to 1739 and `LOW59` rows 1 to 859 of sector 59 camera 1 CCD 4, columns 45 to 2092 (tess_ffi_strips.py); `LOW` and `HIGH` are the strips of the earlier record.

```sh
S=docs/evidence/tess-tglc-star-model
"$PYTHON" $S/po175_joint_width.py rehearse --strip "$OLD59"
"$PYTHON" $S/po175_body_width.py read --strip "$LOW" --band low
"$PYTHON" $S/po175_body_width.py read --strip "$HIGH" --band high
"$PYTHON" $S/po175_body_width.py judge
"$PYTHON" $S/po175_joint_width.py read --strip "$LOW59"
"$PYTHON" $S/po175_joint_width.py judge
"$PYTHON" $S/po175_joint_width.py check
```
