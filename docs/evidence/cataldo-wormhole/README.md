# Retained records of the Cataldo wormhole scripts

The three scripts behind the [reconciliation note](../../notes/topics/casimir-wormhole-zpe-reconciliation.md) each
write a validated record with `--out` and compare it byte for byte with `--check`. The records here are their
outputs under the pinned interpreter (ci-py3.14.7), retained so that a gate replays each script against bytes and
not only against its self-test.

| Record | Script | What it holds | Replay |
|---|---|---|---|
| [bounds.json](bounds.json) | `scripts/cataldo_wormhole_bounds.py` | the omega = 3 reproduction: Einstein residuals, tidal and traversability figures, null-energy integrals | 0.4 s, 85 MB |
| [ledger.json](ledger.json) | `scripts/cataldo_wormhole_ledger.py` | general omega: the number ledger and the evidence ladder | 2.1 s, 137 MB |
| [stability.json](stability.json) | `scripts/cataldo_wormhole_stability.py` | the radial stability search with its declared response and controls | 29 s, 200 MB |

**Evidence class.** Exact and numerical consequences of an assumed static metric. The records derive no physical
source ([derivation index](../../notes/topics/flagship-derivations.md#cataldo-wormhole)).

The records hold floating-point numbers, so byte equality is a statement about the pinned interpreter and its
numerical libraries; a replay under another environment that differs in a last digit reports a difference and is
read against the script's own `validate`, which checks every claim within its stated tolerance.

    "$PYTHON" -B -W error scripts/cataldo_wormhole_bounds.py --check docs/evidence/cataldo-wormhole/bounds.json
    "$PYTHON" -B -W error scripts/cataldo_wormhole_ledger.py --check docs/evidence/cataldo-wormhole/ledger.json
    "$PYTHON" -B -W error scripts/cataldo_wormhole_stability.py --check docs/evidence/cataldo-wormhole/stability.json

Gates `core-cataldo-wormhole-bounds-replay`, `core-cataldo-wormhole-ledger-replay` and
`core-cataldo-wormhole-stability-replay`.
