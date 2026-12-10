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

## Addendum 5: catalog extensions, the symbolic intercept and the static-vacuum estimate

Written at 2026-12-10T16:28:36Z, before any computation of this addendum. The closed forms below come from hand derivations made
before this record; each run checks one. Source numbers marked "read" were read from the cited page before this
addendum.

- **(f) symbolic assembly.** Inputs: the zero-energy solutions v = sqrt(1 + x^2) arccot x and w = sqrt(1 + x^2), with
  Wronskian v w' - v' w = 1; inner corrections v1 = -w int_0^x v^2 + v int_0^x v w and w1 = -w int_0^x v w + v int_0^x w^2,
  so that f = A (v + s^2 v1) + B (w + s^2 w1) gives f(0) = A pi/2 + B and f'(0) = -A exactly; the outer first Born term
  f1(rho) = e^(i rho) (1/(6 rho^2) + i/(3 rho)) - (2/3) e^(-i rho) E1(-2 i rho), rho = s x; and matching of the x^0 and
  x^1 coefficients in the overlap. Predictions: SymPy evaluates I = int_0^inf (v^2 - 1) dx = (pi/6)(4 ln 2 - 1) and
  C = lim (int_0^x v w - x^2/2 - (2/3) ln x) = 8/9 from their integrals; f1 = 1/(6 rho^2) + i/(2 rho)
  + (2/3)(gamma + ln 2 rho) - 5/12 - i pi/3 + i rho (41/36 - (2/3)(gamma + ln 2 rho)) - (pi/3) rho + O(rho^2 ln rho);
  and the assembly gives d = 50/9 - (8/3) gamma - (16/3) ln 2 and the linear coefficient e = 8/3, each with a symbolic
  difference that simplifies to zero. Counts against: a nonzero difference, or a rho ln rho coefficient other than
  -2i/3, the value the inner -(2/3) x ln x term of w1 requires.
- **(f) integer relation.** Inputs: R(s) = D - (8/3) ln(1/s) from the Taylor-Jost solver of addendum 3, returned as
  mpmath strings, at s = 1e-35 with 120 digits and matching radius 200/s; refinements at 140 digits and at 300/s.
  Predictions: |R - d_closed| < 1e-33 (the linear term e s is 2.7e-35); the refinements move R by less than 1e-40;
  PSLQ on (R, 1, gamma, ln 2, pi, ln 3, zeta(3)) at 30 digits returns (9, -50, 24, 48, 0, 0, 0) up to sign; PSLQ on
  R + 1e-20 returns no relation of coefficient norm below 1e4. At s = 1e-18 and 80 digits, (R - d_closed)/s lies
  within 1e-12 of 8/3, and PSLQ on (e, 1, pi, gamma, ln 2) returns (3, -8, 0, 0, 0). Counts against: a different
  relation, a nonzero coefficient on pi, ln 3 or zeta(3), no relation on R, or a relation on the perturbed R.
- **Static-vacuum estimate, two-dimensional and s-wave.** Inputs: the omega = 3 metric reduced to
  ds^2 = e^(2 phi)(-dt^2 + dr*^2), e^(2 phi) = (3r/(3r + r0))^2, dr/dr* = F = sqrt(3 (r - r0)/(3r + r0)); r* covers the
  line and phi vanishes at both ends, so the conformal vacuum of the (t, r*) modes is the static vacuum; the Polyakov
  stress tensor T_uu = T_vv = -(hbar/(48 pi))(phi'^2 - phi''), T_uv = hbar phi''/(48 pi), ' = d/dr*; static-observer
  density e2 = e^(-2 phi)(2 phi'' - phi'^2) hbar c/(24 pi); the s-wave estimate e2/(4 pi r^2). Hand results:
  e2(r0) = +hbar c/(72 pi r0^2), the estimate k = +1/(288 pi^2) = +3.52e-4 in units hbar c/r0^4, and
  e2 -> -hbar c r0/(18 pi r^3) at large r. Predictions: SymPy reproduces both; a finite-difference evaluation on a
  numerically integrated r* grid agrees within 1e-6 relative at r = 1.001 r0 and 2 r0; e2 changes sign exactly once.
  Control on the same code path: Schwarzschild, e^(2 phi) = 1 - r_h/r, gives the static (Boulware) T_uu(r_h)
  = -kappa^2/(48 pi), kappa = 1/(2 r_h), and with the Unruh constant t_u = kappa^2/(48 pi) a flux kappa^2/(48 pi) at
  infinity. Decision rule: |k| >= 1e3 scopes a four-dimensional mode-sum computation; below it the gap stays open
  with the estimate recorded, since a two-dimensional conformal field neither fires nor clears the note's falsifier,
  which concerns the four-dimensional minimally coupled scalar. Prediction: |k| below 1e-2, so no four-dimensional
  scope. Counts against: |k| >= 1e3, or a control off by more than 1e-12 relative.
- **Scale rows.** A density of magnitude K hbar c/L^4 matches the omega = 3 need c^4/(24 pi G r0^2) at
  L = (24 pi K)^(1/4) sqrt(l_P r0); only K can be wrong in a row. Predictions, with L at r0 = 1e-15 m:
  - massless Dirac field between bag plates: K = 7 pi^2/2880 (Johnson's energy per area, read as eq. 38 of
    arXiv:hep-th/0206114), a mean density; (24 pi K)^(1/4) = 1.15969, L = 1.474e-25 m;
  - ordinary periodic direction, massless scalar: the massless limit of eq. 52 of arXiv:1107.2557 (derived here, [I])
    gives rho = -pi^2/(90 L^4), with mixed stress diag(1, 1, 1, -3) times rho, so p_z = 3 rho, p_perp = -rho, and the
    null condition fails only along the periodic direction; factor 1.69572, L = 2.156e-25 m;
  - compact extra dimension: eq. 52 at D = 4, integrated over the circle, gives rho_4 = -3 zeta(5)/(4 pi^2 L^4) per
    scalar, with every non-compact diagonal entry equal to the time entry, so rho_4 + p_4 = 0 along every
    four-dimensional null vector: a negative vacuum energy that cannot open a throat at any L;
  - horizon (Unruh state): the Killing-energy flux through the future horizon, s-wave Polyakov estimate,
    K = 1/(768 pi^2) with L = r_h; factor 0.315809, r_h = 4.01e-26 m, a hole of r_h c^2/(2G) = 27 kg;
  - rotating vacuum: the superradiant band 0 < omega < m Omega (Brito, Cardoso and Pani, arXiv:1501.06570, eqs. 1.1
    and 3.47, read), where the co-rotating energy change dE(1 - m Omega/omega) has the opposite sign of dE; a
    mechanism row with no length, like the helium entry.
  Counts against: a script value of K or of the factor off its closed form by 1e-9 relative, or a four-dimensional
  null violation in the reduced extra-dimension stress.
- **Throat self-vacuum (an elucidation, [I], not a test).** The two-dimensional estimate is the case L = r0:
  e/rho_need = l_P^2/(12 pi r0^2). Hochberg, Popov and Sushkov (arXiv:gr-qc/9701064, read) find self-consistent
  throats near 67 l_P at xi = 1/6 with f(0) = f''(0) = 1 in Planck units; the identity reads that redshift curvature
  as the scale L = sqrt(l_P r0), about 8 l_P there.
- **Interacting dark radiation.** Inputs (read): Blinov and Marques-Tavares, arXiv:2003.08387, eq. 2.7,
  N_fld = (8/7)(11/4)^(4/3)(T_d/T_gamma)^4 N_d with N_d counting two-state bosons, and eq. 4.1,
  N_d (T_d/T_gamma)^4 <= 0.087 with N_eff = 3.046 fixed and <= 0.14 with both free (Planck TT,TE,EE + BAO, 95 percent).
  The fixed model is the one for a decoupled sector beside standard neutrinos. A dark photon and N_D Dirac fermions
  count N_d = 1 + 7 N_D/4, so N_fld = (8/7 + 2 N_D) x^4 with x = T_D/T_nu, the free-streaming expression. Predictions:
  ceilings N_fld <= 0.3831 (fixed) and 0.6164 (free); at x = 0.4652, three flavors fit the fixed bound (0.3347; four
  give 0.4284) and five the free one (0.5221; six give 0.6158, within 1e-3 of the edge and left undecided); the
  N_D = 1 temperature ceilings are x < 0.5909 and 0.6655. The fluid reading loosens the free-streaming count from two
  to three, so the record states a bracket, not a resolution. The sector is a fluid at recombination when its
  scattering rate, of order alpha_D^2 T_D, exceeds the Hubble rate, which takes alpha_D above a value between 1e-15
  and 1e-13 [I]. Counts against: a different flavor count, or a ceiling outside 1e-3 relative.

## Addendum 6: review repairs and the s^2 ln^2(1/s) coefficient

Written 2026-12-10 after the local review of the addendum-5 records and before any code change or run below.

- **Perturbed relation control.** The control R + 1e-20 was formed at mpmath's ambient 15 digits, where the shift
  rounds away (both reviewers), so it tested a 15-digit rounding of R. Repair: form R + 1e-20 inside the 60-digit
  context and record the applied shift. Predictions: applied shift 1.00e-20 to three digits; no relation of norm at
  most 1e4 at 30 digits on the perturbed value; the unperturbed vector unchanged at (9, -50, 24, 48, 0, 0, 0). The
  linear search gets a perturbed control e + 1e-9, predicted to return no relation; e - 8/3 is formed at 60 digits.
  Counts against: an applied shift off 1e-20, or a relation on either perturbed value.
- **The s^2 ln^2(1/s) coefficient g.** Both reviewers derive g = 32/9 by hand, one from the second outer Born
  equation (coefficients 1/9 and 2/9 on rho^-2 ln rho and ln^2 rho) and one from the second inner correction (2/9 on
  ln^2 x at x^0); the exploratory fit of the earlier record gave 3.5997 with no constant s^2 term in its model.
  Test: Q(s) = (R - d_closed - (8/3) s)/s^2 at s = 1e-10, 1e-14, 1e-18 and 1e-22 (L = ln(1/s) equally spaced by
  4 ln 10), each at 120 digits with matching radius 200; Q = g L^2 + h L + k + O(s L^3), so the second difference of
  Q in L divided by 2 (4 ln 10)^2 is g, and the third difference vanishes up to O(1e-9). Predictions: g = 32/9 within
  1e-6; the third difference below 1e-6 in absolute value; a second run at 140 digits moves g by less than 1e-9.
  Counts against: |g - 32/9| above 1e-6, or a third difference above 1e-6 (a missing term).
- **Wording and controls, no new numbers.** The horizon row compares the magnitude of a flux with a density and
  leaves the static rows; the factor range of the static rows becomes 1.16 to 1.70. The periodic direction violates
  the null condition along every null direction with a periodic component (rho + sum p_i n_i^2 = 4 rho n_z^2). In the
  superradiant band the body's co-rotating energy rises (second law) and its inertial energy falls. The
  Hochberg-Popov-Sushkov 67 l_P is a root of their local throat condition, where the redshift curvature length is
  l_P itself; their integrated solution has r0 near 0.02 l_P. The fluid reading of the dark sector takes Blinov and
  Marques-Tavares' threshold alpha_d >~ 1e-12 (eq. 2.5, equilibrium before T_gamma ~ keV); the rate crossing at
  recombination (2e-14) is a weaker necessary condition. The zeta mutant runs through the gap function, and a
  trace-anomaly check (trace = R/(24 pi)) guards the sign of T_uv. Counts against: any existing record value moving.

## Addendum 7: second-round repairs, the s^3 ln(1/s) term and a closed form for h

Written 2026-12-10 after the second review round (agy Carbon, grok, opencode on GLM-5.4 and Muse, vibe) and before
any code change or run below. Addendum 6 and its outcome row stay as recorded.

- **Debiased coefficients.** The third difference of addendum 6 (-2.47e-8) is the remainder of Q at s = 1e-10, not a
  vanishing O(1e-9) term, and it biases g by -third/(2 (4 ln 10)^2) = 1.46e-10, all of g - 32/9 (three reviewers). The
  record takes g, h and k from the three points s = 1e-14, 1e-18 and 1e-22, whose own remainder is about 1e-4 of that.
  Predictions: |g - 32/9| < 1e-12; the 85-digit R strings of the 140-digit runs move g by less than 1e-12.
- **The s^3 ln(1/s) term of D.** agy derives [s^3 ln(1/s)] D = 32/3 from the outer real part (2 pi/9) rho ln rho of
  the second Born term. Test: the remainder of Q at s = 1e-10 against the quadratic through the other three points,
  divided by s ln(1/s), predicted 32/3 within 3 percent (the O(s) term is the uncounted part). Counts against: a value
  outside [10.35, 10.99].
- **A closed form for h.** agy derives h = (8/3) d + 152/135 - 32/(3 pi^2) = 2128/135 - (64/9) gamma - (128/9) ln 2
  - 32/(3 pi^2) = 0.897243485737 from the second inner correction, without the second Born term. Prediction: the
  debiased h lies within 1e-10 of it. Counts against: a gap above 1e-10.
- **A longer relation search.** R - (8/3) s at s = 1e-35 removes the e s term, leaving O(s^2 ln^2 s), about 1e-66, below
  the solver's refinement floor (3.4e-47). PSLQ at 45 digits (tolerance 1e-43, coefficients up to 1e4) on
  (R - (8/3) s, 1, gamma, ln 2, pi, ln 3, zeta(3), pi^2): predicted (9, -50, 24, 48, 0, 0, 0, 0), and no relation on
  the value plus 1e-35 formed at 60 digits. Counts against: another vector, or a relation on the perturbed value.
- **Conservation in the tensor checks.** Static conservation in conformal gauge reads (T_uu - T_uv)' + 2 phi' T_uv = 0
  (derivatives in r*). Prediction: it holds on the throat and on Schwarzschild, and a mutant with T_uu + phi' phi''/(48 pi)
  and the matching density, which passes the density and trace checks, fails it.
- **Wording.** In the superradiant band the body's co-rotating energy rises and its inertial energy falls; in the
  body's rest frame the wave's frequency omega - m Omega is negative and absorption turns into amplification (Brito,
  Cardoso and Pani, eq. 3.50 and the text after it); the note drops the energy-of-the-wave phrasing. Blinov and
  Marques-Tavares state eq. 2.5 for non-Abelian dark radiation; for a dark photon with charged fermions the rate of the
  same order makes it an estimate [I], and it conditions both fluid counts. No other existing value moves.
