# What makes the TESS sector 59 peak

The peak (z 4.48) stands 87 arcsec from the orbit of 2018 PO175 and passes the map rule. Three records test it, each committed before its data were read:
[planted causes](PREDICTIONS-po175-peak-controls.md), [velocity, time and shape](PREDICTIONS-po175-peak-shape.md) and [ZTF images of the same dates](PREDICTIONS-po175-ztf-sector59.md).

**Answer.** No body of the brightness of the peak stands there. ZTF images of the same weeks recover 60 of 60 planted bodies at r 21.7 and read noise at the place. A star residual and structure from outside the map are rejected. A chance maximum
is the one ordinary account left, a rare one: about one map in 300 reads as high.

| Cause | Verdict | Evidence |
|---|---|---|
| a body as bright as the peak | rejected | ZTF: S 5.05 where the largest of 78 empty cells reads 6.75; a body of r 21.3 reads 13.8 |
| star residual | rejected by the rule | on 0 of 150 sites does a star, jitter or few-stars plant look like the peak |
| structure from outside the map | rejected | 0 of 150 |
| other static structure | undecided by the rule | structure bright at both passes 1 of 150, a bar along y 2 of 150, a bar along x 26 of 150 |
| chance maximum | rare, and what remains | 2 of 602 source-free maps reach 4.48; over three sectors 1.0 percent, upper end 3.6 percent |

## ZTF images of the same dates

A body behind the peak moves with 2018 PO175 and stands at a fixed offset from it, 11.5 arcsec east and 86.3 north. The difference images of 17 nights (39 images, BTJD 2900 to 2947) stack along that path with no orbit to fit.

| Cell | Largest S |
|---|---:|
| the place of the peak | 5.05, below 76 of the 78 offset cells |
| offset cells | median 5.57, largest 6.75 |
| 2018 PO175 itself, in the same images | 9.67 |
| 60 planted bodies of r 21.3 | median 13.8, 60 above the largest offset cell |
| r 21.7 | median 9.6, 60 above |
| r 22.1 | median 7.1, 36 above |

- The peak's flux gives r 21.1 to 21.3. At two standard errors less flux a body has r 21.8 to 21.95, between the brightness where all planted bodies are found and the one where 60 percent are. Such a body stays possible, and its TESS peak would then owe half of its height to noise.
- Z-1, Z-2 and Z-3 hold.
- One image failed to arrive (HTTP 503) and a first null ran on 38 images. It was fetched, and the null, the control and the planted bodies were run again on all 39 before the target cell was opened.

## Planted causes at the height of the peak

175 of 520 sites read no flag before a plant. The first 150 carry each cause at the flux that brings the read point to z 4.48.

| Cause | Sites that reach the height | Of these like the peak | Wilson interval over 150 | Verdict |
|---|---:|---:|---|---|
| star | 42 | 0 | 0 to 0.025 | rejected |
| jitter | 39 | 0 | 0 to 0.025 | rejected |
| few stars | 0 | | 0 to 0.025 | rejected |
| outside | 150 | 0 | 0 to 0.025 | rejected |
| static | 150 | 1 | 0.001 to 0.037 | rejected |
| bar along y | 150 | 2 | 0.004 to 0.047 | rejected, at the limit |
| bar along x | 31 | 26 | 0.121 to 0.242 | undecided |

- **A star plant rarely makes a peak at all.** On 108 of 150 sites no flux does, since the background filter takes the plant out. The rejection of star and jitter rests on that as well as on the reading: among the sites that reach the height alone, 0 of 42 and 0 of 39 leave an upper end of 0.08 and 0.09.
- **The bar along x needs an unlikely source.** The 26 sites like the peak take 208 to 348 e/s for each of its sources, about 300 times the flux of a moving source with the same peak. The rule sets no limit on flux, so the verdict stays undecided.
- **A fault in the first run.** Its flux search gave up 26 sites whose z had passed the height at the last doubling, and rejected static structure for that reason. The addendum of the prediction records it. The search now closes every crossing, and the verdict changed as predicted (K-11).

| ID | Predicted | Measured | Verdict |
|---|---|---|---|
| K-1 | 0.15 to 0.45 of the sites quiet | 0.34 | holds |
| K-2, K-3, K-4 | star, jitter and few stars rejected | rejected; median correlation 0.385 for star | hold |
| K-5 | outside rejected | rejected | holds |
| K-6 | static, row and column rejected | row undecided | fails |
| K-7 | a moving source raises no flag on 120 or more sites; the peak inside its central 95 percent | 140; the width along x, 2.5 px, equals the largest of 150 | fails in its second part |
| K-8 | 0 to 2 maps of 59-1-3 at 4.48 | 0 of 172 | holds |
| K-9 | pass rate on 59-1-3 of 0.01 to 0.09 | 0.023 (4 of 172) | holds |
| K-10 | 10 or more chance maxima for each unrelated body | 6.0 | fails |
| K-11 to K-13 | row undecided; star, jitter, outside, static, column unchanged | as predicted | hold |

K-10 bounds the bodies from above, by known bodies at perihelion brightness and five times the mean density. Chance led by six to one before the ZTF images were read.

## What velocity, time and shape add

A map keeps one number. The record argued that in Gaussian noise that number holds everything, so that the fading with velocity, the share of each time bin and the blur cannot tell a source from a chance maximum of the same height. **The data refute it for two of seven readings.**

| Reading | Median, 52 chance maxima | Median, planted sources of like height | Area (0.39 to 0.61 without a difference) | The peak |
|---|---:|---:|---:|---:|
| drift where the score is highest, px | 0.5 | 0.5 | 0.49 | 1.0 |
| z gained by it | 0.01 | 0.06 | 0.48 | 0.13 |
| height lost at 2 px of drift | 0.56 | 0.57 | 0.56 | 0.40 |
| scatter of the time bins | 1.90 | 1.59 | **0.26** | 1.85 |
| scatter of six segments | 1.33 | 1.18 | 0.46 | 1.39 |
| misfit of a Gaussian blur | 0.19 | 0.23 | 0.61 | 0.12 |
| width of the blur, px | 1.05 | 0.85 | **0.24** | 1.3 |

- **Width and bin scatter carry evidence that the height does not.** Chance maxima are wider than sources and sit where the bins scatter more. The second is partly a property of the place: hypothesis, a noisier patch of sky makes more high maxima.
- **Velocity adds nothing here.** The peak is highest within 1 px of the assumed motion at the ends of the sector, and so are chance maxima.
- **The peak is no point source by its shape.** It is wider than all 54 planted sources of z 4.2 to 4.8 and fades less than 98 percent of them (exploratory: the bins of height were chosen after the run). This agrees with the ZTF reading.
- H-1 fails for two readings. H-2 fails: the peak lies inside both samples on three of seven. H-3 fails, since its misfit is as rare as its height.

## The three sectors together

At its own place 2018 PO175 reads z 2.66, 2.79 and 2.00 in sectors 59, 73 and 86. The sum over the square root of three is 4.29. Of 43,962,340 triples of source-free maps 1,329 reach it, a share of 3.0e-5 (J-1 and J-2 hold). The single sectors reach their values with chances of
0.012, less than 0.005 and 0.027. The combined score uses the place the orbit gives and no map rule, so the displaced peak of sector 59 does not enter.

## What these runs did not ask

- Whether width and bin scatter, added to the height in one score fixed in advance, lower the false-pass rate of the map rule. The two areas say they can. It needs new source-free maps.
- Whether maxima cluster in noisy patches, so that a local noise estimate would remove the excess scatter.
- What makes the largest null maximum, z 5.57 at the center (624, 24) of 59-1-4. "Source-free" is an assumption there.

## Limits

- The ZTF search covers motions within 2.9 arcsec per day of that of 2018 PO175 on each axis and 14 arcsec about the place.
- The 150 sites share sky and controls, so their intervals are somewhat narrow. Two causes stand at the limit of 2 of 150.
- A cause that gives half of the height, with noise for the rest, is not planted.
- The triples reuse 1,151 maps, so their share has the precision of those maps and not of 44 million trials.
