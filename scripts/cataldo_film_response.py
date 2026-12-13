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
        if self.film_nm + self.backing_nm <= 0 or not math.isfinite(self.mass):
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
    return Response(scale * energy, 2 * scale * force / d, 4 * scale * slope / d**2)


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


def compare(case: tuple[float, float, bool, bool]) -> tuple[float, float, bool, bool, float | None]:
    film, back, binding, mass = case
    au = Stack("gold_drude", film, back, 19300, 2330)
    si = Stack("silicon", film, back, 2330, 2330)
    return (*case, crossing(au, si, 5, 300, binding=binding, per_mass=mass))


if __name__ == "__main__":
    cases = [
        (t, h, b, m)
        for t, h in [(10.0, 0.0), (10.0, 100.0), (100.0, 100.0), (100.0, 10000.0)]
        for b in (False, True)
        for m in (False, True)
    ]
    print("film_nm backing_nm binding per_mass bracket_root_nm")
    for row in ordered_map(compare, cases, min_items=1):
        print(*row)
