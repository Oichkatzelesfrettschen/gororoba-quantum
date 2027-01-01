"""Order enumeration, exchangeability boundaries and independent tails."""

import math
import sys

import kingston_box_blocks as b
import pytest
from scipy.integrate import quad
from scipy.stats import chi2, norm, t


def test_replay(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(sys, "argv", ["blocks", "--check"])
    b.main()
    monkeypatch.setattr(sys, "argv", ["blocks", "--submit"])
    with pytest.raises(SystemExit, match="2"):
        b.main()


def test_design() -> None:
    for parity in (0, 1):
        schedules = [b.block(i, parity) for i in range(48)]
        if len({tuple(v) for v in schedules}) != 48:
            pytest.fail("incomplete transformation group")
        for f, r in zip(schedules[::2], schedules[1::2], strict=True):
            if len(set(f)) != 28 or set(f) != set(r) or any(f[i] != r[i ^ 1] for i in range(16)):
                pytest.fail("missing arm or unmatched flip")
    with pytest.raises(ValueError):
        b.block(48, 0)


def test_tails() -> None:
    if b.sign_probability(8, 0) != 2 / 256 or b.sign_probability(0, 0) != 1:
        pytest.fail("exact two-sided tail differs")
    for n in (20, 40, 80):
        se, _, power, _ = b.power(n, 10240 // n, 0.001, 0.0, 0.02, 0.081)
        if not se or not power:
            raise ValueError("missing result")
        threshold = t.isf(0.0005, n - 1)

        def density(x: float, df: int = n - 1, limit: float = threshold, scale: float = se) -> float:
            v = limit * math.sqrt(x / df)
            return float((norm.cdf(0.081 / scale - v) + norm.cdf(-0.081 / scale - v)) * chi2.pdf(x, df))

        if abs(quad(density, 0, 500)[0] - power) > 1e-6:
            pytest.fail("independent integral differs")


def test_false_positive() -> None:
    gains = {151: 0.989, 138: 0.949}
    for mode in ("common", "linear"):
        if b.drift(gains, mode)["veto_survivors"]:
            pytest.fail("common phase passed phase veto")
    for mode in ("carry", "sorted"):
        if b.drift(gains, mode)["veto_survivors"] != 48:
            pytest.fail("lost confounding example")
    if b.archive()["order_verified"]:
        pytest.fail("one execution span cannot identify a schedule")


def test_windows() -> None:
    keys = ["first", "second"]
    valid = [("first", 0, 9), ("second", 10, 20)]
    b.check_windows(keys, valid, 1)
    for broken in (valid[::-1], valid[:1], [("first", 0, 20), ("second", 0, 20)], valid * 2):
        with pytest.raises(ValueError):
            b.check_windows(keys, broken, 0)
    with pytest.raises(ValueError):
        b.check_windows(keys, valid, 2)
