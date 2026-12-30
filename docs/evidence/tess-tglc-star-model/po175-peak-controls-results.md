# What makes the TESS sector 59 peak

The peak (z 4.48) stands 87 arcsec from the orbit of 2018 PO175 and passes the map rule. Three records test it, each committed before its data were read:
[planted causes](PREDICTIONS-po175-peak-controls.md), [velocity, time and shape](PREDICTIONS-po175-peak-shape.md) and [ZTF images of the same dates](PREDICTIONS-po175-ztf-sector59.md).

**Answer.** No body of the brightness of the peak stands there. ZTF images of the same weeks recover 60 of 60 planted bodies at r 21.7, at any distance a bound body can have there, and read noise at the place. A star residual and structure from outside the map are rejected. A chance maximum
is the one ordinary account left, though a rare one: about one map in 300 reads as high, and the 5 percent rule of the record rejects it.

| Cause | Verdict | Evidence |
|---|---|---|
| a body as bright as the peak | rejected | ZTF: S 5.05 where the largest of 78 empty cells reads 6.75; a body of r 21.3 reads 13.8 |
| star residual | rejected by the rule | on 0 of 150 sites does a star, jitter or few-stars plant look like the peak; on 108, 110 and 150 of them because no flux gives the height |
| structure from outside the map | rejected | 0 of 150 |
| other static structure | undecided by the rule | structure bright at both passes 1 of 150, a bar along y 2 of 150, a bar along x 26 of 150 |
| chance maximum | rejected by the 5 percent rule, and still what remains | 2 of 602 source-free maps reach 4.48; over three sectors 1.0 percent, upper end 3.6 percent |

## ZTF images of the same dates

A body behind the peak moves with 2018 PO175 and stands at a fixed offset from it, 11.5 arcsec east and 86.3 north. The difference images of 17 nights (39 images, BTJD 2900.8 to 2936.8) stack along that path with no orbit to fit.

| Cell | Largest S |
|---|---:|
| the place of the peak | 5.05, below 76 of the 78 offset cells; 94 percent of its places and nights are covered, as in the offset cells |
| offset cells | median 5.57, largest 6.75 |
| 2018 PO175 itself, in the same images | 9.67 |
| 60 planted bodies of r 21.3 | median 13.8, 60 above the largest offset cell |
| r 21.7 | median 9.6, 60 above |
| r 22.1 | median 7.1, 36 above |

- **Distance.** TESS moves up to 0.0025 au from Palomar, so a body nearer or farther than 2018 PO175 (39.1 au) leaves the fixed offset by up to 3 arcsec. A bound body with the motion of the peak stands between 35.7 and 55.3 au. The stack at one distance recovers 30 of 30 bodies of r 21.7 at the near end and 12 of 30 at the far end, so Z-4 fails. Searched over five
  distances it recovers 30 of 30 at both ends. The largest offset cell stays at 6.75 and the place of the peak reads 5.43, below 71 of 78 cells (Z-5 and Z-6 hold; `every-distance.json`). Bodies halfway between the trial distances are recovered too, 60 of 60 (Z-8, `between.json`). The parallax used agrees within 0.08 arcsec with the places of 2018 PO175 that Horizons gives from TESS and from Palomar, which differ by up to 10.5 arcsec (Z-7). This search came after the target had been read once.
- **How bright a body would be.** On a site with a score of zero a source needs 0.72 e/s to reach the height, TESS magnitude 20.80. Stars on this CCD hold 74 percent of their light in the core that the plants imitate, which makes a real source up to 0.32 mag brighter. Distant bodies are
  0.35 to 0.75 mag fainter in r, the reddest included. Together r lies between 20.8 and 21.55 (`verdict.json`); the faint end leaves out the light outside the core, so it is a safe bound. The prediction gave the narrower 21.1 to 21.3.
- **A fainter body stays possible.** At two standard errors less flux r is 21.5 to 22.2, and at 22.1 the stack finds 60 percent of the planted bodies. The TESS peak would then owe half of its height to noise.
- The planted bodies have g - r = 0.65. 2018 PO175 has 1.14 with an error of 0.28, for which the stack is about 0.12 mag shallower.
- Z-1, Z-2 and Z-3 hold.
- One image failed to arrive (HTTP 503) and a first null ran on 38 images. It was fetched, and the null, the control and the planted bodies were run again on all 39 before the target cell was opened.

## Planted causes at the height of the peak

175 of 520 sites read no flag before a plant. The first 150 carry each cause at the flux that brings the read point to z 4.48.

| Cause | Sites that reach the height | Of these like the peak | Wilson interval over 150 | Verdict |
|---|---:|---:|---|---|
| star | 42 | 0 | 0 to 0.025 | rejected |
| jitter | 40 | 0 | 0 to 0.025 | rejected |
| few stars | 0 | | 0 to 0.025 | rejected: no flux reaches the height |
| outside | 150 | 0 | 0 to 0.025 | rejected |
| static | 150 | 1 | 0.001 to 0.037 | rejected |
| bar along y | 150 | 2 | 0.004 to 0.047 | rejected, at the limit |
| bar along x | 31 | 26 | 0.121 to 0.242 | undecided |

- **A star plant rarely makes a peak at all.** On 108 of 150 sites no flux does, since the background filter takes a bright plant out. The rejection of star and jitter rests on that as well as on the reading: among the sites that reach the height alone, 0 of 42 and 0 of 40 leave an upper end of 0.08 and 0.09, which would not reject them.
- **The site rule prefers places with a negative score.** Three flags need a positive score, so 135 of 261 sites below zero read quiet and 40 of 259 above. On the 44 planted sites above zero star and jitter reach the height on 22 and 20, again none like the peak.
- **Few stars cannot reach it by construction.** The filter clips each bin at 1.345 of its noise, so 21 bright bins of 171 give a raw score of at most 2.56, about z 3.4.
- **The bar along x needs an unlikely source.** The 26 sites like the peak take 208 to 348 e/s for each of its sources, about 300 times the flux of a moving source with the same peak. The rule sets no limit on flux, so the verdict stays undecided.
- **A fault in the first run.** Its flux search gave up 26 sites whose z had passed the height at the last doubling, and rejected static structure for that reason. The addendum of the prediction records it. The search now closes every crossing, and the verdict changed as predicted (K-11).
- **A crossing between two samples.** The second search could step over a narrow maximum of z. The third reads four fluxes per doubling and halves the intervals that could hide one, down to 2 percent in flux. It finds one jitter site more (40 for 39), again unlike the peak, and leaves star, few stars and the bar along x at 42, 0 and 31 (K-14, K-15).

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
| K-14 | star and jitter reach the height on at most 60 sites each, few stars on none | 42, 40 and 0 | holds |
| K-15 | every verdict stays | all stay | holds |

K-10 bounds the bodies from above, by known bodies at perihelion brightness and five times the mean density. Chance led by six to one before the ZTF images were read.

## What velocity, time and shape add

A map keeps one number. In Gaussian noise that number holds everything a steady source of known motion can show, so the fading with velocity, the share of each time bin and the blur could not tell a source from a chance maximum of the same height. The test pairs 52 chance maxima one to one with planted sources of like height, planted with the blur of
the filter (0.80 px) and with one close to the core of real stars (0.69 px; the recorded fit of 54 stars gives 0.71).

| Reading | Median, chance | Median, planted at 0.69 px | Area at 0.69 px | Area at 0.80 px | The peak |
|---|---:|---:|---:|---:|---:|
| drift where the score is highest, px | 0.5 | 0.0 | 0.42 | 0.48 | 1.0 |
| z gained by it | 0.01 | 0.00 | 0.45 | 0.48 | 0.13 |
| height lost at 2 px of drift | 0.58 | 0.62 | 0.62 | 0.51 | 0.42 |
| scatter of the time bins | 0.89 | 0.93 | 0.60 | 0.57 | 0.91 |
| scatter of six segments | 0.60 | 0.66 | 0.53 | 0.55 | 0.69 |
| misfit of a Gaussian blur | 0.19 | 0.23 | 0.64 | 0.60 | 0.13 |
| width of the blur, px | 1.00 | 0.80 | **0.19** | **0.29** | 1.25 |

An area of 0.39 to 0.61 is no difference; the registered limits were 0.35 and 0.65, and the width leaves both. The pairs differ in height by 0.13 on average at 0.69 px (median 0.01, largest 0.59). On the pairs within 0.1 (37 at 0.69 px, 44 at 0.80 px) the width gives 0.21 and 0.28 and the drift at 0.69 px falls to 0.34 (exploratory).

- **The width of the blur carries evidence that the height does not.** Chance maxima are broader than sources at either blur, so the noise of these maps is not that of independent pixels. With the blur of stars the fading and the misfit, which measure the same thing, leave the band by a little as well.
- **The time bins add nothing to the height, and velocity little.** This is what the argument predicts.
- **The peak is broader than a point source of this blur that moves with 2018 PO175.** Its own best drift is 1 px, and a drifting source is not planted. It is as wide as or wider than all 57 planted sources of its height (z 4.2 to 4.8) at 0.69 px and all 54 at 0.80 px (H-6). Among chance maxima it stands at the 88th percentile. This agrees with ZTF and does not rest on it.
- **A first run overstated this.** It divided the scatter of the bins by the square of the controls' spread. A cut on z selects maps with a small spread, so the scatter seemed to separate the two (0.26). A review found it. The repaired readings use the same maps, so they are a repair and no fresh test.

| ID | Predicted | Verdict |
|---|---|---|
| H-1 | all seven areas between 0.35 and 0.65 | fails, on the width |
| H-2 | the peak inside the central 95 percent of both samples on six or seven readings | fails |
| H-3 | the height is the one rare quantity | fails: the blur fits a Gaussian better than any of the 52 chance maxima |
| H-4 | both scatters inside the band | holds |
| H-5 | the width outside it, and star-like plants no wider | holds |
| H-6 | the peak at least as wide as 95 percent of plants of its height | holds |

## The three sectors together

At its own place 2018 PO175 reads z 2.66, 2.79 and 2.00 in sectors 59, 73 and 86. The sum over the square root of three is 4.29. Of 43,962,340 triples of source-free maps 1,329 reach it, a share of 3.0e-5 (J-1 and J-2 hold). The single sectors reach their values on
5 of 430, 0 of 194 and 14 of 527 maps. The combined score uses the place the orbit gives and no map rule, so the displaced peak of sector 59 does not enter.

## What these runs did not ask

- Whether the width of the blur, added to the height in one score fixed in advance, lowers the false-pass rate of the map rule. The areas say it can. It needs new source-free maps.
- What makes the largest null maximum, z 5.57 at the center (624, 24) of 59-1-4. "Source-free" is an assumption there.

## Limits

- The ZTF search covers motions within 2.9 arcsec per day of that of 2018 PO175 on each axis and 14 arcsec about the place. Distances outside 35.7 to 55.3 au are not searched: a bound body there moves otherwise near opposition.
- The 150 sites share sky and controls, so their intervals are somewhat narrow. Two causes stand at the limit of 2 of 150. The 602 maps of the chance count share sky as well.
- A cause that gives half of the height, with noise for the rest, is not planted.
- The triples reuse 1,151 maps, so their share has the precision of those maps and not of 44 million trials.
