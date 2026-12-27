# Search calibration and the adjacent sector

The historical grid rotates flux and distance together inside each core. Their index difference is constant
there. The replacement crosses the two rotations independently. Require every site to see all 16 cells in
separate copies at each motion and phase. Test against an equal rotation that visits only four.

The error budget is 0.05 per detector. Rank a peak against the maximum of each complete control search,
including every core, shell, trajectory, filter and selection step. Count ties against the peak and add one
to numerator and denominator. Reject an incomplete family or fewer than 19 controls. Aim for 199.
Exchangeability under the complete null remains a physical assumption. A single reversed pass cannot
qualify it. Use the old Gumbel fits only to explore sensitivity to a stricter threshold. Expect fewer listed
recoveries at each size than at the old median maximum. Check against the retained three detectors.

For the narrow cross-sector recovery test, the two-pixel limit applies at each covered epoch. A two-cell
cut on lattice axes loses valid tracks. Compare a reduced-epoch scan followed by all epochs with exhaustive
enumeration including one best match beyond two cells. The earlier exploratory replay at 0.91 electrons
per second predicts two of 16 at p at most 0.01. At 0.45 and 0.68 expect fewer than twelve at each flux.
Any loss of a previously eligible member or lower maximum on identical inputs refutes the repair.

For the camera 3 peak, freeze the first adjacent-sector read before looking at its flux. Project the
sector 19 tangent motion with heliocentric TESS vectors. Keep the 86 stress trajectories within two
nominal pixels at all 194 bins. These vary distance, transverse motion and radial speed. Use sector 18,
which gives the smaller projected envelope. Reserve sector 20. Use the quality-zero images in three-hour
bins, subtract a temporal median 1.5 to 3 days away with four samples per side, then subtract a square
median of width 5, 7, 9 or 15 without column subtraction. Use a Gaussian of sigma 0.8 pixel and the
Huber score. Maximize jointly over the four widths and 86 paths. Compare with the same maximum translated
by integer multiples of four pixels, at least eight pixels away, keeping full kernel support on each
track. Count ties against the peak. Treat this rank as descriptive because translated tracks overlap.
Require at least 19 translations and positive scores in both spacecraft orbits on the winning track.
Test the scorer first with separate artificial sources of 1 and 5 electrons per second on displaced
nominal tracks. Require the brighter plants to beat the unplanted controls on their own tracks.
Expect the target to fall below the upper 5 percent of control maxima. An exceedance with both orbits
positive motivates independent follow-up. A miss constrains only the tested flux, coverage and motion.
Neither outcome establishes identity. A detector-wide claim still requires full-search calibration.

Run the bounded tests with pytest on the TESS cross-sector and selection modules. Keep the first read
and any revised analysis separate.

## Coverage amendment before scoring

The sector 18 cutout starts at raw column -35. The first 36 columns lack flux in all 1,103 quality-zero
frames. With science columns starting at 45, only indices 80 through 95 are science pixels. The predicted
centers span indices 18.82 to 82.56. The five-pixel kernel radius rules out full support. The finite-pixel
guard halted before scoring. Use the reserved sector 20 under the same rule. Its 96 by 96 cutout starts at
raw (1719, 1833) with finite pixels throughout the 1,183 quality-zero frames. Test the path margins first.
