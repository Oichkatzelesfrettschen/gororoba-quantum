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
in `ci/runner_image_records.json`. Measured on one CPU, an AMD Ryzen 9 7945HX (Zen 4): both replay byte for byte
natively, where OpenBLAS selects its SkylakeX core, and with the OpenBLAS core set to Haswell for the probe. That
probe leaves numpy's own dispatch on the Zen 4 targets, so it does not reproduce a Zen 3 runner; no replay on a
Zen 3 CPU is run. Neither script imports numpy; both compute through `math`, scipy `integrate` and `optimize`.

**No retained stability record.** The record of `scripts/cataldo_wormhole_stability.py` (the radial stability
search, 29 s, numpy and scipy `linalg`) differs in bytes between those two OpenBLAS cores on the same CPU, so a
record written here would fail its replay on a CPU that selects the Haswell core. Its self-test gate runs; a
retained record waits for a write on a CPU that selects the Haswell core natively.

    "$PYTHON" -B -W error scripts/cataldo_wormhole_bounds.py --check docs/evidence/cataldo-wormhole/bounds.json
    "$PYTHON" -B -W error scripts/cataldo_wormhole_ledger.py --check docs/evidence/cataldo-wormhole/ledger.json

Gates `core-cataldo-wormhole-bounds-replay` and `core-cataldo-wormhole-ledger-replay`.
