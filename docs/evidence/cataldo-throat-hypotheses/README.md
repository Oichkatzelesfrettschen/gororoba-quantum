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
| (a) form of the correction | of order s ln(1/s) | linear in s, coefficient 4.189 at s = 1e-6 | deviation: new hypothesis (e) |
| (b) T_l (1 + C_l^2 s^-(4l+2)) at s = 1e-3, l = 1, 2, 3 | within 1e-3 of 1 | 1.000009, 1.000004, 1.000002 | held |
| (b) the same at s = 1e-2 | within 1e-2 of 1 | 1.000628, 1.000311, 1.000219 | held |
| (c) D(s/2) - D(s) | equal to 5 percent and nonzero | 1.8481 to 1.8373, slope c = 2.666 | held; new hypothesis (f): c = 8/3 |
| (d) emissivity of 3.70e39 species | at most about 1e5 erg/g/s | 2.9e4 erg/g/s, 2.9e-15 of the bound | falsifier fires: (d) refuted |
| (d) emissivity where the cutoff reaches 30 MeV | below the bound | 1.3e6 erg/g/s at N = 1.66e41 | held |
| MMP dark sector, femtometer, g_D N_D = 1 | q 3.49e19, 1.35e12 kg, 0.23 m, 8.5e-7 eV, -2.45e-4 GeV, 1.6e-43, 0.018 s, 7.7e-10 s | 3.49072e19, 1.34659e12 kg, 0.230928 m, 8.54496e-7 eV, -2.45356e-4 GeV, 1.62405e-43, 0.0183871 s, 7.70293e-10 s | held |
| Standard-Model window, g' = 0.36 | q below about 6e8, r_e about 5e-26 m, about 60 kg | 5.93912e8, 4.72612e-26 m, 63.6414 kg | q held; the one-figure hand values of r_e and the mass sit 5.5 and 6 percent off |

## Replay

```sh
"$PYTHON" -B -W error scripts/cataldo_throat_hypotheses.py --self-test
"$PYTHON" -B -W error scripts/cataldo_throat_hypotheses.py --check docs/evidence/cataldo-throat-hypotheses/results.json
```

Both run in about 10 s on a laptop-class workstation; the gates `core-cataldo-throat-hypotheses-self-test` and
`core-cataldo-throat-hypotheses-replay` in `ci/gates.json` run them, and `ci/runner_image_records.json` binds the
record to the runner image. The self-test checks the closed forms of C_1, C_2 and C_3 in exact fractions, the omega = 3
potential against the metric, a sign-flipped plane-wave decomposition that must fail a free wave, and a redshift-free
omega = 3 metric whose J must differ.

## Evidence class

The transmission rows are numerical (DOP853 at rtol 1e-12, matching radius 1e3/(k r0) for omega = 3 and 1e5 r0 for
the logarithmic series), each checked against an analytic leading-order law; C_l is a derivation the integrations
confirm for l = 1, 2, 3. The supernova rows are order-of-magnitude estimates whose verdict holds across a factor 1e14.
The MMP rows evaluate the paper's equations, several of them parametric (`<<` conditions); the antimatter rows quote
measurements. Values are rounded to six or seven significant digits.
