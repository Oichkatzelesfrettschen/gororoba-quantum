# Noise scale of a trial track against its length: prediction

The blind search divides the score of every trial track by one scale per position, the pooled spread of 24 trial tracks.
A slow track stays longer on each pixel, so correlated noise should give it a larger spread than a fast one.

## Exploratory step, done before this record

Cores 3,6 1,2 6,1 of sector 19, camera 1, CCD 3, V4 background computed on the CPU, all 15946 trials of the reversed cube:
the spread s of the normalized score over a core runs from 0.90 to 1.17 and has rank correlation -0.97 to -0.98 with the
track length L (pixels between the first and last bin). A cubic fit gives s = 1.149, 1.105, 1.062, 1.021 at L = 40, 60,
80, 100. Divided by that fit, the reversed maxima over 64 cores change from 6.047 6.502 6.615 7.167 for shells 1 to 4 to
6.150 6.182 6.087 6.317. The prediction written for that step was: largest over smallest falls from 1.185 to below 1.08
(held, 1.038); overall threshold falls by 5 to 12 percent (held, 11.9); median margin of injected bodies against the shell
thresholds changes by 1.00 to 1.03 (held, 1.009), below the 1.01 set as the line for a gain beyond the shells.

## Confirmation, not yet run

Cores 0,2 1,5 2,7 3,4 4,1 5,3 6,6 7,0, unused for the fit; background, scores and null from the pipeline's GPU path;
400 trials per core, evenly spaced over the bank.

1. Rank correlation of s with L below -0.90 on every core.
2. The mean curve of the eight cores, relative to its value at L = 100, agrees with the cubic above within 0.03 at
   L = 40, 60, 80.
3. With the cubic fitted on these eight cores alone, the shell thresholds have largest over smallest below 1.08.

Against the claim: a core with correlation above -0.7, a difference above 0.05 in 2, or a ratio above 1.12 in 3.
