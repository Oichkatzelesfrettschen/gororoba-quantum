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
