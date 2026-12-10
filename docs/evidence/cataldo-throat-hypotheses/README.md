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

## Replay

```sh
"$PYTHON" -B -W error scripts/cataldo_throat_hypotheses.py --self-test
"$PYTHON" -B -W error scripts/cataldo_throat_hypotheses.py --check docs/evidence/cataldo-throat-hypotheses/results.json
```

Both run in about 13 s of wall time on a laptop-class workstation (the 60-digit rows add about 6 s); the gates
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

## Review

The pair at high (codex on gpt-6.2-sol, agy on Gemini 4 Neon high) read the first version; the reconciliation is in
[the review record](../../archive/reviews/cataldo-throat-hypotheses/README.md). The addendum-3 and addendum-4 rows
come from a second change, whose review (the pair at high, then grok and opencode) is in
[its own record](../../archive/reviews/cataldo-negative-energy-catalog/README.md).
