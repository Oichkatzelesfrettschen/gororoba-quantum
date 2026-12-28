# Results: the CCD 4 body night by night

Record: [six single nights](PREDICTIONS-blind-s19-ccd4-nights.md), committed before any place was read; null cells and planted bodies were committed with the body withheld, which was then opened once. Code: [blind_s19_ccd4_nights.py](blind_s19_ccd4_nights.py).

The body is steady and moves as the orbit says. No single night carries it: the evidence is the sum. One of five registered tests fails.

## Registered readings

| Night | S | Largest null cell | Offset from the orbit (arcsec) | Chi-square (2) |
|---|---|---|---|---|
| ZTF, BTJD 2801.99 | 5.58 | 3.69 | -0.12, -0.22 | 0.60 |
| ZTF, BTJD 2906.84 | 4.75 | 3.33 | 0.25, -0.43 | 1.39 |
| ZTF, BTJD 3061.66 | 4.43 | 3.01 | 0.07, 0.66 | 2.64 |
| ZTF, BTJD 3168.99 | 3.87 | 4.04 | -0.13, -0.39 | 0.45 |
| Pan-STARRS1, MJD 56624 | 4.52 | 6.47 | 0.29, 0.05 | 0.13 |
| Pan-STARRS1, MJD 56994 | 5.05 | 7.43 | 0.02, -0.10 | 0.04 |

| Item | Measured | Verdict |
|---|---|---|
| N-1 (the nights) | 3 of 6 exceed their null cells; 5 were predicted | fails |
| N-2 (chance) | 0.05 nights at 5 a null cell, at most 1 | holds |
| N-3 (place) | sum 5.2 on 12 | holds; the errors of the Pan-STARRS1 nights rest on one planted body each, and a reader's errors from all bodies found within 2 arcsec give 5.6 |
| N-4 (motion) | 4.75 along the motion against 3.33 held still; 4.52 against 1.99 | holds as worded, and is weak: see below |
| N-5 (nights of 2018 to 2021) | 1 night at 5, median S 1.44 | holds, at its lower edge |

The first look had taken the spread of S as 1, where the null cells give 1.15 to 1.74, and had picked the largest values. Its six nights at 5 are 2 of 571 ZTF nights once the spread is applied.

## After the opening (exploratory)

- **All nights.** On the orbit 571 nights sum to S = 39.3, with 512 of them positive. The same orbit moved to 80 other places gives a mean of 0.15, a spread of 0.94 and at most 2.23 ([unselected.txt](blind-s19-ccd4/nights/unselected.txt)). By rank alone that is 1 in 81; the distance from the null values says more and carries no fitted probability.
- **Motion, no night chosen.** 136 nights hold images over an hour apart between which the body moves more than 3 arcsec. Along the motion they sum to S = 21.94. Held at the body's place in the first image of each night they give 9.23, in a middle one 11.80, in the last 11.12; the null cells reach 2.72 at most. A source fixed on the sky for a night would read highest held still. Of these, 127 nights cover the body's place itself in two images or more that meet the same limits; they give 21.88 along the motion against 9.20, 12.17 and 11.43 ([each night](blind-s19-ccd4/nights/long-nights.tsv)).
- **Motion on one night.** The night of BTJD 2906.84 was chosen for its S along the motion. A reader's simulation of noise chosen in that way shows a gap as large in 54 percent of cases, so that night adds nothing. The Pan-STARRS1 night of MJD 56624 was chosen in the same way, and 1 of the 3 null cells as loud as the body passes the test there; it is withdrawn too. The 136 nights replace both.
- **Steady.** The nights fit one flux with chi-square 563.5 on 570 degrees of freedom. A steady source of that flux reaches 5 on 1.7 nights and has a median S of 1.44; 2 and 1.44 are read. With the spread taken from each whole map and no floor at 1 ([robust-spread.txt](blind-s19-ccd4/nights/robust-spread.txt)) S is 39.1 and chi-square 579.5.
- **The errors are not fully right.** Nights of three or more images scatter by 1.22 times the variance their errors give, those of one or two by 0.94. That excess is taken up in [the results of 2005](blind-s19-ccd4-sdss-results.md). The eight seasons differ in flux with p = 0.04.
- **Variability.** If the errors are right, the scatter of the body's flux from night to night is under 20 percent at 95 percent confidence. If they are a tenth too large, which the middle of the distribution suggests, 22 percent fits best and the limit is 29 percent.
- **Color.** Each filter summed over its own nights gives S 18.2 in g and 34.9 in r, and g - r = 0.67 +- 0.07 ([bands-and-variability.txt](blind-s19-ccd4/nights/bands-and-variability.txt)).
- **Rare noise.** A null cell's middle reaches 5 in 1.6 of 10,000 readings, some 560 times the rate of a Gaussian of unit width and, by a reader's count, 6 to 50 times that of one as wide as the nulls, and a search within 3 arcsec multiplies the chance by some 20 in ZTF and 80 in Pan-STARRS1 (a reader's simulation). A single peak at 5 is therefore no detection, on this body or in a search.

## What follows

A place measured on one ZTF night cannot stand alone. The places that can are sums over many nights, and the better unit is [one orbit fitted to all images at once](blind-s19-ccd4-sdss-results.md). The orbit was fitted to season stacks of these same images; the six numbers fitted cannot raise S squared, 1,545, by more than a few units.

Nothing has been sent to the Minor Planet Center.
