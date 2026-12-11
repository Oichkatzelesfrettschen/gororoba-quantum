# Engineering budget of the omega = 3 Casimir-like wormhole

`scripts/cataldo_engineering_budget.py` writes [budget.json](budget.json) with `--out` and compares it byte for byte
with `--check`; `--self-test` runs four mutant controls. The [prediction record](prediction.md) was committed before
the script existed, and its [successor for the factors at general omega](prediction-omega-factors.md) before those
factors ran away from omega = 3. The interpretation lives in the
[engineering note](../../notes/topics/casimir-wormhole-engineering-materials.md).

**Evidence class.** Exact arithmetic. Each value is a closed form in pi, c, G, hbar, a throat radius or a plate gap,
held as a SymPy expression; a sample of `F(omega)` is its antiderivative evaluated through asin, asinh and log
balls, a sample of `A(omega)` is a python-flint ball of the hypergeometric function, and a sample product is ball
arithmetic on `F`. The identities below are settled on those expressions with no tolerance. Each decimal
string is the closed form at its exact inputs, rounded half to even from a python-flint ball at 256 bits whose two
ends agree; the record holds strings and integers and no float. The comparisons that read a float within a stated
number of units in the last place are `F(3)` and `A(3)` of the retained bounds record within two, and three floats
of the module `scripts/cataldo_wormhole_bounds.py`: its hbar within one, its Casimir prefactor within four, and its
lapse function `exp_2phi` at three radii for each of seven omega within four. The constants c, G, G M_sun and the
atomic stress scale are compared for equality with that module's floats, and the isotropic growth multiplier with
`1/Re(s)` of the retained roots at five digits. Both growth multipliers equal their strings in the
[growth-times record](../cataldo-wormhole/README.md#growth-times-record), which replays the float search of the
stability script at four decimals. The inputs set the
physical accuracy: the CODATA G carries a relative uncertainty of 2.2e-5, so the sixth digit of a G-dependent value
is arithmetic; the growth multipliers carry four and five digits; the graphene and graphite values are quoted from
memory and stay unverified (item E7 of the note).

The bytes and the checks that admit them depend on different things. An admitted byte is fixed by the closed form
and its exact inputs. The admitting checks also read IEEE doubles (the comparisons above and the constants of
`scripts/cataldo_wormhole_bounds.py`, which come from SciPy's CODATA table), adaptive ball quadratures and a
hypergeometric ball, so a library release can fail a check; it cannot change a byte that passes.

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
| with `u = r0/r`: `1 - b/r = (1 - u)(1 + u/omega)`, `kappa (rho + p_r) r0^2 = -((1 + omega)/omega) u^4`, lapse `e^(2 phi) = (1 + u/omega)^(1 - omega)` | the shape function and the retained exact stress components for symbolic omega; the lapse against the float `exp_2phi` of `scripts/cataldo_wormhole_bounds.py` at `r/r0` = 5/4, 2 and 7 for the seven omega |
| `F(omega) = 2 sqrt(omega) asin(1/sqrt(1 + omega))` on omega > 0 and `2 sqrt(-omega) asinh(1/sqrt(-omega - 1))` on omega < -1 | on each branch, for symbolic omega, the antiderivative in `t = sqrt(1 - u)` times the positive root of the bracket has the derivative 2 and vanishes at `t = 0`, and the closed form is that antiderivative at `t = 1`; its continuity on 0 <= t <= 1 is read from its form; ball quadrature of the integral within 1e-60 of it at omega = -2, -3/2, 1/2, 1, 2, 3 and 5; `F(1) = pi/2` and `F(3) = pi/sqrt(3)` within 1e-60 of it |
| `A(omega) = (2/3) 2F1(-omega/2, 1; 5/2; -1/omega)` | Euler's integral of the hypergeometric function with `b = 1`, `c = 5/2`; ball quadrature of `sqrt(1 - u) (1 + u/omega)^(omega/2)` within 1e-60 of the hypergeometric ball at the seven omega; `A(1) = pi/4`, `A(2) = 4/5` and `A(-2) = 4 - pi` from antiderivatives and `A(3)`, each within 1e-60 of that ball; the integral equals 1 at omega = -1 |
| the two-sided affine integral of the source metric is `-A c^4/(2 pi G r0)` | its integrand in `u` is `u^2 (1 + u/omega)^(omega/2 - 1)/sqrt(1 - u)`, assembled by hand from the three identities above and `dr = -r0 du/u^2`, and tested end to end by the float integral of the bounded tests; the derivative of `u sqrt(1 - u) (1 + u/omega)^(omega/2)` reduces the integral to `2 omega A/(1 + omega)` by a polynomial identity in omega, and the boundary term vanishes at both ends on omega > 0 and omega < -1, where `1 + u/omega` stays positive at `u = 1`; the exponent of `A` equals half the lapse exponent plus one half for symbolic omega; ball quadrature of the source integrand within 1e-60 of the hypergeometric ball and of the quadrature of `A` at the seven omega |
| `(F (1 + omega)/omega)^2/8 > 1/2 + 1/(2 omega)` at every omega > 0 | two identities: the bracket of `F` is `1 + 1/omega - t^2/omega`, and `(2/sqrt(1 + 1/omega))^2 ((1 + omega)/omega)^2/8 = 1/2 + 1/(2 omega)`; the comparison of the integrals, `F > 2/sqrt(1 + 1/omega)`, follows from the first; each of the five positive samples exceeds the floor as balls |
| cavity density, stress and mass allowance: the energy per area over the gap, minus its gap derivative, and over `c^2` | exponent maps |
| inverse forms: radius for a tension or a density, gap for a stress or an areal mass, equal-density gap | substitution into the forward form returns the argument |
| the cavity whose stress equals a throat's tension is that throat's equal-density cavity | exponent maps; both sides carry a stress of three times the density, the equation of state that sets omega = 3 |
| pair allowance set against two sheets, in the ratio and in the net-negative gap; mass excess at the stress gap equals the cubed gap window | exponent maps |
| each closed form the record rounds as a magnitude is positive | sign of each monomial in `POSITIVE_FORMS` |
| constants and inputs | c, G, G M_sun and the atomic stress scale equal their floats in `scripts/cataldo_wormhole_bounds.py`; each growth multiplier stands in exactly one row of the table of the reconciliation note and equals its string in the growth-times record, and the isotropic one equals `1/Re(s)` of each retained isotropic root at five digits |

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

## Outcome against the omega-factor prediction

The [omega-factor prediction](prediction-omega-factors.md) names six claims over omega = -2, -3/2, 1/2, 1, 2, 3 and
5. Values below stand in that order.

| Claim | Predicted | Result | Verdict |
|---|---|---|---|
| P1 closed form of F | ball quadrature within 1e-60 of the asin form on omega > 0 and of the asinh form on omega < -1; a derivative identity for each; `F(1) = pi/2` | every comparison passes inside `validate`; the seven strings stand under `general_omega.factors.samples` of the record | held |
| P2 closed form of A | ball quadrature within 1e-60 of the hypergeometric form; `A(2) = 4/5`, `A(-2) = 4 - pi`, `A(3)`; the integrand in `u` equal to 1 at omega = -1 | every comparison passes; the seven strings stand in the same rows | held |
| P3 tie of A to the source metric | a polynomial identity with vanishing boundary terms; the source integrand's quadrature agrees at each omega | the identity leaves zero for symbolic omega, and `(1 + omega)/(2 omega)` times the source quadrature lies within 1e-60 of A and of the quadrature of A at each omega | held |
| P4 proper-volume product | `(F (1 + omega)/omega)^2/8` above 1/2 at each positive omega | each of the five positive samples exceeds 1/2, and the floor `1/2 + 1/(2 omega)` holds at every omega > 0 | held |
| P5 record and control | every earlier leaf keeps its value; new keys under `general_omega` alone; the mutant with the exponent held at 3/2 passes at omega = 3 and fails at another omega | the diff of `budget.json` against commit 276b810c4 adds lines under `general_omega.factors` and removes none; the mutant is rejected by "affine factor at omega = -2", and its integral agrees with `A(3)` | held |
| P6 growth multipliers (replay) | growth times 0.6712, 1.0731, 0.8460 and 0.9809; each isotropic `re_s` of the shooting section at five digits | 0.671203, 1.073070, 0.846042 and 0.980864 `r0/c` from one run of `scripts/cataldo_wormhole_stability.py --out` at its bytes of commit 276b810c4 on x86-64 (Zen 4, Python 3.14.7, every pin); the eight isotropic `re_s` equal the retained floats | held |

One value outside the prediction surfaced in the samples: `A(1) = pi/4`, the area under `sqrt(1 - u^2)`, which the
script now certifies by its antiderivative. `F(1) = pi/2` makes the proper-volume product at omega = 1 equal to
`pi^2/8`.

The prediction record keeps its bytes. Its P2 says "the integrand is 1" at omega = -1 beside the integrand in `t`;
the integrand in `u` is 1 there, and the one in `t` is `2 t`. Its P4 predicts the product bound at the samples; the
floor at every positive omega came from the review of this change.

The P6 run also measured the retained `shooting.json` beyond the prediction: 33 of its leaves differ from the run,
the complex root at a relative 4e-11 and residual-sized leaves by a factor of up to 8.23, so that record is no byte
replay on this CPU and runtime. The five-digit tie that the budget script reads from it holds.

## Replay

```sh
"$PYTHON" -B -W error scripts/cataldo_engineering_budget.py --self-test
"$PYTHON" -B -W error scripts/cataldo_engineering_budget.py --check docs/evidence/cataldo-engineering-budget/budget.json
```

Each runs in about 3 s, of which 1.6 s is imports. Gates `core-self-test-09` and `core-record-check-08` of
`ci/gates.json` run them in process, and `tests/scripts/test_cataldo_engineering_budget.py` holds the bounded
contracts, with an independent float recomputation of nine values and of the twenty-one factor strings.

## Limits

- `validate` settles the closed forms. The unit conversions and ratios that the writer composes from them are guarded
  by the literal strings of the bounded tests and by the byte replay.
- The slope-closure multiplier 0.6712 is the string of the
  [growth-times record](../cataldo-wormhole/README.md#growth-times-record), a replay of the finite-difference search
  at four decimals with equal bytes on three numeric identities. Its other homes are the table of the reconciliation
  note and `tests/scripts/test_cataldo_wormhole_stability.py`, which recomputes it on a small grid to 1e-3. The
  string states the discretized search and no continuum limit. The full search of P6 retains no record, since it
  holds rounding-level values that change with the numeric library.
- `docs/evidence/cataldo-stability-shooting/shooting.json` names no omega. Its isotropic roots belong to omega = 3
  because `scripts/cataldo_wormhole_stability.py` fixes the background of its shooting solver there, so that tie rests
  on the script.
- `F` and `A` are compared with ball quadratures at seven values of omega. On omega > 0 and omega < -1 the script
  settles, for symbolic omega, the antiderivative of `F` with its value at both ends and the reduction of the
  source's affine integral to `A`; the hypergeometric form of `A` rests on Euler's integral and is compared at the
  seven values. On -1 < omega < 0 the bracket `1 + u/omega` reaches zero inside the range, at omega = -1 it reaches
  zero at `u = 1`, and omega = 0 leaves it undefined; the closed forms refuse each of these inputs.
- The affine integrand follows the convention of the retained omega = 3 integral of
  `scripts/cataldo_wormhole_bounds.py`, `e^(-phi) (rho + p_r) dr/sqrt(1 - b/r)` on both sides. At other omega the
  retained code supplies the lapse, the shape function and the stress, and no retained float of the integral; the
  bounded tests integrate those three float functions at the seven omega and meet `A` to a relative 1e-8.
- The product is an identity of rational functions at every nonzero omega. The record states the flare-out domain
  and the domain of the cut; the retained ledger classifies which omega give a traversable throat.
