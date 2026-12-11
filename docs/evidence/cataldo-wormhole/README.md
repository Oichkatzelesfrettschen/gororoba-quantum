# Retained records of the Cataldo wormhole scripts

The scripts behind the [reconciliation note](../../notes/topics/casimir-wormhole-zpe-reconciliation.md) each
write a validated record with `--out` and compare it byte for byte with `--check`. The records here are their
outputs under the pinned interpreter (ci-py3.14.7), retained so that a gate replays each script against bytes and
not only against its self-test.

| Record | Script | What it holds | Replay |
|---|---|---|---|
| [bounds.json](bounds.json) | `scripts/cataldo_wormhole_bounds.py` | the omega = 3 reproduction: Einstein residuals, tidal and traversability figures, null-energy integrals | 0.4 s, 85 MB |
| [ledger.json](ledger.json) | `scripts/cataldo_wormhole_ledger.py` | general omega: the number ledger and the evidence ladder | 2.1 s, 137 MB |

**Evidence class.** Exact and numerical consequences of an assumed static metric. The records derive no physical
source ([derivation index](../../notes/topics/flagship-derivations.md#cataldo-wormhole)).

The records hold floating-point numbers. They were written through `ci/runner_image_records.py write` and are bound
in `ci/runner_image_records.json`. Neither script imports numpy; both compute through `math` and scipy `integrate`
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

## The stability search has no retained record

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
written on one identity fails its replay on another. The self-test gate covers the script. A retained record waits
for a producer whose record holds the verdicts and the converged values to a stated tolerance and leaves out the
rounding-level maxima and the candidate counts.

A run of 11 December 2026 of the script as later extended with its shooting section (x86-64 Zen 4, Python 3.14.7
with every pin, NumPy 2.5.4, SciPy 1.18.1, OpenBLAS core SkylakeX; 680 s on two workers) gives the four growth times
of the [reconciliation note](../../notes/topics/casimir-wormhole-zpe-reconciliation.md) at their printed digits.
Against the retained [shooting.json](../cataldo-stability-shooting/shooting.json) it holds the eight isotropic
`re_s` as equal floats and differs in 33 of 326 leaves, the complex root at a relative 4e-11 and residual-sized
leaves by a factor of up to 8.2, so that file is bound to the numeric identity that wrote it as well. The
[engineering budget record](../cataldo-engineering-budget/README.md#outcome-against-the-omega-factor-prediction)
reports the run as its P6.

    "$PYTHON" -B -W error scripts/cataldo_wormhole_bounds.py --check docs/evidence/cataldo-wormhole/bounds.json
    "$PYTHON" -B -W error scripts/cataldo_wormhole_ledger.py --check docs/evidence/cataldo-wormhole/ledger.json

Gates `core-cataldo-wormhole-bounds-replay` and `core-cataldo-wormhole-ledger-replay`.
