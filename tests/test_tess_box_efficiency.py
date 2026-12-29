"""The logistic efficiency fit of the box-size study."""

import importlib.util
from pathlib import Path
from types import ModuleType

import numpy as np
import pytest
from numpy.testing import assert_allclose as close
from numpy.testing import assert_equal as equal

SOURCE = Path(__file__).resolve().parents[1] / "docs/evidence/tess-tglc-star-model/background-box-size/efficiency.py"


@pytest.fixture(scope="module")
def eff() -> ModuleType:
    spec = importlib.util.spec_from_file_location("box_efficiency", SOURCE)
    if spec is None or spec.loader is None:
        raise ImportError(str(SOURCE))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_two_shares_fix_the_logistic(eff: ModuleType) -> None:
    # shares 3/4 at 0 and 1/4 at 1: half recovery at 0.5, and a logit of ln 3 at half a magnitude from it
    fit, cov = eff.logistic(np.array([0.0, 1.0]), np.array([12.0, 4.0]), np.array([16.0, 16.0]))
    close(fit[0] / fit[1], 0.5)
    close(1 / fit[1], 0.5 / np.log(3))
    # each cell holds 16 x 3/16 = 3 of information, at rows (1, 0) and (1, -1)
    close(cov, np.linalg.inv([[6.0, -3.0], [-3.0, 3.0]]))


def test_the_deviance_of_a_cell(eff: ModuleType) -> None:
    tried = np.array([16.0, 16.0, 16.0])
    got = eff.deviance(np.array([8.0, 16.0, 0.0]), tried, np.array([0.5, 0.5, 0.5]))
    close(got, [0.0, 32 * np.log(2), 32 * np.log(2)], atol=1e-12)


@pytest.mark.audit
def test_the_retained_table(eff: ModuleType) -> None:
    equal(eff.table(), (SOURCE.parent / "efficiency.tsv").read_text())
