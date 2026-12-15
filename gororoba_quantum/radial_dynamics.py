"""Cataldo scalar evolution, an ultrastatic family and linear material controls in SI."""

from __future__ import annotations

from dataclasses import dataclass
from math import pi, sqrt
from typing import Any

import numpy as np
from scipy.constants import G, c
from scipy.integrate import quad, solve_ivp
from scipy.linalg import eigh_tridiagonal, solve_banded


@dataclass(frozen=True)
class ScalarResult:
    origin: float
    ground: float
    branch: float
    minimum_f: float
    sampled_f: float
    first_zero: float | None
    passes_sign_screen: bool
    final: float
    balance: float


def scalar(half: int, end: float, xi: float, quartic: float, duration: float) -> ScalarResult:
    """Even positive branch and radiating time evolution of chi=r phi.

    The optical coordinate has dr/dy=t and dt/dy=3(1-t^2)^2/8.
    Use half boundary cells for the outgoing flux. The static branch
    imposes the zero-frequency limit of that finite-window condition.
    """
    if (
        type(half) is not int
        or half < 20
        or min(end, quartic, duration) <= 0
        or not np.isfinite([end, xi, quartic, duration]).all()
    ):
        raise ValueError("invalid scalar domain")
    dx = end / half
    sol = solve_ivp(
        lambda _, t: 3 * (1 - t * t) ** 2 / 8,
        (0, end),
        [0.0],
        t_eval=np.linspace(0, end, half + 1),
        rtol=1e-11,
        atol=1e-13,
    )
    if not sol.success:
        raise ArithmeticError(sol.message)
    t = np.r_[-sol.y[0, :0:-1], sol.y[0]]
    r = (3 + t * t) / (3 * (1 - t * t))
    lapse = (3 + t * t) / 4
    potential = 3 * (1 - t * t) ** 2 / (8 * r) - 4 * xi * lapse**2 / (r**3 * (3 * r + 1))
    coupling = quartic * lapse**2 / r**2
    weight = np.ones_like(t)
    weight[[0, -1]] = 0.5
    diag = 2 / dx**2 + potential
    off = -1 / dx**2 / np.sqrt(weight[1:] * weight[:-1])
    values, vectors = eigh_tridiagonal(diag, off, select="i", select_range=(0, 0))
    if values[0] >= 0:
        raise ValueError("no negative seed mode")
    mode = vectors[:, 0] / np.sqrt(weight)
    mode = mode / mode[half]
    seed = mode * sqrt(-values[0] * (weight @ mode**2) / (weight @ (coupling * mode**4)))

    def gradient(u: Any) -> Any:
        slope = np.diff(u) / dx**2
        return -np.diff(slope, prepend=0, append=0) / weight + potential * u + coupling * u**3

    # Newton continuation from a one-mode variational amplitude.
    u = seed.copy()
    for _ in range(50):
        residual = gradient(u)
        if np.max(abs(residual)) < 1e-10:
            break
        jac = np.array([np.r_[0, off], diag + 3 * coupling * u**2, np.r_[off, 0]])
        step = solve_banded((1, 1), jac, np.sqrt(weight) * residual) / np.sqrt(weight)
        scale = 1.0
        while scale > 1e-10 and (
            np.min(u - scale * step) <= 0 or np.linalg.norm(gradient(u - scale * step)) >= np.linalg.norm(residual)
        ):
            scale /= 2
        if scale <= 1e-10:
            raise ArithmeticError("lost positive branch")
        u -= scale * step
    else:
        raise ArithmeticError("static residual")
    gap = eigh_tridiagonal(diag + 3 * coupling * u**2, off, select="i", select_range=(0, 0), eigvals_only=True)[0]
    n = len(t)

    def rhs(_: float, y: Any) -> Any:
        speed = y[n : 2 * n]
        acceleration = -gradient(y[:n])
        acceleration[[0, -1]] -= 2 * speed[[0, -1]] / dx
        return np.r_[speed, acceleration, speed[0] ** 2 + speed[-1] ** 2]

    def energy(y: Any) -> float:
        field = y[:n]
        return float(
            0.5 * np.sum(np.diff(field) ** 2) / dx
            + dx * (weight @ (0.5 * y[n : 2 * n] ** 2 + 0.5 * potential * field**2 + 0.25 * coupling * field**4))
        )

    initial = np.r_[0.01 * seed, np.zeros(n + 1)]

    def factor(_: float, state: Any) -> float:
        return float(np.min(1 - xi * (state[:n] / r) ** 2))

    # Retain the diagnostic probe beyond the first failure to distinguish endpoint and history.
    run = solve_ivp(
        rhs, (0, duration), initial, events=factor, method="DOP853", max_step=0.7 * dx, rtol=1e-9, atol=1e-12
    )
    if not run.success:
        raise ArithmeticError(run.message)
    final = run.y[:, -1]
    minimum = factor(0, u)
    floor = float(np.min(1 - xi * (run.y[:n] / r[:, None]) ** 2))
    zero = float(run.t_events[0][0]) if len(run.t_events[0]) else None
    return ScalarResult(
        float(u[half]),
        float(values[0]),
        float(gap),
        minimum,
        floor,
        zero,
        minimum > 0 and floor > 0 and zero is None,
        float(final[half]),
        energy(final) + final[-1] - energy(initial),
    )


@dataclass(frozen=True)
class Geometry:
    radius: float
    width: float
    null_integral: float
    transverse: float
    tension: float


def ultrastatic(radius: float, width: float, speed: float, length: float) -> Geometry:
    """r=a+sqrt(s²+b²)-b. Null integral is dimensionless in units of 1/a."""
    if not np.isfinite([radius, width, speed, length]).all() or min(radius, width, length) <= 0 or not 0 <= speed < c:
        raise ValueError("invalid geometry")

    def density(angle: float) -> float:
        return 4 * radius * width * np.sin(angle) ** 2 / (width + (radius - width) * np.cos(angle)) ** 2

    demand, error = quad(density, 0, pi / 2, epsabs=1e-11, epsrel=1e-11)
    if error > 1e-8:
        raise ArithmeticError("null integral")
    return Geometry(
        radius,
        width,
        demand,
        length * speed**2 / (radius * width * (1 - (speed / c) ** 2)),
        c**4 / (8 * pi * G * radius**2),
    )


def modulus(temperature: float) -> float:
    """NIST 6061-T6 Young modulus fit in Pa, 2 through 295 K. Static response only."""
    if not 2 <= temperature <= 295:
        raise ValueError("outside NIST fit")
    return float(
        1e9
        * np.polynomial.polynomial.polyval(
            temperature, [77.71221, 0.01030646, -0.0002924100, 8.993600e-7, -1.070900e-9]
        )
    )


def brake(initial: float, target: float, acceleration: float, clearance: float) -> float:
    """Initial distance to throat for constant Newtonian deceleration in a flat approach."""
    if (
        not np.isfinite([initial, target, acceleration, clearance]).all()
        or not 0 < target <= initial < 0.01 * c
        or min(acceleration, clearance) <= 0
    ):
        raise ValueError("invalid approach")
    return clearance + (initial - target) * (initial + target) / (2 * acceleration)


def payload(
    geometry: Geometry, speed: float, length: float, temperature: float, density: float, thrust_gradient: float
) -> tuple[float, float]:
    """Return peak local tidal rate and formal center strain for an axial rod transverse to travel."""
    if not np.isfinite([speed, length, density, thrust_gradient]).all() or density <= 0:
        raise ValueError("invalid material")
    tide = ultrastatic(geometry.radius, geometry.width, speed, length).transverse / length
    sound = sqrt(modulus(temperature) / density)
    if tide == 0:
        return tide, thrust_gradient * length**2 / (8 * sound**2)
    # Transverse geodesic deviation stretches for positive r''. Stay below the first static pole.
    z = sqrt(tide) * length / (2 * sound)
    if z >= pi / 2:
        raise ValueError("elastic pole")
    return tide, float((1 + thrust_gradient / tide) * 2 * np.sin(z / 2) ** 2 / np.cos(z))


def transfer(
    radius: float,
    width: float,
    speed: float,
    length: float,
    elapsed: float,
    temperature: float,
    density: float,
    mass: float,
    exhaust: float,
    deceleration: float,
) -> tuple[float, float, float, float]:
    """Local transverse two-mass approximation with an ideal axial rocket in the low-speed limit.

    The lossless dynamic spring extrapolates the static modulus.
    Both endpoints shed mass equally. Each exhaust element leaves with forward
    velocity v + exhaust in the inertial frame. The spring constant stays
    fixed as propellant leaves. Return strain, mass, speed and momentum defect.
    """
    geo = ultrastatic(radius, width, speed, length)
    if (
        not np.isfinite([elapsed, density, mass, exhaust, deceleration]).all()
        or min(density, mass, exhaust, elapsed) <= 0
        or deceleration < 0
        or speed < elapsed * deceleration
        or speed + exhaust >= 0.01 * c
    ):
        raise ValueError("invalid low-speed burn")
    stiffness = mass * modulus(temperature) / (density * length**2)

    def rhs(_: float, state: Any) -> Any:
        extension, rate, remaining, velocity, _ = state
        size = length + extension
        if remaining <= 0 or size <= 0:
            raise ValueError("invalid mass or length")
        tide = velocity**2 / ((1 - (velocity / c) ** 2) * geo.radius * geo.width)
        loss = remaining * deceleration / exhaust
        acceleration = tide * size - 4 * stiffness * extension / remaining - G * remaining / size**2
        return [rate, acceleration, -loss, -deceleration, loss * (velocity + exhaust)]

    def limit(_: float, state: Any) -> float:
        return float(0.001 - abs(state[0] / length))

    vars(limit)["terminal"] = True
    solution = solve_ivp(
        rhs,
        (0, elapsed),
        [0.0, 0.0, mass, speed, 0.0],
        events=limit,
        rtol=1e-10,
        atol=[1e-17, 1e-14, 1e-11, 1e-12, 1e-10],
        method="DOP853",
        max_step=length / sqrt(modulus(temperature) / density) / 16,
    )
    if solution.status != 0:
        raise ArithmeticError("trajectory leaves integration or strain envelope")
    extension, _, remaining, velocity, momentum = solution.y[:, -1]
    return extension / length, remaining, velocity, remaining * velocity + momentum - mass * speed
