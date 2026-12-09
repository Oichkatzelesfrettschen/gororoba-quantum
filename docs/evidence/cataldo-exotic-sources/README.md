# Exotic-source bounds for Casimir-like wormholes

`scripts/cataldo_exotic_source_bounds.py` writes [bounds.json](bounds.json) with `--out` and compares it byte for
byte with `--check`; `--self-test` runs three mutant controls. The [prediction record](prediction.md) was committed
before the script existed (P1 to P5) and amended before the second run (P5a, P5b). The interpretation lives in the
[reconciliation note](../../notes/topics/casimir-wormhole-zpe-reconciliation.md#exotic-sources-species-caps-and-small-throats-ei).

**Evidence class.** Arithmetic on CODATA constants, page-checked literature values (Caupin and Balibar 2001;
Hasenbusch 2009; CMS 2018; Maldacena, Milekhin and Popov 2018) and an ODE scattering computation. The densities,
lambda temperature, sound speed, nuclear density and LHC energy are reference values for scale; no verdict rests on
them, and the record states the density threshold every helium verdict holds above.

## Outcome against the prediction

| Claim | Predicted | Result | Verdict |
|---|---|---|---|
| P1 helium NEC | p/(rho c^2) no more negative than -1e-12 | -8.0e-14 (4He at -10.4 bar), -4.3e-14 (3He at -3.1534 bar) | held for bulk liquid over the quoted pressures |
| P1 critical Casimir, 10 nm film | below 1e3 J/m^3 (the prediction called it a free-energy density; it is a force per area) | 39.4 Pa | held |
| P1 phonon Casimir | c_s/c below photon | 7.9e-7 | held |
| P1 shortfall at r0 = 1e8 m | at least 20 orders | 6.5e-21 (4He tension), 2.5e-25 (film) | held |
| P2 cutoff identity | 0.984 at every r0 | 0.983639178 at three radii | held |
| P2 collider cap | N near 1e30, r0 near 1e-20 m | 1.46e30, 1.99e-20 m, conditional on a species cutoff at or above 10.1 TeV | arithmetic held; the cap itself is not established (review) |
| P2 Newtonian separation | listed as an input | not computed | dropped |
| P3 signal ratio | (l_P/r0)^2, about 0.97 | 0.9675 | held |
| P3 probe gap | about 1e15 | 8.8e14 | held |
| P4 femto | Lambda 3.7e39, 1e36 nuclear, QI 5.7e30, signal 2.6e-40 | 3.70e39, 6.7e37, 5.70e30, 2.61e-40 | held |
| P5 scalar slope | 2 +- 0.1 | 2.004 (k r0 0.01 to 0.02), 2.000 (0.001 to 0.002) | held |
| P5 electromagnetic slope | near 4 | 6.002 | deviation: (k r0)^(4l+2), two centrifugal barriers |
| P5a matched law | T/(4 (k r0)^2/(4 (k r0)^2 + pi^2)) within 2e-4 of 1 at k r0 = 0.001 | 1.000019 | held |
| P5b electromagnetic slope | 6 within 0.01 | 6.000 | held |

## Replay

```sh
"$PYTHON" -B -W error scripts/cataldo_exotic_source_bounds.py --self-test
"$PYTHON" -B -W error scripts/cataldo_exotic_source_bounds.py --check docs/evidence/cataldo-exotic-sources/bounds.json
```

Both run in about 22 s; the transmission grid (27 integrations, including a halved match radius and a free control
through the production matching) goes through `parallel.ordered_map`. Values are rounded to six significant digits,
the matched-law ratios to seven, the slopes to four and the cutoff ratios to nine. Rounding chooses a bin: a value
near a bin edge can change its printed digits across platforms, which the runner-image binding guards.

## Review

The pair at high (codex on gpt-6.2-sol, agy on Gemini 4 Neon high) read the first version; the reconciliation
is in [the review record](../../archive/reviews/cataldo-exotic-source-bounds/README.md).
