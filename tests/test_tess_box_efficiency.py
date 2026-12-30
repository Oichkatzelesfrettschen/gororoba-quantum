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


def test_a_table_of_known_counts(eff: ModuleType, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    # shares 15/16, 12/16, 4/16 and 1/16 at -1.5, -0.5, 0.5 and 1.5 magnitudes: half recovery at the injected unit
    head = "box_px\tfactor_of_0.91_e_s\tdelta_au\tinjections\tlisted"
    cells = [
        (10 ** (-0.4 * m), d, n) for m, n in ((-1.5, 15), (-0.5, 12), (0.5, 4), (1.5, 1)) for d in (33, 45, 60, 80)
    ]
    rows = [f"15\t{f!r}\t{d}\t16\t{n}" for f, d, n in cells]
    # another box and the sums over a flux or a distance stay out of the fit
    rows += ["21\t1.0\t33\t16\t16", "15\tall\t33\t64\t64", "15\t1.0\tall\t64\t64"]
    (tmp_path / "one").mkdir()
    (tmp_path / "one/completeness.tsv").write_text("\n".join([head, *rows]) + "\n")
    monkeypatch.setattr(eff, "HERE", tmp_path)
    monkeypatch.setattr(eff, "FOLDERS", {"a field": "one"})
    _, values = (line.split("\t") for line in eff.table().splitlines())
    # the width solves sum of m (found - 16 share) = 0, and the errors follow from the information at it
    equal(values[:9], ["a field", "256", "128", "20.542", "0.092", "0.522", "0.059", "0.7", "yes"])
    equal(abs(float(values[9])), 0.4)
    equal([abs(float(v)) for v in values[10:]], [0.0] * 4)
    (tmp_path / "one/completeness.tsv").write_text("\n".join([head, *rows[1:]]) + "\n")
    with pytest.raises(ValueError, match="lattice of 16"):
        eff.table()


@pytest.mark.audit
def test_the_retained_table(eff: ModuleType) -> None:
    equal(eff.table(), (SOURCE.parent / "efficiency.tsv").read_text())
