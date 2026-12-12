"""Read the default IBM account and score the retained crossover pattern. Read access only."""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "gororoba_quantum"))

import heron_layout as layout  # noqa: E402
import ibm_account  # noqa: E402
import live_run  # noqa: E402


def main() -> None:
    if ibm_account.account_name():
        raise ValueError("the crossover uses the default account")
    policy, bodies = layout.routed()
    service = ibm_account.open_service()
    names = sorted(
        b.name for b in service.backends(simulator=False) if b.name in {"ibm_fez", "ibm_kingston", "ibm_marrakesh"}
    )
    if not names:
        raise ValueError("no Heron r2 backend available")
    screens = []
    for name in names:
        snap = live_run.take_snapshot(service, name, policy["operator_excluded_qubits"].get(name, []))
        screen, _ = layout.placements(live_run, snap, bodies, policy["replica_floor"])
        screens.append(screen)
    print(
        json.dumps(
            {"seconds_remaining": service.usage()["usage_remaining_seconds"], "screens": screens}, allow_nan=False
        )
    )


if __name__ == "__main__":
    main()
