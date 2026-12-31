"""Which causes of the change by the pulses meet the readings of 151, and whether they could feign 109. Exploratory.

In the job of 2026-12-31 a pair of pulses right behind each cz changes the turn of qubit 151. Causes are fitted to the
six turns with rests and to the difference along z between "flip" and "plain", for each state of the neighbor:

  axis     a pulse that starts in the instant a cz ends turns about an axis that is off by one angle in the plane;
  shift    the frequency is off behind the cz and fades, by 1/e in 1 to 25 dt, also during the pulses;
  no gate  as "axis", with gates that turn as in a row. If it met 109, no change of the gate would be needed there.

All hold a turn of the waits that fades in 15 to 600 dt, in "no gate" from 1 dt on; the first two also hold a turn of
the gate after each of the two rests. So they have five, six and three numbers for seven readings. Pulses last 8 dt,
even or raised-cosine; relaxation follows the calibration. No gate recomputes this record: it takes a minute.

    "$PYTHON" -B docs/evidence/kingston-cz-rest/causes.py
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any

import numpy as np
import pulses
from scipy.optimize import least_squares

OUT = Path(__file__).with_suffix(".json")
SX, STEPS = 8, 16
GATE = {151: 20, 109: 17}  # dt
LIVES = {151: (330e-6 / 4e-9, 238e-6 / 4e-9), 109: (191e-6 / 4e-9, 59e-6 / 4e-9)}  # T1 and T2 in dt, as calibrated
ARMS = (("plain", 70), ("flip", 70), ("plain", 310), ("flip", 310), ("early", 310), ("late", 310))
Array = np.ndarray
Fades = list[tuple[float, float]]  # turn in rad and time in dt of each shift behind a cz


def about_z(turn: float) -> Array:
    c, s = math.cos(turn), math.sin(turn)
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.0]])


def about_x(turn: float) -> Array:
    c, s = math.cos(turn), math.sin(turn)
    return np.array([[1.0, 0, 0], [0, c, -s], [0, s, c]])


def relaxed(turn: Array, time: float, lives: tuple[float, float]) -> Array:
    """The turn followed by the relaxation of its time, as a map of (x, y, z, 1)."""
    flat, up = math.exp(-time / lives[1]), math.exp(-time / lives[0])
    out = np.eye(4)
    out[:3, :3] = np.diag([flat, flat, up]) @ turn
    out[2, 3] = 1 - up
    return out


def end(
    center: int, arm: str, bit: int, rest: int, gate: float, fades: Fades, axis: float, offset: float, shape: str
) -> Array:
    """Bloch vector after seven cz with their waits."""
    lives = LIVES[center]

    def turn(since: float, till: float) -> float:
        return offset * (till - since) + sum(a * (math.exp(-since / t) - math.exp(-till / t)) for a, t in fades)

    places = (np.arange(STEPS) + 0.5) / STEPS
    drive = 1 - np.cos(2 * math.pi * places) if shape == "raised cosine" else np.ones(STEPS)
    drive = math.pi * drive / drive.sum()

    def pulse(since: float, sign: int) -> Array:
        out = np.eye(3)
        for n in range(STEPS):
            a, b = since + n * SX / STEPS, since + (n + 1) * SX / STEPS
            middle = (a + b) / 2
            out = about_z(turn(middle, b)) @ about_x(sign * drive[n]) @ about_z(turn(a, middle)) @ out
        return about_z(axis) @ out @ about_z(-axis) if since == 0 else out

    whole = relaxed(about_z(gate + math.pi * bit), GATE[center], lives)
    starts = {"flip": (0, rest - SX), "early": (0, SX), "late": (rest - 2 * SX, rest - SX)}.get(arm, ())
    now = 0
    for start, sign in zip(starts, (1, -1), strict=False):
        whole = relaxed(pulse(start, sign), SX, lives) @ relaxed(about_z(turn(now, start)), start - now, lives) @ whole
        now = start + SX
    whole = relaxed(about_z(turn(now, rest)), rest - now, lives) @ whole
    return np.asarray((np.linalg.matrix_power(whole, pulses.GATES) @ np.array([0.95, 0, 0, 1.0]))[:3])


def fitted(center: int, site: pulses.Site, bit: int, cause: str, shape: str) -> dict[str, Any]:
    seen = {arm: site.turn(*arm, bit, pulses.PASSES) for arm in ARMS}
    still = site.phase("stillplain", bit, 0, 310, pulses.PASSES)[0] - site.phase("row", bit, 0, 0, pulses.PASSES)[0]
    row = site.turn("row", 0, bit, pulses.PASSES)[0]
    offset = math.remainder(still, 2 * math.pi) / (pulses.GATES * 310)
    heights = [site.point((arm, bit, pulses.GATES, 310, "z"), pulses.PASSES) for arm in ("plain", "flip")]
    rise, error = heights[1][0] - heights[0][0], math.hypot(heights[0][1], heights[1][1])

    def model(q: Array) -> tuple[dict[tuple[str, int], float], float]:
        gates, slow, first = (
            {70: q[0], 310: q[1]} if cause != "no gate" else dict.fromkeys((70, 310), row / pulses.GATES),
            (q[2], math.exp(q[3])),
            q[4],
        )
        fades = [slow] if cause != "shift" else [slow, (first, math.exp(q[5]))]
        axis = first if cause != "shift" else 0.0
        turns, z = {}, {}
        for arm, rest in ARMS:
            full = end(center, arm, bit, rest, gates[rest], fades, axis, offset, shape)
            bare = end(center, arm, 0, rest, 0.0, [], 0.0, offset, shape)
            turns[arm, rest] = math.atan2(full[1], full[0]) - math.atan2(bare[1], bare[0]) - math.pi * bit
            z[arm, rest] = float(full[2])
        return turns, z["flip", 310] - z["plain", 310]

    def misses(q: Array) -> list[float]:
        turns, z = model(q)
        out = [math.remainder(turns[arm] - t, 2 * math.pi) / math.sqrt(v) for arm, (t, v) in seen.items()]
        return [*out, (z - rise) / error]

    low, high = [-1, -1, -1, math.log(15), -1], [1, 1, 1, math.log(600), 1]
    starts = [[0.15, 0.15, 0.05, math.log(60), first] for first in (-0.03, 0.03)]
    if cause == "no gate":
        low[3] = 0.0
        starts = [[0, 0, size, math.log(t), a] for size in (-0.05, 0.05) for t in (3, 100) for a in (-0.03, 0.03)]
    if cause == "shift":
        low, high = [*low, 0.0], [*high, math.log(25)]
        starts = [[0.2, 0.2, 0.05, math.log(60), -0.06, math.log(t)] for t in (2, 5, 10, 20)]
    best = min((least_squares(misses, s, bounds=(low, high)) for s in starts), key=lambda f: float(f.cost))
    return {
        "chi2": round(2 * float(best.cost), 1),
        "of_it_along_z": round(misses(best.x)[-1] ** 2, 1),
        "along_z_flip_less_plain": {
            "model": round(model(best.x)[1], 3),
            "seen": round(rise, 3),
            "error": round(error, 3),
        },
        "rad_a_gate": round(float(best.x[4]), 3),
        "at_a_bound": bool(np.any(best.active_mask)),
        "gates_add": round(pulses.GATES * float(best.x[1]) - row, 2) if cause != "no gate" else 0.0,
        "waits_add": round(pulses.GATES * float(best.x[2]), 2),
        "waits_fade_in_dt": round(math.exp(best.x[3])),
    } | ({"fades_in_dt": round(math.exp(best.x[5]), 1)} if cause == "shift" else {})


def main() -> int:
    sites = pulses.loaded()[0]
    found = {
        f"{center}, neighbor in {bit}": {
            cause: {shape: fitted(center, sites[center], bit, cause, shape) for shape in ("raised cosine", "even")}
            for cause in causes
        }
        for center, causes in ((151, ("axis", "shift")), (109, ("axis", "no gate")))
        for bit in (0, 1)
    }
    text = json.dumps(
        {"schema": "kernel-cz-rest-causes-v1", "status": "exploratory", "run": pulses.RUN.name, "fits": found}, indent=1
    )
    OUT.write_text(text + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
