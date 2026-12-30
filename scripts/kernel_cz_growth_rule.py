"""How the turn of qubit 151 grows with the number of cz with qubit 138 in a row, and what makes the first gates differ.

The circuits are those of gororoba_quantum/kernel_cz_growth.py. T(n) is the turn of the center after n cz against none,
followed from count to count, less the turn at rest for the same time. Each state of the neighbor is read alone, and a
reading holds if it holds in both. The verdict is the first that applies:

  void       the planted angle comes back more than TOLERANCE off, a qubit of the star reads a prepared bit right in
             less than ASSIGNED of the shots, or in a circuit the neighbor reads as prepared in fewer than LEAST_KEPT of
             the shots;
  end        a wait between the last cz and the reading pulse changes the turn by one amount of at least LEAST_TAIL,
             after one cz at every wait and after seven: it belongs to the pulse behind the gate, or to a ringing of
             each
             gate that ends within 33 dt;
  swings     after one cz the center turns on by at least LEAST_TAIL while it waits, and comes back by as much: an
             exchange with something outside the qubit;
  fades      it turns on by as much and does not come back in the waits read: a shift of the frequency that outlasts the
             gate, or an exchange that is slow or falls on the waits;
  equal      one turn about z, repeated, fits x, y and z of the whole row: chi squared at most MOST_CHI2;
  one gate   one rotation about any axis, repeated, fits them;
  void       a mean along x and y is shorter than LEAST_LENGTH, so that a turn has no value;
  uneven     T(n) follows no law b n + a (1 - k^n), one turn of every gate and one that dies away at one rate: chi
             squared above MOST_UNEVEN, in either state;
  start      after a wait of 310 or of 2170 dt before the first of 7 cz a part of at least LEAST_TAIL of the turn
             that comes once is gone, in both states: the effect belongs to what ends at the first gate, the pulse
             before it or the reset before that;
  recovers   with a wait of 310 dt behind each gate, 7 cz turn at least HALF of the way from T(7) to 7 T(1);
  lasts      they turn at most FIFTH of that way;
  open       else, where the two states differ, where T(7) and 7 T(1) lie closer than LEAST_WAY, or where a whole turn
             more or less gives a second share between -0.3 and 1.3.

An earlier verdict can stand before a later one that also holds; "signs" lists all that hold in both states.

The part of T that comes once, (4 T(4) - T(16))/3 up to 2 pi/3, is reported beside it: 0.59 and 0.38 on 2026-12-29.

Usage: "$PYTHON" scripts/kernel_cz_growth_rule.py RUN [--out FILE | --check FILE]
       "$PYTHON" scripts/kernel_cz_growth_rule.py --simulate [--out FILE | --check FILE]
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import sys
from collections.abc import Callable
from pathlib import Path
from typing import Any, NamedTuple

import numpy as np
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "gororoba_quantum")]
import kernel_echo_frames_rule as first_rule  # noqa: E402

import kernel_cz_growth as family  # noqa: E402
import parallel  # noqa: E402
import qrng_seeds  # noqa: E402

Array = np.ndarray[Any, np.dtype[Any]]
Point = tuple[float, float]  # a mean and its standard error
TOLERANCE, LEAST_LENGTH, ASSIGNED = 0.1, 0.1, first_rule.ASSIGNED
LEAST_KEPT = 0.8
MOST_CHI2 = 60.0  # of 26 readings by 5 or 7 numbers; chance reaches it in about 1 of 100,000
HALF, FIFTH, LEAST_WAY = 0.5, 0.2, 0.3
LEAST_TAIL = 0.15  # rad, 5 errors
MOST_UNEVEN = 30.0  # of 9 readings by 4 numbers; chance reaches it in about 1 of 70,000
STEP = 2 * math.pi / 3
SIM_SEED = "qrng:docs/evidence/anu_qrng/draw-2026-12-25T163723Z.json#969"
TRIALS = 40
ROW, MANY = family.ROW, family.ROW[-1]
INDEX = np.arange(2**family.WIRES)


def least_kept(counts: dict[str, Array]) -> float:
    """Least share of shots whose neighbor reads as prepared, over all circuits that read the center."""
    shares = []
    for kind, bit, repeats, rest, axes in family.rows():
        if kind == "partner":
            continue
        right = INDEX >> family.TARGET & 1 == bit
        laws = [counts[family.name_of(kind, bit, repeats, rest, axis)] for axis in axes]
        shares += [float(law[right].sum() / max(law.sum(), 1)) for law in laws]
    return min(shares)


def right_of(counts: dict[str, Array], wire: int) -> Point:
    """Share of right readings of wire prepared in 0 and in 1."""
    laws = [counts[f"{family.READ}-{bit}-c0"] for bit in (0, 1)]
    zero, one = (float(law[INDEX >> wire & 1 == bit].sum() / law.sum()) for bit, law in enumerate(laws))
    return zero, one


def mean(counts: dict[str, Array], kind: str, bit: int, repeats: int, rest: int, axis: str) -> Point:
    """Mean of the turned qubit over the shots whose other qubit reads as prepared, with its readout taken off."""
    turned, other = (family.TARGET, 0) if kind == "partner" else (0, family.TARGET)
    zero, one = right_of(counts, turned)
    scale = max(zero + one - 1, 1e-9)
    law = counts[family.name_of(kind, bit, repeats, rest, axis)]
    law = np.where(INDEX >> other & 1 == bit, law, 0)
    kept = max(float(law.sum()), 1.0)
    raw = float((law * (1 - 2 * (INDEX >> turned & 1))).sum()) / kept
    return (raw - (zero - one)) / scale, math.sqrt(max(1 - raw**2, 1 / kept) / kept) / scale


def plane(counts: dict[str, Array], kind: str, bit: int, repeats: int, rest: int = 0) -> tuple[complex, float]:
    """The mean in the plane of x and y, and an error of its angle that is never too small."""
    x, y = (mean(counts, kind, bit, repeats, rest, axis) for axis in "xy")
    # An ideal cz with the other qubit in 1 is a Z on this one, half a turn that belongs to the gate.
    ideal = -1 if bit and repeats % 2 and kind not in ("wait", "outer") else 1
    point = ideal * complex(x[0], y[0])
    laws = [counts[family.name_of(kind, bit, repeats, rest, axis)] for axis in "xy"]
    prepared = INDEX >> (0 if kind == "partner" else family.TARGET) & 1 == bit
    kept = max(min(float(law[prepared].sum()) for law in laws), 1.0)
    return point, 1 / (max(abs(point), 1e-9) * math.sqrt(0.9 * kept))


def angle(point: complex, zero: complex, near: float = 0.0) -> float:
    """Turn from zero to point, by the count of whole turns that lies nearest to near."""
    turn = float(np.angle(point / zero))
    return turn + 2 * math.pi * round((near - turn) / (2 * math.pi))


class Row:
    """The row of one state of the neighbor, and how far many trial gates at once miss it.

    A trial q holds the rotation vector of a gate, its loss, and length, angle and z of the start. The model turns the
    start n times by the ideal gate followed by that rotation, one turn by n times the angle about one axis.
    """

    def __init__(self, counts: dict[str, Array], bit: int) -> None:
        start, self.start_error = plane(counts, "row", bit, 0)
        self.bit, self.tipped = bit, mean(counts, "row", bit, 0, 0, "z")
        frame = np.exp(-1j * np.angle(start))
        self.counts = np.array(ROW[1:], dtype=float)
        seen, errors = [], []
        for n in ROW[1:]:
            x, y, z = (mean(counts, "row", bit, n, 0, axis) for axis in "xyz")
            # mean() keeps the half turn of an ideal gate, which the model plays too.
            turned = complex(x[0], y[0]) * frame
            seen.append([turned.real, turned.imag, z[0]])
            errors.append([max(x[1], y[1])] * 2 + [z[1]])
        self.seen, self.errors = np.array(seen), np.array(errors)

    def misses(self, q: Array) -> Array:
        """One line of 26 misses, in standard errors, for each line of q."""
        size = np.linalg.norm(q[:, :3], axis=1)
        x, y, z = (q[:, :3] * (np.sinc(size / (2 * math.pi)) / 2)[:, None]).T
        w = np.cos(size / 2)
        if self.bit:  # the quaternion times that of half a turn about z
            w, x, y, z = -z, y, -x, w
        along = np.stack([x, y, z], axis=1)
        sine = np.linalg.norm(along, axis=1)
        axis = np.where(sine[:, None] > 1e-12, along / np.maximum(sine, 1e-300)[:, None], [0.0, 0.0, 1.0])
        turn = (2 * np.arctan2(sine, w))[:, None] * self.counts
        first = np.stack([q[:, 4] * np.cos(q[:, 5]), q[:, 4] * np.sin(q[:, 5]), q[:, 6]], axis=1)
        kept = ((axis * first).sum(axis=1)[:, None] * axis)[:, None, :]
        moved = (first[:, None, :] - kept) * np.cos(turn)[..., None] + kept
        moved = moved + np.cross(axis, first)[:, None, :] * np.sin(turn)[..., None]
        rows = (moved * np.exp(-q[:, 3, None] * self.counts)[..., None] - self.seen) / self.errors
        # The start was read once; its error is common to all rows, so its angle and z are readings of their own.
        own = [q[:, 5] / self.start_error, (q[:, 6] - self.tipped[0]) / self.tipped[1]]
        return np.concatenate([rows.reshape(len(q), -1), np.stack(own, axis=1)], axis=1)

    def least(self, starts: Array, free: list[int]) -> tuple[float, Array]:
        """The nearest eight starts by their own misses, then a descent from each in the free numbers."""
        low = np.array([-math.pi] * 3 + [0, 0.9, -0.3, -0.3])[free]
        high = np.array([math.pi] * 3 + [0.05, 1.02, 0.3, 0.3])[free]
        steps = np.concatenate([np.eye(7)[free], -np.eye(7)[free]]) * 1e-7

        def full(p: Array) -> Array:
            out = np.zeros(7)
            out[free] = p
            return out

        def slope(p: Array) -> Array:
            ahead, behind = np.split(self.misses(full(p) + steps), 2)
            return np.asarray((ahead - behind).T / 2e-7)

        nearest = starts[np.argsort((self.misses(starts) ** 2).sum(axis=1), kind="stable")[:8]]
        fits = [
            least_squares(lambda p: self.misses(full(p)[None])[0], q[free], jac=slope, bounds=(low, high))
            for q in nearest
        ]
        best = min(fits, key=lambda f: float(f.cost))
        return 2 * float(best.cost), full(best.x)


REST = (0.002, 0.97, 0.0, 0.0)
FLAT = np.array([(0, 0, z, *REST) for z in np.arange(-math.pi, math.pi, 0.03)])
TILTS = (-0.8, -0.3, 0.0, 0.3, 0.8)
TILTED = np.array(
    [(x, y, z, *REST) for x in TILTS for y in TILTS for z in (-2.4, -1.2, -0.6, -0.2, 0.0, 0.1, 0.2, 0.6, 1.2, 2.4)]
)


def one_gate(counts: dict[str, Array], bit: int) -> dict[str, Any]:
    """The rotation that, repeated after the ideal gate, comes nearest to the row.

    The length along x and y may start at 0.9 to 1.02 and shrinks evenly; the start may lie off that plane."""
    row = Row(counts, bit)
    about_z = row.least(FLAT, [2, 3, 4, 5, 6])
    any_axis = min(row.least(TILTED, list(range(7))), row.least(about_z[1][None], list(range(7))), key=lambda f: f[0])
    return {
        "chi2_about_z": round(about_z[0], 1),
        "chi2_any_axis": round(any_axis[0], 1),
        "rotation": [round(float(v), 4) for v in any_axis[1][:3]],
    }


def unevenness(row: dict[int, float], error: float) -> dict[str, float]:
    """Least chi squared of the turns against c + b n + a (1 - k^n); c is the error of the start, read once."""
    counts = np.array(ROW[1:], dtype=float)
    seen = np.append([row[n] for n in ROW[1:]], 0.0) / error
    best = (math.inf, 0.0, 0.0, 0.0)
    for k in np.arange(0, 0.981, 0.02):
        terms = np.stack([np.ones(len(counts)), counts, 1 - k**counts], axis=1)
        model = np.concatenate([terms, [[1.0, 0.0, 0.0]]]) / error
        found, *_ = np.linalg.lstsq(model, seen, rcond=None)
        best = min(best, (float(((model @ found - seen) ** 2).sum()), float(k), float(found[1]), float(found[2])))
    chi2, k, each, once = best
    return {"chi2": round(chi2, 1), "each_gate": round(each, 4), "dies_away": round(once, 4), "kept": round(k, 2)}


def tail_of(turns: list[float]) -> str:
    """What the center does while it waits after one gate; the turns are less those at rest."""
    if max(map(abs, turns)) < LEAST_TAIL:
        return "still"
    back = [
        math.copysign(1, turn) * (turn - later)
        for n, turn in enumerate(turns)
        if abs(turn) >= LEAST_TAIL
        for later in turns[n + 1 :]
    ]
    return "swings" if max(back, default=0.0) >= LEAST_TAIL else "fades"


def state(counts: dict[str, Array], bit: int, cz_dt: int) -> dict[str, Any]:
    """All readings of a site with its target neighbor in bit; no turns where a mean has no length."""
    zero = plane(counts, "row", bit, 0)
    points = {n: plane(counts, "row", bit, n) for n in ROW[1:]}
    waits = [plane(counts, "wait", bit, 0, rest) for rest in family.WAITS]
    gaps = [plane(counts, "gap", bit, family.GAPPED, rest) for rest in family.GAPS]
    tails = [plane(counts, "after", bit, 1, rest) for rest in family.TAILS]
    trail = plane(counts, "after", bit, family.GAPPED, family.TRAIL)
    leads = [plane(counts, "lead", bit, family.GAPPED, rest) for rest in family.LEADS]
    fit = one_gate(counts, bit)
    if min(abs(p[0]) for p in (zero, *points.values(), *waits, *gaps, *tails, trail, *leads)) < LEAST_LENGTH:
        return {"one_gate": fit, "turn_by_count": None}
    short = angle(waits[0][0], zero[0])
    long = angle(waits[1][0], zero[0], short * family.WAITS[1] / family.WAITS[0])

    def rest_of(time: float) -> float:
        return float(np.interp(time, [0, *family.WAITS], [0, short, long]))

    row = {0: 0.0}
    for n in ROW[1:]:
        before = sorted(row)[-2:]
        slope = (row[before[1]] - row[before[0]]) / (before[1] - before[0]) if len(before) > 1 else 0.0
        row[n] = angle(points[n][0], zero[0], row[before[-1]] + slope * (n - before[-1]))
    row = {n: turn - rest_of(n * cz_dt) for n, turn in row.items()}
    once = (4 * row[4] - row[MANY]) / 3
    once -= STEP * round(once / STEP)
    way = family.GAPPED * row[1] - row[family.GAPPED]
    gapped = {}
    for rest, point in zip(family.GAPS, gaps, strict=True):
        slow = rest_of(family.GAPPED * (cz_dt + rest))
        turn = angle(point[0], zero[0], row[family.GAPPED] + slow) - slow
        shares = [(turn + 2 * math.pi * k - row[family.GAPPED]) / way for k in (-1, 0, 1)] if way else []
        fair = [round(s, 2) for s in shares if -0.3 <= s <= 1.3]
        # Whole turns are lost: a share counts if it is the only one that lies between no return and a full one.
        gapped[str(rest)] = {
            "turn_up_to_whole_turns": round(turn, 4),
            "share_of_the_way": fair[0] if len(fair) == 1 and abs(way) >= LEAST_WAY else None,
        }
    tail = {}
    turn = 0.0
    for rest, point in zip(family.TAILS, tails, strict=True):
        turn = angle(point[0] * np.exp(-1j * (row[1] + rest_of(cz_dt + rest))), zero[0], turn)
        tail[str(rest)] = round(turn, 4)
    slow = rest_of(family.GAPPED * cz_dt + family.TRAIL)
    behind = angle(trail[0], zero[0], row[family.GAPPED] + slow) - slow
    waited = {}
    for rest, point in zip(family.LEADS, leads, strict=True):
        slow = rest_of(rest + family.GAPPED * cz_dt)
        lead = angle(point[0], zero[0], row[family.GAPPED] + slow) - slow
        waited[str(rest)] = round(lead - row[family.GAPPED], 4)
    beside = {}
    for n in (4, MANY):
        turn = angle(plane(counts, "busy", bit, n)[0], zero[0], row[n] + rest_of(n * cz_dt)) - rest_of(n * cz_dt)
        beside[str(n)] = round(turn - row[n], 4)
    # The gates of the neighbors alone take the length of theirs.
    outer = angle(plane(counts, "outer", bit, MANY)[0], zero[0]) - rest_of(MANY * family.CZ_DT)
    return {
        "turn_by_count": {str(n): round(v, 4) for n, v in row.items() if n},
        "z_by_count": {str(n): round(mean(counts, "row", bit, n, 0, "z")[0], 4) for n in ROW},
        "error_of_a_turn": round(math.hypot(points[4][1], zero[1]), 4),
        "once": round(once, 4),
        "one_gate": fit,
        "gap": gapped,
        "uneven": unevenness(row, points[4][1]),
        "tail_after_one_gate": tail,
        "after_one_gate": tail_of(list(tail.values())),
        "wait_behind_adds": round(behind - row[family.GAPPED], 4),
        "wait_before_adds": waited,
        "busy_adds": beside,
        "outer_alone": round(outer, 4),
        "long_rest_less_line": round(long - short * family.WAITS[1] / family.WAITS[0], 4),
        "error_of_that": round(
            math.hypot(
                waits[1][1],
                waits[0][1] * family.WAITS[1] / family.WAITS[0],
                zero[1] * (family.WAITS[1] / family.WAITS[0] - 1),
            ),
            4,
        ),
        "offset_khz": round(short / (2 * math.pi * family.WAITS[0] * first_rule.DT * 1e3), 1),
    }


def partner(counts: dict[str, Array], cz_dt: int) -> dict[str, float] | None:
    """Turn of the target neighbor by 4 and 16 cz, less its turn at rest, with the center in 0 and in 1."""
    out = {}
    for bit in (0, 1):
        zero, four, many = (plane(counts, "partner", bit, n)[0] for n in (0, 4, MANY))
        wait = plane(counts, "partner", bit, 0, family.WAITS[0])[0]
        if min(map(abs, (zero, four, many, wait))) < LEAST_LENGTH:
            return None
        slow = angle(wait, zero) * cz_dt / family.WAITS[0]
        few = angle(four, zero) - 4 * slow
        out[f"turn_4_center_in_{bit}"] = round(few, 4)
        out[f"turn_16_center_in_{bit}"] = round(angle(many, zero, 4 * (few + 4 * slow)) - MANY * slow, 4)
    return out


def other_couplers(counts: dict[str, Array]) -> dict[int, float]:
    """Turn of the center by 16 cz with wire 1 and with wire 2 in 0, less its turn at rest for that time."""
    zero = plane(counts, "row", 0, 0)[0]
    slow = angle(plane(counts, "wait", 0, 0, family.WAITS[0])[0], zero) * MANY * family.CZ_DT / family.WAITS[0]
    return {wire: round(angle(plane(counts, k, 0, MANY)[0], zero) - slow, 4) for k, wire in family.LEGS.items()}


def planted_off(counts: dict[str, Array]) -> float:
    with_it, plain = (plane(counts, kind, 0, 0, family.WAITS[0])[0] for kind in ("planted", "wait"))
    return round(float(np.angle(with_it / plain * np.exp(-1j * family.PLANTED))), 4)


def site(counts: dict[str, Array], layout: list[int]) -> dict[str, Any]:
    cz_dt = family.CZ_LENGTHS.get(frozenset((layout[0], layout[family.TARGET])), family.CZ_DT)
    return {
        "center": layout[0],
        "target": layout[family.TARGET],
        "planted_off": planted_off(counts),
        "least_kept": round(least_kept(counts), 4),
        "least_assignment": round(min(min(right_of(counts, w)) for w in (0, 1, 2, family.TARGET)), 4),
        "neighbor_in": {str(bit): state(counts, bit, cz_dt) for bit in (0, 1)},
        "partner": partner(counts, cz_dt),
        "turn_16_of_the_other_couplers": {str(layout[w]): turn for w, turn in other_couplers(counts).items()},
    }


def agree(values: list[float]) -> bool:
    """Whether every value reaches LEAST_TAIL with one sign."""
    return min(values) >= LEAST_TAIL or max(values) <= -LEAST_TAIL


def starts_with_the_pulse(states: list[dict[str, Any]]) -> bool:
    """Whether a wait before the first gate takes away from the turn that comes once, with one sign in both states.

    A coupler that has not rested since the shot before gains by the wait instead."""
    return any(
        agree([s["wait_before_adds"][str(rest)] for s in states])
        and all(s["wait_before_adds"][str(rest)] * s["uneven"]["dies_away"] < 0 for s in states)
        for rest in family.LEADS
    )


def ends_with_the_pulse(states: list[dict[str, Any]]) -> bool:
    """Whether a wait behind the last cz adds the same after one cz, however long, as after seven."""
    added = [[*s["tail_after_one_gate"].values(), s["wait_behind_adds"]] for s in states]
    return agree([v for one in added for v in one]) and all(max(one) - min(one) < LEAST_TAIL for one in added)


def beside(subject: dict[str, Any]) -> list[str]:
    """The conditions that hold in both states, whichever of them gives the verdict."""
    states = list(subject["neighbor_in"].values())
    if any(s["turn_by_count"] is None for s in states):
        return []
    shares = [s["gap"][str(family.GAPS[-1])]["share_of_the_way"] for s in states]
    signs = {
        "a wait behind the last gate counts": agree([s["wait_behind_adds"] for s in states]),
        "turns on after one gate": all(s["after_one_gate"] != "still" for s in states),
        "one turn about z fits": all(s["one_gate"]["chi2_about_z"] <= MOST_CHI2 for s in states),
        "a wait before the first gate takes away": starts_with_the_pulse(states),
        "a wait before the first gate counts": any(
            agree([s["wait_before_adds"][str(rest)] for s in states]) for rest in family.LEADS
        ),
        "rested gates turn like first ones": None not in shares and min(shares) >= HALF,
        "rested gates turn like late ones": None not in shares and max(shares) <= FIFTH,
    }
    return [name for name, holds in signs.items() if holds]


def verdict(subject: dict[str, Any]) -> str:
    states = list(subject["neighbor_in"].values())
    if abs(subject["planted_off"]) > TOLERANCE or subject["least_assignment"] < ASSIGNED:
        return "void"
    if subject["least_kept"] < LEAST_KEPT:
        return "void"
    tails = {s.get("after_one_gate") for s in states}
    if None not in tails and ends_with_the_pulse(states):
        return "end"
    if tails == {"fades"} and not agree([max(s["tail_after_one_gate"].values(), key=abs) for s in states]):
        return "open"
    if tails in ({"swings"}, {"fades"}):
        return str(*tails)
    if tails & {"swings", "fades"}:
        return "open"
    for name, model in (("equal", "chi2_about_z"), ("one gate", "chi2_any_axis")):
        fits = [s["one_gate"][model] <= MOST_CHI2 for s in states]
        if all(fits):
            return name
    if any(s["turn_by_count"] is None for s in states):
        return "void"
    if any(fits):
        return "open"
    if any(s["uneven"]["chi2"] > MOST_UNEVEN for s in states):
        return "uneven"
    if starts_with_the_pulse(states):
        return "start"
    shares = [s["gap"][str(family.GAPS[-1])]["share_of_the_way"] for s in states]
    if None in shares:
        return "open"
    return "recovers" if min(shares) >= HALF else "lasts" if max(shares) <= FIFTH else "open"


def analyze(run: Path) -> dict[str, Any]:
    data = (run / "collect.json").read_bytes()
    head, *groups = json.loads(data)
    if len(groups) != 1 or groups[0]["group"] != family.FAMILY:
        raise ValueError(f"groups {[g['group'] for g in groups]}")
    if void := first_rule.custody(head, groups[0]["executed"]):
        raise ValueError(f"void: {'; '.join(void)}")
    record = json.loads((run / "record.json").read_text(encoding="utf-8"))["groups"][0]
    layouts = [r["initial_layout"] for r in record["replicas"]]
    index = family.placed(layouts)
    if index is None:
        raise ValueError(f"void: placements {layouts}")
    counts = first_rule.collected(groups[0], {c.name for c in family.design()})
    sites = [site(counts[n], layouts[n]) for n in index]
    return {
        "schema": "kernel-cz-growth-v1",
        "run": run.name,
        "collect_sha256": hashlib.sha256(data).hexdigest(),
        "sites": [{**s, "signs": beside(s), "verdict": verdict(s)} for s in sites],
        "verdict": verdict(sites[0]),
    }


class Fault(NamedTuple):
    each: tuple[float, float, float] = (0.0, 0.0, 0.0)  # rotation vector of every cz beside the ideal gate
    extra: float = 0.0  # rad about z that a rested coupler adds at its first gate
    keep: float = 0.5  # share of that extra left for the next gate
    recovery: float = 100.0  # dt in which the coupler rests again, by 1/e
    rate: float = 0.0  # rad per dt about z at all times
    shift: tuple[float, float] = (0.0, 1.0)  # rad per dt that the first gate starts, and the dt of its fading by 1/e
    tipped: float = 0.0  # z of the center at the start
    swing: tuple[float, float] = (0.0, 1.0)  # rad and period in dt of a turn to and fro that the first gate starts
    start: tuple[float, float] = (
        0.0,
        100.0,
    )  # rad at the first gate from the pulse before it, and dt in which it fades
    unrested: float = 0.0  # share of the extra that the gates of the shot before have left missing
    end: float = 0.0  # rad where the reading pulse follows the last cz at once
    scale: float = 1.0  # of the planted angle


def drawn(fault: Fault, cz_dt: int, draws: np.random.Generator) -> dict[str, Array]:
    """Counts of one site with 0.05 of the length lost at once, readout and shot noise.

    The fault is of the center at its cz with the target: the target itself and the other couplers have none."""

    def law_of(values: dict[int, float]) -> Array:
        """values: the chance of 1 by wire; the others stand in 0."""
        law = np.ones(len(INDEX))
        for wire in range(family.WIRES):
            one = values.get(wire, 0.0) * 0.97 + 0.01
            law = law * np.where(INDEX >> wire & 1, one, 1 - one)
        return np.asarray(law / law.sum())

    out: dict[str, Array] = {
        f"{family.READ}-{bit}-c0": draws.multinomial(family.SHOTS, law_of(dict.fromkeys(range(family.WIRES), bit)))
        for bit in (0, 1)
    }
    step = Rotation.from_rotvec(fault.each)
    for kind, bit, repeats, rest, axes in family.rows():
        vector, rested, clock = np.array([math.sqrt(1 - fault.tipped**2), 0, fault.tipped]), 1.0, 0
        size, fade = fault.shift

        def faded(since: int, till: int, size: float = size, fade: float = fade) -> float:
            """Turn by the shift and the swing between two times after the first gate starts."""
            wide, period = fault.swing
            swung = math.sin(2 * math.pi * till / period) - math.sin(2 * math.pi * since / period)
            return size * fade * (math.exp(-since / fade) - math.exp(-till / fade)) + wide * swung

        before = rest if kind == "lead" else 0
        vector = Rotation.from_rotvec([0, 0, fault.rate * before]).apply(vector)
        rested = 1 - fault.unrested * math.exp(-before / fault.recovery)
        for gate in range(0 if kind in ("outer", "partner", *family.LEGS) else repeats):
            time = cz_dt + (rest if kind == "gap" or (kind == "after" and gate == repeats - 1) else 0)
            turn = fault.extra * rested + fault.rate * time + faded(clock, clock + time)
            turn += fault.start[0] * math.exp(-before / fault.start[1]) if gate == 0 else 0.0
            turn += fault.end if gate == repeats - 1 and kind not in ("gap", "after") else 0.0
            clock += time
            ideal = np.array([-1, -1, 1]) if bit else 1  # an ideal cz with the neighbor in 1
            vector = Rotation.from_rotvec([0, 0, turn]).apply(step.apply(ideal * vector))
            rested *= fault.keep
            if kind == "gap":
                rested = 1 - (1 - rested) * math.exp(-rest / fault.recovery)
        if kind in ("wait", "outer", "planted", *family.LEGS):
            turn = fault.rate * (rest or repeats * family.CZ_DT) + (
                family.PLANTED * fault.scale if kind == "planted" else 0.0
            )
            vector = Rotation.from_rotvec([0, 0, turn]).apply(vector)
        vector = vector * (0.95 if repeats or rest else 1.0)
        turned, other = (family.TARGET, 0) if kind == "partner" else (0, family.TARGET)
        for axis in axes:
            values = {turned: (1 - vector["xyz".index(axis)]) / 2, other: float(bit)}
            out[family.name_of(kind, bit, repeats, rest, axis)] = draws.multinomial(family.SHOTS, law_of(values))
    return out


KHZ = 2 * math.pi * 1e3 * first_rule.DT
CASES = {
    "a swing of 0.3 rad in 2400 dt": Fault(each=(0, 0, 0.077), swing=(0.3, 2400)),
    "a swing of 0.3 rad in 60 dt": Fault(each=(0, 0, 0.077), swing=(0.3, 60)),
    "the pulse before the first gate adds 0.5": Fault(each=(0, 0, 0.04), start=(0.5, 100)),
    "the pulse before the first gate adds 0.5, faded in 1000 dt": Fault(each=(0, 0, 0.04), start=(0.5, 1000)),
    "the pulse behind the last gate adds 0.5": Fault(each=(0, 0, 0.04), end=0.5),
    "a swing of 0.3 rad in 20 dt": Fault(each=(0, 0, 0.077), swing=(0.3, 20)),
    "a shift of 0.6 rad in all, faded in 10 dt": Fault(each=(0, 0, 0.04), shift=(0.06, 10)),
    "equal angles of 0.08, the start tipped by 0.1": Fault(each=(0, 0, 0.08), tipped=0.1),
    "equal angles of 2.0": Fault(each=(0, 0, 2.0)),
    "a shift of 0.6 rad in all, faded in 60 dt": Fault(each=(0, 0, 0.04), shift=(0.01, 60)),
    "a shift of 0.6 rad in all, faded in 1000 dt": Fault(each=(0, 0, 0.04), shift=(0.0006, 1000)),
    "first gates 0.65, rested in 100 dt": Fault(each=(0, 0, 0.04), extra=0.65),
    "equal angles of 0.077": Fault(each=(0, 0, 0.077)),
    "equal angles of 0.12, 20 kHz": Fault(each=(0, 0, 0.12), rate=20 * KHZ),
    "one tilted gate (0.10, 0.07, 0.08)": Fault(each=(0.10, 0.07, 0.08)),
    "one tilted gate (0.25, 0, 0.10)": Fault(each=(0.25, 0, 0.10)),
    "first gates 0.35, halved each gate, rested in 100 dt": Fault(each=(0, 0, 0.04), extra=0.35),
    "the same, 20 kHz": Fault(each=(0, 0, 0.04), extra=0.35, rate=20 * KHZ),
    "the same, rested in 5000 dt": Fault(each=(0, 0, 0.04), extra=0.35, recovery=5000),
    "first gates 0.2, 0.7 kept, rested in 100 dt": Fault(each=(0, 0, 0.04), extra=0.2, keep=0.7),
    "first gates 0.2, 0.7 kept, rested in 5000 dt": Fault(each=(0, 0, 0.04), extra=0.2, keep=0.7, recovery=5000),
    "first gates 0.5, 0.7 kept, rested in 5000 dt, 0.3 missing from the shot before": Fault(
        each=(0, 0, 0.04), extra=0.5, keep=0.7, recovery=5000, unrested=0.3
    ),
    "first gates 0.35, rested in 600 dt": Fault(each=(0, 0, 0.04), extra=0.35, recovery=600),
    "a planted angle played at 0.8 of its size": Fault(scale=0.8),
}
LAYOUT = [151, 150, 152, 138, 149, 153]


def trials(item: tuple[Fault, int, int]) -> list[str]:
    fault, seed, count = item
    draws = np.random.default_rng(seed)
    return [verdict(site(drawn(fault, 20, draws), LAYOUT)) for _ in range(count)]


def simulate(count: int = TRIALS) -> dict[str, Any]:
    seeds = np.random.default_rng(qrng_seeds.resolve(SIM_SEED)[0]).integers(2**31, size=len(CASES))
    items = [(fault, int(seed), count) for fault, seed in zip(CASES.values(), seeds, strict=True)]
    out = {}
    for label, names in zip(CASES, parallel.ordered_map(trials, items, min_items=1), strict=True):
        out[label] = {n: round(names.count(n) / count, 3) for n in sorted(set(names))}
    return {"schema": "kernel-cz-growth-simulation-v1", "trials": count, "verdicts": out}


def main() -> int:
    parser = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("run", type=Path, nargs="?")
    source.add_argument("--simulate", action="store_true")
    choice = parser.add_mutually_exclusive_group()
    choice.add_argument("--out", type=Path)
    choice.add_argument("--check", type=Path)
    args = parser.parse_args()
    read: Callable[[], dict[str, Any]] = simulate if args.simulate else lambda: analyze(args.run)
    text = json.dumps(read(), indent=1) + "\n"
    if args.check:
        if args.check.read_text(encoding="utf-8") != text:
            print(f"{args.check.name}: differs", file=sys.stderr)
            return 1
        print(f"{args.check.name}: recomputed")
    elif args.out:
        args.out.write_text(text, encoding="utf-8")
    else:
        print(text, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
