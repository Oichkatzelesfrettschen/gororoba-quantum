"""What turns qubit 151 back after a short rest behind a cz: the shape of the swing and where it sits.

The circuits are those of gororoba_quantum/kernel_cz_short_rests.py. T is the turn of a circuit less that of the same
circuit without the cz with the target; under plain, the turn of the waits alone is a line between the rests played.

  G(R) = T(plain, R) - T(plain, 0);  swing A = T(plain, 8) - T(plain, 310);
  dip = [T(other, 8) - T(other, 0)] / G(8)      1 if what turns the qubit ends with the next gate, as its own phase or
                                                a change of the second coupler; 0 if only the next cz with 138 ends it;
  return = [T(other, 8) - T(other, 310)] / A    the same for the way from 8 to 310 dt;
  near = 2 [T(pairs, 8) - T(plain, 310)] / A    1 if a gate knows only the rest just before it.

These three are ratios of sums over both states of the neighbor. Reported alone is

  pulses_see = [T(plain, 310) - T(early, 310)] 6 / 14    what a phase adds to six waits between 4 and 12 dt.

Seven pairs of pulses, with their middles there, show such a phase twice each, and six waits add it once each. What two
pulses at once do beside that is in the number too.

The verdict of a site is the first that applies:

  void            as in kernel_cz_settling_rule, with a mean shorter than LEAST_LENGTH for one of no length;
  drifts          G(8), A or a change of other differs by more than MOVED between two of the four passes and the other
                  two, or a share of right readings by more than STRAYED between two passes;
  tips            plain or other, with the cz, leaves the plane of x and y by more than TIPPED, or plain by amounts more
                  than TWISTED apart. Circuits with pulses are left out: they serve no number here;
  moved to R      G(8) is above -BACK or A above -SWING in a state, but at the rests R of the least G up to 34 dt both
                  bounds hold in both states;
  not reproduced  they do not;

and else four parts:

  shape   "slow curve" if a quartic in R meets the rests from 2 to 17 dt: chi squared of both states up to MOST_CHI2
          with 16 degrees of freedom; else "fast parts": a ripple, a narrow dip or a corner;
  front   the first rest with SHARE of the least G up to 34 dt, for each state; two states may name two rests;
  place   of the dip and of the return: "qubit" if the ratio exceeds HIGH, "gate" if it is under LOW, else "between";
  memory  "last rest" if near is within NEAR of 1, else "longer memory".

Usage: "$PYTHON" scripts/kernel_cz_short_rests_rule.py RUN [--out FILE | --check FILE]
       "$PYTHON" scripts/kernel_cz_short_rests_rule.py --simulate [--out FILE | --check FILE]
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

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "gororoba_quantum")]
import kernel_cz_growth_rule as growth  # noqa: E402
import kernel_cz_rest_rule as before  # noqa: E402
import kernel_echo_frames_rule as first_rule  # noqa: E402

import kernel_cz_short_rests as family  # noqa: E402
import parallel  # noqa: E402
import qrng_seeds  # noqa: E402

Array = growth.Array
TOLERANCE, LEAST_KEPT = growth.TOLERANCE, growth.LEAST_KEPT
Counts = dict[str, list[int]]  # of each circuit: center and target read 0 0, 1 0, 0 1 and 1 1, the target second
OUTCOMES = np.arange(2**family.WIRES)
FOUR = np.equal.outer(2 * (OUTCOMES >> family.TARGET & 1) + (OUTCOMES & 1), np.arange(4)).astype(np.int64)
NAMES = [f"{family.READ}-{bit}-c0" for bit in (0, 1)]
SENT = [f"{family.READ}-{bit}-c{n}" for bit in (0, 1) for n in family.PASSES]
for _kind, _bit, _repeats, _rest, _axes in family.rows():
    for _axis in _axes:
        NAMES.append(family.name_of(_kind, _bit, _repeats, _rest, _axis))
        SENT += [family.sent_as(NAMES[-1], n) for n in family.PASSES]
LEAST_LENGTH = 0.5  # the last job read 0.88 and more at 151
ASSIGNED, STRAYED, PAIRS = before.ASSIGNED, before.STRAYED, before.PAIRS
TIPPED, TWISTED = before.TIPPED, before.TWISTED
MOVED = 0.4  # rad
BACK, SWING = 0.3, 0.5  # rad; the last job read -0.71 and -0.53 for G(8), -1.18 and -0.77 for A
MOST_CHI2 = 39.0  # cautious: the errors hold that of the waits, which the rests share, so a smooth curve gives 5 to 7
# and not 16
SHARE, LOW, HIGH, NEAR = 0.8, 0.25, 0.75, 0.2
AT, SUBJECT = 8, 151
LAYOUT = list(family.LAYOUTS[0])
SIM_SEED = "qrng:docs/evidence/anu_qrng/draw-2026-12-25T163723Z.json#985"
TRIALS = 200


def fours(sent: dict[str, Array]) -> Array:
    """Counts by circuit, pass and reading of the center and the target."""
    table = np.stack([np.asarray(sent[name]) for name in SENT]) @ FOUR
    return np.asarray(table.reshape(len(NAMES), len(family.PASSES), 4))


def pooled(table: Array, passes: tuple[int, ...] = family.PASSES) -> Counts:
    """Counts by the name of a circuit, summed over the named passes, each with its own readout."""
    return dict(zip(NAMES, table[:, list(passes)].sum(axis=1).tolist(), strict=True))


def right_of(counts: Counts, wire: int) -> growth.Point:
    """Share of right readings of the center or the target, prepared in 0 and in 1."""
    zero, one = (counts[f"{family.READ}-{bit}-c0"] for bit in (0, 1))
    step = 1 if wire == family.TARGET else 2
    return (zero[0] + zero[step]) / sum(zero), (one[3] + one[3 - step]) / sum(one)


def mean(counts: Counts, kind: str, bit: int, repeats: int, rest: int, axis: str) -> growth.Point:
    """growth.mean on four counts: numpy spends more on starting a call than on sixteen numbers."""
    zero, one = right_of(counts, 0)
    scale = max(zero + one - 1, 1e-9)
    up, down = counts[family.name_of(kind, bit, repeats, rest, axis)][2 * bit : 2 * bit + 2]
    kept = max(float(up + down), 1.0)
    raw = (up - down) / kept
    return (raw - (zero - one)) / scale, math.sqrt(max(1 - raw**2, 1 / kept) / kept) / scale


def plane(counts: Counts, kind: str, bit: int, repeats: int, rest: int = 0) -> tuple[complex, float]:
    """growth.plane on four counts."""
    x, y = (mean(counts, kind, bit, repeats, rest, axis)[0] for axis in "xy")
    point = (-1 if bit and repeats % 2 else 1) * complex(x, y)
    both = (counts[family.name_of(kind, bit, repeats, rest, axis)][2 * bit : 2 * bit + 2] for axis in "xy")
    kept = max(min(float(sum(pair)) for pair in both), 1.0)
    return point, 1 / (max(abs(point), 1e-9) * math.sqrt(0.9 * kept))


def least_kept(counts: Counts) -> float:
    """Least share of shots whose neighbor reads as prepared, over all circuits."""
    laws = [
        (bit, counts[family.name_of(kind, bit, repeats, rest, axis)])
        for kind, bit, repeats, rest, axes in family.rows()
        for axis in axes
    ]
    return min(sum(law[2 * bit : 2 * bit + 2]) / max(sum(law), 1) for bit, law in laws)


def turns_of(counts: Counts, bit: int) -> dict[str, dict[int, growth.Point]] | None:
    """T and its error by kind and rest, or None where a mean has no length."""
    points = {
        (kind, rest): plane(counts, kind, bit, repeats, rest)
        for kind, b, repeats, rest, _ in family.rows()
        if b == bit and (kind == "start" or kind.removeprefix(family.STILL) in family.RESTS)
    }
    if min(abs(p) for p, _ in points.values()) < LEAST_LENGTH:
        return None
    zero = points["start", 0][0]
    still: list[growth.Point] = []
    near = 0.0
    for rest in family.STILLS:
        point, error = points[family.STILL + "plain", rest]
        near = growth.angle(point, zero, near)
        still.append((near, error))
    out: dict[str, dict[int, growth.Point]] = {"plain": {}}
    near = 0.0
    for rest in family.SWEEP:
        whole, error = points["plain", rest]
        bare, more = (float(np.interp(rest, family.STILLS, [s[n] for s in still])) for n in (0, 1))
        near = growth.angle(whole, zero * np.exp(1j * bare), near)
        out["plain"][rest] = near, math.hypot(error, more)
    for kind in ("pairs", "other", "early"):
        out[kind], near = {}, out["plain"][family.LONG][0]
        for rest in reversed(family.RESTS[kind]):
            (full, one), (still_one, two) = points[kind, rest], points[family.STILL + kind, rest]
            near = growth.angle(full, still_one, near)
            out[kind][rest] = near, math.hypot(one, two)
    return out


def state(counts: Counts, bit: int) -> dict[str, Any] | None:
    """The readings of a site with its neighbor in bit."""
    turns = turns_of(counts, bit)
    if turns is None:
        return None
    plain, other, end = turns["plain"], turns["other"], turns["plain"][family.LONG][0]
    rests = np.array([r for r in family.SWEEP if 2 <= r <= 17])
    values, errors = np.array([plain[int(r)] for r in rests]).T
    fit = np.polynomial.Polynomial.fit(rests, values, 4, w=1 / errors)
    gate = {r: plain[r][0] - plain[0][0] for r in family.SWEEP}
    short = {r: g for r, g in gate.items() if r < family.LONG}
    least = min(short, key=lambda r: short[r])
    return {
        "turns": {kind: {r: list(t) for r, t in found.items()} for kind, found in turns.items()},
        "gate": gate,
        "swing": plain[AT][0] - end,
        "least_at": least,
        "other_dip": other[AT][0] - other[0][0],
        "other_return": other[AT][0] - other[family.LONG][0],
        "pairs_swing": turns["pairs"][AT][0] - end,
        "pulses_see": (end - turns["early"][family.LONG][0]) * 6 / 14,
        "chi2": float((((values - fit(rests)) / errors) ** 2).sum()),
        "front": next(r for r, g in short.items() if g <= SHARE * min(short.values())),
        "along_z": {
            f"{kind} {rest}": mean(counts, kind, bit, repeats, rest, "z")[0]
            for kind, b, repeats, rest, axes in family.rows()
            if b == bit and "z" in axes
        },
    }


def watched(found: dict[str, Any]) -> dict[str, float]:
    return {
        "G(8)": found["gate"][AT],
        "swing": found["swing"],
        "other dip": found["other_dip"],
        "other return": found["other_return"],
    }


def site(sent: dict[str, Array], layout: list[int]) -> dict[str, Any]:
    return read_site(fours(sent), layout)


def read_site(table: Array, layout: list[int]) -> dict[str, Any]:
    counts = pooled(table)
    zero, planted = (plane(counts, kind, 0, 0)[0] for kind in ("start", "planted"))
    halves = [[pooled(table, half) for half in (p, tuple(n for n in family.PASSES if n not in p))] for p in PAIRS]
    right = [[right_of(pooled(table, (n,)), wire) for wire in (0, family.TARGET)] for n in family.PASSES]
    states: dict[str, Any] = {}
    for bit in (0, 1):
        states[str(bit)] = found = state(counts, bit)
        if not found:
            continue
        both = [(state(a, bit), state(b, bit)) for a, b in halves]
        found["moved"] = (
            {
                f"{name} {pair[0]}{pair[1]}": watched(b)[name] - watched(a)[name]
                for pair, (a, b) in zip(PAIRS, both, strict=True)
                if a and b
                for name in watched(a)
            }
            if all(a and b for a, b in both)
            else None
        )
    read = [s for s in states.values() if s]
    swing, back = sum(s["swing"] for s in read), sum(s["gate"][AT] for s in read)
    return {
        "center": layout[0],
        "neighbor": layout[family.TARGET],
        "planted_off": growth.angle(planted, zero) - family.PLANTED
        if min(abs(planted), abs(zero)) >= LEAST_LENGTH
        else math.pi,
        "least_assignment": min(min(right_of(counts, wire)) for wire in (0, family.TARGET)),
        "assignment_moved": float(np.max(np.ptp(right, axis=0))),
        "least_kept": least_kept(counts),
        "dip": sum(s["other_dip"] for s in read) / back if back else None,
        "return": sum(s["other_return"] for s in read) / swing if swing else None,
        "near": 2 * sum(s["pairs_swing"] for s in read) / swing if swing else None,
        "neighbor_in": states,
    }


def verdict(found: dict[str, Any]) -> str:
    states = list(found["neighbor_in"].values())
    if abs(found["planted_off"]) > TOLERANCE or found["least_assignment"] < ASSIGNED:
        return "void"
    if found["least_kept"] < LEAST_KEPT or not all(s and s["moved"] for s in states):
        return "void"
    if found["assignment_moved"] > STRAYED or max(abs(v) for s in states for v in s["moved"].values()) > MOVED:
        return "drifts"
    for s in states:
        plain = [z for name, z in s["along_z"].items() if name.startswith("plain")]
        if max(abs(z) for z in (*plain, s["along_z"][f"other {AT}"])) > TIPPED or max(plain) - min(plain) > TWISTED:
            return "tips"
    if max(s["gate"][AT] for s in states) > -BACK or max(s["swing"] for s in states) > -SWING:
        depths = [(s["gate"][s["least_at"]], s["gate"][s["least_at"]] - s["gate"][family.LONG]) for s in states]
        if any(g > -BACK or a > -SWING for g, a in depths):
            return "not reproduced"
        return "moved to " + " or ".join(map(str, sorted({s["least_at"] for s in states})))
    shape = "fast parts" if sum(s["chi2"] for s in states) > MOST_CHI2 else "slow curve"
    front = " or ".join(map(str, sorted({s["front"] for s in states})))
    places = [
        f"{part} in the qubit"
        if found[part] > HIGH
        else f"{part} in the gate"
        if found[part] < LOW
        else f"{part} between"
        for part in ("dip", "return")
    ]
    memory = "last rest" if abs(found["near"] - 1) <= NEAR else "longer memory"
    return ", ".join([shape, f"front by {front}", *places, memory])


def written(found: dict[str, Any]) -> dict[str, Any]:
    """A site as the record holds it; the last digits of a turn differ between processors."""

    def short(value: Any) -> Any:
        if isinstance(value, dict):
            return {str(k): short(v) for k, v in value.items()}
        if isinstance(value, list):
            return [short(v) for v in value]
        return round(value, 4) + 0.0 if isinstance(value, float) else value

    out: dict[str, Any] = short({**found, "verdict": verdict(found)})
    return out


def analyze(run: Path) -> dict[str, Any]:
    data = (run / "collect.json").read_bytes()
    head, *groups = json.loads(data)
    if len(groups) != 1 or groups[0]["group"] != family.FAMILY:
        raise ValueError(f"groups {[g['group'] for g in groups]}")
    if void := first_rule.custody(head, groups[0]["executed"]):
        raise ValueError(f"void: {'; '.join(void)}")
    whole = json.loads((run / "record.json").read_text(encoding="utf-8"))
    if family.sent_otherwise(whole):
        raise ValueError("void: the circuits were sent in another order than the case")
    layouts = [r["initial_layout"] for r in whole["groups"][0]["replicas"]]
    index = family.placed(layouts)
    if index is None:
        raise ValueError(f"void: placements {layouts}")
    counts = first_rule.collected(groups[0], {c.name for c in family.design()}, family.SHOTS)
    sites = [site(counts[n], layouts[n]) for n in index]
    return {
        "schema": "kernel-cz-short-rests-v1",
        "run": run.name,
        "collect_sha256": hashlib.sha256(data).hexdigest(),
        "verdict": next(verdict(s) for s in sites if s["center"] == SUBJECT),
        "sites": [written(s) for s in sites],
    }


# What one rest adds, in rad, by the rest in dt: a sixth of G as the job of 2027-01-01 read it at 151.
READ_AT = (0, 8, 17, 34, 70, 310)
LAST = ((0, -0.119, -0.085, -0.02, 0.052, 0.078), (0, -0.088, -0.079, -0.022, 0.013, 0.04))


class Fault(NamedTuple):
    size: float = 1.0  # of the curve that was read
    start: int = 0  # dt by which the swing is whole; 0 for a line from 0 to 8 dt
    own: float = 0.0  # share of the curve up to 8 dt that is a phase of the qubit
    later: float = 0.0  # the same share of the curve from there on
    memory: float = 0.0  # share by which a rest counts less where a rest of 310 dt stands before it
    ripple: float = 0.0  # rad for each rest of up to 34 dt
    period: float = 4.2  # dt
    phase: float = 0.0  # rad
    narrow: float = 0.0  # dt; if set, the curve up to 34 dt is a dip of this width at center
    center: float = 8.0  # dt
    offset: float = 0.0  # rad per dt
    drift: float = 0.0  # rad per dt by which the offset rises over the job
    bend: float = 0.0  # rad per dt by which it is greater at both ends than in the middle
    inner: float = 0.0  # the share own and later rise by in the two middle passes
    tilt: float = 0.0  # along z in circuits with a cz
    lift: float = 0.15  # along z in circuits with pulses


def added(fault: Fault, bit: int, rest: int) -> float:
    """Turn that one rest adds to what no rest gives."""
    at, curve = list(READ_AT), list(LAST[bit])
    if fault.start:
        at, curve = [0, fault.start, *at[1:]], [0, curve[1], *curve[1:]]
    wave = fault.ripple * math.sin(2 * math.pi * rest / fault.period + fault.phase) if 0 < rest <= 34 else 0.0
    if fault.narrow and rest <= 34:
        return LAST[bit][1] * math.exp(-(((rest - fault.center) / fault.narrow) ** 2)) * (rest > 0) + wave
    return fault.size * float(np.interp(rest, at, curve)) + wave


def rests_of(kind: str, rest: int) -> int:
    """All waits of a circuit behind the preparation, in dt."""
    bare = kind.removeprefix(family.STILL)
    if bare not in family.RESTS:
        return 0
    extra = (family.MANY - 1) * (2 * family.LONG - rest + family.CZ_DT) if bare == "other" else 0
    return int(sum(family.waits(bare, rest))) + extra


def angle_of(fault: Fault, kind: str, bit: int, repeats: int, rest: int, offset: float) -> float:
    bare = kind.removeprefix(family.STILL)
    if bare not in family.RESTS:
        return family.PLANTED if kind == "planted" else 0.0
    gaps = family.waits(bare, rest)
    turn = offset * rests_of(kind, rest)
    if not repeats:
        return turn
    turn += family.MANY * 0.14
    for gap in gaps[:-1]:
        if bare == "other":
            early = added(fault, bit, min(gap, AT))
            turn += fault.own * early + fault.later * (added(fault, bit, gap) - early)
        else:
            less = fault.memory if bare == "pairs" and gap != family.LONG else 0.0
            turn += (1 - less) * added(fault, bit, gap)
    return turn


def laws_of(fault: Fault) -> dict[str, Array]:
    """Law of the readings of one site for each circuit as sent.

    The readout errs by 0.01 and 0.02, and both qubits live as short as the check before the send admits.
    """

    def law_of(values: dict[int, float]) -> Array:
        law, index = np.ones(2**family.WIRES), np.arange(2**family.WIRES)
        for wire in range(family.WIRES):
            one = 0.01 + values.get(wire, 0.0) * 0.97
            law = law * np.where(index >> wire & 1, one, 1 - one)
        return np.asarray(law / law.sum())

    place = {c.name: n / (len(family.design()) - 1) - 0.5 for n, c in enumerate(family.design())}
    out = {
        f"{family.READ}-{bit}-c{n}": law_of(dict.fromkeys(range(family.WIRES), bit))
        for bit in (0, 1)
        for n in family.PASSES
    }
    for kind, bit, repeats, rest, axes in family.rows():
        for n in family.PASSES:
            for axis in axes:
                name = family.sent_as(family.name_of(kind, bit, repeats, rest, axis), n)
                changed = fault.inner * (n in (1, 2))
                turn = angle_of(
                    fault._replace(own=fault.own + changed, later=fault.later + changed),
                    kind,
                    bit,
                    repeats,
                    rest,
                    fault.offset + fault.drift * place[name] + fault.bend * (2 * place[name]) ** 2,
                )
                time = 4e-9 * (rests_of(kind, rest) + family.MANY * family.LONGEST)
                length = 0.95 * math.exp(-time / family.LEAST_T2)
                up = (fault.tilt if repeats else 0.0) + (fault.lift if "early" in kind else 0.0)
                up += 1 - math.exp(-time / family.LEAST_T1)
                kept = 0.97 * math.exp(-time / family.LEAST_NEIGHBOR_T1)
                seen = {"x": length * math.cos(turn), "y": length * math.sin(turn), "z": up}[axis]
                out[name] = law_of({0: (1 - seen) / 2, family.TARGET: kept * bit})
    return out


KHZ = before.KHZ
GATE = ("dip in the gate", "return in the gate", "last rest")
CASES: dict[str, tuple[Fault, tuple[str, ...]]] = {
    "as read, in the gate": (Fault(), ("slow curve", *GATE)),
    "as read, in the qubit": (
        Fault(own=1, later=1),
        ("slow curve", "dip in the qubit", "return in the qubit", "last rest"),
    ),
    "as read, half in each": (Fault(own=0.5, later=0.5), ("slow curve", "dip between", "return between", "last rest")),
    "the dip in the gate, the return in the qubit": (Fault(later=1), ("dip in the gate", "return in the qubit")),
    "the dip in the qubit, the return in the gate": (Fault(own=1), ("dip in the qubit", "return in the gate")),
    "whole by 2 dt": (Fault(start=2), ("slow curve", "front by 2", *GATE)),
    "whole by 4 dt": (Fault(start=4), ("front by 4", *GATE)),
    "a rest counts half behind a long one": (Fault(memory=0.5), ("dip in the gate", "longer memory")),
    "a dip of 3 dt about 8": (Fault(narrow=3), ("fast parts", "dip in the gate")),
    "a dip of 2 dt about 5": (Fault(narrow=2, center=5), ("moved to 5",)),
    "ripples of 0.02 rad each, 2.5 dt": (Fault(ripple=0.02, period=2.5), ("fast parts",)),
    "ripples of 0.02 rad each, 4.2 dt": (Fault(ripple=0.02), ("fast parts",)),
    "ripples of 0.01 rad each, 4.2 dt": (Fault(ripple=0.01), ("fast parts",)),
    "ripples of 0.02 rad each, 6 dt, a quarter on": (Fault(ripple=0.02, period=6, phase=math.pi / 2), ("fast parts",)),
    "ripples of 0.01 rad each, 6 dt": (Fault(ripple=0.01, period=6), ("fast parts",)),
    "ripples of 0.01 rad each, 9 dt, a quarter on": (Fault(ripple=0.01, period=9, phase=math.pi / 2), ("fast parts",)),
    "ripples of 0.02 rad each, 12 dt": (Fault(ripple=0.02, period=12), ("slow curve",)),
    "gone": (Fault(size=0.0), ("not reproduced",)),
    "a third of its size": (Fault(size=0.33), ("not reproduced",)),
    "20 kHz": (Fault(offset=20 * KHZ), ("slow curve", *GATE)),
    "15 kHz of drift": (Fault(drift=15 * KHZ), ("slow curve", *GATE)),
    "15 kHz more at both ends": (Fault(bend=15 * KHZ), ("slow curve", *GATE)),
    "in the gate, in the qubit in the two middle passes": (Fault(inner=1.0), ("drifts",)),
    "0.7 of its size": (Fault(size=0.7), ("slow curve", *GATE)),
    "a tilt of 0.3": (Fault(tilt=0.3), ("tips",)),
}


def numbers(found: dict[str, Any]) -> dict[str, float]:
    one = found["neighbor_in"]["0"]
    if not all(s and s["moved"] for s in found["neighbor_in"].values()):
        return {}
    return {
        "dip": found["dip"],
        "return": found["return"],
        "near": found["near"],
        "G(8)": one["gate"][AT],
        "swing": one["swing"],
        "chi2": sum(s["chi2"] for s in found["neighbor_in"].values()),
        "moved": one["moved"]["G(8) 01"],
    }


def trials(item: tuple[Fault, int, int]) -> list[tuple[str, dict[str, float]]]:
    fault, seed, count = item
    draws, laws = np.random.default_rng(seed), laws_of(fault)
    # One call draws the same numbers as one call for each circuit and job.
    drawn = draws.multinomial(family.SHOTS, np.stack(list(laws.values())), size=(count, len(laws))) @ FOUR
    places = {name: n for n, name in enumerate(laws)}
    tables = drawn[:, [places[name] for name in SENT]].reshape(count, len(NAMES), len(family.PASSES), 4)
    out = []
    for table in tables:
        found = read_site(table, LAYOUT)
        out.append((verdict(found), numbers(found)))
    return out


def simulate(count: int = TRIALS) -> dict[str, Any]:
    draws = np.random.default_rng(qrng_seeds.resolve(SIM_SEED)[0])
    seeds = draws.integers(2**31, size=len(CASES))
    items = [(fault, int(seed), count) for (fault, _), seed in zip(CASES.values(), seeds, strict=True)]
    out = {}
    for (label, (_, want)), read in zip(CASES.items(), parallel.ordered_map(trials, items, min_items=1), strict=True):
        names = [name for name, _ in read]
        seen = [r for _, r in read if r]
        columns = {k: [r[k] for r in seen] for k in (seen[0] if seen else ())}
        out[label] = {
            "right": round(sum(all(w in name.split(", ") for w in want) for name in names) / count, 3),
            "parts": {w: round(sum(w in name.split(", ") for name in names) / count, 3) for w in want},
            "mean": {k: round(float(np.mean(v)), 3) + 0.0 for k, v in columns.items()},
            "scatter": {k: round(float(np.std(v)), 3) for k, v in columns.items()},
            "verdicts": {name: round(names.count(name) / count, 3) for name in sorted(set(names))},
        }
    return {"schema": "kernel-cz-short-rests-simulation-v1", "trials": count, "cases": out}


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
