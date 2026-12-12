"""Contracts for scripts/numeric_platform.py: the fields match ci/run_gates.py's numeric stack, and the sidecar
sits beside its record."""

from __future__ import annotations

import json
from pathlib import Path

import numeric_platform as npf


def check(condition: bool, message: object = "") -> None:
    if not condition:
        raise AssertionError(message)


def test_fields_match_the_gate_runner_probe() -> None:
    found = npf.numeric_platform()
    check(set(found) == {"avx512f", "cpu", "numpy_dispatch", "openblas"}, found)
    check(isinstance(found["cpu"], str) and bool(found["cpu"]), found)
    check(all(isinstance(name, str) for name in found["numpy_dispatch"]), found)
    libraries = [(str(item["library"]), str(item["version"])) for item in found["openblas"]]
    check(libraries == sorted(libraries), libraries)
    check(json.loads(npf.serialized()) == found)


def test_sidecar_sits_beside_the_record(tmp_path: Path) -> None:
    record = tmp_path / "response.json"
    check(npf.sidecar(record) == tmp_path / "response.platform.json")
    check("recorded platform absent" in npf.mismatch_detail(record))
    npf.sidecar(record).write_text(npf.serialized(), encoding="utf-8")
    check("recorded platform {" in npf.mismatch_detail(record))
