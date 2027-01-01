"""Replay published joint medians and synthetic controls. No parameter inference."""

import hashlib
import math
import struct
import sys
from pathlib import Path

GM, C, RS, AU = 1.3271244e20, 299792458.0, 6.957e8, 149597870700.0
# Kawahara et al. Table 1. Days, solar masses and radii, eccentricity,
# absolute tilt from edge-on in degrees, mas, ppm, marginal radius endpoints.
ROWS = (
    (79.603105, 1.076, 0.637, 0.937, 0.01224, 0.0045, 0.359, 8.145, 1030.0, 0.869, 1.0, 0.01168, 0.01283),
    (21.705295, 1.390, 1.040, 1.612, 0.00763, 0.0069, 0.622, 4.328, 302.0, 1.522, 1.706, 0.00692, 0.00834),
)


def check(ok: bool, label: str) -> None:
    if not ok:
        raise ValueError(label)


def pulse(area: float, r: float, w: float, eta: float = 1.0, fraction: float = 1.0) -> float:
    return 1e6 * fraction * (eta * area - w * w) / (r * r)


def binary(i: int) -> None:
    days, m, n, r, w, e, tilt, parallax, peak, lo, hi, small, big = ROWS[i]
    period = days * 86400
    a = math.cbrt(GM * (m + n) * (period / (2 * math.pi)) ** 2)
    primary = a * n / (m + n)
    rv = 2 * math.pi * primary * math.cos(math.radians(tilt)) / (period * math.sqrt(1 - e * e) * 1000)
    reflex = primary / AU * parallax
    area = 8 * GM * n * a / (C * RS) ** 2
    signal = pulse(area, r, w)
    # Invert exactly for the attainable eta interval at a fixed positive peak.
    low = (peak * 1e-6 * lo**2 + small**2) / area
    high = (peak * 1e-6 * hi**2 / 0.8 + big**2) / area
    print(i + 5, "au, ppm, km/s, mas, eta range", a / AU, signal, rv, reflex, low, high)
    check(abs(signal / peak - 1) < 0.15 and abs(rv - (22.02, 43.92)[i]) < 0.1, "pulse or RV")
    check(abs(reflex - (1.312, 0.379)[i]) < 0.01 and low < high, "reflex or profile")
    check(pulse(area, r, w, -1) < pulse(area, r, w, 0) < 0 < signal, "signs")
    check(
        math.isclose(pulse(area, lo, small, low), peak) and math.isclose(pulse(area, hi, big, high, 0.8), peak),
        "bounds",
    )


def cancellation() -> None:
    w = 0.012
    a = (C * RS * w) ** 2 / (8 * GM * 0.6)
    p = 2 * math.pi * math.sqrt(a**3 / (GM * 1.6))
    values = [pulse(8 * GM * 0.6 * a * x / (C * RS) ** 2, 1.0, w) for x in (0.5, 1.0, 2.0)]
    print("critical au, days, ppm", a / AU, p / 86400, values)
    check(abs(a / AU - 0.06573) < 0.001 and abs(p / 86400 - 4.866) < 0.01, "critical orbit")
    check(all(abs(x - y) < 1e-8 for x, y in zip(values, (-72.0, 0.0, 144.0), strict=True)), "crossing")

    def photo(mass_ratio: float, flux_ratio: float) -> float:
        return abs(mass_ratio / (1 + mass_ratio) - flux_ratio / (1 + flux_ratio))

    equal_mass_a = math.cbrt(GM * 2 * (p / (2 * math.pi)) ** 2)
    check(math.pi * equal_mass_a / p > 0, "edge-on equal-mass RV")
    check(photo(1, 1) == 0 and photo(1, 0) == 0.5 and photo(0.6, 1) > 0, "photocenter")


def controls() -> None:
    # Two synthetic pixels, four times, per-pixel offsets, inverse variances.
    def residual(row: list[float]) -> list[float]:
        weights = [1.0, 2.0, 2.0, 1.0]
        mu = math.sumprod(row, weights) / sum(weights)
        return [(x - mu) * math.sqrt(w) for x, w in zip(row, weights, strict=True)]

    t = residual([0, 1, 1, 0])
    zeros = [0.0] * 4
    s = t + zeros
    power = math.sumprod(s, s)

    def fit(v: list[float]) -> float:
        return max(0.0, math.sumprod(s, v)) / math.sqrt(power * math.sumprod(v, v))

    scores = [
        fit(v)
        for v in (s, [-x for x in s], residual([0, 1, 0.25, 0.1]) + zeros, residual([0, 0, 1, 1]) + zeros, zeros + t)
    ]
    print("pulse, dip, flare, phase, offset", scores)
    check(math.isclose(scores[0], 1.0) and max(scores[1:]) < 0.99 and scores[1] == scores[4] == 0, "controls")

    # Unit-normalized derivatives in eta and mass at eta=mass=1.
    def determinant(u: list[float], v: list[float]) -> float:
        return math.sumprod(u, u) * math.sumprod(v, v) - math.sumprod(u, v) ** 2

    rv = s + [1.0]
    lens = s + [0.0]

    def remove(v: list[float], nuisance: list[float]) -> list[float]:
        coefficient = math.sumprod(v, nuisance) / math.sumprod(nuisance, nuisance)
        return [x - coefficient * y for x, y in zip(v, nuisance, strict=True)]

    projected = remove(s, [2 * x for x in s])
    check(remove(s, zeros + t) == s and power > 0, "orthogonal nuisance")
    check(determinant(s, s) == 0 and math.isclose(determinant(lens, rv), power), "independent velocity")
    check(determinant(projected + [0.0], projected + [1.0]) == 0, "floating dilution")


def sector(path: Path) -> None:
    data = path.read_bytes()
    # Only the pinned LC file. Its first binary table starts at FITS block 7.
    check(
        hashlib.sha256(data).hexdigest() == "725720d0229b32af5d89f0c3ec7346bc590eb0462982f7567fc2ccba98f6d40c",
        "LC digest",
    )
    cards = {data[i : i + 8].strip(): data[i + 10 : i + 30].strip() for i in range(0, 19120, 80)}
    check(cards[b"TICID"] == b"382044802" and cards[b"SECTOR"] == b"39", "identity")
    check(cards[b"NAXIS1"] == b"100" and cards[b"NAXIS2"] == b"4024", "shape")
    rows = struct.iter_unpack(">d24xf4xi56x", data[20160 : 20160 + 402400])
    times = [t for t, f, q in rows if not q and math.isfinite(t) and math.isfinite(f)]
    check(len(times) >= 500 and max(times) - min(times) >= 15, "coverage")
    print("finite quality-zero rows, span (d)", len(times), max(times) - min(times))


if __name__ == "__main__":
    binary(0)
    binary(1)
    cancellation()
    controls()
    if len(sys.argv) == 2:
        sector(Path(sys.argv[1]))
    else:
        check(len(sys.argv) == 1, "expected one LC or no arguments")
        print("sector skipped: supply pinned LC")
