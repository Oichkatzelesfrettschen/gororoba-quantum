"""How the turn of qubit 151 grows with the number of cz with qubit 138 in a row, and what makes the first gates differ.

The circuits are those of gororoba_quantum/kernel_cz_growth.py. T(n) is the turn of the center after n cz against none,
followed from count to count, less the turn at rest for the same time. Each state of the neighbor is read alone, and a
reading holds if it holds in both. The verdict is the first that applies:

  void       the planted angle comes back more than TOLERANCE off, or a qubit of the star reads a prepared bit right in
             less than ASSIGNED of the shots;
  fades      after one cz the center turns on by at least LEAST_TAIL while it waits 300 or 2100 dt, in both states: a
             shift of the frequency that outlasts the gate;
  equal      one turn about z, repeated, fits x, y and z of the whole row: chi squared at most MOST_CHI2;
  one gate   one rotation about any axis, repeated, fits them;
  void       a mean along x and y is shorter than LEAST_LENGTH, so that a turn has no value;
  recovers   after a wait of 300 dt behind each gate, 7 cz turn at least HALF of the way from T(7) to 7 T(1);
  lasts      they turn at most FIFTH of that way;
  open       else, where the two states differ, where T(7) and 7 T(1) lie closer than LEAST_WAY, or where a whole turn
             more or less gives a second share between -0.3 and 1.3.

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
MOST_CHI2 = 60.0  # of 26 readings by 5 or 7 numbers; chance reaches it in about 1 of 100,000
HALF, FIFTH, LEAST_WAY = 0.5, 0.2, 0.3
LEAST_TAIL = 0.15  # rad, 5 errors
STEP = 2 * math.pi / 3
SIM_SEED = "qrng:docs/evidence/anu_qrng/draw-2026-12-25T163723Z.json#969"
TRIALS = 40
ROW, MANY = family.ROW, family.ROW[-1]
INDEX = np.arange(2**family.WIRES)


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
    return point, 1 / (max(abs(point), 1e-9) * math.sqrt(0.9 * family.SHOTS))


def angle(point: complex, zero: complex, near: float = 0.0) -> float:
    """Turn from zero to point, by the count of whole turns that lies nearest to near."""
    turn = float(np.angle(point / zero))
    return turn + 2 * math.pi * round((near - turn) / (2 * math.pi))


def one_gate(counts: dict[str, Array], bit: int) -> dict[str, Any]:
    """The rotation that, repeated after the ideal gate, comes nearest to the row.

    The length along x and y may start at 0.9 to 1.02 and shrinks evenly; the start may lie off that plane."""
    ideal = Rotation.from_rotvec([0, 0, math.pi * bit])
    start, start_error = plane(counts, "row", bit, 0)
    tipped = mean(counts, "row", bit, 0, 0, "z")
    frame = np.exp(-1j * np.angle(start))
    seen = []
    for n in ROW[1:]:
        x, y, z = (mean(counts, "row", bit, n, 0, axis) for axis in "xyz")
        # mean() keeps the half turn of an ideal gate, which the model plays too.
        turned = complex(x[0], y[0]) * frame
        seen.append((n, np.array([turned.real, turned.imag, z[0]]), np.array([max(x[1], y[1])] * 2 + [z[1]])))

    def misses(q: Array) -> Array:
        """q: rotation vector of a gate, loss of a gate, and length, angle and z at the start."""
        turn = Rotation.from_rotvec(q[:3]) * ideal
        first = [q[4] * math.cos(q[5]), q[4] * math.sin(q[5]), q[6]]
        rows = [((turn**n).apply(first) * math.exp(-q[3] * n) - want) / error for n, want, error in seen]
        # The start was read once; its error is common to all rows, so its angle and z are readings of their own.
        return np.concatenate([*rows, [q[5] / start_error, (q[6] - tipped[0]) / tipped[1]]])

    def least(starts: list[Array], free: list[int]) -> Any:
        """The nearest eight starts by their own misses, then a descent from each in the free numbers."""
        low = np.array([-math.pi] * 3 + [0, 0.9, -0.3, -0.3])[free]
        high = np.array([math.pi] * 3 + [0.05, 1.02, 0.3, 0.3])[free]

        def full(q: Array) -> Array:
            out = np.zeros(7)
            out[free] = q
            return out

        nearest = sorted(starts, key=lambda q: float((misses(q) ** 2).sum()))[:8]
        fits = [least_squares(lambda q: misses(full(q)), q[free], bounds=(low, high)) for q in nearest]
        best = min(fits, key=lambda f: f.cost)
        return 2 * float(best.cost), full(best.x)

    rest = [0.002, 0.97, 0, 0]
    tilts, turns = (-0.8, -0.3, 0.0, 0.3, 0.8), (-2.4, -1.2, -0.6, -0.2, 0.0, 0.1, 0.2, 0.6, 1.2, 2.4)
    flat = [np.array([0, 0, z, *rest]) for z in np.arange(-math.pi, math.pi, 0.03)]
    about_z = least(flat, [2, 3, 4, 5, 6])
    grid = [np.array([x, y, z, *rest]) for x in tilts for y in tilts for z in turns]
    any_axis = min(least(grid, list(range(7))), least([about_z[1]], list(range(7))), key=lambda f: f[0])
    return {
        "chi2_about_z": round(about_z[0], 1),
        "chi2_any_axis": round(any_axis[0], 1),
        "rotation": [round(float(v), 4) for v in any_axis[1][:3]],
    }


def state(counts: dict[str, Array], bit: int, cz_dt: int) -> dict[str, Any]:
    """All readings of a site with its target neighbor in bit; no turns where a mean has no length."""
    zero = plane(counts, "row", bit, 0)
    points = {n: plane(counts, "row", bit, n) for n in ROW[1:]}
    waits = [plane(counts, "wait", bit, 0, rest) for rest in family.WAITS]
    gaps = [plane(counts, "gap", bit, family.GAPPED, rest) for rest in family.GAPS]
    tails = [plane(counts, "after", bit, 1, rest) for rest in family.TAILS]
    fit = one_gate(counts, bit)
    if min(abs(p[0]) for p in (zero, *points.values(), *waits, *gaps, *tails)) < LEAST_LENGTH:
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
    for rest, point in zip(family.TAILS, tails, strict=True):
        turn = float(np.angle(point[0] / zero[0] * np.exp(-1j * (row[1] + rest_of(cz_dt + rest)))))
        tail[str(rest)] = round(turn, 4)
    beside = {}
    for n in (4, MANY):
        turn = angle(plane(counts, "busy", bit, n)[0], zero[0], row[n] + rest_of(n * cz_dt)) - rest_of(n * cz_dt)
        beside[str(n)] = round(turn - row[n], 4)
    outer = angle(plane(counts, "outer", bit, MANY)[0], zero[0]) - rest_of(MANY * cz_dt)
    return {
        "turn_by_count": {str(n): round(v, 4) for n, v in row.items() if n},
        "z_by_count": {str(n): round(mean(counts, "row", bit, n, 0, "z")[0], 4) for n in ROW},
        "error_of_a_turn": round(math.hypot(points[4][1], zero[1]), 4),
        "once": round(once, 4),
        "one_gate": fit,
        "gap": gapped,
        "tail_after_one_gate": tail,
        "busy_adds": beside,
        "outer_alone": round(outer, 4),
        "offset_khz": round(short / (2 * math.pi * family.WAITS[0] * first_rule.DT * 1e3), 1),
    }


def partner(counts: dict[str, Array]) -> dict[str, float] | None:
    """Turn of the target neighbor by 4 and 16 cz and by a wait of the time of 16, with the center in 0 and in 1."""
    out = {}
    for bit in (0, 1):
        zero, four, many = (plane(counts, "partner", bit, n)[0] for n in (0, 4, MANY))
        if min(map(abs, (zero, four, many))) < LEAST_LENGTH:
            return None
        few = angle(four, zero)
        out[f"turn_4_center_in_{bit}"] = round(few, 4)
        out[f"turn_16_center_in_{bit}"] = round(angle(many, zero, 4 * few), 4)
        out[f"turn_wait_center_in_{bit}"] = round(angle(plane(counts, "partner", bit, 0, family.WAITS[0])[0], zero), 4)
    return out


def planted_off(counts: dict[str, Array]) -> float:
    with_it, plain = (plane(counts, kind, 0, 0, family.WAITS[0])[0] for kind in ("planted", "wait"))
    return round(float(np.angle(with_it / plain * np.exp(-1j * family.PLANTED))), 4)


def site(counts: dict[str, Array], layout: list[int]) -> dict[str, Any]:
    cz_dt = family.CZ_LENGTHS.get(frozenset((layout[0], layout[family.TARGET])), family.CZ_DT)
    return {
        "center": layout[0],
        "target": layout[family.TARGET],
        "planted_off": planted_off(counts),
        "least_assignment": round(min(min(right_of(counts, w)) for w in (0, 1, 2, family.TARGET)), 4),
        "neighbor_in": {str(bit): state(counts, bit, cz_dt) for bit in (0, 1)},
        "partner": partner(counts),
        "turn_16_of_the_other_couplers": {
            str(layout[wire]): round(angle(plane(counts, kind, 0, MANY)[0], plane(counts, "row", 0, 0)[0]), 4)
            for kind, wire in family.LEGS.items()
        },
    }


def verdict(subject: dict[str, Any]) -> str:
    states = list(subject["neighbor_in"].values())
    if abs(subject["planted_off"]) > TOLERANCE or subject["least_assignment"] < ASSIGNED:
        return "void"
    tails = [max(map(abs, s["tail_after_one_gate"].values())) if s["turn_by_count"] else 0.0 for s in states]
    if min(tails) >= LEAST_TAIL:
        return "fades"
    for name, model in (("equal", "chi2_about_z"), ("one gate", "chi2_any_axis")):
        fits = [s["one_gate"][model] <= MOST_CHI2 for s in states]
        if all(fits):
            return name
    if any(s["turn_by_count"] is None for s in states):
        return "void"
    shares = [s["gap"][str(family.GAPS[-1])]["share_of_the_way"] for s in states]
    if None in shares or any(fits) or max(tails) >= LEAST_TAIL:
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
        "sites": sites,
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
    scale: float = 1.0  # of the planted angle


def drawn(fault: Fault, cz_dt: int, draws: np.random.Generator) -> dict[str, Array]:
    """Counts of one site with the fault, 0.05 of the length lost at once, readout and shot noise."""

    def law_of(values: dict[int, float]) -> Array:
        """values: the chance of 1 by wire; the others stand in 0."""
        law = np.ones(len(INDEX))
        for wire in range(family.WIRES):
            one = values.get(wire, 0.0) * 0.98 + 0.01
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
            """Turn by the shift between two times after the first gate starts."""
            return size * fade * (math.exp(-since / fade) - math.exp(-till / fade))

        for _ in range(0 if kind in ("outer", "partner", *family.LEGS) else repeats):
            time = cz_dt + (rest if kind in ("gap", "after") else 0)
            turn = fault.extra * rested + fault.rate * time + faded(clock, clock + time)
            clock += time
            ideal = np.array([-1, -1, 1]) if bit else 1  # an ideal cz with the neighbor in 1
            vector = Rotation.from_rotvec([0, 0, turn]).apply(step.apply(ideal * vector))
            rested *= fault.keep
            if kind == "gap":
                rested = 1 - (1 - rested) * math.exp(-rest / fault.recovery)
        if kind in ("wait", "outer", "planted", *family.LEGS):
            turn = fault.rate * (rest or repeats * cz_dt) + (family.PLANTED * fault.scale if kind == "planted" else 0.0)
            vector = Rotation.from_rotvec([0, 0, turn]).apply(vector)
        vector = vector * (0.95 if repeats or rest else 1.0)
        turned, other = (family.TARGET, 0) if kind == "partner" else (0, family.TARGET)
        for axis in axes:
            values = {turned: (1 - vector["xyz".index(axis)]) / 2, other: float(bit)}
            out[family.name_of(kind, bit, repeats, rest, axis)] = draws.multinomial(family.SHOTS, law_of(values))
    return out


KHZ = 2 * math.pi * 1e3 * first_rule.DT
CASES = {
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
