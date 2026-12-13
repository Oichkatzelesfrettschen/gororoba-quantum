"""Contracts for scripts/cataldo_reduction_copy.py: the stored generic reduction and its guards."""

from __future__ import annotations

import gzip
import json
from typing import Any

import cataldo_reduction_copy as crc
import cataldo_wormhole_stability as cws
import pytest
import sympy as sp

LIVE = cws.generic_reduction


def test_parser_round_trips_srepr_and_refuses_code() -> None:
    crc.self_test()


def test_decode_refuses_a_copy_that_is_no_object() -> None:
    with pytest.raises(RuntimeError, match="no JSON object"):
        crc.decode(gzip.compress(json.dumps(["reduction", "reduction_sha256", "script_sha256", "sympy"]).encode()))
    body = json.loads(gzip.decompress(crc.COPY.read_bytes()))
    body["reduction"] = list(body["reduction"].values())
    with pytest.raises(RuntimeError, match="no srepr text"):
        crc.decode(gzip.compress(json.dumps(body).encode()))


def _stored_body() -> dict[str, Any]:
    body: dict[str, Any] = json.loads(gzip.decompress(crc.COPY.read_bytes()))
    return body


@pytest.mark.parametrize(
    ("field", "value", "message"),
    [
        ("script_sha256", "0" * 64, "other bytes of scripts/cataldo_wormhole_stability.py"),
        ("sympy", "0.0", "written by SymPy 0.0"),
        ("reduction", "theta_residual", "the stored values were edited"),
        ("note", "an added field", "a copy with other fields"),
    ],
    ids=["script-digest", "sympy-release", "edited-value", "added-field"],
)
def test_decode_refuses_a_stale_or_edited_copy(field: str, value: str, message: str) -> None:
    body = _stored_body()
    if field == "reduction":
        body["reduction"][value] = "Integer(0)"
    else:
        body[field] = value
    with pytest.raises(RuntimeError, match=message):
        crc.decode(gzip.compress(json.dumps(body).encode()))


def test_stored_copy_holds_the_reduction_keys_and_its_time_coefficient() -> None:
    # The pinned reduction requires d = -2 exp(-2 n0) / r; the stored d must satisfy the same identity.
    stored = crc.stored_reduction()
    expected = {"theta_residual", "x_function", "c2", "c1", "c0", "d", "theta_bg", "symbols"}
    if set(stored) != expected or len(stored["symbols"]) != 10:
        raise AssertionError(f"stored reduction keys {sorted(stored)}, symbols {stored['symbols']}")
    n0, _, r = stored["symbols"][:3]
    if sp.expand(stored["d"] + 2 * sp.exp(-2 * n0) / r) != 0:
        raise AssertionError(f"stored time coefficient {stored['d']}")


@pytest.mark.audit
def test_stored_copy_is_the_live_reduction() -> None:
    # The live reduction takes 4.2 s of CPU cold (measured on the x86-64 compute workstation, CPython 3.14.7); the
    # decompressed stored text must equal the text it writes.
    written = crc.text(LIVE())
    stored = gzip.decompress(crc.COPY.read_bytes()).decode()
    if stored != written:
        raise AssertionError("tests/scripts/data/cataldo_generic_reduction.json.gz differs from the live reduction")
