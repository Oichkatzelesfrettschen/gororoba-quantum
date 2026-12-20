"""Leased submission of the coin-arm coset-block series: the successor of qi_pathion_coset_coin_series.py --submit-next.

qi_pathion_coset_coin_series.py sends through qi_platform.submit, which holds this device's SUBMIT_LOCK and no
account-wide lease, and retained Kaggle submission records pin its bytes. This module keeps that module's series gate
(order, completed jobs and full shot lists, the recorded drift, the QX control, the pause step, the gate receipt) and
sends through qi_platform_leased.submit, so a hardware batch holds the account's submit lease
(docs/notes/quantum_inspire/usage.md, "Submit lease"). The gate runs as the dry path of the pinned submit_next under the
series lock, and the pause wait, the copy, series-gate.json and the submission are
qi_pathion_coset_block_series_leased.submit_gated_batch's. --sanity is the pinned module's.

Usage: "$QI_PYTHON" scripts/qi_pathion_coset_coin_series_leased.py
       (--sanity RUN_DIR... | --submit-next SERIES_DIR --approval QUOTE [--control FILE] [--runs DIR] [--dry])
"""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "gororoba_quantum")]
import qi_pathion_coset_block_series_leased as leased  # noqa: E402
import qi_pathion_coset_coin_series as coin  # noqa: E402


def submit_next(
    series_dir: Path,
    runs: Path,
    approval: str,
    control: Path | None = None,
    dry: bool = False,
    client: Any = None,
) -> tuple[Path, dict[str, Any]]:
    """Copy the next batch of the coin-arm series into its run directory and submit it under the submit lease."""
    return leased.submit_gated_batch(
        coin.submit_next, coin.TUNA_SERIES, series_dir, runs, approval, control, dry, client
    )


def main() -> int:
    return leased.run_cli(__doc__.splitlines()[0], coin.sanity, submit_next, stop_on_sanity_flag=False)


if __name__ == "__main__":
    sys.exit(main())
