"""Contract of gororoba_quantum/idle_phase_schedule.py: the scans pass durations explicitly and patch no module."""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

import numpy as np

import idle_phase_schedule as ips

ROOT = Path(__file__).resolve().parents[2]
SCANS = ROOT / "docs" / "evidence" / "pathion-kernel-map" / "bit4-idle-phase"


def _expect(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def test_walsh_matrix_equals_the_producers() -> None:
    sys.path.insert(0, str(ROOT / "docs" / "evidence" / "pathion-kernel-map" / "nhat-bias"))
    import nhat_spectral as ns

    _expect(np.array_equal(ips.WALSH, ns.walsh_matrix(32)), "the successor's Walsh matrix differs from nhat_spectral's")


def test_importing_the_fez_scan_leaves_the_producer_unpatched() -> None:
    spec = importlib.util.spec_from_file_location("fez_forward_scan_contract", SCANS / "fez_forward_scan.py")
    if spec is None or spec.loader is None:
        raise AssertionError("cannot load fez_forward_scan.py")
    scan = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(scan)
    _expect(scan.bip.kingston.__name__ == "kingston", "importing the scan replaced the producer's kingston()")
    _expect(scan.DURATIONS is not None and "cz" in scan.DURATIONS, "the scan holds no explicit duration table")
