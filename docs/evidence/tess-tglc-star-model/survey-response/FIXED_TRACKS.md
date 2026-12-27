# Fixed-center sensitivity of the extra far windows

The wide-lattice support check preceded this design. No expanded target
score enters the choice. Restrict the experiment to the retained maps,
zero added north rate and zero initial position error. These restrictions
sacrifice discovery completeness in exchange for matched support.

Use both reference paths and all 13 low-distance examples on far7.
Read additional east rates from 1.95 through 4.00 arcsec/day at 0.05
spacing, both signs. Include 0 and ±1.90 as anchors. Use centered
nearest pixels on the 9 by 9 grid at 32 arcsec separation. Reject a
trajectory for every offset if any offset exits its map. Require at
least 35 positive-weight nights at every offset and within both night
selections. Pair full stacks with the 166-frame night removed. A rate
perturbation is a kinematic test and may leave the bound orbit family.

For each of the 80 noncentral cells take the maximum across all windows,
both senses and both night selections. Freeze the largest of these and
the reversed center before opening the forward center. Predict the
forward center stays below this maximum. An exceedance refutes that
prediction. Empirical ranks cannot resolve 0.001.

For the first 64 noncentral cells in row-major order and each forward
window, cycle through surviving trajectories in distance then signed
rate order. Add flux times weight to the exact numerator at r = 21.4,
21.8 and 22.2. Compare with the same bar. This ideal linear response
tests weight support at perfect alignment. It omits subtraction, clipping,
centroid loss, template mismatch and the search for an unknown position.
It cannot certify an exclusion. Keep the original pixel-injection
prediction open. Freeze these results before reading any new home score.
