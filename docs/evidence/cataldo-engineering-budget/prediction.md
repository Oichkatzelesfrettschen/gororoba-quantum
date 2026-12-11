# Engineering budget record: prediction

Written 2026-12-11T04:33:14Z, before `scripts/cataldo_engineering_budget.py` exists or runs. That script succeeds
`engineering_budget.py` of this directory. It holds each closed form as an exact SymPy expression over pi, c, G, hbar,
a throat radius and a plate gap, settles the identities on those expressions, evaluates them as python-flint balls at
256 bits, and writes each value as a decimal string of six significant digits (four for the growth times) once both
ends of its ball round to the same string. The merged record is `budget.json` at commit cb88a58ab, sha256
bafdd415d48701a8f720bba30f3542e164554d0b988d71508b0724e5bfcfbd59; its 164 numeric leaves are floats rounded by
`float(f"{x:.6g}")`.

An exploratory probe ran at 2026-12-11T04:29Z, before this record. It showed the one-side integral
J(omega) = -(1 + omega)/omega computed from the retained stress components of `scripts/cataldo_wormhole_bounds.py`, its
value -(1 + omega) when cut at X = 1/(1 - omega), ball enclosures of the F(3) and A(3) integrals that contain
pi/sqrt(3) and 4 pi/(9 sqrt(3)), and the two retained floats within one unit in the last place of those closed forms.
P2 and P3 therefore regress an observed result. P1, P4 and P5 are blind.

## P1. Values against the merged record

- Inputs: the merged `budget.json`; c and h by SI definition, G = 6.67430e-11 m^3 kg^-1 s^-2, the IAU 2015 nominal
  G M_sun = 1.3271244e20 m^3 s^-2, the Julian year of 31557600 s, and the retained and unverified inputs the merged
  record lists.
- Prediction: every numeric leaf of the merged record equals `float()` of the new string at the same key path, so zero
  of the 164 leaves move.
- Known sources of movement: the merged script's hbar literal 1.054571817e-34 lies 6.1e-10 (relative) below
  h/(2 pi), and each float operation of the merged script carries about 1e-16. A leaf whose exact value lies within
  that distance of a rounding boundary moves by one unit in its last digit.
- Against: any moved leaf. The README lists each one with its cause.

## P2. Trade product (regression)

- Inputs: the exact stress components at general omega, the throat tension tau = -p_r(r0), and the two-sided
  coordinate-volume integral I of rho + p_r.
- Prediction: pi tau I^2/(c^4/G)^3 = ((1 + omega)/omega)^2/8 as a rational function of omega, with the values 1/72,
  9/8, 1/2 and 2/9 at omega = -3/2, 1/2, 1 and 3; the cut at r_max = 2 r0 for omega = 1/2 gives 9/32.
- Against: another rational at any of those five points.

## P3. Retained ties (regression)

- Prediction: the two-sided coefficient G I/(c^4 r0) equals twice the one-side row of
  `docs/evidence/cataldo-wormhole/ledger.json` at the four values of omega (-1/3, -3, -2 and -4/3); F(3) and A(3) lie
  within two units in the last place of the floats `proper_over_coord_exact_factor` and
  `visser_1d_anec_coeff_over_c4_div_2piGr0` of `docs/evidence/cataldo-wormhole/bounds.json`; the isotropic growth
  multiplier 1.0731 equals 1/Re(s) of every isotropic root of `docs/evidence/cataldo-stability-shooting/shooting.json`
  at five significant digits.
- Against: one failed comparison.

## P4. Mutants

- Prediction: `--self-test` rejects three mutants, each by the requirement that names its defect: a one-side integral
  in place of the two-sided one (the product at omega = 3 reads 1/(18 pi)), a radial stress of flipped sign (tension
  over density magnitude reads -3), and one sheet's mass set against the pair allowance (the ratio halves).
- Against: an accepted mutant, or a rejection raised by a requirement other than the named one.

## P5. Machine independence

- Prediction: `--check` on the x86-64 workstation reproduces the committed bytes, and the literal strings of
  `tests/scripts/test_cataldo_engineering_budget.py` hold in the hosted x86-64 and arm64 lanes.
- Against: one differing string on any of those machines.
