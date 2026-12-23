# Prediction: half-pixel phases recover signal that whole-pixel tracks lose (written 2026-12-22T21:03:42Z, before any forced score of this script)

## Loss, term by term

The search filters each bin with the ePSF at the pixel center and moves the image by a whole number of pixels per bin. A
body at start offset a inside its pixel and displacement d_t is then read at a distance

    e_t = a + (d_t - round(d_t)),

two offsets, each uniform over one pixel along each axis, so e_t has a triangular distribution on (-1, 1). The kept part of the S/N is the response of the
center kernel to a source displaced by e_t, over the norm of the exactly placed kernel. The best start pixel and trial remove
neither term. With kernels at the four half-pixel phases, starts and displacements round to half a pixel and both terms halve.

The ePSF grid has 23 x 23 samples at half a pixel, so the three added kernels are samples of the same grid
(rows 0, 2, ..., 20 in place of 1, 3, ..., 21, and the same for columns).

Model (`half_pixel_forced.py model`, white noise, linear score, 15 tiles of CCD 3): whole pixels keep 0.823 of the attainable S/N, half
pixels 0.968; the gain is 1.146 at the median tile, 1.116 to 1.303 over the tiles.

The model leaves out: the Huber clip (it caps bright bins and lowers the ratio), the residual's own spatial
correlation, trailing inside a 3 hour bin (0.5 px at 40 au), and the larger number of starts tried.

## Run

Sector 19, camera 1, CCD 3, V4 background. Eight cores (0,3; 1,6; 2,5; 3,1; 4,7; 5,2; 6,4; 7,0), 16 tracks each, 128 in
all: injected at 0.91 e/s with zero body velocity, distances 33, 45, 60 and 80 au, start offsets from the plastic-number sequence (no seed).
Each track is scored at its exact displacement under both variants, as the largest score over starts within one pixel (9 starts
at whole pixels, 25 at half pixels), on the cube with and without the injections. The clean scores give each
variant its own center and robust scale, so the cost of the added starts enters the comparison.

## Predictions

1. The ratio of median significances, half over whole, lies in 1.05 to 1.20, and its expected value is 1.12. Against: below 1.03, which refutes the
   gain on this cube.
2. The median injected minus clean score rises by a factor of 1.08 to 1.25.
3. At least 80 percent of the tracks gain. Against: fewer than 65 percent.

This is a forced test at the known track. A gain here does not show a lower detection limit: the full search would
try four times the starts, and its reversed-pass maximum must be measured with the same phases.
