"""Independent static, spectral and conservation controls for the radial calculation."""

import math
from dataclasses import replace

import numpy as np
import pytest
from scipy.constants import alpha
from scipy.integrate import quad

import radial_dynamics as d
import radial_response as r


@pytest.mark.parametrize("mass", [1.0, 2.0])
def test_tower_subtraction(mass: float) -> None:
    def cutoff(x: float) -> float:
        ell = np.arange(1, 513)
        t = x * (1 - x)
        z = mass**2 + 2 * t
        modes = 2 * (2 * ell + 1) / (ell * (ell + 1) + z)
        return float(
            alpha
            / math.pi
            * t
            * (1 / z + 4 * math.log(mass) + np.sum(modes) - 2 * math.log(512 * 513 + z) - modes[-1] / 2)
        )

    reference = quad(cutoff, 0, 1)[0]
    require(r.polarization(1, mass, 1, 1j) == pytest.approx(reference, abs=1e-8))
    z = 0.4 + 0.1j
    require(r.polarization(1, 1, 1, -z.conjugate()) == pytest.approx(r.polarization(1, 1, 1, z).conjugate()))
    require(abs(r.polarization(1, 1, 1, 3 + 0.1j).imag) > 1e-5)
    with pytest.raises(ValueError):
        r.polarization(1, 1, 1, -1j)


def test_constraint_and_contact() -> None:
    ch = r.Channel(13, 4, 1.0, 1, 1, 1)
    k, contact = ch.response(0j)
    require(abs(k[-1, -1]) < 1e-10)
    require(abs(contact[-1, -1]) > 1e-4)
    require(ch.energy(phase=0.7) == pytest.approx(ch.energy(), abs=1e-10))
    h = 0.001
    require((ch.energy(h) + ch.energy(-h) - 2 * ch.energy()) / h**2 == pytest.approx(k[0, 0], abs=1e-4))
    require(abs(k[2, 3]) > 1e-6)
    biased, _ = replace(ch, bias=0.25).response(0j)
    old_pole = -float(biased[1, 1].real)
    require(old_pole > 0 and r.gauss(ch) > 0)
    correction = r.screened(biased, old_pole, 1.0) - biased[0, 0]
    require(correction.real > 0)
    require(correction == pytest.approx(abs(biased[0, 1]) ** 2 / (2 * old_pole)))
    with pytest.raises(ValueError):
        r.screened(-biased, old_pole, 1.0)
    with pytest.raises(ValueError):
        replace(ch, flux=0, level=0).energy()


def test_charge_conjugation() -> None:
    ch = r.Channel(13, 4, 1.0, 1, 1, 1)
    z = 0.4 + 0.1j
    require(abs(r.tower(ch, 2, z)[0, 1]) < 1e-10)
    response, _ = ch.response(z)
    require(response[4, 4] == pytest.approx(z**2 * response[1, 1], abs=1e-11))
    require(response[1, 4] == pytest.approx(1j * z * response[1, 1], abs=1e-11))
    plus = r.tower(replace(ch, bias=0.25), 2, z)
    minus = r.tower(replace(ch, bias=-0.25), 2, z)
    require(abs(plus[0, 1]) > 1e-5)
    require(plus[0, 1] == pytest.approx(-minus[0, 1], abs=1e-10))
    require(r.screened(plus, r.gauss(ch), 0.0) == plus[0, 0])


def test_calibration() -> None:
    # alpha=2, beta=-1 on paired constant-curvature surfaces.
    a, b = r.curvature_bounds((6.0, 6.0), (28.0, 28.0))
    require(a == (2.0, 2.0) and b == (-1.0, -1.0))
    require(2 * b[0] * 2 == -4)
    with pytest.raises(ValueError):
        r.curvature_bounds((1.0, 0.0), (0.0, 1.0))


def test_even_scalar_branch() -> None:
    result = d.scalar(80, 16, 1.5, 1.0, 50.0)
    require(result.ground == pytest.approx(-0.1424, abs=0.001))
    require(result.branch > 0 and result.minimum_f > 0)
    require(result.sampled_f < 0 and result.first_zero is not None and not result.passes_sign_screen)
    stronger = d.scalar(80, 16, 1.5, 2.0, 50.0)
    require(stronger.sampled_f > 0 and stronger.passes_sign_screen)
    require(stronger.origin * math.sqrt(2) == pytest.approx(result.origin))
    require(abs(result.final - result.origin) < 0.01 and abs(result.balance) < 1e-7)
    require(d.scalar(80, 16, 1.5, 0.5, 1.0).minimum_f < 0)
    with pytest.raises(ValueError):
        d.scalar(80, 16, 0, 1.0, 1.0)


def test_payload() -> None:
    rest = d.ultrastatic(50.0, 50.0, 0.0, 2.0)
    require(rest.null_integral == pytest.approx(math.pi))
    require(rest.transverse == 0)
    require(d.payload(rest, 10.0, 2.0, 293.0, 2700.0, 0.0)[1] > 0)
    require(68e9 < d.modulus(293.0) < 72e9)
    for t in (1.0, 296.0, math.nan):
        with pytest.raises(ValueError):
            d.modulus(t)
    require(d.brake(100.0, 10.0, 2.0, 100.0) == 2575)
    _, mass, v, error = d.transfer(50.0, 50.0, 10.0, 2.0, 0.002, 293.0, 2700.0, 1e5, 3000.0, 2.0)
    require(mass == pytest.approx(1e5 * math.exp(-0.004 / 3000)))
    require(v == pytest.approx(9.996))
    require(abs(error) < 1e-6)


def require(value: object) -> None:
    if not value:
        raise AssertionError("radial control failed")
