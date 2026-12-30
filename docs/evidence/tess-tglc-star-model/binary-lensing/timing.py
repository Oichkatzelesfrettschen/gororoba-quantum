"""Historical V541 Cyg gap trend and conditional extrapolation, Baroch et al. (2021)."""

import math

# Tables 6 and 4. Gap and standard error in microdays, already corrected for dN.
HISTORY = (
    (-387, 7004800, 800),
    (-129, 7011800, 1000),
    (-82, 7013900, 1000),
    (19, 7018600, 3000),
    (180, 7022500, 300),
    (395, 7029500, 3000),
)
TESS = ((513, 7032672, 81), (514, 7032794, 84))
UNIT = 0.0864
PS = 15.3378992
E = 0.4684


def fit(rows: tuple[tuple[int, int, int], ...], fixed: float | None = None) -> tuple[float, float, float, float, float]:
    weights = [(UNIT * u) ** -2 for _, _, u in rows]
    total = sum(weights)
    x = [n for n, _, _ in rows]
    y = [(v - 7000000) * UNIT for _, v, _ in rows]
    center = math.sumprod(x, weights) / total
    mean = math.sumprod(y, weights) / total
    xx = sum(w * (n - center) ** 2 for w, n in zip(weights, x, strict=True))
    xy = sum(w * (n - center) * (v - mean) for w, n, v in zip(weights, x, y, strict=True))
    return center, mean, 1 / total, xy / xx if fixed is None else fixed, 1 / xx if fixed is None else 0.0


def forecast(fixed: float | None = None) -> tuple[list[float], list[float]]:
    center, mean, var, b, vb = fit(HISTORY, fixed)
    errors = [(v - 7000000) * UNIT - mean - b * (n - center) for n, v, _ in TESS]
    sd = [math.sqrt((UNIT * u) ** 2 + var + vb * (n - center) ** 2) for n, _, u in TESS]
    print("s/orbit, error, O-C and marginal errors (s)", b, math.sqrt(vb), errors, sd)
    if fixed is None:
        print("shared forecast covariance (s^2)", var + vb * (513 - center) * (514 - center))
    return errors, sd


def near(x: float, y: float, tolerance: float) -> None:
    if not abs(x - y) < tolerance:
        raise ValueError((x, y, tolerance))


def main() -> None:
    observed, sd = forecast()
    for x, expected, sigma in zip(observed, (-32, -24), sd, strict=True):
        near(x, expected, 3)
        near(x, 0, 2 * sigma)
    for extra in ((), TESS[:1], TESS[1:], TESS):
        *_, slope, variance = fit(HISTORY + extra)
        print("added cycles", [r[0] for r in extra], slope, math.sqrt(variance))
        if not extra or len(extra) == 2:
            near(slope, 2.690 if extra else 2.745, 0.01)
            near(math.sqrt(variance), 0.049 if extra else 0.118, 0.01)

    # Edge-on tangent at omega0. dM/df at the two true anomalies.
    omega = math.radians(262.72)

    def derivative(f: float) -> float:
        return (1 - E**2) ** 1.5 / (1 + E * math.cos(f)) ** 2

    f = math.pi / 2 - omega
    classical = 0.0000392
    pa = PS / (1 - 0.0003516 / 360)
    gr = 0.0005447 * ((2.335 + 2.260) / pa) ** (2 / 3) / (1 - E**2)
    factor = pa * 86400 * (derivative(f) - derivative(f + math.pi)) / 360
    print("GR deg/orbit, tangent seconds/degree, 22-day drift", gr, factor, factor * (gr + classical) * 22 / PS)
    near(gr, 0.0003124, 0.0000012)
    for rate in (0.0, classical, classical + gr):
        residuals, _ = forecast(rate * factor)
        for error in residuals:
            if abs(error) >= 150 if rate > classical else abs(error) <= 500:
                raise ValueError((rate, error))
    for n, v, _ in HISTORY + TESS:
        a = n * PS * 86400
        b = a + v * UNIT
        common = 100 * n + 3 * n**2
        near((b + common) - (a + common), v * UNIT, 1e-5)
    print(
        "Table 9 observed minus classical, independent error approximation",
        0.000352 - classical,
        math.hypot(0.000004, 0.0000017),
    )


if __name__ == "__main__":
    main()
