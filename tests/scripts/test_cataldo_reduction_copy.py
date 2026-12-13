"""Contracts for scripts/cataldo_reduction_copy.py: the stored generic reduction and its guards."""

from __future__ import annotations

import gzip
import json
from pathlib import Path

import cataldo_reduction_copy as crc
import cataldo_wormhole_stability as cws
import pytest

LIVE = cws.generic_reduction


def test_parser_round_trips_srepr_and_refuses_code() -> None:
    crc.self_test()


def test_load_refuses_a_copy_for_other_script_bytes(tmp_path: Path) -> None:
    body = json.loads(gzip.decompress(crc.COPY.read_bytes()))
    body["script_sha256"] = "0" * 64
    with pytest.raises(RuntimeError, match="other bytes of scripts/cataldo_wormhole_stability.py"):
        crc.decode(gzip.compress(json.dumps(body).encode()))
    body = json.loads(gzip.decompress(crc.COPY.read_bytes()))
    body["sympy"] = "0.0"
    with pytest.raises(RuntimeError, match="written by SymPy 0.0"):
        crc.decode(gzip.compress(json.dumps(body).encode()))


def test_stored_copy_holds_every_key_of_the_reduction() -> None:
    stored = crc.stored_reduction()
    expected = {"theta_residual", "x_function", "c2", "c1", "c0", "d", "theta_bg", "symbols"}
    if set(stored) != expected or len(stored["symbols"]) != 10:
        raise AssertionError(f"stored reduction keys {sorted(stored)}, symbols {stored['symbols']}")


@pytest.mark.audit
def test_stored_copy_is_the_live_reduction() -> None:
    # The live reduction takes 4.2 s of CPU cold; the stored text must equal the text it writes, byte for byte.
    written = crc.text(LIVE())
    stored = gzip.decompress(crc.COPY.read_bytes()).decode()
    if stored != written:
        raise AssertionError("tests/scripts/data/cataldo_generic_reduction.json.gz differs from the live reduction")
