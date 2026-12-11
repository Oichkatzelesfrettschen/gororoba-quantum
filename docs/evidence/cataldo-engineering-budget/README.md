# Engineering budget of the omega = 3 Casimir-like wormhole

`scripts/cataldo_engineering_budget.py` writes [budget.json](budget.json) with `--out` and compares it byte for byte
with `--check`; `--self-test` runs three mutant controls. The [prediction record](prediction.md) was committed before
the script existed. The interpretation lives in the
[engineering note](../../notes/topics/casimir-wormhole-engineering-materials.md).

**Evidence class.** Exact arithmetic. Each value is a closed form in pi, c, G, hbar, a throat radius or a plate gap,
held as a SymPy expression. The identities below are settled on those expressions with no tolerance. Each decimal
string is the closed form at its exact inputs, rounded half to even from a python-flint ball at 256 bits whose two
ends agree; the record holds strings and integers and no float. Four comparisons read a retained float: `F(3)` and
`A(3)` within two units in the last place, hbar within one, the Casimir prefactor within four. The inputs set the
physical accuracy: the CODATA G carries a relative uncertainty of 2.2e-5, so the sixth digit of a G-dependent value
is arithmetic; the growth multipliers carry four and five digits; the graphene and graphite values are quoted from
memory and stay unverified (item E7 of the note).

The bytes and the checks that admit them depend on different things. An admitted byte is fixed by the closed form
and its exact inputs. The admitting checks also read IEEE doubles (the four comparisons above and the constants of
`scripts/cataldo_wormhole_bounds.py`, which come from SciPy's CODATA table) and two adaptive quadratures, so a
library release can fail a check; it cannot change a byte that passes.

## Checks before a value is written

| Statement | Mechanism |
|---|---|
| `tau = 3 abs(rho)`, `p_t = (5/2) abs(rho)`, `4 pi r0^2 tau = c^4/(2 G)` | exponent maps of the forms built from the retained exact stress components at omega = 3 |
| flare-out `b'(r0) = -1/omega < 1` for omega > 0 or omega < -1 | derivative of the shape function; the inequality solved for omega |
| `G I/(c^4 r0) = -(1 + omega)/omega` for the two-sided coordinate-volume integral of `rho + p_r` | SymPy integral of the retained components for symbolic omega; twice the one-side row of the retained ledger at omega = -3/2, 1/2, 1 and 3 |
| `pi tau I^2/(c^4/G)^3 = ((1 + omega)/omega)^2/8 = 1/8 + (2 omega + 1)/(8 omega^2)` | rational-function identity; 1/72, 9/8, 1/2 and 2/9 at the four values; limit 1/8 at large omega, with a positive excess at every positive omega |
| cut at `r_max = r0/(1 - omega)`, which lies outside the throat for 0 < omega < 1: integral `-(1 + omega)`, product `(1 + omega)^2/8` over pi, 9/32 at omega = 1/2 | `b(r_max) = 0` on the shape function; `r_max > r0` solved for omega; `r_max` against the retained ledger row |
| ADM mass `c^2 r0/(3 G)` | limit of the shape function against the retained ledger coefficient |
| `F(3) = pi/sqrt(3)`, `A(3) = 4 pi/(9 sqrt(3))` | antiderivatives at the ends of the interval, the one of `A(3)` certified by a polynomial identity; the retained floats; ball quadratures of both integrals within 1e-60 of the closed forms |
| cavity density, stress and mass allowance: the energy per area over the gap, minus its gap derivative, and over `c^2` | exponent maps |
| inverse forms: radius for a tension or a density, gap for a stress or an areal mass, equal-density gap | substitution into the forward form returns the argument |
| the cavity whose stress equals a throat's tension is that throat's equal-density cavity | exponent maps; both sides carry a stress of three times the density, the equation of state that sets omega = 3 |
| pair allowance set against two sheets, in the ratio and in the net-negative gap; mass excess at the stress gap equals the cubed gap window | exponent maps |
| each closed form the record rounds as a magnitude is positive | sign of each monomial in `POSITIVE_FORMS` |
| constants and inputs | c, G, G M_sun and the atomic stress scale equal their floats in `scripts/cataldo_wormhole_bounds.py`; each growth multiplier stands in exactly one row of the table of the reconciliation note, and the isotropic one equals `1/Re(s)` of each retained isotropic root at five digits |

## Outcome against the prediction

| Claim | Predicted | Result | Verdict |
|---|---|---|---|
| P1 values | zero of 164 leaves move | 164 compared by `float(string) == value` against the record of commit cb88a58ab: 0 moved, 0 missing | held |
| P2 product (regression) | 1/72, 9/8, 1/2, 2/9; 9/32 at the cut | the same five rationals | held |
| P3 retained ties (regression) | twice the one-side rows; `F(3)`, `A(3)` within two units; isotropic multiplier at five digits | every comparison passes inside `validate` | held |
| P4 mutants | three rejections, each by its named requirement | `--self-test` passes, also under `-O`; the one-side product reads 1/(18 pi), the flipped ratio -3, the one-plate ratio of mass to allowance half the pair's | held |
| P5 machine independence | identical bytes on the workstation; literal strings in the hosted lanes | `--check` reproduces the committed bytes on x86-64 (Zen 4, Python 3.14.10); the hosted checks `tests (scripts)` (x86-64 Linux, Python 3.14.7) and `arm (macos-26, scripts)` (arm64 macOS, Python 3.14.7) pass the literal strings of `tests/scripts` | held |

The prediction record keeps its bytes, and two of its sentences misdescribe what they name without touching a
prediction. Its second paragraph calls `J(omega) = -(1 + omega)/omega` and the cut value `-(1 + omega)` one-side
integrals; both are the two-sided coefficients, as P2 and P3 of that record use them, and the one-side values are
half. Its first paragraph gives `float(f"{x:.6g}")` as the rounding of all 164 leaves; the merged script rounded the
growth times to four digits and wrote its input literals unrounded.

## Replay

```sh
"$PYTHON" -B -W error scripts/cataldo_engineering_budget.py --self-test
"$PYTHON" -B -W error scripts/cataldo_engineering_budget.py --check docs/evidence/cataldo-engineering-budget/budget.json
```

Each runs in about 2 s, of which 1.6 s is imports. Gates `core-self-test-09` and `core-record-check-08` of
`ci/gates.json` run them in process, and `tests/scripts/test_cataldo_engineering_budget.py` holds the bounded
contracts, with an independent float recomputation of nine values.

## Limits

- `validate` settles the closed forms. The unit conversions and ratios that the writer composes from them are guarded
  by the literal strings of the bounded tests and by the byte replay.
- The slope-closure multiplier 0.6712 has no retained JSON record. Its homes are the table of the reconciliation note
  and `tests/scripts/test_cataldo_wormhole_stability.py`, which recomputes it on a small grid to 1e-3.
- `docs/evidence/cataldo-stability-shooting/shooting.json` names no omega. Its isotropic roots belong to omega = 3
  because `scripts/cataldo_wormhole_stability.py` fixes the background of its shooting solver there, so that tie rests
  on the script.
- `F(omega)` and `A(omega)` away from omega = 3 lie outside the record.
- The product is an identity of rational functions at every nonzero omega. The record states the flare-out domain
  and the domain of the cut; the retained ledger classifies which omega give a traversable throat.
