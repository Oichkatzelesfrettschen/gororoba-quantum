"""Zero-temperature Lifshitz response of identical finite stacks across vacuum.

Each stack faces the gap with a dispersive film, a finite silicon backing
and vacuum beyond it. Thicknesses use nm, mass densities use kg/m³ and
support stiffness per area uses Pa/m. The stiffness is for gap closure.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from functools import lru_cache
from typing import Any

import cataldo_plate_realism as plates
import numpy as np
from scipy.constants import c, hbar
from scipy.optimize import brentq

from parallel import ordered_map


@dataclass(frozen=True)
class Stack:
    film: str
    film_nm: float
    backing_nm: float
    film_density: float
    backing_density: float
    frame_kg_m2: float = 0.0

    def __post_init__(self) -> None:
        if self.film not in plates.PLATES:
            raise ValueError("unknown dispersion")
        dimensions = self.film_nm, self.backing_nm, self.frame_kg_m2
        densities = self.film_density, self.backing_density
        if not all(math.isfinite(x) and x >= 0 for x in dimensions) or not all(
            math.isfinite(x) and x > 0 for x in densities
        ):
            raise ValueError("invalid thickness, density or frame mass")
        if self.film_nm + self.backing_nm <= 0 or not 0 < self.mass < math.inf:
            raise ValueError("invalid stack mass")

    @property
    def mass(self) -> float:
        """Both plates and their combined frame mass per active area."""
        return 2e-9 * (self.film_nm * self.film_density + self.backing_nm * self.backing_density) + self.frame_kg_m2


@dataclass(frozen=True)
class Response:
    binding: float
    pressure: float
    gradient: float

    @property
    def critical_closure_nm(self) -> float:
        """Marginal balanced deflection of an unpreloaded linear spring at this gap."""
        return 1e9 * self.pressure / self.gradient

    def stable(self, stiffness: float) -> bool:
        """Positive linear stiffness at an assumed equilibrium with positive damping."""
        if not math.isfinite(stiffness) or stiffness < 0:
            raise ValueError("invalid stiffness")
        return stiffness > self.gradient


@lru_cache
def rule(n: int) -> tuple[Any, Any, Any]:
    if n not in (8, 12, 16):
        raise ValueError("unknown quadrature order")
    x, w = np.polynomial.legendre.leggauss(n)

    def panels(edges: Any) -> tuple[Any, Any]:
        z = np.asarray(edges, dtype=float)
        h = np.diff(z)[:, None] / 2
        return (z[:-1, None] + (1 + x) * h).ravel(), (h * w).ravel()

    k, wk = panels(plates.K_EDGES)
    s, ws = panels(plates.S_EDGES)
    return k[:, None], s, wk[:, None] * ws


def permittivity(name: str, gap: float, u: Any) -> Any:
    kind, ratios, _ = plates.plate_spec(name, str(gap))
    p = tuple(map(float, ratios))
    if kind == "lorentz":
        return p[1] + (p[0] - p[1]) / (1 + (u / p[2]) ** 2)
    if kind not in ("plasma", "drude"):
        raise ValueError("unknown dielectric model")
    rate = 2 * math.pi * p[1] if kind == "drude" else 0
    return 1 + (2 * math.pi * p[0]) ** 2 / (u * (u + rate))


def response(stack: Stack, gap: float, n: int = 12) -> Response:
    """Magnitudes in J/m² and Pa, and negative gap derivative of pressure in Pa/m."""
    if not math.isfinite(gap) or gap <= 0:
        raise ValueError("invalid gap")
    k, s, w = rule(n)
    ef = permittivity(stack.film, gap, s * k)
    eb = permittivity("silicon", gap, s * k)
    f = np.sqrt(1 + (ef - 1) * s * s)
    b = np.sqrt(1 + (eb - 1) * s * s)
    tf = np.tanh(k * f * stack.film_nm / gap)
    tb = np.tanh(k * b * stack.backing_nm / gap)
    energy = force = slope = 0.0
    for film, back in ((f, b), (f / ef, b / eb)):
        # Positive input admittances avoid a 0/0 Fresnel sum for vanishing metal.
        rear = back * (1 + back * tb) / (back + tb)
        front = film * (rear + film * tf) / (film + rear * tf)
        reflect = (1 - front) / (1 + front)
        y = reflect**2 * np.exp(-2 * k)
        if not np.all((y >= 0) & (y < 1)):
            raise ValueError("nonpassive reflection")
        energy -= float(np.sum(w * k**2 * np.log1p(-y)))
        force += float(np.sum(w * k**3 * y / (1 - y)))
        slope += float(np.sum(w * k**4 * y / (1 - y) ** 2))
    d = gap * 1e-9
    scale = hbar * c / (4 * math.pi**2 * d**3)
    values = scale * energy, 2 * scale * force / d, 4 * scale * slope / d**2
    if not all(math.isfinite(value) and value > 0 for value in values):
        raise ValueError("invalid optical response")
    return Response(*values)


def crossing(
    left: Stack, right: Stack, low: float, high: float, *, binding: bool = False, per_mass: bool = False, n: int = 12
) -> float | None:
    """One bracketed equality. Equal endpoint signs leave interior roots undecided."""
    if not 0 < low < high or not math.isfinite(high):
        raise ValueError("invalid bracket")

    def score(stack: Stack, gap: float) -> float:
        r = response(stack, gap, n)
        return (r.binding if binding else r.pressure) / (stack.mass if per_mass else 1)

    def diff(gap: float) -> float:
        return score(left, gap) - score(right, gap)

    a, b = diff(low), diff(high)
    if a == b == 0:
        raise ValueError("both endpoints coincide")
    if (a > 0 and b > 0) or (a < 0 and b < 0):
        return None
    return float(brentq(diff, low, high, xtol=1e-7))


def sample(case: tuple[float, float, int]) -> list[tuple[float, float, int, bool, bool, list[float]]]:
    film, back, n = case
    au = Stack("gold_drude", film, back, 19300, 2330)
    si = Stack("silicon", film, back, 2330, 2330)
    grid = np.geomspace(5.0, 300.0, 65)
    values = []
    for gap in grid:
        left, right = response(au, float(gap), n), response(si, float(gap), n)
        values.append((left.pressure / right.pressure, left.binding / right.binding))
    result = []
    for binding in (False, True):
        for mass in (False, True):
            scores = np.asarray(values)[:, int(binding)] - (au.mass / si.mass if mass else 1)
            roots = []
            for j in np.flatnonzero(scores[1:] * scores[:-1] < 0):
                root = crossing(au, si, float(grid[j]), float(grid[j + 1]), binding=binding, per_mass=mass, n=n)
                if root is None:
                    raise ValueError("lost bracket")
                roots.append(root)
            roots.extend(map(float, grid[scores == 0]))
            result.append((film, back, n, binding, mass, sorted(roots)))
    return result


if __name__ == "__main__":
    cases = [(t, h, n) for t, h in [(10.0, 0.0), (10.0, 100.0), (100.0, 100.0), (100.0, 10000.0)] for n in (8, 12, 16)]
    print("film_nm backing_nm nodes binding per_mass bracket_roots_nm")
    for rows in ordered_map(sample, cases, min_items=1):
        for row in rows:
            print(*row, flush=True)
