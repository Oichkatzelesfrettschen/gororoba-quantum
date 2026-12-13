"""Calibrate the rotated equation and the finite count on bounded inputs."""

from __future__ import annotations

import importlib
import sys
from fractions import Fraction
from pathlib import Path
from typing import Any

import pytest
from flint import acb, arb, ctx

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "docs/evidence/cataldo-stability-continuation"))
solver = importlib.import_module("impedance")
bounds = importlib.import_module("impedance_bounds")
cover = importlib.import_module("winding")


def test_tail_and_frequency_domain() -> None:
    bounds.require(bounds.transverse(Fraction(0)) == (1, 0), "calibration")
    bounds.require(bounds.transverse(Fraction(3, 4))[0] <= 15, "calibration")
    with pytest.raises(ValueError):
        bounds.transverse(Fraction(751, 1000))
    with pytest.raises(ArithmeticError, match="ray"):
        solver.impedance(4, 0)


def test_throat_and_step_determinants() -> None:
    with ctx.workprec(192):
        x = acb(8, -15) / (17 * 32)
        z = acb(-1, 1) / 4
        e, g = solver.throat(4, z, x, -1, 38)
        r, j = solver.throat(4, z, x, 5, 38)
        wr = (e * j - r * g) / x
        bounds.require(wr.contains(arb(3) / 2) and wr.rad() < arb("1e-20"), "calibration")
        a, b, f, k = solver.step(4, z, x, arb(3) / 8, 96)
        det = a * k - b * f
        bounds.require(det.contains(arb(11) / 8) and det.rad() < arb("1e-20"), "calibration")
        with pytest.raises(ArithmeticError, match="recurrence"):
            solver.throat(4, z, x * 32, -1, 38)


def test_damaged_samples(monkeypatch: pytest.MonkeyPatch) -> None:
    with ctx.workprec(192):

        def observations(_: Any, items: list[Any], **kwargs: Any) -> list[Any]:
            return [("0", "0", "2", "0") for _ in items]

        monkeypatch.setattr(cover, "ordered_map", observations)
        args = ("4.6", "4.7", [["-0.4", "0.01"]])
        bounds.require(cover.certify(*args) == "right", "calibration")
        for spoiled in (("0.1", "0", "2", "0"), ("0", "0", "0", "0")):
            monkeypatch.setattr(cover, "ordered_map", lambda *args, row=spoiled, **kwargs: [row] * cover.N)
            with pytest.raises(ArithmeticError, match="Rouche"):
                cover.certify(*args)


def test_discontinuous_cover(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    monkeypatch.setattr(cover, "HERE", tmp_path)
    (tmp_path / "impedance-cover.txt").write_text('["3.282","10.0",[]]\n')
    with ctx.workprec(192), pytest.raises(ArithmeticError, match="gap"):
        cover.main()
