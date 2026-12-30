"""The split of a calibrated GLS score into its signal and its scatter part."""

import importlib.util
from pathlib import Path
from types import ModuleType

import numpy as np
import pytest
from numpy.testing import assert_allclose as close
from numpy.testing import assert_equal as equal

SOURCE = Path(__file__).resolve().parents[1] / "docs/evidence/tess-tglc-star-model/gls-robust/score_split.py"


@pytest.fixture(scope="module")
def module() -> ModuleType:
    spec = importlib.util.spec_from_file_location("gls_score_split", SOURCE)
    if spec is None or spec.loader is None:
        raise ImportError(str(SOURCE))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_the_split_of_a_known_null(module: ModuleType) -> None:
    # offsets 1 to 84 have the median 42.5 and the median absolute deviation 21
    null = np.arange(1.0, 85.0)
    plain, robust = np.r_[63.5, null, 0.0], np.r_[53.0, null / 2 + 21.25, 0.0]
    both = module.split(plain, robust)
    # the Huber signal is half the plain one, 10.5 of 21, and so is its scatter
    close(both, [1 / 1.4826, 1 / 1.4826, 1.0, 0.5, 2.0])


def test_a_table_of_a_known_run(module: ModuleType, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    # a pattern of bins on every track, and one bin that is high on the track and on half of the offsets: the Huber
    # estimate clips it; the values come from a separate bisection of the Huber equation
    tracks = np.r_[63.5, np.arange(1.0, 85.0), 0.0]
    amplitudes = tracks[:, None] + np.array([-2.0, -1.0, 0.0, 3.0, 0.5, -0.5])
    amplitudes[0, 3] += 60
    amplitudes[43:85, 3] += 30
    (tmp_path / "gls-bins").mkdir()
    np.savez(tmp_path / "gls-bins/one.npz", amplitudes=amplitudes, variances=np.ones_like(amplitudes))
    monkeypatch.setattr(module, "HERE", tmp_path / "gls-robust")
    monkeypatch.setattr(module, "RUNS", ("one",))
    head, whole, without = (line.split("\t") for line in module.table().splitlines())
    equal(head[:2], ["run", "bins"])
    equal(whole, ["one", "all", "0.818", "0.674", "0.818", "0.674", "0.825", "0.737", "1.119"])
    equal(
        without, ["one", "without 3 (0.287 of the sum)", "0.674", "0.674", "0.674", "0.674", "1.000", "1.000", "1.000"]
    )


@pytest.mark.audit
def test_the_retained_table(module: ModuleType) -> None:
    equal(module.table(), (SOURCE.parent / "score-split.tsv").read_text())
