# Prediction: plate-realism probes (items E2, E3 and E7)

Recorded 2026-12-11T20:28Z, before the first run of `scripts/cataldo_plate_realism.py`. The claims under test are rows E2,
E3 and E7 of the [investigation note](../../notes/topics/casimir-wormhole-engineering-materials.md) as they stand at
commit 5f73eec9a; this file adds the definitions, the inputs with their pages, and the numbers expected.

## Sources opened on the page

Each PDF is the exact arXiv version named, identified by sha256; reading copies stay outside this tree.

| Source | Version read | sha256 | Pages read |
|---|---|---|---|
| Lambrecht and Reynaud, *Casimir force between metallic mirrors*, Eur. Phys. J. D 8, 309 (2000) | [arXiv:quant-ph/9907105v2](https://arxiv.org/abs/quant-ph/9907105v2) | `395c3e2bb1ee093d84db8f5e1a4dc1cf2d596e9e3258f911eef4777f482ec74b` | 2 to 6 |
| Pirozhenko and Lambrecht, *Influence of slab thickness on the Casimir force*, Phys. Rev. A 77, 013811 (2008) | [arXiv:0801.3392v2](https://arxiv.org/abs/0801.3392v2) | `95cb8a38b326f32ca98ac942da3929be34abcc5fec8fa4c7cd05dae7fc71049e` | 3 |
| Drosdoff and Woods, *Casimir forces and graphene sheets*, Phys. Rev. B 82, 155459 (2010) | [arXiv:1007.1231v1](https://arxiv.org/abs/1007.1231v1) | `dc8ca88b32aefd575574be5dfa25e85eeface2b9a7b209c688821e79a8cf52bd` | 7, 11 and 12 |
| Castro Neto, Guinea, Peres, Novoselov and Geim, *The electronic properties of graphene*, Rev. Mod. Phys. 81, 109 (2009) | [arXiv:0709.1163v2](https://arxiv.org/abs/0709.1163v2) | `511bb6291782619c7eac6c8fc8461eb5aa5345727a1914656bb41bc0b5b604bb` | 2, 4, 12 and 26 |

## Definitions

Two identical plates face each other across a vacuum gap `a` at zero temperature. With `K = kappa a` and
`Omega = xi a / c` the imaginary wavevector and frequency in units of the gap, Lambrecht and Reynaud (p. 3,
eqs. 9 and 10) write the force and the energy per area over their ideal-mirror values as

    eta_F = (120 / pi^4) int_0^inf dK K^2 int_0^K dOmega sum_p r_p^2 / (e^(2K) - r_p^2)
    eta_E = -(180 / pi^4) int_0^inf dK K int_0^K dOmega sum_p log(1 - r_p^2 e^(-2K))

with `r_p` the reflection amplitude of one plate in polarization p. The two differ for a dispersive plate:
`eta_F = eta_E - (a / 3) d eta_E / d a` [I], since the ideal energy scales as `a^-3`. The record gives both. The
energy factor multiplies the energy per area of section 3.2 of the note and the force factor the normal stress of
section 3.1; for a plate whose response carries no length (a constant permittivity, a constant sheet conductance)
the two coincide.

- Half-space (E2): the vacuum-metal amplitudes of p. 3, eq. 11, with `K' = sqrt(K^2 + (eps - 1) Omega^2)`,
  `r_TE = (K - K') / (K + K')` and `r_TM = (eps K - K') / (eps K + K')`, `eps` taken at the imaginary frequency.
- Thin sheet (E3) [I]: a sheet of conductance `sigma` in vacuum has, with `S = sigma / (2 eps_0 c)`,
  `r_TM = S K / (Omega + S K)` and `r_TE = -S Omega / (K + S Omega)`, from the jump of the tangential magnetic
  field across the sheet. Drosdoff and Woods (pp. 7 and 12) are the control for this form.

## Inputs

| Input | Value | Page |
|---|---|---|
| Gold, plasma model `eps = 1 + omega_P^2 / xi^2` | `hbar omega_P = 9.0 eV` | Lambrecht and Reynaud p. 4 eq. 13, p. 5 |
| Gold, Drude model `eps = 1 + omega_P^2 / (xi (xi + gamma))` | `hbar gamma = 35 meV` | Lambrecht and Reynaud p. 6 |
| Intrinsic silicon `eps = eps_inf + (eps_0 - eps_inf) omega_0^2 / (xi^2 + omega_0^2)` | `eps_0 = 11.87`, `eps_inf = 1.035`, `omega_0 = 6.6e15 rad/s` | Pirozhenko and Lambrecht p. 3 eq. 6 |
| Graphene sheet conductance | `sigma_0 = e^2 / (4 hbar)`, so `S_0 = pi alpha / 2` | Drosdoff and Woods p. 12 |

The same page 5 of Lambrecht and Reynaud prints a plasma wavelength of 136 nm beside 9.0 eV, which is 9.12 eV; the
record takes the 9.0 eV as printed, a plasma wavelength of 137.8 nm. Gaps are 10, 30, 100 and 300 nm, with 0.5 and
3.0 um for gold as comparison rows.

Scope of the models: a local permittivity with no interband term for gold, so the gold rows are plasma-model and
Drude-model gold and no table of measured optical data enters; no spatial dispersion, which matters most at 10 nm;
zero temperature.

## E2: predicted

The note's claim: at zero temperature the reduction factor of gold and of silicon stays below 1 and deepens as the
gap falls from 300 to 10 nm. Counts against it: a computed factor above 1, or a factor that rises as the gap falls.

Expected numbers, estimated by hand from the short-gap and long-gap laws before any run:

| Plate | Gap | eta_F | eta_E |
|---|---|---|---|
| gold, plasma | 10 nm | 0.060 to 0.087 | 0.090 to 0.130 |
| gold, plasma | 30 nm | 0.17 to 0.26 | 0.24 to 0.39 |
| gold, plasma | 100 nm | 0.45 to 0.60 | 0.52 to 0.68 |
| gold, plasma | 300 nm | 0.68 to 0.82 | 0.74 to 0.86 |
| silicon | 10 nm | 0.05 to 0.15 | 0.08 to 0.22 |
| silicon | 300 nm | 0.18 to 0.29 | 0.20 to 0.29 |

- Every factor lies in (0, 1); each of the six sequences (three plates, two factors) rises with the gap; `eta_F`
  lies below `eta_E` in every row.
- Gold, Drude: below the plasma value at every gap and by less than 3 percent of it. The two prescriptions differ at
  zero temperature only by the relaxation term (Lambrecht and Reynaud p. 4 report under 2 percent in `eta_F` at
  `gamma / omega_P = 4e-3`); their known disagreement is thermal, and the pair is no bracket on real gold.
- Silicon stays below the constant-permittivity limit at `eps_0 = 11.87`, itself between 0.25 and 0.33.
- Comparison with measured-data gold (Lambrecht and Reynaud p. 6, table 20: `eta_F` 0.48, 0.81, 0.96 and `eta_E`
  0.55, 0.85, 0.97 at 0.1, 0.5 and 3.0 um, numerical error under 2 percent): the model rows lie at or above those
  values, within 0.01 at 3.0 um and within 0.12 at 0.1 um, since the plasma model leaves out the interband
  absorption that lowers the reflectivity.

Controls, each able to fail:

1. Perfect mirrors, `r_p^2 = 1`: both factors equal 1 within 1e-20.
2. Constant permittivity 6.3 and 7.1: the two-variable integral equals the one-variable polylogarithm form
   `(45 / pi^4) sum_p int_0^1 Li_4(r_p^2) ds` within 1e-12 and rounds to the retained 0.204 and 0.223.
3. Plasma model, short gap: `eta_F lambda_P / a` at `a / lambda_P = 1e-4` lies within 1 percent of
   `alpha = (30 / pi^2) int_0^inf dK K^2 e^(-3K/4) (sinh(K/2)^(-1/2) - cosh(K/2)^(-1/2))`, the non-retarded
   limit of p. 4, eq. 14, and that integral, evaluated here, rounds to the printed 1.193; `eta_E lambda_P / a`
   lies within 1 percent of `3 alpha / 2` (eq. 15).
4. Plasma model, long gap: `(1 - eta_F) a / lambda_P` at `a / lambda_P = 1e3` lies within 1 percent of
   `8 / (3 pi)` (p. 2, eq. 5).
5. The identity between the two factors holds within 1e-6 at 100 nm for each plate, with the derivative taken as a
   central difference at a relative step of 1e-3.
6. Mutants: the TE polarization dropped; the permittivity on the wrong term of `r_TM`; the permittivity taken at
   the real frequency; the force weight used for the energy. Each is refused by a named control.

## E3: predicted

The note's claim, recorded before any run: against the graphene-pair baseline, perforating or diluting a sheet
lowers its Casimir energy at least as fast as its mass, so the energy-to-mass ratio gains no factor above 1. Counts
against it: a geometry whose ratio gains above 1, which refutes the rate claim, or 10 or more, which refutes a gain
under one decade.

Declared geometry: circular holes of area fraction `phi` in the coated-disk arrangement (each hole of radius `b`
centered in a disk of the sheet of radius `b / sqrt(phi)`, the disks filling the plane), every radius far below the
gap. Its in-plane conductance is `g sigma` with `g = (1 - phi) / (1 + phi) = f / (2 - f)` exactly, `f = 1 - phi`
the fill fraction [I], verified in the script by the field of one coated disk. The gain is
`eta_E(g S) / (f eta_E(S))`, a ratio inside one sheet model, with rim and support mass set to zero, the most
favorable case. Fill fractions tested: 0.9, 0.7, 0.5, 0.3 and 0.1.

Validity of the homogenized sheet [I]: the charge that a perforation of period `p` piles up at its rims screens
on that scale once `sigma / (2 eps_0 xi p)` is large, and the frequencies that carry the gap energy have
`sigma / (2 eps_0 xi a)` of order 1, so the static conductance `g sigma` applies up to corrections of order
`p / a`. In the opposite limit `p >> a` the patches act alone, energy and mass both scale with `f`, and the gain
is 1 by construction: the control of the note.

An analysis made before the run changes the expectation, and both stand here.

- Graphene, `S_0 = pi alpha / 2 = 0.01146`: the energy is linear in the conductance at leading order,
  `eta = (45 / pi^4) S sum_n 1 / (n^4 (2n - 1)) + O(S^2 log S)` [I]. Expected: `eta_E = eta_F`, rounding to the
  0.00538 of Drosdoff and Woods (p. 12); gains of 0.91, 0.77, 0.67, 0.59 and 0.53 at the five fill fractions, each
  within 2 percent above `1 / (2 - f)`. The claim holds on this model.
- A lossless plasma sheet, `sigma = n e^2 / (m xi)`, enters through one number, `W = a n e^2 / (2 eps_0 m c^2)`.
  For `W << 1` the energy scales as `sqrt(W)` [I], so dilution gains `1 / sqrt(f (2 - f))`: 1.005, 1.05, 1.15,
  1.40 and 2.29. Expected at `W` = 1e-3, 1e-2, 1e-1, 1 and 10: every gain above 1, rising with `W`, and below
  `1 / f`, so below 10 at every tested fill fraction. The claim fails on this model at every tested fill fraction,
  by less than one decade.

The verdict on E3 therefore depends on the sheet: the record reports both families and claims nothing beyond the
tested fill fractions and `W` values. Counts against the analysis: a graphene gain above 1, a plasma-sheet gain
at or below 1, or a plasma-sheet gain of 10 or more.

Controls: the constant-conductance factor at `S_0` against the printed 0.00538; `eta` between 0.9999 and 1 at
`S = 1e6`; the coated-disk conductance by exact algebra; mutants with the two sheet amplitudes exchanged and with
`g = f` in place of the coated-disk value, the second of which must return a graphene gain above 0.99.

## E7: expected

| Quoted value | Page | Expected outcome |
|---|---|---|
| Graphene pair areal mass 1.526e-6 kg/m^2 | carbon-carbon distance 1.42 A, Castro Neto et al. pp. 2 and 4; two atoms per cell of area `(3 sqrt(3) / 2) a_cc^2` | derived value within 1 percent of the quoted one |
| Graphite interlayer spacing 0.335 nm | 3.4 A, Castro Neto et al. p. 12 | within 5 percent |
| Lattice-spacing comparison of the 0.58 light-year row | the same two lengths | 0.30 nm lies between them |
| Visser, Kar and Dadhich reading of section 2 | arXiv:gr-qc/0301003v2, held as a reading copy | to be read; cited or withdrawn |
| 1.3e11 Pa graphene strength | Lee, Wei, Kysar and Hone, Science 321, 385 (2008), no open copy found | cited to the published abstract, or withdrawn |

## Arithmetic

Fixed Gauss-Legendre rules on dyadic panels, evaluated in ball arithmetic (python-flint), so the digits written do
not depend on the processor. The balls bound rounding alone; the truncation of the rule is bounded by a second,
finer rule, and a printed digit that the two rules do not share is refused.
