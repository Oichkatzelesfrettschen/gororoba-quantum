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


@pytest.mark.audit
def test_the_retained_table(module: ModuleType) -> None:
    equal(module.table(), (SOURCE.parent / "score-split.tsv").read_text())
