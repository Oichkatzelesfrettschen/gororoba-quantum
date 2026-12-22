"""Engine v17 batches the closure echelon insertions and keeps every rank of v16."""

from __future__ import annotations

import contextlib
import importlib
import importlib.util
import io
import json
import sys
from pathlib import Path
from typing import Any

import numpy as np
import pytest

ENGINE_DIR = Path(__file__).parents[1] / "docs/evidence/a5-exceptional-fibers/replay/engine"
PRIME = 32009
BATCH_SEED = 37542
RREF_SEED = 60605


def _check(condition: bool) -> None:
    if not condition:
        raise AssertionError


def _load(version: int) -> Any:
    path = ENGINE_DIR / f"fiber_rank_v{version}.py"
    spec = importlib.util.spec_from_file_location(f"fiber_rank_v{version}_batched_test", path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"cannot load {path}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def _run(module: Any, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, options: list[str]) -> dict[str, Any]:
    order = 7
    basis = [(x, degree - x) for degree in range(order) for x in range(degree + 1)]
    tables = [
        [
            {tuple(exponent + int(axis == variable) for axis, exponent in enumerate(monomial)): 1}
            if sum(monomial) + 1 < order
            else {}
            for monomial in basis
        ]
        for variable in range(2)
    ]
    generators = [{(1, 0): 1}, {(0, 1): 1}, {(1, 1): 1}]
    header = tmp_path / "batched.sing"
    header.write_text(f"ring r={PRIME},(x,y),dp;\nideal J=x^9,y^9;\nideal G=x,y,x*y;\n")

    def quotient_data(*args: Any, **kwargs: Any) -> tuple[Any, ...]:
        args[-1](basis)
        return basis, tables, [dict(g) for g in generators], {}

    monkeypatch.setattr(module, "quotient_data", quotient_data)
    monkeypatch.setattr(sys, "argv", ["engine", str(header), "2", str(order), "--quotient", *options])
    stdout = io.StringIO()
    with contextlib.redirect_stdout(stdout):
        module.main()
    return json.loads(stdout.getvalue())


def _ranks(record: dict[str, Any]) -> tuple[Any, ...]:
    return record["r_N"], record["per_block"], record["product_operator"]


OPTIONS = ["--stream-products", "--echelon", "compact", "--chunk", "3"]


@pytest.mark.parametrize("batch", [1, 4, 64, 2048])
def test_v17_ranks_equal_v16(batch: int, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    old = _run(_load(16), tmp_path, monkeypatch, OPTIONS)
    new = _run(_load(17), tmp_path, monkeypatch, [*OPTIONS, "--reduce-batch", str(batch)])
    _check(_ranks(old) == _ranks(new))
    _check(new["reduce_batch"] == batch and "closure_stages" in new and "blas_threads" in new)


def test_batched_echelon_has_the_row_space_and_pivots_of_compact(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    _load(17)
    batched = importlib.import_module("modular_echelon_batched")
    compact = importlib.import_module("modular_echelon_compact")
    rng = np.random.default_rng(BATCH_SEED)
    base = rng.integers(0, PRIME, size=(9, 40))
    x = (rng.integers(0, PRIME, size=(30, 9)) @ base) % PRIME
    x = np.vstack([x, rng.integers(0, PRIME, size=(3, 40))])
    ref = compact.CompactEchelon(40, PRIME, "compact")
    ref.insert(x, 4)
    new = batched.BatchedEchelon(40, PRIME, "compact", 16)
    new.insert(x, 4)
    _check(len(ref) == len(new) == 12)
    _check(set(ref.piv.tolist()) == set(new.piv.tolist()))
    order_ref, order_new = np.argsort(ref.piv), np.argsort(new.piv)
    _check(bool(np.array_equal(ref.rows(order_ref), new.rows(order_new))))
    _check(new.batches == 3 and new.residual_rows >= 12)


def test_skipping_the_residual_rref_breaks_the_ranks(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    old = _run(_load(16), tmp_path, monkeypatch, OPTIONS)
    batched = importlib.import_module("modular_echelon_batched")

    def unreduced(self: Any, y: np.ndarray, free: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        rows = y[:, free].astype(np.int64)
        return rows, np.argmax(rows != 0, axis=1).astype(np.int64)

    monkeypatch.setattr(batched.BatchedEchelon, "_residual_rref", unreduced)
    try:
        mutant = _run(_load(17), tmp_path, monkeypatch, [*OPTIONS, "--reduce-batch", "2048"])
    except Exception:  # noqa: BLE001
        return
    _check(_ranks(old) != _ranks(mutant))


@pytest.mark.parametrize("panel", [1, 7, 128, 256])
def test_blocked_rref_equals_flint(panel: int) -> None:
    _load(17)
    batched = importlib.import_module("modular_echelon_batched")
    echelon = importlib.import_module("modular_echelon")
    rng = np.random.default_rng(RREF_SEED)
    cases = [
        np.zeros((5, 9), dtype=np.int64),
        rng.integers(0, PRIME, size=(1, 300)),
        rng.integers(0, PRIME, size=(40, 30)),
    ]
    for rows, cols, rank in [(60, 301, 17), (90, 260, 90), (33, 129, 0)]:
        left = rng.integers(0, PRIME, size=(rows, rank)).astype(np.float64)
        right = rng.integers(0, PRIME, size=(rank, cols)).astype(np.float64)
        cases.append(np.mod(left @ right, PRIME).astype(np.int64))
    sparse = rng.integers(0, PRIME, size=(50, 200)) * (rng.random((50, 200)) < 0.03)
    cases.append(sparse.astype(np.int64))
    for a in cases:
        want, want_piv = echelon.rref_flint(a, PRIME)
        got, got_piv = batched.rref_blocked(a, PRIME, panel)
        _check(got.shape == want.shape and bool(np.array_equal(got, want)))
        _check(bool(np.array_equal(got_piv, want_piv)))


def test_blocked_rref_reduces_before_the_float64_range_ends() -> None:
    """At p = 2^26 - 5 one unit panel may move an entry by (p - 1)^2 ~ 2^52, so the lazy reduction runs every two
    panels; a missed full reduction leaves the exact range and breaks the equality with FLINT."""
    _load(17)
    batched = importlib.import_module("modular_echelon_batched")
    echelon = importlib.import_module("modular_echelon")
    p = 67108859
    rng = np.random.default_rng(RREF_SEED)
    a = rng.integers(0, p, size=(30, 20)) @ rng.integers(0, 2, size=(20, 45))
    want, want_piv = echelon.rref_flint(np.mod(a, p), p)
    got, got_piv = batched.rref_blocked(np.mod(a, p), p, 1)
    _check(bool(np.array_equal(got, want)) and bool(np.array_equal(got_piv, want_piv)))


def test_blocked_rref_refuses_an_inexact_panel() -> None:
    _load(17)
    batched = importlib.import_module("modular_echelon_batched")
    with pytest.raises(ValueError):
        batched.rref_blocked(np.ones((2, 2), dtype=np.int64), PRIME, 2**30)


def test_flint_residual_keeps_the_ranks(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    blocked = _run(_load(17), tmp_path, monkeypatch, [*OPTIONS, "--reduce-batch", "16"])
    flint_run = _run(_load(17), tmp_path, monkeypatch, [*OPTIONS, "--reduce-batch", "16", "--residual-rref", "flint"])
    _check(_ranks(blocked) == _ranks(flint_run))
    _check(blocked["residual_rref"] == "blocked" and flint_run["residual_rref"] == "flint")
