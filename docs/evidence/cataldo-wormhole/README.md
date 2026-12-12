# Retained records of the Cataldo wormhole scripts

The scripts behind the [reconciliation note](../../notes/topics/casimir-wormhole-zpe-reconciliation.md) each
write a validated record with `--out` and compare it byte for byte with `--check`. The records here are their
outputs under the pinned interpreter (ci-py3.14.7), retained so that a gate replays each script against bytes and
not only against its self-test.

| Record | Script | What it holds | Replay |
|---|---|---|---|
| [bounds.json](bounds.json) | `scripts/cataldo_wormhole_bounds.py` | the omega = 3 reproduction: Einstein residuals, tidal and traversability figures, null-energy integrals | 0.4 s, 85 MB |
| [ledger.json](ledger.json) | `scripts/cataldo_wormhole_ledger.py` | general omega: the number ledger and the evidence ladder | 2.1 s, 137 MB |
| [growth-times.json](growth-times.json) | `scripts/cataldo_growth_times.py` | omega = 3: the growth time of the growing even radial mode under the slope and the isotropic closure, as four-decimal strings | 8 s, 228 MB |
| [stability-verdicts.json](stability-verdicts.json) | `scripts/cataldo_stability_verdicts.py` | the bounded mode search of `scripts/cataldo_wormhole_stability.py`, its shooting replay aside: each verdict with its deciding eigenvalues as decimal strings, both controls, the collocation cross-check | 11 s, all workers |

**Evidence class.** Exact and numerical consequences of an assumed static metric. The records derive no physical
source ([derivation index](../../notes/topics/flagship-derivations.md#cataldo-wormhole)).

The bounds and ledger records hold floating-point numbers. They were written through `ci/runner_image_records.py write` and are bound
in `ci/runner_image_records.json`; the growth-times record holds no float and has [its own section](#growth-times-record). Neither script imports numpy; both compute through `math` and scipy `integrate`
and `optimize`. Measured on one CPU, an AMD Ryzen 9 7945HX (Zen 4), both replay byte for byte on three numeric
identities:

| Identity | OpenBLAS core | numpy dispatch | bounds | ledger |
|---|---|---|---|---|
| native | SkylakeX | X86_V4 groups of Zen 4 | match | match |
| OpenBLAS core set to Haswell for the probe | Haswell | unchanged | match | match |
| Intel SDE 10.13.1 `-hsw -follow_subprocess` | Haswell | X86_V3 | match, 16 s | match, 43 s |

The emulated Haswell reports the OpenBLAS core and the numpy dispatch that the build host and the Zen 3 runners
select ([emulating another CPU](../../PYTHON.md#emulating-another-cpu-with-intel-sde)). No replay on a real chip of
that identity is run.

## Growth-times record

`scripts/cataldo_growth_times.py` replays two rows of the stability search, omega = 3 under the slope and under the
isotropic closure, and writes [growth-times.json](growth-times.json): the e-folding time of the growing even radial
mode, "0.6712" and "1.0731" in units of `r0/c`.

**Evidence class.** Simulated: a bounded finite-difference search under a declared response model, at the grids (600
and 1200 points) and map scales (2 and 4) of `scripts/cataldo_wormhole_stability.py`. The search covers modes even
across the throat and proves no stability statement.

Each closure gives four values of `s^2`, one per spectrum the search row reads: the coarse and the fine grid at each
map scale. A spectrum must be finite and hold exactly one eigenvalue above the growth floor 1e-6 of the search, with
an imaginary part of exactly zero, and no eigenvalue at or below the floor may lie off the real axis by more than
1e-6, the measure of the search's count of oscillatory candidates. `1/sqrt(s^2)` is then the e-folding time of the
only growing eigenvalue of its discretization. The record reads the four values as one mode on that ground and on
their agreement at four decimals; it compares no eigenvector. The verdict of the search alone asks less: it admits an
imaginary part of up to 2e-3 of the real part, it matches a fine-grid eigenvalue to any coarse-grid eigenvalue
within that distance, and it is reached before the count of oscillatory candidates is read.

A string `T` is written once all four values lie strictly between `(T + h)^-2` and `(T - h)^-2`, with `h` half a
unit of the fourth decimal. The comparison runs on integers and exact rationals: with `q` the time in units of the
last decimal, the floor of `2 q` is an integer root, and a value sits on a rounding end exactly when `2 q` is an odd
integer. The record holds strings and integers and no float, and a numeric identity that carries a value across a
rounding end stops the script before it writes. `validate` requires the search verdict "growing mode found,
converged in resolution and map scale" for both closures, the two strings of the prediction record, and the eight
isotropic roots of [shooting.json](../cataldo-stability-shooting/shooting.json) under exactly the outer conditions,
outer radii and starts their producer declares, each with `1/Re(s)` rounding to the isotropic string. Those roots
come from shooting, another discretization of the same reduced equation. The file names no omega, its producer
shoots at omega = 3, and this script reads the retained file without replaying it.

`--self-test` refuses each closure's values under the other's label and the slope values under the isotropic label
alone, refuses either closure at seven decimals, where its four discretizations disagree, refuses a spectrum with a
second growing eigenvalue, with none, with a growing eigenvalue off the real axis, with an oscillatory candidate or
with a non-finite value, and refuses a value that sits on a rounding end.

Outcome against the [prediction record](prediction-growth-times.md). G1 to G5 were committed before the script
existed, G6 and G7 before its first change ran, and G8 and G9 before its second, each change after a review pass
showed a gap that the paragraphs above close.

| # | Prediction | Measured | Outcome |
|---|---|---|---|
| G1 | the slope growth time lies in (0.67115, 0.67125) | the four discretizations give 0.671194 to 0.671203 | held; a full run had shown 0.671203 on the native identity before the prediction, so the row confirms a seen value |
| G2 | the four discretizations of each closure share one string | "0.6712" and "1.0731"; the isotropic values run from 1.073058 to 1.073070 | held; the rule was chosen after exploration on the native identity |
| G3 | the record has the same bytes on three numeric identities | equal bytes under the first rule string | held, and tested again as G7 and G9 |
| G4 | each of the eight shooting roots rounds to the isotropic string | 1.073069 and 1.073070, four roots each | held; the budget record already held these roots at five significant digits, the same step, so the row restates a known agreement |
| G5 | seven decimals and exchanged labels are refused | each closure stops on its disagreement at seven decimals, and each exchanged label on its predicted string | held |
| G6 | each of the eight spectra holds one eigenvalue above the floor, with an imaginary part of exactly zero | the requirement passes on the three identities; natively every eigenvalue of the eight spectra is real and the next-largest real part stays below 1e-11 in size | held |
| G7 | the record under the changed rule string has equal bytes on the three identities | equal bytes | held |
| G8 | each of the eight spectra is finite with zero oscillatory candidates | the requirement passes on the three identities | held |
| G9 | the record keeps its bytes under the integer rounding rule | the table below | held |

The six-decimal ranges are the values of one native run; the replay holds the interval of each string and no
narrower one.

| Identity (one CPU, AMD Ryzen 9 7945HX) | OpenBLAS core | numpy AVX-512 | growth-times.json |
|---|---|---|---|
| native | SkylakeX | on | written |
| OpenBLAS core set to Haswell | Haswell | on | equal bytes |
| Intel SDE 10.13.1 `-hsw -follow_subprocess`, userland with glibc 2.39 | Haswell | off | equal bytes, 36 s |
| QEMU 10.0.13 user emulation of linux/aarch64 (`-cpu neoverse-n1`), the aarch64 wheels of numpy 2.5.4 and scipy 1.18.1 | the wheel's aarch64 kernels | none | equal bytes |

The emulated run sits in a container because the C library of that machine is built for x86-64-v4 and stops on a
CPU without AVX-512 ([emulating another CPU](../../PYTHON.md#emulating-another-cpu-with-intel-sde)). The aarch64
run replays the producer of commit 5f73eec9a with `--out` and `--check` on one worker. It is an emulated
instruction set on this one CPU. The pull-request lanes on native arm64 deselect replays of retained records.

Limits. The strings state the discretized search: on the native identity the four values span a relative 1.4e-5 for
the slope closure and 1.1e-5 for the isotropic one, and no extrapolation to the continuum is made. The record covers
two rows of the search; the next section holds the state of the full search.

## Stability verdicts record

[stability-verdicts.json](stability-verdicts.json) retains the bounded mode search of
`scripts/cataldo_wormhole_stability.py`, its shooting replay aside, on bytes that do not depend on the numeric
identity. `scripts/cataldo_stability_verdicts.py` reads the pinned search's spectra, and the pinned script keeps its
bytes. The spectra are the coarse and the fine grid at each map scale.

**Rules.**

- **Verdict margin.** `classify()` transcribes the decision of the pinned `_search_row`, and must return the
  pinned verdict. Each of seven thresholds is multiplied and divided, alone, by 1.1: the convergence match, the
  complex-pair cut, the grid agreement, the pair match, the growth floor, the count cut and the ill-posed ratio. A
  row is written only when every such run returns the nominal verdict.
- **Value strings.** A value is written at the most significant figures, up to four, at which its four
  discretizations round alike. It is written only when each lies farther than 1e-8, relative, from every rounding end
  at one to four figures.
- **Guards.** Either guard stops the script before it writes.
- **Scale.** Between numeric identities an eigenvalue moves by about 1e-10 relative; between the four
  discretizations it moves by about 1e-5. Both guards act on the second scale.

**What the record holds.** Strings, integers and booleans only, so the runner-image ledger admits it without a
binding, as `ci/runner_image_records.py` admits a float-free record.

- The verdicts: growing at omega = 3 and 1 under both closures (omega = 3 growth times 0.6712 and 1.073), ill-posed
  at omega = -3/2, and none found on the three Bronnikov comoving rows.
- The seven closure probes, the stiffness 10 pair among them: s^2 = -1.658 ± 0.1767i, Re(s) = 0.0685.
- The GGS growth time, 0.8460 against the published 0.846.
- The Bronnikov 2013 cases and their mutant (s^2 0.685).
- The collocation cross-check.

**What it drops.** The rounding-level maxima, the candidate counts and lists, and the signal-speed samples.

**The count that decides a verdict.** The row `3:stiff:4` reads "a complex candidate without a converged match".
That verdict rests on two eigenvalues at map scale 4 with `|Im(s^2)| = 7.7e-4`, 770 times the count cut of 1e-6 and
inside the pair cut of 4e-3, so the margin holds it. The counts that move between identities, in the row
`3:beta:-100` (0 and 4 natively, 2 and 2 on the Haswell core), sit in a row whose verdict is decided before the
counts are read.

**Prediction and outcome.** [prediction-stability-verdicts.md](prediction-stability-verdicts.md) set the rule on two
design identities and predicted the held-out one.

| Id | Prediction | Outcome |
|---|---|---|
| V1 | Intel SDE 10.13.1 `-hsw` writes sha256 `8fa49bae...` | held: equal bytes. numpy dispatched up to `X86_V3`, and OpenBLAS selected `Haswell` |
| V2 | neither guard stops, and every verdict equals the pinned search's | held |
| V3 | the run ends within 30 minutes | held: 82 s |
| V4 | `--self-test` passes on that identity | held: 102 s |

The prediction named an Ubuntu 24.04 userland with glibc 2.39. The container that ran was Ubuntu 26.04 with glibc
2.43. The identity under test is the emulated CPU, which the dispatch readout confirms.

| Identity | numpy dispatch | OpenBLAS core | Bytes |
|---|---|---|---|
| native Zen 4 (design) | AVX-512 | SkylakeX | sha256 `8fa49bae...`, 11 s |
| `OPENBLAS_CORETYPE=Haswell` (design) | AVX-512 | Haswell | equal, 12 s |
| Intel SDE `-hsw` (held out) | X86_V3 | Haswell | equal, 82 s |
| runner image `ci/runner_image.sh` (after the prediction) | AVX-512 | SkylakeX | `--check` PASS, 18 s; the image supplies the runner's libm and Python build |

The shooting replay and `docs/evidence/cataldo-stability-shooting/shooting.json` stay bound to the identity that
wrote them, as below.

## History: why the pinned search had no retained record

`scripts/cataldo_wormhole_stability.py` (numpy and scipy `linalg`, 29 s native) writes a record of 435 scalar
fields. Its `validate` passes on all three identities above, and no verdict string differs between them. The bytes
do differ:

| Against the native record | Fields that differ | Non-float fields that differ | Largest relative float difference |
|---|---|---|---|
| OpenBLAS core set to Haswell | 155 | 4 | 5.1e-5 |
| Intel SDE `-hsw` (213 s, 1.2 GB) | 176 | 10 | 0.38 |

The fields that move carry no claim of the record:

- `max_re_s2` values of stable rows, which sit at rounding level (1.4e-15 against 1.9e-15 gives the 0.38);
- `overstable_candidates`, the count of converged eigenvalues with an imaginary part above 1e-6, which changes with
  the kernel (8 against 16, 14 against 12, 0 against 2) and with it the list `overstable_s2`;
- converged eigenvalues in their last digits (at most 5.8e-11 relative among values above 1e-6).

A byte record of this script is therefore bound to one numeric identity by fields that decide nothing, and a record
written on one identity fails its replay on another. The self-test gate covers the script. The
[growth-times record](#growth-times-record) retains the two omega = 3 rows with a growing mode. The
[stability verdicts record](#stability-verdicts-record) retains every row and both controls: the verdicts and the
converged values at the figures their discretizations share, without the rounding-level maxima and the candidate
counts.

A run of 11 December 2026 of the script as later extended with its shooting section (x86-64 Zen 4, Python 3.14.7
with every pin, NumPy 2.5.4, SciPy 1.18.1, OpenBLAS core SkylakeX; 680 s on two workers) gives the four growth times
of the [reconciliation note](../../notes/topics/casimir-wormhole-zpe-reconciliation.md) at their printed digits.
Against the retained [shooting.json](../cataldo-stability-shooting/shooting.json) it holds the eight isotropic
`re_s` as equal floats and differs in 33 of 326 leaves, the complex root at a relative 4e-11 and residual-sized
leaves by a factor of up to 8.23, so that file is bound to the numeric identity that wrote it as well. The
[engineering budget record](../cataldo-engineering-budget/README.md#outcome-against-the-omega-factor-prediction)
reports the run as its P6.

    "$PYTHON" -B -W error scripts/cataldo_wormhole_bounds.py --check docs/evidence/cataldo-wormhole/bounds.json
    "$PYTHON" -B -W error scripts/cataldo_wormhole_ledger.py --check docs/evidence/cataldo-wormhole/ledger.json
    "$PYTHON" -B -W error scripts/cataldo_growth_times.py --check docs/evidence/cataldo-wormhole/growth-times.json
    "$PYTHON" -B -W error scripts/cataldo_stability_verdicts.py --check docs/evidence/cataldo-wormhole/stability-verdicts.json

Gates `core-cataldo-wormhole-bounds-replay` and `core-cataldo-wormhole-ledger-replay`; the growth-times record
replays in `core-record-check-08` and its controls run in `core-self-test-09`; the stability verdicts record replays in
`core-record-check-12` and its controls run in `core-self-test-11`.
