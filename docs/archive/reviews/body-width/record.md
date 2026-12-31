# The blur width of real slow bodies

The T3 brief challenges seven claims before any pixel near the five bodies is opened: the sources of the numbers, the fairness of the planted stacks, the coverage of the interval, the break-even, the verdict rule, the guards and the predictions.

## First independent pass

Gemini Neon high reads a03fe730f and simulates from the retained sums. Verdict: fix first.

| Finding | Disposition and evidence |
|---|---|
| A peak on the border of the search, a width at the end of its range or a value that is not finite can return a verdict | Fixed in 8ae4547ea, with tests. These give "no reading". |
| One star of 0.71 px for every body, where the stars of the detector may differ | Confirmed and fixed in 8ae4547ea. 769 stars give cores of 0.59 to 0.80 px, and each body has the star of its surroundings. |
| The width of 1.25 px in sector 59 belongs to a refuted peak off the orbit, not to 2018 PO175 | Confirmed and fixed in 8ae4547ea. |
| The rehearsal can be written anew once a band is open; the judgment ignores the marks; the check passes without records; the archive is written in place | Fixed in 8ae4547ea. |
| Coverage falls for light off the expected and for one body alone | Fixed for the stack in 8ae4547ea by five lights and 36 places. Single bodies are descriptive. |
| One-sided or incomplete entries against B-2, B-3 and B-5 | Fixed in 8ae4547ea. |
| Motion within a bin shifts the zero by 0.01 to 0.03 px | Stated in 8ae4547ea; the limit follows in the next pass. |
| A bright residual that raises the mean of the controls lowers the width of a clean star | Boundary. The planted stacks share the fit and the kind of controls, and the verdict states the mean of the controls. |
| Sector 59 bodies without a source; 2004 UE10 in the box of 2007 XV50; "all 152 bins"; the weight of 2011 UD63 | Fixed in 8ae4547ea, in the record. |
| Boxes of neighboring places overlap | Stated in 8ae4547ea. |
| A weight by the controls of each body, or a fixed center, gains 3 to 16 percent | Boundary. The joint score reads at the peak, and the simpler stack stays. |

## Second independent pass

DeepSeek V4.1 Flash high and Mistral 5 Flash at max read 8ae4547ea. Both find the nine earlier rows resolved. Verdicts: fix first.

| Finding | Reader | Disposition and evidence |
|---|---|---|
| The limit ignores the motion part of the width | DeepSeek | Fixed in bacd27795. The limit is 0.075 px. The part that counts is that of the motion of 2018 PO175, 0.01 px, and not the 0.03 px of the fastest body. |
| The break-even holds the height fixed, and a wider source is lower | DeepSeek | Stated in bacd27795. The reader's model lowers the joint score alone, while the map rule loses sources too. |
| The bands of B-1 and B-2 do not follow from the printed table | both | Fixed in bacd27795. The rehearsal judges all 360 stacks, and the bands are read from it. |
| Star fits without bounds; nine give a share above 1 | DeepSeek | Boundary. Without them the median core near 2023 XA13 moves by 0.004 px. |
| Numbers without a retained source: the motion part, the first rehearsal, the range of the cores | DeepSeek | Fixed in bacd27795 by labels and places. |
| The check skips gate.json | DeepSeek | Fixed in bacd27795. |
| verdict.json is written in place | DeepSeek | Boundary. The judgment has no random part and repeats from the sums. |
| 2004 UE10 stays 82 px away, not 68 | Mistral | Fixed in bacd27795. |
| The weight that was left out is not named; the sentence on the zero misleads | Mistral | Fixed in bacd27795. |
| Plant more kinds of blur for a curve of power | Mistral | Boundary. Two points and the interval give the power near the limit. |

## The Advisor's ruling

The Advisor reads the findings and dispositions on bacd27795. The limit of 0.075 px, the break-even at fixed height and the boundaries stand. The counts of the second reader for a lower source are refuted as a comparison, since they lower the joint score alone. Four points come first, and the commit that adds this section holds them.

| Point | Disposition |
|---|---|
| The judgment and the read with bodies had never run | Fixed. Tests run read, judge and a second judge on planted stars in place of the bodies. |
| A failed reading had no rule, and would have forced a change on an open band | Fixed, with tests. Places, boxes and stars are settled before the mark. |
| The exploratory star run loaded the boxes of the bodies | Stated in the record. |
| Rows and commits missing from this page | Added. |

## The hosted round

| Finding | Disposition |
|---|---|
| The star fits of three strips run in one process | Fixed in 6e7f84a25. Each strip has its own worker, and stars.tsv comes out byte for byte the same. |
