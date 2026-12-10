# Prediction: throat hypotheses (a) to (d) and the MMP dark sector

Written at 2026-12-10T01:50:36Z, before `scripts/cataldo_throat_hypotheses.py` exists or runs. The four hypotheses are the open items
(a) to (d) of the section "Exotic sources, species caps and small throats" of
[the reconciliation note](../../notes/topics/casimir-wormhole-zpe-reconciliation.md); each gets its inputs, its predicted
outcome and what counts against it. Units: r0 = 1, s = k r0.

## (a) Scalar s-wave through the omega = 3 throat

Metric (Cataldo eqs. 40 and 41, as in `scripts/cataldo_wormhole_bounds.py`): b(r) = r0 - r0 (r - r0)/(3 r),
e^{2 phi} = (3 r/(3 r + r0))^2. Then dr*/dr = sqrt((3 r + r0)/(3 (r - r0))), and the coordinate y with
r = 1 + y^2 is regular across the throat: dr*/dy = 2 sqrt((4 + 3 y^2)/3). The minimally coupled s-wave potential is
V = (1/r) d^2 r/dr*^2 = 6/(r (3 r + 1)^2), with a tail 2/(3 r*^3).

- Method: integrate u'' = (V - s^2) u in y with r* as a state, from an outgoing wave at r* = +L to r* = -L, and
  decompose into plane waves; L = 1e3/s.
- Inputs: s in {1e-3, 1e-4, 1e-5, 1e-6}; J = integral of dr*/r^2 by quadrature.
- Prediction: J = 2 + 4 pi/(3 sqrt 3) = 4.418399 to 1e-9, and T/s^2 tends to 4/J^2 = 0.204895 (limit within 1e-4,
  read from the s sequence).
- The recorded falsifier reads T/s^2 at s = 1e-3 against 0.205 +- 1e-3. The r*^-3 tail gives zero-energy solutions
  with a logarithm, so a relative correction of order s ln(1/s), about 7e-3 at s = 1e-3, is expected: the value at
  s = 1e-3 is predicted inside [0.200, 0.210] and may leave the +-1e-3 window for that reason alone.
- Counts against: a limit outside 0.204895 +- 1e-4, or a sequence that does not converge.

## (b) General-l law for V = l(l+1)/(1 + x^2)

Zero-energy matching gives T_l = [1 + (C_l/s^(2l+1))^2]^-1 with
C_l = A_l (2l-1)!! (2l+1)!!/2, where A_l is the growth coefficient on the right of the zero-energy solution that
decays as |x|^-l on the left. With u = (1 + x^2) F'(i x) for a Legendre function F, the decaying solution comes from
Q_l continued along the imaginary axis, whose logarithm gains 2 pi i: A_l = pi l (2l-1)!! (2l+1)!!/((l+1) (l!)^2). So
C_l = pi l [(2l-1)!! (2l+1)!!]^2/(2 (l+1) (l!)^2): C_1 = 9 pi/4 (the recorded value), C_2 = 675 pi/4,
C_3 = 826875 pi/32.

- Prediction: T_l (1 + C_l^2 s^-(4l+2)) within 1e-3 of 1 at s = 1e-3 and within 1e-2 at s = 1e-2, for l = 1, 2, 3.
- Counts against: any of the six values outside its window.

## (c) Correction to the omega = 1 scalar law

delta(s) = T(s)/(4 s^2/(4 s^2 + pi^2)) - 1, on s = 1e-4 * 2^k, k = 0..6, with D(s) = delta/s^2.

- Hypothesis (c) predicts D(s) = c ln(1/s) + d with c nonzero: the differences D(s/2) - D(s) are equal (to 5
  percent) and nonzero. The session's own expectation agrees with the hypothesis.
- Counts against: differences consistent with zero (D constant: a pure s^2 correction), or differences that double
  with each halving (a correction linear in s).

## (d) Supernova cooling and light species

Species that couple only through gravity are made in pairs through a virtual graviton. In the core of SN 1987A
(T = 30 MeV, rho = 3e14 g/cm^3, and the bound eps < 1e19 erg/g/s; Raffelt, arXiv:hep-ph/0611350, eq. 21) the emission
per species is bounded by n_N^2 sigma v E/rho with sigma = K G^2 m_N^2 (the graviton couples to nucleon rest energy),
n_N = rho/m_N, v = c/3, E = T and a generous K = 10; a thermal estimate N T^9/(M_P^4 rho) gives a lower value.

- Prediction: the emissivity of 3.70e39 species is at most about 1e5 erg/g/s, at least 13 orders below the bound,
  so the falsifier recorded for (d) fires and the hypothesis is refuted for gravitationally coupled species.
- Structural prediction: the species cutoff M_P/sqrt(N) reaches T = 30 MeV at N = (M_P/T)^2 = 1.65e41; below that
  count the emissivity stays under the bound, so the supernova bounds no gravitationally coupled species count
  that the effective theory can still describe at 30 MeV.
- Counts against: an emissivity within 1e6 of the bound for N = 3.70e39.

## MMP with a dark U(1)

Inputs: MMP eqs. 2.3, 5.31, 6.50, 6.51, 7.58 and Sec. 8 (arXiv:1807.04726); g_D the dark coupling, N_D charged dark
flavors; rotation as the stabilizer (Sec. 6.1). The mouth separation d must exceed d_min = (4 r_e l^2)^(1/3)
(Omega l = 1 with Omega = 2 sqrt(r_e/d^3)); charged fermions must be light on the outside part of each field-line
circle, m c^2 below hbar c/d, as Sec. 8 requires of the Standard Model with d below the electroweak length.

- Femtometer throat, r_e = 1e-15 m: q = 3.49e19 g_D; each mouth is an extremal black hole of r_e c^2/G = 1.35e12 kg;
  d_min = 0.23 m (g_D N_D)^(-2/3); dark fermions below 8.5e-7 eV (g_D N_D)^(2/3); binding energy
  -2.45e-4 GeV (g_D N_D)^2, a fraction 1.6e-43 (g_D N_D)^2 of the mouths' rest energy; crossing time
  pi l/c = 0.018 s/(g_D N_D) against 7.7e-10 s outside at d_min.
- Standard Model (g' = 0.36, N_f = 54): d_min below 2e-19 m requires q below about 6e8 and r_e below about 5e-26 m,
  mouths below about 60 kg.
- Counts against: any value off by more than 5 percent when computed from the cited equations.

## Addendum: hypotheses (e) and (f), written before their runs

Written at 2026-12-10T02:12:05Z, after the run above and the local review, before any computation of the rows
below. The review supplied the candidate closed forms tested here.

- **(e) omega = 2 and omega = 5 throats (fresh geometries).** Cataldo's family at omega = 2 gives F^2 = e^{2 phi}(1 - b/r) = 1 - 1/r,
  dr*/dy = 2 sqrt(1 + y^2) with r = 1 + y^2, r*(y) = y sqrt(1 + y^2) + asinh(y), V = 1/(2 r^3), and tail strength 1/2
  per side. Predictions: J = 4 to 1e-9 by quadrature; T/s^2 tends to 4/J^2 = 0.25; the relative correction
  (T/(4 s^2/J^2) - 1)/s at s = 1e-6 lies within 1e-3 of pi (the rule pi (a_+ + a_-) with a = 1 - 1/omega, so
  2 pi (omega - 1)/omega). The same rule predicts 8 pi/5 = 5.02655 at omega = 5, where the general metric
  F^2 = (1 - 1/r) (omega r/(omega r + 1))^(omega - 2) applies. Counts against: a slope outside its value +- 1e-3 at
  s = 1e-6, or a sequence that does not settle.
- **(e) general omega.** J(omega) = 4 2F1(1, 1 - omega/2; 3/2; -1/omega). Predictions: the closed form equals the
  quadrature of r0 dr*/r^2 to 1e-9 at omega = 1, 2, 3, 4 and 5 (J(1) = pi, J(2) = 4, J(4) = 14/3). Counts against: any gap above 1e-9.
- **(f) omega = 1 logarithmic correction.** A least-squares fit of D = c ln(1/s) + d + e s on s = 1e-4 * 2^k, k = 0..6,
  with matching radius 1e6 r0. Predictions: c within 2e-3 of 8/3 and d within 2e-3 of
  50/9 - (8/3) gamma - (16/3) ln 2 = 0.319529. Counts against: either value outside its window.

## Addendum 2: revised test of the intercept d, written before its run

Written at 2026-12-10T02:16:36Z, after the addendum run. Outcome of that run: the slope rules of (e) held at omega = 2
and 5, J(omega) held at omega = 1 to 5, c held (2.666971), and the free three-parameter fit gave d = 0.3167856,
2.7e-3 from 0.319529 and outside the recorded 2e-3 window. The fitted c sits 3.0e-4 above 8/3, and with ln(1/s) near 9
that offset moves d by about -2.7e-3, so the free fit trades c against d. The original window stays as recorded.

- **Revised test (fresh points).** Fix c = 8/3 and fit R(s) = D - (8/3) ln(1/s) = d + e s + f s ln(1/s) on
  s = 1.5e-4 * 2^k, k = 0..5, a grid disjoint from both earlier grids, with matching radius 1e6 r0.
- Prediction: |d - 0.319529| < 5e-4.
- Counts against: d outside that window.

## Addendum 3: an independent intercept method, the cosmology and electron checks, and the negative-energy catalog

Written at 2026-12-10T04:19:28Z, before any computation of this addendum. Each item names its inputs, the prediction and what counts
against it.

- **(f) by an independent method.** Inputs: the omega = 1 scalar equation (1 + x^2)^2 u'' = (1 - s^2 (1 + x^2)^2) u,
  solved in arbitrary precision (mpmath, 50 digits) by Taylor series in steps bounded by half the distance to the
  singular points x = +-i, matched at |x| = 100/s to the asymptotic Jost series e^(+-isx) sum c_n x^-n of the exact
  tail V = (1 + x^2)^-2. Points s = 1e-6 * 2^k, k = 0..5, none computed before, plus s = 1e-3 and 1e-4 as cross-checks.
  Predictions: (i) T agrees with the two-sided DOP853 rows at s = 1e-3 and 1e-4 (matching radius 1e5 r0) within 1e-9
  relative; (ii) R(s) = D - (8/3) ln(1/s) at s = 1e-6 lies in [0.31952, 0.31955]; (iii) a fit
  R = d + e s + f s ln(1/s) on the six small-s points gives |d - 0.3195288| < 2e-6. Counts against: d outside
  0.3195288 +- 1e-5 (the earlier re-analysis value 0.31968 fails this window), or cross-check (i) outside 1e-9.
- **Dark sector against N_eff.** Inputs: Planck 2018 VI (arXiv:1807.06209), Eq. 67b, N_eff = 2.99 (+0.34, -0.33) at
  95 percent (TT,TE,EE+lowE+lensing+BAO), and the Standard-Model value 3.046 the paper uses; Eq. 65 weights 4/7 per
  bosonic and 1/2 per fermionic degree of freedom. A massless dark photon (2) and N_D Dirac fermions (4 each) at
  temperature ratio x = T_D/T_nu give Delta N_eff = (8/7 + 2 N_D) x^4. Predictions: Delta N_eff < 0.284;
  x < 0.548 for N_D = 1; a sector thermalized with the Standard Model and decoupled before top freeze-out
  (g_s = 106.75, x = (43/427)^(1/3) = 0.4653) gives 0.147, 0.241 and 0.335 for N_D = 1, 2, 3, so at most two such
  flavors fit; the same formula reproduces the paper's 0.027 for one boson. Counts against: a different weight or a
  Delta N_eff for N_D = 1 above 0.284 at that decoupling.
- **Ordinary charges at a femtometer.** Inputs: the MMP relations of the record with g = g'/6 and N_f = 54. Prediction:
  the charged fermions must be lighter than 1.87e-6 eV (g' = 0.36) or 2.33e-6 eV (g' = 0.5), so the electron is
  2.7e11 or 2.2e11 times too heavy. Counts against: a ceiling above 1e-3 eV.
- **Catalog scales.** Casimir plates whose density matches the throat need a spacing a = sqrt(r_G r0) with
  r_G = sqrt(pi^3/30) l_P: 1.28e-25 m at r0 = 1e-15 m and 4.05e-14 m at r0 = 1e8 m, the latter 1.3e3 times below the
  Bohr radius. The flat Ford-Roman inequality for a massless scalar, rho >= -3 hbar/(32 pi^2 c^3 tau^4), sustains the
  throat density for at most c tau = (9/(4 pi))^(1/4) sqrt(l_P r0), 1.17e-25 m at r0 = 1e-15 m. A single-mode squeezed
  vacuum at 15 dB (Vahlbruch et al., arXiv:2411.07379) reaches a minimum normal-ordered energy of
  -(1 - 10^-1.5)/2 = -0.48419 quanta per mode volume, against the limit -1/2. Superfluid 4He rotons with
  Delta = 0.7418 meV, k_R = 1.918 A^-1 and mu = 0.141 m_4 (Godfrin et al., arXiv:2012.09067, Table IV) give a Landau
  velocity of 57.97 m/s, below Delta/(hbar k_R) = 58.75 m/s. Counts against: any of these outside 1e-3 relative.

## Addendum 4: review re-analysis (written before the runs it predicts)

The local review of the addendum-3 change (codex and agy at high) raised four computations. Each prediction below
precedes its run; all four are post-review re-analyses of the retained grid or new controls, not tests of addendum 3.

- **Solver convergence at s = 1e-6.** R changes by less than 1e-9 when the precision moves from 60 to 50 or 75
  digits, the matching radius from 100/s to 150/s or 200/s, or the step cap s|h| from 8 to 4. Counts against: any
  change of 1e-8 or more, which would make the 2.2e-8 fit gap of addendum 3 a resolution artifact.
- **Fit model.** The reviewers derive R = d + (8/3) s + g s^2 ln^2(1/s) + O(s^2 ln(1/s)), with no s ln(1/s) term.
  A fit of R = d + e s + g s^2 ln^2(1/s) + h s^2 ln(1/s) on the six addendum-3 points gives |d - d_closed| < 1e-8 and
  |e - 8/3| < 1e-3. Counts against: either outside.
- **Planck one-tailed bound.** With Planck's one-tailed 95 percent limit Delta N_eff < 0.30 for Delta N_eff > 0
  (Sec. 7.5.2), T_D/T_nu < 0.5559 for N_D = 1 and 0.3451 for N_D = 10, and at most two flavors fit when the sector
  decouples above top freeze-out. Counts against: a different flavor count, or either ceiling outside 1e-3 relative.
- **Dark temperature at recombination.** With z* about 1090 (Planck Table 2), T0 = 2.7255 K and
  T_D = 0.4652 (4/11)^(1/3) T_gamma, k T_D at recombination is about 0.085 eV, and the femtometer mass ceiling at
  g_D N_D = 1 is about 1e-5 of it. Counts against: a ratio above 1e-4.
- **Jost tail against the Taylor steps.** At s = 1, Taylor steps from the Jost solution at x = 20 reach x = 15 within
  1e-40 of the Jost solution there, while the bare plane wave e^(isx) differs from it by more than 1e-6.
