# Throat hypotheses, the MMP dark sector and antimatter

[scripts/cataldo_throat_hypotheses.py](../../../scripts/cataldo_throat_hypotheses.py) tests hypotheses (a) to (d) of
the section "Exotic sources, species caps and small throats" of
[the reconciliation note](../../notes/topics/casimir-wormhole-zpe-reconciliation.md), evaluates the
Maldacena-Milekhin-Popov wormhole with a dark U(1), and records the measured inputs on antimatter.
[prediction.md](prediction.md) was committed before the script existed; [results.json](results.json) is the record.
The note's section "Throat hypotheses, a dark-sector MMP wormhole and antimatter" reads the outcomes.

| Claim | Predicted | Result | Verdict |
|---|---|---|---|
| (a) J = integral of r0 dr*/r^2, omega = 3 | 2 + 4 pi/(3 sqrt 3) = 4.418399 to 1e-9 | quadrature 4.41839915 | held |
| (a) limit of T/s^2 | 0.204895 +- 1e-4 | 0.2048953 at s = 1e-6, sequence converging to 0.2048944 | held |
| (a) T/s^2 at s = 1e-3 | inside [0.200, 0.210]; may leave 0.205 +- 1e-3 | 0.2057576, inside both | held |
| (a) form of the correction | of order s ln(1/s) | linear in s, slope 4.18885 at s = 1e-6 | deviation: new hypothesis (e) |
| (b) T_l (1 + C_l^2 s^-(4l+2)) at s = 1e-3, l = 1, 2, 3 | within 1e-3 of 1 | 1.000009, 1.000004, 1.000002 | held |
| (b) the same at s = 1e-2 | within 1e-2 of 1 | 1.000628, 1.000311, 1.000219 | held |
| (c) D(s/2) - D(s) | equal to 5 percent and nonzero | 1.8481 to 1.8373, slope c = 2.666 | held; new hypothesis (f): c = 8/3 |
| (d) emissivity of 3.70e39 species | at most about 1e5 erg/g/s | 2.9e4 erg/g/s, 2.9e-15 of the bound | falsifier fires: (d) refuted for graviton-mediated pair emission |
| (d) emissivity where the cutoff reaches 30 MeV | below the bound | 1.3e6 erg/g/s at N = 1.66e41 | held |
| MMP dark sector, femtometer, g_D N_D = 1 | q 3.49e19, 1.35e12 kg, 0.23 m, 8.5e-7 eV, -2.45e-4 GeV, 1.6e-43, 0.018 s, 7.7e-10 s | 3.49072e19, 1.34659e12 kg, 0.230928 m, 8.54496e-7 eV, -2.45356e-4 GeV, 1.62405e-43, 0.0183871 s, 7.70293e-10 s | held |
| Standard-Model window, g' = 0.36 | q below about 6e8, r_e about 5e-26 m, about 60 kg | first run 5.93912e8, 4.72612e-26 m, 63.6414 kg; after review (g = g'/6 with N_f = 54) 4.83404e7 unit charges, 2.30804e-26 m, 31.0799 kg | the prediction and the first run shared a normalization error the review found; the corrected window is 2.0 times smaller |
| (e) slope at s = 1e-6, omega = 2 (addendum) | pi +- 1e-3 | 3.14164 | held |
| (e) slope at s = 1e-6, omega = 5 (addendum) | 8 pi/5 = 5.02655 +- 1e-3 | 5.02662 | held |
| (e) J(omega) closed form against quadrature, omega = 1 to 5 (addendum) | within 1e-9 | within 2.2e-16 | held |
| (f) free fit, c (addendum) | 8/3 +- 2e-3 | 2.666971 | held |
| (f) free fit, d (addendum) | 0.319529 +- 2e-3 | 0.3167856 | missed: the free fit trades c against d |
| (f) fixed c, interleaved grid, d (addendum 2) | 0.319529 +- 5e-4 | 0.3196788 | agrees on re-analysis; not an independent pre-registered test, since the interleaved points sample the same function and the first-grid value D - (8/3) ln(1/s) = 0.31973 at s = 1e-4 was in view when addendum 2 was written |
| (f) 60-digit Taylor and Jost method, T against DOP853 at s = 1e-3, 1e-4 (addendum 3) | within 1e-9, at 50 digits | 4.9e-13, 6.5e-13, at 60 digits | held; the run used 60 digits where addendum 3 named 50, and the 50-digit refinement row of addendum 4 leaves R unchanged |
| (f) the same, R = D - (8/3) ln(1/s) at s = 1e-6 (addendum 3) | in [0.31952, 0.31955] | 0.319531487 | held |
| (f) the same, fit d on s = 1e-6 to 3.2e-5 (addendum 3) | 0.3195288 +- 2e-6 | 0.319528842 (closed form 0.319528819) | held: the intercept 50/9 - (8/3) gamma - (16/3) ln 2 stands to 2.2e-8 |
| N_eff room, Planck Eq. 67b minus 3.046 (addendum 3) | 0.284 | 0.284 | held as arithmetic; the review replaced the room by Planck's one-tailed Delta N_eff < 0.30 (Sec. 7.5.2), which applies to Delta N_eff > 0 |
| T_D/T_nu ceiling, N_D = 1 (addendum 3) | 0.548 | 0.5483 (`x_max_by_N_D_under_eq_67b_edge`) | held |
| Delta N_eff decoupled above top, N_D = 1, 2, 3 (addendum 3) | 0.147, 0.241, 0.335; at most two flavors | 0.1472, 0.2409, 0.3347; two | held; one boson gives 0.02677 against the paper's 0.027 |
| femtometer fermion ceiling with g'/6, N_f = 54, the rotating hypercharge envelope (addendum 3) | 1.87e-6 and 2.33e-6 eV; electron 2.7e11 and 2.2e11 times heavier | 1.871e-6 and 2.32908e-6 eV; 2.73e11 and 2.19e11 | held |
| Casimir spacing matching the need, r0 = 1e-15 m and 1e8 m (addendum 3) | 1.28e-25 m; 4.05e-14 m, 1.3e3 below the Bohr radius; each to 1e-3 | 1.28185e-25 m; 4.05356e-14 m, 7.66e-4 of the Bohr radius (1/1305.5) | missed at the stated tolerance: the rounded targets differ by 1.45e-3 and 4.2e-3; the formula matches the need to 1e-9 (self-test), so the miss is the prediction's rounding |
| flat Ford-Roman length at r0 = 1e-15 m (addendum 3) | 1.17e-25 m | 1.16953e-25 m (0.919937 sqrt(l_P r0)) | held |
| 15 dB squeezed vacuum, minimum local normal-ordered energy density of a traveling mode (addendum 3) | -0.48419 quanta per mode | -0.484189 | held |
| 4He roton Landau velocity (addendum 3) | 57.97 m/s, below 58.75 m/s | 57.98 m/s, below 58.759 m/s | held |
| solver refinement at s = 1e-6: 50 and 75 digits, matching 150/s and 200/s, step cap 4 (addendum 4) | each change of R below 1e-9 | R unchanged in double precision in all five | held |
| fit R - d_closed = (d - d_closed) + e s + g s^2 ln^2(1/s) + h s^2 ln(1/s) (addendum 4) | abs(d - d_closed) < 1e-8, abs(e - 8/3) < 1e-3 | 9.65e-13; e = 2.666665 (e - 8/3 = -1.5e-6) | held: the 2.2e-8 gap of addendum 3 came from the s ln(1/s) term of its fit model |
| T_D/T_nu ceilings under Delta N_eff < 0.30 (addendum 4) | 0.5559 (N_D = 1), 0.3451 (N_D = 10); two flavors | 0.5558, 0.3451; two | held |
| dark temperature at recombination and mass-ceiling ratio (addendum 4) | about 0.085 eV; ratio about 1e-5, counts against above 1e-4 | 0.0851 eV; 1.0e-5 | held |
| Jost tail against Taylor steps at s = 1 (addendum 4) | x = 20 to 15 within 1e-40; plane wave off by more than 1e-6 | at s x = 20 the asymptotic series diverges before 60 digits and the solver's guard raises; the test runs from x = 120 to 100 instead, within 1e-40, plane wave off by 1.67e-7 | deviation: the predicted points lie outside the series' range; the moved test catches a dropped series (measured: with the Jost series replaced by the bare plane wave the test fails by 6.9e-8) |
| symbolic assembly: I, C, Born-term expansion, d and e (addendum 5) | I = (pi/6)(4 ln 2 - 1), C = 8/9, rho ln rho coefficient -2i/3, d = d_closed, e = 8/3 | as predicted; every symbolic difference simplifies to 0 | held |
| R at s = 1e-35, 120 digits, and its refinements (addendum 5) | abs(R - d_closed) < 1e-33; refinements below 1e-40 | 2.67e-35 (the e s term); 2.0e-48 and 3.4e-47 | held |
| integer relation on (R, 1, gamma, ln 2, pi, ln 3, zeta(3)) at 30 digits (addendum 5) | (9, -50, 24, 48, 0, 0, 0); none on R + 1e-20 | (9, -50, 24, 48, 0, 0, 0); none | held |
| linear coefficient e at s = 1e-18 (addendum 5) | within 1e-12 of 8/3; relation (3, -8, 0, 0, 0) | 8/3 + 6.1e-15; (3, -8, 0, 0, 0) | held; the gap is the predicted s^2 terms, 1e-18 (g L^2 + h L + k) = 6.1e-15 at L = 41.4 |
| two-dimensional static vacuum at the omega = 3 throat (addendum 5) | +1/(72 pi r0^2); k = 1/(288 pi^2) = 3.52e-4 below 1e-2; large r -1/(18 pi r^3); one sign change; finite differences within 1e-6 | as predicted; sign change at r = 1.27883 r0; finite-difference gaps 2.1e-13 and 3.7e-14 | held; four-dimensional mode sum not scoped (rule: abs(k) >= 1e3) |
| Schwarzschild control on the same code (addendum 5) | Boulware T_uu(r_h) = -kappa^2/(48 pi); Unruh flux kappa^2/(48 pi) | -1/(192 pi) and 1/(192 pi) at kappa = 1/2 | held |
| scale rows (addendum 5) | factors 1.15969 (Dirac slab), 1.69572 (periodic direction), 0.315809 (horizon flux); L = 1.474e-25, 2.156e-25, 4.01e-26 m at a femtometer; 27 kg hole | 1.15969, 1.69572, 0.315809; 1.474e-25, 2.156e-25, 4.015e-26 m; 27.0 kg | held |
| compact extra dimension (addendum 5) | rho_4 = -3 zeta(5)/(4 pi^2 L^4) per scalar; rho_4 + p_4 = 0 | factor 1.56123; null entries read from eq. 52; massless-limit gaps 9.5e-6 (D = 3) and 4.8e-6 (D = 4) at m L = 5e-3 | held |
| interacting dark radiation (addendum 5) | ceilings 0.3831 and 0.6164; three flavors (fixed N_eff), five (free) with six undecided; x < 0.5909 and 0.6655; alpha_D threshold between 1e-15 and 1e-13 | 0.3831, 0.6164; three; five, six within the rounding band 0.022 (margin -6.9e-4); 0.5909, 0.6655; 2e-14 | held; the first run counted six under the bare ceiling, and the record now reports six as inside the rounding of the printed 0.14, as the prediction stated; the review showed 2e-14 is the rate crossing at recombination, and addendum 6 takes the source's fluid threshold 1e-12 (eq. 2.5) |
| perturbed relation control formed at 60 digits (addendum 6) | applied shift 1.00e-20; no relation on R + 1e-20 or on e + 1e-9; the unperturbed vectors unchanged | 1.0e-20; none on either; (9, -50, 24, 48, 0, 0, 0) and (3, -8, 0, 0, 0) | held; the addendum-5 control had formed the shift at 15 digits, where it rounds away; against the prediction that no existing value moves, two moved in their last digits from the precision repair alone: e - 8/3 reads 6.14e-15 (6.29e-15 formed at 15 digits) and the first refinement change 2.05e-48 (2.04e-48 from 50-digit strings) |
| s^2 ln^2(1/s) coefficient g from second differences at s = 1e-10 to 1e-22 (addendum 6) | 32/9 within 1e-6; third difference below 1e-6; 140 digits move g by less than 1e-9 | g = 3.55555555570 (g - 32/9 = 1.5e-10); third difference -2.5e-8; R identical to 60 digits at 120 and 140, so g unchanged | held; the third difference exceeds the addendum's "O(1e-9)" wording by 25 times, and the second review traced it and g - 32/9 to the s^3 ln(1/s) term of D at s = 1e-10, which addendum 7 removes; the 60-digit strings made the higher-digit control blind (R parsed identically), and addendum 7 repairs it. Against "no existing record value moving", the Hochberg-Popov-Sushkov entry changed by design: 67.0 and 8.185 became the root 67.26, the curvature lengths 1.0 and 0.1219 and the integrated throat 0.02 |
| g, h and k through s = 1e-14, 1e-18 and 1e-22 at 90 working digits (addendum 7) | g within 1e-12 of 32/9; h within 1e-10 of (8/3) d + 152/135 - 32/(3 pi^2); 140 digits move g by less than 1e-12 | g - 32/9 = 2.0e-14; h = 0.89724348573, 1.9e-12 from the closed form; k = -4.473615985; g moves 9.8e-32 | held; the addendum named 60 digits, and the first run read a g change of exactly 0.0 because both solver precisions parse to the same 60 digits, so the block runs at 90 digits; h's closed form is the second reviewer's matched-asymptotics derivation, confirmed numerically here and not yet assembled in SymPy; k carries no closed form |
| s^3 ln(1/s) coefficient of D from the remainder at s = 1e-10 (addendum 7) | 32/3 = 10.67, inside [10.35, 10.99] | 10.72 | held; the 0.5 percent excess is the uncounted O(s^3) term |
| 45-digit relation search on R - (8/3) s with pi^2 added (addendum 7) | (9, -50, 24, 48, 0, 0, 0, 0); no relation on the value plus 1e-35 | both as predicted | held |
| static conservation in the tensor checks (addendum 7) | holds on the throat and Schwarzschild; a T_uu shifted by phi' phi''/(48 pi) fails it alone | as predicted | held |

## Replay

```sh
"$PYTHON" -B -W error scripts/cataldo_throat_hypotheses.py --self-test
"$PYTHON" -B -W error scripts/cataldo_throat_hypotheses.py --check docs/evidence/cataldo-throat-hypotheses/results.json
"$PYTHON" -B -W error scripts/cataldo_intercept_derivation.py --self-test
"$PYTHON" -B -W error scripts/cataldo_intercept_derivation.py --check docs/evidence/cataldo-throat-hypotheses/intercept-derivation.json
"$PYTHON" -B -W error scripts/cataldo_catalog_extensions.py --self-test
"$PYTHON" -B -W error scripts/cataldo_catalog_extensions.py --check docs/evidence/cataldo-throat-hypotheses/catalog-extensions.json
```

The first two run in about 13 s of wall time on a laptop-class workstation (the 60-digit rows add about 6 s); the gates
`core-cataldo-throat-hypotheses-self-test` and `core-cataldo-throat-hypotheses-replay` in `ci/gates.json` run them,
and `ci/runner_image_records.json` binds the record to the runner image. The self-test checks the closed forms of C_1,
C_2 and C_3 in exact fractions, J(1) and J(2), the potential against the metric functions of
`scripts/cataldo_wormhole_bounds.py` at omega = 2, 3 and 5, a sign-flipped plane-wave decomposition that must read no
incident wave from a free wave, a redshift-free omega = 3 metric whose J must differ, the outcome windows of the
general-l law, the logarithmic increments and the supernova margin, and a regression check on the Standard-Model
window of the production record, which fails with the conventional coupling in place of g'/6 (measured) and passes
with it. `tests/scripts/test_cataldo_throat_hypotheses.py` runs the fast contracts (closed forms, potential, J(omega),
the flipped decomposition, the Standard-Model window, the supernova margin, the 60-digit solver against a free wave
and the integrator, the Jost tail against the Taylor steps, the N_eff weights, the catalog scales and the electron
ceiling) in the pull-request suite in
about 1.5 s. The self-test also requires the independent intercept within 1e-5 of the closed form, the 60-digit free
wave, the agreement with DOP853 within 1e-9, the solver refinements within 1e-8 and the N_eff flavor count.

The addendum-5 to addendum-7 records take about 25 s (`intercept-derivation.json`: the SymPy assembly, three 120- to
140-digit solves at s = 1e-35, one 80-digit solve at s = 1e-18 and eight 120- and 140-digit solves for g) and 1 s
(`catalog-extensions.json`); their self-tests run a C = 1 mutant of the assembly (it moves d by 4/9), a Born term
without its E1 part (it fails its equation), PSLQ on sqrt(2) + e (no relation) and on the closed form (the expected
relation), a shift of 1e-20 on a value rounded to 15 digits (it rounds away, swamped by the rounding) and at 60 (it survives),
the log-squared extraction on a quadratic plus (32/3) s L (it returns 32/9 and 32/3) and with an added L^3 term (it
moves g), flat space and a
redshift-free throat (zero Polyakov density), the zeta(D) mutant of the massless limit (it fails the gap check), a
flipped T_uv (it fails every tensor check), a T_uu shifted by phi' phi''/(48 pi) (it passes density and trace and
fails conservation), and the record validation.
`tests/scripts/test_cataldo_intercept_derivation.py` and `tests/scripts/test_cataldo_catalog_extensions.py` hold
twelve contracts.

## Evidence class

The transmission rows are numerical (DOP853 at rtol 1e-12, matching radius 1e3/(k r0) for Cataldo's family and 1e5 r0
or 1e6 r0 for the logarithmic series), each checked against an analytic leading-order law; the independent intercept
rows use 60-digit arithmetic, Taylor steps inside half the distance to the singular points x = +-i and the asymptotic
Jost series of the exact tail at |x| = 100/s, so they share no integrator, precision or matching scheme with the
DOP853 rows; C_l is a derivation the integrations
confirm for l = 1, 2, 3. The supernova rows are order-of-magnitude estimates whose verdict holds across a factor 1e14.
The MMP rows evaluate the paper's equations, several of them parametric (`<<` conditions); the antimatter rows quote
measurements; the cosmology rows read Planck's one-tailed 95 percent limit as a Delta N_eff room for free-streaming radiation; the catalog rows are arithmetic on quoted measurements. Values are rounded to six or seven significant digits; the fit coefficients e and f and the last digits
of D sit at the level of the integration noise (fit residuals 2.1e-4 and 3.1e-5), and halving the omega = 3 matching
radius moves T by at most 9.1e-12.

The addendum-5 to addendum-7 rows are of two kinds. The symbolic assembly is a computer-checked formal matched expansion: SymPy
verifies each antiderivative by differentiation, each equation by substitution and each limit, and one classical input,
Euler's integral of ln sin over [0, pi/2], enters by name with a 45-digit check. The integer relation is a bounded numerical
search (PSLQ at 30 digits, coefficients up to 1e4) on the same constant from an independent route (the Taylor-Jost
solver), which shares the potential, the normalization of T, the baseline law and the (8/3) ln(1/s) subtraction with
the assembly. A union bound puts the chance of a spurious relation with coefficients up to 50 near 1e-16 at the 1e-28
tolerance (3e-22 at the measured residual 2.4e-34), and up to 1e4 near 2e-3 at 30 digits; the 45-digit search on the
eight-term vector of R - (8/3) s lowers the second to about 4e-14 [I]. The vector was also predicted in addendum 5
before the search ran. A perturbed control
shows the search can return no relation; it does not measure the spurious chance. The coefficient g is a numerical
second difference whose value the reviewers derived by hand. The vacuum and horizon rows evaluate the two-dimensional conformal (Polyakov)
stress tensor, an s-wave estimate that omits the angular modes and the four-dimensional anomaly; the compact-dimension
rows take a massless limit of a published formula; the dark-fluid rows convert published limits.

## Formal proof scope for the intercept

The remaining step is a bound on the remainder of the matched expansion. Three tiers, cheapest first, in Lean, whose
Mathlib carries `Real.eulerMascheroniConstant` and `integral_log_sin_zero_pi_div_two`, the two constants the
derivation names:

1. **Assembly (hours).** From the stated expansions of A and B, the identity for T/law through order s^3 is ring
   arithmetic over the reals with ln s, gamma and ln 2 as atoms; it certifies the combination of constants.
2. **Constants (days).** C = 8/9 from the elementary antiderivative of v w and its limit at infinity; I = (pi/6)(4 ln 2 - 1)
   by the substitution x = cot(phi), two integrations by parts (csc^4 to cot + cot^3/3, then phi cot phi to -ln sin phi) and `integral_log_sin_zero_pi_div_two`; the Born-term
   equation from the integral definition of E1, which Mathlib lacks for complex arguments.
3. **Remainder (weeks).** A Volterra bound for the Jost solution on the outer region and a Gronwall bound on the inner
   region, giving abs(D - (8/3) ln(1/s) - d - (8/3) s) <= K s^2 ln^2(1/s) for s below an explicit s0; a bound of
   order s ln^2(1/s) on D - (8/3) ln(1/s) - d would certify d and leave e open.

Tiers 1 and 2 turn the computer check into a kernel-checked one; tier 3 removes the formal-expansion caveat and pays
only if another result cites d.

## Review

The pair at high (codex on gpt-6.2-sol, agy on Gemini 4 Neon high) read the first version; the reconciliation is in
[the review record](../../archive/reviews/cataldo-throat-hypotheses/README.md). The addendum-3 and addendum-4 rows
come from a second change, whose review (the pair at high, then grok and opencode) is in
[its own record](../../archive/reviews/cataldo-negative-energy-catalog/README.md). The addendum-5 to addendum-7 rows
come from a third change, reviewed by the pair at high and then by five further readers
([record](../../archive/reviews/cataldo-catalog-extensions/README.md)).
