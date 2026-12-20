"""Leased submission of the A_5 coset-block series: the successor of qi_pathion_coset_block_series.py --submit-next.

qi_pathion_coset_block_series.py sends through qi_platform.submit, which holds this device's SUBMIT_LOCK and no
account-wide lease, and retained Kaggle submission records pin its bytes. This module keeps that module's series gate
and sends through qi_platform_leased.submit, so a hardware batch holds the account's submit lease
(docs/notes/quantum_inspire/usage.md, "Submit lease"):

- the gate (submission order, readout-bracket drift stop, QX control, pause step, gate receipt) is the dry path of
  qi_pathion_coset_block_series.submit_next, evaluated under the exclusive lock this module takes on the series case
  directory;
- the pause wait, the copy into the run directory, series-gate.json and the submission are this module's, and a refusal
  or a failure before the submission checkpoint removes the copy, as the pinned module does;
- --sanity is the pinned module's.

submit_gated_batch serves every series gate that shares this submission tail;
qi_pathion_coset_coin_series_leased.py passes its own gate to it.

Usage: "$QI_PYTHON" scripts/qi_pathion_coset_block_series_leased.py
       (--sanity RUN_DIR... | --submit-next SERIES_DIR --approval QUOTE [--control FILE] [--runs DIR] [--dry])
"""

from __future__ import annotations

import argparse
import json
import sys
from collections.abc import Callable
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "gororoba_quantum")]
import qi_pathion_coset_block_series as pcs  # noqa: E402

Gate = Callable[..., tuple[Path, dict[str, Any]]]


def submit_gated_batch(
    gate: Gate,
    hardware_series: str,
    series_dir: Path,
    runs: Path,
    approval: str,
    control: Path | None = None,
    dry: bool = False,
    client: Any = None,
) -> tuple[Path, dict[str, Any]]:
    """Gate the next batch of a series with `gate`'s dry path, then submit it through the submit lease.

    `gate` is a series module's submit_next, called with dry=True under this call's exclusive lock on the series case
    directory: it returns the run directory and the gate receipt, and sends nothing. A hardware batch (the series named
    `hardware_series`) waits out the account's hardware pause first. `client` replaces qi_platform.Client for the pause
    wait (tests)."""
    import fcntl
    import os
    import shutil
    import time

    fd = os.open(series_dir, os.O_RDONLY)
    try:
        if not dry:
            try:
                fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError:
                raise SystemExit(f"another --submit-next holds {series_dir.name}") from None
        hardware = series_dir.name == hardware_series
        # The gate builds its own client only after its local refusals pass, as the pinned gate does, so a refused or
        # dry call reads no token here.
        run_dir, receipt = gate(series_dir, runs, approval, control, True, client)
        if dry:
            return run_dir, receipt
        import qi_platform
        import qi_platform_leased

        if hardware and client is None:
            client = qi_platform.Client()

        batch = receipt["batch"]
        first = json.loads((series_dir / batch / "cases.json").read_text(encoding="utf-8"))
        if hardware:
            # hardware_pause_left refuses while any hardware job of the account is unfinished.
            while (left := qi_platform.hardware_pause_left(client)) > 0:
                time.sleep(left + 1)
        if run_dir.exists():
            raise SystemExit(f"{run_dir.name} already exists; another submission holds it")
        try:
            shutil.copytree(series_dir / batch, run_dir)
            (run_dir / "series-gate.json").write_text(json.dumps(receipt, indent=1) + "\n", encoding="utf-8")
            record = qi_platform_leased.submit(
                run_dir, first["backend_type_id"], approval, expected_cases_sha256=receipt["cases_sha256"]
            )
        except BaseException:
            # A refusal, a missing lease or a failure before the checkpoint leaves nothing on the service; the copy
            # goes so the next call does not read an unsent batch as submitted.
            if run_dir.exists() and not (run_dir / "submission-state.json").exists():
                shutil.rmtree(run_dir)
            raise
        print(
            f"{run_dir.name}: batch {record['batch_job']}, jobs {[row['job'] for row in record['jobs']]}",
            file=sys.stderr,
        )
        return run_dir, receipt
    finally:
        os.close(fd)


def submit_next(
    series_dir: Path,
    runs: Path,
    approval: str,
    control: Path | None = None,
    dry: bool = False,
    client: Any = None,
) -> tuple[Path, dict[str, Any]]:
    """Copy the next batch of the coset-block series into its run directory and submit it under the submit lease."""
    return submit_gated_batch(pcs.submit_next, pcs.TUNA_SERIES, series_dir, runs, approval, control, dry, client)


def run_cli(
    description: str, sanity: Callable[[list[Path]], dict[str, Any]], submit: Gate, *, stop_on_sanity_flag: bool
) -> int:
    """The command line shared by the leased series gates: --sanity prints the series report, --submit-next submits."""
    parser = argparse.ArgumentParser(description=description)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--sanity", type=Path, nargs="+", metavar="RUN_DIR")
    mode.add_argument("--submit-next", type=Path, metavar="SERIES_DIR")
    parser.add_argument("--approval")
    parser.add_argument("--control", type=Path)
    parser.add_argument("--runs", type=Path, default=pcs.RUNS_ROOT)
    parser.add_argument("--dry", action="store_true")
    args = parser.parse_args()
    if args.sanity:
        report = sanity(args.sanity)
        print(json.dumps(report, indent=1, sort_keys=True))
        return 1 if stop_on_sanity_flag and report["stopped"] else 0
    if not args.approval:
        parser.error("--submit-next needs --approval")
    run_dir, receipt = submit(args.submit_next, args.runs, args.approval, args.control, args.dry)
    if args.dry:
        print(json.dumps(receipt, indent=1, sort_keys=True), file=sys.stderr)
    print(run_dir)
    return 0


def main() -> int:
    return run_cli(__doc__.splitlines()[0], pcs.sanity, submit_next, stop_on_sanity_flag=True)


if __name__ == "__main__":
    sys.exit(main())
