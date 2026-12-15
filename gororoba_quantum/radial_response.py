"""One-fermion-loop controls in units of radius, with hbar=c=1.

The exact product-space subtraction and the finite optical Wilson chain
answer different questions. The chain Hessian retains its regulator.
"""

from __future__ import annotations

from dataclasses import dataclass
from math import isfinite, log, pi
from typing import Any

import numpy as np
from scipy.constants import alpha
from scipy.special import digamma, roots_legendre

from parallel import ordered_map


def polarization(flux: int, mass: float, momentum: float, frequency: complex, order: int = 128) -> complex:
    """Retarded longitudinal form factor on flat 1+1 times a unit sphere.

    A magnetic monopole contributes n zero modes and two towers at
    eigenvalues squared j(j+n), each with multiplicity 2j+n. The flat
    zero-momentum reference fixes the charge subtraction.
    """
    if (
        type(flux) is not int
        or flux < 0
        or not mass > 0
        or not frequency.imag > 0
        or type(order) is not int
        or not 8 <= order <= 1024
    ):
        raise ValueError("positive mass, retarded frequency and nonnegative integral flux required")
    if not all(map(isfinite, (mass, momentum, frequency.real, frequency.imag))):
        raise ValueError("nonfinite momentum or mass")
    previous = _rule(flux, mass, momentum, frequency, order)
    while order < 4096:
        order *= 2
        current = _rule(flux, mass, momentum, frequency, order)
        if abs(current - previous) <= 1e-12 + 1e-9 * abs(current):
            return current
        previous = current
    raise ArithmeticError("unresolved angular form factor quadrature")


def _rule(flux: int, mass: float, momentum: float, frequency: complex, order: int) -> complex:
    x, weights = roots_legendre(order)
    t = (1 - x * x) / 4
    z = mass**2 + t * (momentum**2 - frequency**2)
    a = (flux + np.sqrt(flux**2 - 4 * z + 0j)) / 2
    b = z / a
    density = flux / z - 2 * (digamma(1 + a) + digamma(1 + b)) + 4 * log(mass)
    return complex(alpha / (2 * pi) * (weights @ (t * density)))


def curvature_bounds(u: tuple[float, float], v: tuple[float, float]) -> tuple[tuple[float, float], tuple[float, float]]:
    """Independent intervals for effective action densities on (1,0) and (1,1) product curvatures.

    Both densities must already exclude lower-order terms, nonlocal pieces
    and the Euler contribution in a common scheme.
    """
    if not all(map(isfinite, (*u, *v))) or u[0] > u[1] or v[0] > v[1]:
        raise ValueError("ordered finite calibration intervals required")
    return ((v[0] - 2 * u[1]) / 8, (v[1] - 2 * u[0]) / 8), (u[0] - v[1] / 4, u[1] - v[0] / 4)


@dataclass(frozen=True)
class Channel:
    """Optical mesh on a finite interval with open ends. Modes use a zero Fermi level."""

    sites: int
    half_length: float
    mass: float
    flux: int
    level: int
    sign: int
    bias: float = 0.0
    redshift: float = 0.0

    def operators(self, deformation: float = 0.0, phase: float = 0.0) -> tuple[Any, ...]:
        if type(self.sites) is not int or self.sites < 5 or self.half_length <= 0 or self.mass <= 0:
            raise ValueError("invalid radial mesh")
        if (
            type(self.flux) is not int
            or self.flux < 0
            or type(self.level) is not int
            or self.level < 0
            or self.sign not in (-1, 1)
        ):
            raise ValueError("invalid angular channel")
        if self.level == 0 and (self.flux == 0 or self.sign < 0):
            raise ValueError("absent zero mode")
        if not all(map(isfinite, (self.mass, self.half_length, self.bias, self.redshift, deformation, phase))):
            raise ValueError("nonfinite channel")
        x = np.linspace(-self.half_length, self.half_length, self.sites)
        dx = x[1] - x[0]
        r = np.hypot(1, x)
        lapse = np.exp(-self.redshift / r)
        angular = self.sign * np.sqrt(self.level * (self.level + self.flux))
        profile = np.exp(-x * x)
        mu = lapse * angular / r * np.exp(-deformation * profile)
        sx = np.array([[0, 1], [1, 0]])
        sy = np.array([[0, -1j], [1j, 0]])
        sz = np.diag([1, -1])
        onsite = np.kron(np.diag(lapse * self.mass + 1 / dx), sz) + np.kron(np.diag(mu), sy)
        onsite = onsite + np.kron(np.diag(self.bias * profile), np.eye(2))
        # Angular deformation, electric potential and two separated optical probes.
        metric = np.kron(np.diag(-mu * profile), sy)
        contact = np.kron(np.diag(mu * profile**2), sy)
        potential = np.kron(np.diag(profile), np.eye(2))
        left = np.kron(np.diag(np.exp(-4 * (x + 1) ** 2) * (x < 0)), np.eye(2))
        right = np.kron(np.diag(np.exp(-4 * (x - 1) ** 2) * (x > 0)), np.eye(2))
        link = np.diff(profile)
        hop = np.kron(np.diag(np.exp(1j * phase * link), 1), (-1j * sx - sz) / (2 * dx))
        first = 1j * np.repeat(np.r_[link, 0], 2)[:, None] * hop
        second = -np.repeat(np.r_[link**2, 0], 2)[:, None] * hop
        return (
            onsite + hop + hop.conj().T,
            np.stack([metric, potential, left, right, first + first.conj().T]),
            contact,
            second + second.conj().T,
        )

    def energy(self, deformation: float = 0.0, phase: float = 0.0) -> float:
        values = np.linalg.eigvalsh(self.operators(deformation, phase)[0])
        return float(values[values < 0].sum())

    def response(self, z: complex) -> tuple[Any, Any]:
        """Hessian ordered by areal deformation, bias, left, right, pure gauge link."""
        if not np.isfinite(z) or z.imag < 0 or (z.imag == 0 and z.real != 0):
            raise ValueError("use upper half plane or static limit")
        H, ops, second, link = self.operators()
        values, U = np.linalg.eigh(H)
        if np.min(abs(values)) < 1e-10 or not values[0] < 0 < values[-1]:
            raise ValueError("unresolved Fermi surface")
        filled = values < 0
        sea = U[:, filled]
        delta = (values[~filled][None, :] - values[filled][:, None]).ravel()
        vertices = (sea.conj().T @ ops @ U[:, ~filled]).reshape(len(ops), -1)
        response = (vertices / (z - delta)) @ vertices.conj().T - (vertices.conj() / (z + delta)) @ vertices.T
        contact = np.zeros_like(response)
        contact[0, 0] = np.trace(sea.conj().T @ second @ sea)
        contact[-1, -1] = np.trace(sea.conj().T @ link @ sea)
        return response + contact, contact


def _mode(job: tuple[Channel, complex]) -> Any:
    channel, z = job
    return (2 * channel.level + channel.flux) * channel.response(z)[0]


def tower(mesh: Channel, cutoff: int, z: complex) -> Any:
    """Sum through cutoff, including the unpaired magnetic zero modes exactly once."""
    from dataclasses import replace

    if type(cutoff) is not int or cutoff < 1:
        raise ValueError("at least one excited angular level required")
    jobs = [
        (replace(mesh, level=j, sign=sign), z)
        for j in range(cutoff + 1)
        for sign in (1, -1)
        if j or (mesh.flux and sign == 1)
    ]
    return np.sum(ordered_map(_mode, jobs, min_items=1), axis=0)


def gauss(mesh: Channel) -> float:
    """Positive electric stiffness of the Gaussian potential in optical distance.

    The electric background vanishes. Bias couples to the fermions as a
    prescribed probe. The calculation excludes its generating apparatus.
    """
    if (
        type(mesh.sites) is not int
        or mesh.sites < 5
        or not 0 < mesh.half_length < float("inf")
        or not isfinite(mesh.redshift)
    ):
        raise ValueError("invalid optical mesh")
    x = np.linspace(-mesh.half_length, mesh.half_length, mesh.sites)
    midpoint = (x[1:] + x[:-1]) / 2
    radius = np.hypot(1, midpoint)
    lapse = np.exp(-mesh.redshift / radius)
    gradient = np.diff(np.exp(-(x**2))) / np.diff(x)
    return float(4 * pi * np.sum(np.diff(x) * (radius * gradient / lapse) ** 2))


def screened(kernel: Any, inverse: float, charge: float) -> complex:
    """Eliminate the Gaussian potential via D A = e (K10 strain + e K11 A).

    Frequency enters the retarded matter kernel. The bare scalar
    potential enforces the instantaneous Gauss constraint.
    """
    if not 0 < inverse < float("inf") or not isfinite(charge) or not np.isfinite(kernel).all():
        raise ValueError("nonfinite response")
    denominator = inverse - charge**2 * kernel[1, 1]
    if abs(denominator) <= 1e-12 * max(1.0, abs(inverse), abs(charge**2 * kernel[1, 1])):
        raise ValueError("unresolved projected photon pole")
    return complex(kernel[0, 0] + charge**2 * kernel[0, 1] * kernel[1, 0] / denominator)
