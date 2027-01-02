"""The TEMPO2 conventions of the EPTA arrival files and the noise of the release."""

from __future__ import annotations

import json
from decimal import Decimal
from pathlib import Path

import numpy as np
import pytest
from gororoba_quantum.spectra import epta, timing


def require(holds: bool | np.bool_) -> None:
    if not holds:
        raise AssertionError


SPIN = Decimal(100)
TAIL = "1400.0 55000.5 1.5 g -sys A.1 -group A -padd 0.25"


def days(text: str) -> list[Decimal]:
    return [Decimal(line.split()[2]) for line in epta.arrival_lines(text, SPIN)]


def test_comments_need_no_space_and_flags_alone_are_no_arrival() -> None:
    text = f"FORMAT 1\nMODE 1\n one {TAIL}\nC../data/two {TAIL}\n C c3 {TAIL}\n# {TAIL}\n  -padd 0.4\nc4.pazr {TAIL}\n"
    lines = epta.arrival_lines(text, SPIN)
    require(len(lines) == 2)
    require(lines[0].split()[1] == "1400.0")
    require(lines[0].endswith("1.5 g -sys A.1 -group A"))


def test_time_padd_and_addsat_shift_and_end_stops() -> None:
    plain = "x 1400 55000.5 1 g -sys A -group A"
    text = f"{plain}\nTIME +0.001\n{plain}\nTIME -0.001\n{plain} -addsat -1\n{plain} -padd 0.5\nend\n{plain}\n"
    shifts = [float((d - Decimal("55000.5")) * 86400) for d in days(text)]
    require(shifts == pytest.approx([0, 0.001, -1, 0.005], abs=1e-12))


def test_an_unknown_command_is_refused() -> None:
    with pytest.raises(ValueError, match="neither an arrival nor a known command: SKIP"):
        epta.arrival_lines(f"SKIP\nx {TAIL}\n", SPIN)


def test_a_flag_without_a_value_takes_none_from_its_neighbor() -> None:
    require(epta.flags(["-pn", "-pta", "EPTA", "-padd", "-0.2", "-x"]) == {"pta": "EPTA", "padd": "-0.2"})


def test_noise_follows_the_files_of_the_release(tmp_path: Path) -> None:
    n = 40
    t = np.linspace(0, 1000, n)
    data = timing.Arrivals(
        t, np.zeros(n), np.full(n, 1e-6), np.ones((n, 1)), ("Offset",), np.zeros((n, 0)), np.zeros(0)
    )
    values = {"P_A_efac": 2.0, "P_A_log10_tnequad": -6.0, "P_dm_gp_log10_A": -12.0, "P_dm_gp_gamma": 3.0}
    (tmp_path / "P_noise.json").write_text(json.dumps(values))
    (tmp_path / "dm_dict.json").write_text(json.dumps({"P": 3}))
    radio = np.where(np.arange(n) % 2, 1400.0, 700.0)
    got = epta.with_noise(data, np.full(n, "A"), radio, tmp_path / "P_noise.json")
    require(got.sigma == pytest.approx(np.full(n, 1e-6 * np.sqrt(5))))
    require(got.basis.shape == (n, 6))
    size = np.abs(got.basis).max(axis=1)
    require(size[::2].max() > 3.5 > 1.0 >= size[1::2].max())
    f, variance = epta.power_law(1000, 3, -12.0, 3.0)
    require(f == pytest.approx([1e-3, 2e-3, 3e-3]))
    require(variance[0] / variance[1] == pytest.approx(8))
    require(sorted(got.variance) == pytest.approx(sorted(np.repeat(variance, 2))))


def test_a_column_without_arrivals_is_left_out() -> None:
    design = np.array([[1.0, 0.0], [1.0, 0.0]])
    data = timing.Arrivals(
        np.arange(2.0), np.zeros(2), np.ones(2), design, ("Offset", "JUMP1"), np.zeros((2, 0)), np.zeros(0)
    )
    require(epta.without_empty(data).names == ("Offset",))


def test_arrivals_about_half_a_turn_are_rejoined() -> None:
    turn = 0.005
    x = 0.49 * turn + np.array([-1, 0, 1, 2]) * 1e-4
    folded = (x + turn / 2) % turn - turn / 2
    require(np.ptp(folded) > 0.9 * turn)
    got = epta.rejoin(folded, np.ones(4), turn)
    require(np.diff(got) == pytest.approx(np.full(3, 1e-4)))


@pytest.mark.parametrize("line", ["T2EFAC -sys A 1.2", "time 1", "JUMP", "x not-a-frequency 55000 1 g -group A"])
def test_a_command_that_is_not_applied_is_refused(line: str) -> None:
    with pytest.raises(ValueError, match="neither an arrival"):
        epta.arrival_lines(f"{line}\n", SPIN)


def test_an_arrival_without_its_receiver_is_refused() -> None:
    if epta.flags([]):
        raise AssertionError
    with pytest.raises(ValueError, match="without its receiver"):
        epta.arrival_lines("x 1400 55000 1 g\n", SPIN)
    with pytest.raises(ValueError, match="without its receiver"):
        epta.arrival_lines("x 1400 55000 1 g -group A\n", SPIN)


def noisy(tmp_path: Path, extra: dict[str, float]) -> timing.Arrivals:
    n = 40
    t = np.linspace(0, 1000, n)
    data = timing.Arrivals(
        t, np.zeros(n), np.full(n, 1e-6), np.ones((n, 1)), ("Offset",), np.zeros((n, 0)), np.zeros(0)
    )
    (tmp_path / "P_noise.json").write_text(json.dumps({"P_A_efac": 1.0, "P_A_log10_tnequad": -9.0, **extra}))
    for kind in ("red", "chrom"):
        (tmp_path / f"{kind}_dict.json").write_text(json.dumps({"P": 2}))
    return epta.with_noise(data, np.full(n, "A"), np.full(n, 700.0), tmp_path / "P_noise.json")


def test_both_names_of_red_noise_give_the_same_noise(tmp_path: Path) -> None:
    long, short = (noisy(tmp_path, {f"P_{key}_log10_A": -13.0, f"P_{key}_gamma": 2.0}) for key in ("red_noise", "rn"))
    require(long.basis.shape == (40, 4) and np.array_equal(long.basis, short.basis))
    require(np.array_equal(long.variance, short.variance))


def test_scattering_grows_with_the_fourth_power_and_a_dip_starts_at_its_day(tmp_path: Path) -> None:
    law = {"P_cn_4.0_gp_log10_A": -13.0, "P_cn_4.0_gp_gamma": 2.0}
    require(15 < np.abs(noisy(tmp_path, law).basis).max() <= 16)
    dip = {f"P_expd-1.0_490_530_{k}": v for k, v in {"log10_Amp": -6.0, "log10_tau": 1.0, "t0": 500.0}.items()}
    got = noisy(tmp_path, dip)
    require(np.all(got.residual[got.days < 500] == 0))
    first = got.days >= 500
    require(got.residual[first][0] == pytest.approx(2e-6 * np.exp(-(got.days[first][0] - 500) / 10)))


def test_noise_that_is_not_read_is_an_error(tmp_path: Path) -> None:
    with pytest.raises(ValueError, match="not read"):
        noisy(tmp_path, {"P_band_noise_log10_A": -13.0})
