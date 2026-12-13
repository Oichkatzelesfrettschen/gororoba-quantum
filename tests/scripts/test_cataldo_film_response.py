"""Independent limits and derivative checks for the finite optical stack."""

import math
from dataclasses import replace

import cataldo_film_response as film
import pytest
from scipy.constants import c, hbar

AU = film.Stack("gold_drude", 10, 100, 19300, 2330)
SI = film.Stack("silicon", 10, 100, 2330, 2330)


@pytest.mark.parametrize(
    ("name", "energy", "force"),
    [("gold_drude", 0.5174, 0.4366), ("gold_plasma", 0.5253, 0.4424), ("silicon", 0.2817, 0.2700)],
)
def test_retained_half_spaces(name: str, energy: float, force: float) -> None:
    result = film.response(replace(AU, film=name, film_nm=1e6), 100)
    ideal = math.pi**2 * hbar * c / (720 * 1e-21)
    if abs(result.binding / ideal - energy) > 0.0001 or abs(result.pressure * 1e-7 / (3 * ideal) - force) > 0.0001:
        raise AssertionError(result)


def test_vanishing_layer_and_identical_media() -> None:
    single = film.response(replace(SI, film_nm=100, backing_nm=0), 10)
    for sample in (replace(AU, film_nm=0), replace(SI, backing_nm=90)):
        if not math.isclose(film.response(sample, 10).pressure, single.pressure, rel_tol=1e-11):
            raise AssertionError(sample)


def test_force_and_gradient_hold_thickness_fixed() -> None:
    step = 0.001
    left = film.response(AU, 20 - step)
    right = film.response(AU, 20 + step)
    mid = film.response(AU, 20)
    for measured, expected in [
        ((left.binding - right.binding) / (2e-9 * step), mid.pressure),
        ((left.pressure - right.pressure) / (2e-9 * step), mid.gradient),
    ]:
        if not math.isclose(measured, expected, rel_tol=1e-6):
            raise AssertionError((measured, expected))
    if mid.stable(mid.gradient) or not mid.stable(1.01 * mid.gradient):
        raise AssertionError(mid)


@pytest.mark.parametrize(
    ("binding", "mass", "expected"),
    [(False, False, 20.18431), (True, False, 12.74147), (False, True, 148.02204), (True, True, 101.52938)],
)
def test_distinct_brackets(binding: bool, mass: bool, expected: float) -> None:
    for n in (8, 12):
        x = film.crossing(AU, SI, 5, 300, binding=binding, per_mass=mass, n=n)
        if x is None or abs(x - expected) > 0.001:
            raise AssertionError(x)


def test_frame_and_invalid_inputs() -> None:
    if film.crossing(AU, SI, 30, 100) is not None:
        raise AssertionError("unbracketed")
    heavy = replace(AU, frame_kg_m2=0.01)
    if heavy.mass <= AU.mass or film.response(heavy, 10) != film.response(AU, 10):
        raise AssertionError(heavy)
    for bad in (math.inf, math.nan, -1.0):
        with pytest.raises(ValueError):
            replace(SI, film_nm=bad)
        with pytest.raises(ValueError):
            film.response(AU, bad)
    with pytest.raises(ValueError):
        replace(AU, film_nm=0, backing_nm=0)
    with pytest.raises(ValueError):
        film.crossing(AU, AU, 10, 20)


@pytest.mark.parametrize(("observable", "expected_mg"), [("binding", 7.24249), ("pressure", 242.77997)])
def test_common_frame_inverts_the_specific_response(observable: str, expected_mg: float) -> None:
    gold = getattr(film.response(AU, 100, 16), observable)
    silicon = getattr(film.response(SI, 100, 16), observable)
    tie = (AU.mass * silicon - SI.mass * gold) / (gold - silicon)
    if not math.isclose(tie * 1e6, expected_mg, rel_tol=1e-5):
        raise AssertionError(tie)
    for load, sign in ((0, 1), (2 * tie, -1)):
        advantage = silicon / replace(SI, frame_kg_m2=load).mass - gold / replace(AU, frame_kg_m2=load).mass
        if sign * advantage <= 0:
            raise AssertionError((load, advantage))


def test_unpreloaded_spring_balance() -> None:
    for stack in (AU, SI):
        r = film.response(stack, 100)
        critical = r.critical_closure_nm
        if not 25 < critical < 30:
            raise AssertionError(critical)
        for factor in (0.9, 1.1):
            stiffness = r.pressure / (critical * factor * 1e-9)
            if r.stable(stiffness) != (factor < 1):
                raise AssertionError(stiffness)


@pytest.mark.parametrize("stack", [AU, SI])
def test_backed_gradient_at_frame_comparison(stack: film.Stack) -> None:
    left = film.response(stack, 99.999, 16)
    right = film.response(stack, 100.001, 16)
    observed = (left.pressure - right.pressure) / 2e-12
    if not math.isclose(observed, film.response(stack, 100, 16).gradient, rel_tol=1e-6):
        raise AssertionError(observed)
