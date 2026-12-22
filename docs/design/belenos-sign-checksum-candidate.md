# Belenos candidate: read the sign parity of a block with two photons

Status: candidate, 2026-12-22. No case, builder or job exists, and none is approved. The local figures below are exploratory.

## Question

Every four-term sign block of the Cayley-Dickson tower has an even number of minus signs
([parity law](../evidence/cd-block-sign-parity/README.md)), so one wrong sign in a compiled block breaks a rule that holds at every
level. Can qpu:belenos read that parity directly from a block, without a prepared input, a phase reference or knowledge of
the block's class?

The job tests the chip and the readout. It adds nothing to the law, which is proved.

## Why two photons

A block B enters an 8-mode interferometer as V = B / a, with a the largest singular value, completed to a unitary by the Halmos
dilation. A photon that enters one basis mode leaves each block output with probability 1 / a^2 for every sign pattern, so one photon in
a basis mode carries no sign (ledger row A5-371 states the same for nullities). Two photons in columns c, d that leave at rows r, s have

    P(r, s) = (2 / a^4) (1 + v q),   q = B_rc B_rd B_sc B_sd,

with v the overlap of the photons. The four-sign product q does not change when a row or column changes sign. The sixteen signs multiply to
the product of four such q: rows (0, 1) and (2, 3) against columns (0, 1) and (2, 3). Two input settings read all four, since each setting shows
both row pairs. Reconstructing an interferometer from one- and two-photon data up to row and column phases is the method of
Laing and O'Brien ([arXiv:1208.2868](https://arxiv.org/abs/1208.2868)); the parity check is its application to a law of
the algebra.

## What the chip allows

At the overlap 0.896 of 2026-12-22 a pair with q = +1 reads 1.90 times the rate of distinguishable photons and a pair with
q = -1 reads 0.10 times. The rate falls with the fourth power of a:

| Block | Product | a | Rate of distinguishable photons as a share of two-click events | Clicks of 2,048 at q = +1 / q = -1 |
|---|---:|---:|---:|---:|
| Hadamard, spectrum {4, 4, 4, 4} | +1 | 2.000 | 0.238 | 925 / 49 |
| The same with any one sign flipped, {0.536, 4, 4, 7.464} | -1 | 2.732 | 0.044 | 171 / 9 |
| {1.172, 1.172, 6.828, 6.828} | +1 | 2.613 | 0.057 | 222 / 12 |
| Rank one, {0, 0, 0, 16} | +1 | 4.000 | 0.010 | 39 / 2 |

A random coherent mesh error of 0.03 per entry misreads the parity in under 1 % of simulated blocks of the first three rows, and an error of
0.06 in about 3 %. Rank-one blocks fail in 7 % and 46 %. The per-seed share spread of 0.0515 that the mode-swap runs measured corresponds to
an entry error near 0.04 to 0.05 (estimate from the slope of |U|^2 at 1/2). The job therefore uses the first three rows, and the method stays unproved
for the rank-deficient blocks that carry the kernels.

## Job shape

Four blocks (a Hadamard block, the same with one sign flipped, the third row's block, the same with one sign flipped), two input settings and two
compilation seeds: 16 iterations of 2,048 two-click samples. Two retained jobs of this shape took 12.6 and 14.6 s an iteration (6de00147, 04f3d55a), so
the job takes 202 to 234 s of the 600 free seconds a month.

- **Prediction.** All eight parity readings match: +1, -1, +1, -1 under both seeds.
- **Falsifier.** A block that reads the wrong parity under both seeds. One wrong reading of eight sizes the mesh error instead.
- **Blindness.** The analysis receives block labels only after it has written its eight readings.

## Before a case

1. Compute the readings under the fitted Belenos mesh errors, detector efficiencies, g2 and dark counts in place of the random error above.
   sim:belenos uses no QPU time but returns results at the ideal mesh and serves other meshes than the chip
   ([strategy](../notes/quandela/strategy.md)), so it checks the request and the server's compilation and says nothing about mesh error.
2. Search the retained two-photon runs (belenos_associator_visibility, belenos_suppression_law) for four-sign products that already answer the
   question on this chip.
3. Settle the HOM rule: strategy.md asks two-photon blocks to wait for a HOM above 90 %, and the chip reads 89.6 %. The contrast of 19 to 1 does not
   depend on that point, so a waiver needs one sentence in the case.
4. Write the case, review it and ask the owner.
