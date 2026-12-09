# Prediction addendum: critical exponent against chain length

This file records a second prediction, written after an exploratory run of
`scripts/qet_chain_reference.py` and before any execution of that script at a chain length above 96.
`prediction.md` stays as committed; this file adds a test on fresh evidence.

## Exploratory observations that prompted it

Run on the workstation before this file existed, at N = 12, 14, 64 and 96 (exploratory, same script
revision family; the numbers below are not part of the first prediction):

- The free-fermion and dense values of E_A, of the energy after the protocol, of E_B, of C_b and of A_ab
  agreed to 8e-14 for every ordered pair at N = 12 and 14, in all three phases.
- E_B computed as the difference E_A - (energy after the protocol) carries an absolute floor of about
  1e-14, so the gapped-phase fits of that run, which used the difference at distances where E_B is
  below 1e-13, fit rounding noise and are discarded. The final record fits the algebraically identical
  `E_B = A^2 / (sqrt(C_b^2 + A_ab^2) + C_b)`, which keeps its relative precision. The windows, the
  noise-floor cut and the bands of `prediction.md` stay as committed.
- A_ab alternates in sign with d at the critical point and in both gapped phases (the coupling +2k X X
  is antiferromagnetic in the Z basis), and the ratio of successive A_ab magnitudes tends to 1/2 in
  the paramagnet and 1/4 in the ordered phase. These ratios were seen before the gapped-phase fits
  were rerun, so those two tests are confirmatory, not blind.
- The ordered phase has <X_a X_b> = (-1)^d m^2 with m^2 = 0.93060 to six digits; the prediction's
  unsigned statement fails literally on the sign and holds on the magnitude.
- At the critical point the window [4, 14] gave beta = 4.046 at N = 64 and 4.179 at N = 96 for E_B, and
  2.023 at N = 64 for |<Y Y>|: inside the committed bands, near their lower edges, and increasing with N.

## Predicted on fresh evidence

New runs at N = 128, 192 and 256, critical point g = 1 (k = 0.5, h = 1), the pair family
`a = N/2 - 1 - (d - 1)//2`, `b = a + d` for d = 1 to 28, E_B in the stable form, ordinary least
squares on ln E_B against ln d:

1. The window d = 4 to 14 gives an E_B exponent that rises with N at every step in the sequence
   N = 64, 96, 128, 192, 256, and reaches 4.25 to 4.60 at N = 256. (Basis: the exponent of the
   infinite chain is 9/2 by the time-derivative argument of `prediction.md`; the drift from 4.046
   to 4.179 between N = 64 and 96 extrapolates to 4.29 as 1/N^2 and 4.45 as 1/N.)
2. The window d = 10 to 28 at N = 256 gives an E_B exponent of 4.35 to 4.65, since the lattice
   corrections at short distance weigh less there and the boundaries lie 100 sites away.
3. The |<Y_a Y_b>| exponent of the window d = 4 to 14 at N = 256 lies in 2.10 to 2.35.

Each count against this addendum: a non-monotone sequence in 1; an N = 256 exponent below 4.25 in 1,
which would indicate an infinite-chain exponent near 4 instead of 9/2; a value outside the band in 2 or 3.
The identity A_ab = h <Y_a Y_b> at these sizes holds to 1e-11 (the retained maximum of N = 64 is 2e-15).
