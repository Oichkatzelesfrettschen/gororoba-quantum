"""How the phase of a qubit settles behind a cz, and how long a rest brings the gate back.

The circuits are those of gororoba_quantum/kernel_cz_settling.py. T is the turn of seven cz with their waits and
pulses, less that of the same waits and pulses without the cz. For each state of the neighbor,

  D(d) = T(flip, first pulse d dt behind the cz) - T(plain, 310)   twice the phase then, less twice that at 302 dt,
  G(R) = T(plain, R) - T(plain, 0)                                 what a rest of R between the gates adds,
  misfit = [T(early) - T(plain, 310)] - [D(0) - D(8)]              0 if a pulse only reads the phase at its place.

All three are sums over the gates. A site has two verdicts. Both are one of these where it applies, in this order:

  void          as in kernel_cz_rest_rule: planted angle, readout, shots kept, or a mean of no length;
  drifts        D(0), D(8), what the pair adds or G(310) differs by more than MOVED between two of the four passes and
                the other two, or a share of right readings by more than STRAYED between two passes;
  tips          the center leaves the plane of x and y by more than TIPPED, or by amounts more than TWISTED apart.

The phase:

  not additive  the misfit exceeds MISFIT in a state: pulses do more than read the phase, and D is no curve of it;
  flat          |D| stays under LEAST at every start in both states;
  front by a, settled by b
                a, for each state alone: |D| is greatest at a later start than 0 and exceeds D(0), taken with its sign,
                by FRONT; a is the first start with SHARE of that change. Two states may name two starts, or one state
                none. Else "no front". b: the first start from which |D| stays under LEAST in both states, else "not
                settled"; where LEAST less or more one ERROR names another start, both stand.

The gate, which here means all that a rest adds and no pulse sees, a phase of the first 4 dt behind the cz included:

  phase moves   |D| reaches LEAST somewhere: G holds much of the turns of the waits, and no part is named;
  nothing added |G(310)| is under COUNTS in both states;
  uneven        neither b + g (1 - exp(-R/t)) nor a step from b to b + g at one rest of the sweep, b and g for each
                state and one time for both, meets the twelve turns: chi squared above MOST_CHI2 with 7 degrees of
                freedom;
  back by R     R is the first rest of the sweep that is no shorter than t80, the rest at which a law reaches SHARE of
                its value at 310 dt. Each law within 1 of the least chi squared names its rest, a step or an
                exponential, and all of them stand in the verdict. The fit runs twice: on T as read, right if the axis
                of the pulses makes D, and on T less what the waits add if the frequency makes it, 6/14 of the change
                of D up to R.

The question of the case is the phase at 151 and the gate at 109. The other verdicts are reported.

Usage: "$PYTHON" scripts/kernel_cz_settling_rule.py RUN [--out FILE | --check FILE]
       "$PYTHON" scripts/kernel_cz_settling_rule.py --simulate [--out FILE | --check FILE]
"""

from __future__ import annotations

import argparse
import functools
import hashlib
import itertools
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

import kernel_cz_settling as family  # noqa: E402
import parallel  # noqa: E402
import qrng_seeds  # noqa: E402

Array = growth.Array
TOLERANCE, LEAST_LENGTH, LEAST_KEPT = growth.TOLERANCE, growth.LEAST_LENGTH, growth.LEAST_KEPT
ASSIGNED, STRAYED, PAIRS = before.ASSIGNED, before.STRAYED, before.PAIRS
TIPPED, TWISTED = before.TIPPED, before.TWISTED
MOVED = 0.4  # rad, 5 errors of D in two passes less that in the other two
LEAST = 0.2  # rad, 5 errors of D
COUNTS = 0.15  # rad, 4 errors of G
MISFIT = 0.25  # rad, 5 errors
FRONT = 0.2  # rad, 5 errors of a difference of D
ERROR = 0.04  # rad, of D
CHANGES = (0.0, 0.1, 0.15, 0.2, 0.25, 0.3)  # rad, real first changes of D
CURVES = 20_000  # drawn for each
SHARE = 0.8
MOST_CHI2 = 26.0  # of 12 turns by 5 numbers; chance reaches it in 1 of 2,000
TIMES = np.geomspace(0.5, 600, 400)  # dt
INDEX = growth.INDEX
SIM_SEED = "qrng:docs/evidence/anu_qrng/draw-2026-12-25T163723Z.json#980"
TRIALS = 200
SUBJECTS = {151: "phase", 109: "gate"}
Turns = dict[tuple[str, int], growth.Point]  # rad and its error


def pooled(sent: dict[str, Array], passes: tuple[int, ...] = family.PASSES) -> dict[str, Array]:
    """Counts by the name of a circuit, summed over the named passes, each with its own readout."""
    out = {f"{family.READ}-{bit}-c0": sum(sent[f"{family.READ}-{bit}-c{n}"] for n in passes) for bit in (0, 1)}
    for kind, bit, repeats, rest, axes in family.rows():
        for axis in axes:
            name = family.name_of(kind, bit, repeats, rest, axis)
            out[name] = sum(sent[family.sent_as(name, n)] for n in passes)
    return {name: np.asarray(law) for name, law in out.items()}


def least_kept(counts: dict[str, Array]) -> float:
    """Least share of shots whose neighbor reads as prepared, over all circuits."""
    shares = []
    for kind, bit, repeats, rest, axes in family.rows():
        for axis in axes:
            law = counts[family.name_of(kind, bit, repeats, rest, axis)]
            shares.append(float(law[INDEX >> family.TARGET & 1 == bit].sum() / max(law.sum(), 1)))
    return min(shares)


def turns_of(counts: dict[str, Array], bit: int) -> tuple[Turns, float]:
    """T by kind and rest, each by the whole turns nearest to its neighbor in the sweep, and the least length."""
    points = {
        (kind, rest): growth.plane(counts, kind, bit, repeats, rest)
        for kind, b, repeats, rest, _ in family.rows()
        if b == bit and kind not in ("start", "planted", "legs")
    }
    least = min(abs(p) for p, _ in points.values())
    if least < LEAST_LENGTH:
        return {}, least
    out: Turns = {}

    def turn(kind: str, rest: int, near: float) -> growth.Point:
        (full, one), (bare, two) = points[kind, rest], points[family.STILL + kind, rest]
        return growth.angle(full, bare, near), math.hypot(one, two)

    near = 0.0
    for rest in family.RESTS:
        out["plain", rest] = turn("plain", rest, near)
        near = out["plain", rest][0]
    for kind in family.PULSED:
        out[kind, family.LONG] = turn(kind, family.LONG, near)
    return out, least


def by_waits(phase: dict[int, float], rest: int) -> float:
    """Turn that six waits of rest dt make if D is all of the frequency; a pulse reads the phase at its middle."""
    if not rest:
        return 0.0
    places = [start + family.SX_DT / 2 for start in family.STARTS]
    curve = [*(phase[start] for start in family.STARTS), 0.0]
    there = float(np.interp(rest, [*places, family.LONG - family.SX_DT / 2], curve))
    return (family.MANY - 1) / (2 * family.MANY) * (there - phase[0])


def recovery(states: list[dict[str, Any]], less_waits: bool) -> dict[str, Any]:
    """The rest that brings SHARE of the change of the gate at 310 dt, from one law through the turns of both states."""
    rests = np.array(family.RESTS, dtype=float)
    # One line for each law: how much of its change it has made at each rest, and where it reaches SHARE of the last.
    laws = np.concatenate([1 - np.exp(-rests / TIMES[:, None]), (rests >= rests[1:, None]).astype(float)])
    near = np.concatenate([-TIMES * np.log(1 - SHARE * (1 - np.exp(-family.LONG / TIMES))), rests[1:]])
    misses = np.zeros(len(laws))
    for found in states:
        turns, errors = (np.array([found["plain"][r][n] for r in family.RESTS]) for n in (0, 1))
        if less_waits:
            turns = turns - [by_waits(found["phase"], r) for r in family.RESTS]
        weight = 1 / errors**2
        law = laws - (laws @ weight / weight.sum())[:, None]
        off = turns - turns @ weight / weight.sum()
        misses += float(off**2 @ weight) - (law @ (weight * off)) ** 2 / (law**2 @ weight)
    within = near[misses <= misses.min() + 1]
    return {
        "t80_dt": float(near[misses.argmin()]),
        "from_dt": float(within.min()),
        "to_dt": float(within.max()),
        "in_a_step": bool(misses.argmin() >= len(TIMES)),
        "rests": sorted({next(r for r in family.RESTS[1:] if r >= min(t, family.LONG)) for t in within.tolist()}),
        "chi2": float(misses.min()),
    }


def state(counts: dict[str, Array], bit: int) -> dict[str, Any] | None:
    """The readings of a site with its neighbor in bit, or None where a mean has no length."""
    turns, least = turns_of(counts, bit)
    if not turns:
        return None
    at = family.LONG
    plain, zero = turns["plain", at][0], turns["plain", 0][0]
    curve = {start: turns[kind, at][0] - plain for kind, start in family.FLIPS.items()}
    early = turns["early", at][0] - plain
    tall = [(kind, rest) for kind, b, n, rest, axes in family.rows() if b == bit and n and "z" in axes]
    return {
        "seven_in_a_row": zero,
        "plain": {rest: turns["plain", rest] for rest in family.RESTS},
        "phase": curve,
        "pair_adds": early,
        "misfit": early - (curve[0] - curve[family.SX_DT]),
        "gate": {rest: turns["plain", rest][0] - zero for rest in family.RESTS[1:]},
        "along_z": {f"{k} {r}": growth.mean(counts, k, bit, family.MANY, r, "z")[0] for k, r in tall},
        "least_length": least,
    }


def watched(found: dict[str, Any]) -> dict[str, float]:
    return {
        "D(0)": found["phase"][0],
        "D(8)": found["phase"][8],
        "pair": found["pair_adds"],
        "G(310)": found["gate"][family.LONG],
    }


def site(sent: dict[str, Array], layout: list[int]) -> dict[str, Any]:
    counts = pooled(sent)
    zero, planted, legs = (growth.plane(counts, kind, 0, 0)[0] for kind in ("start", "planted", "legs"))
    halves = [[pooled(sent, half) for half in (p, tuple(n for n in family.PASSES if n not in p))] for p in PAIRS]
    right = [[growth.right_of(pooled(sent, (n,)), wire) for wire in (0, family.TARGET)] for n in family.PASSES]
    states: dict[str, Any] = {}
    for bit in (0, 1):
        states[str(bit)] = found = state(counts, bit)
        if not found:
            continue
        found["moved"] = {}
        for pair, both in zip(PAIRS, halves, strict=True):
            one, two = (state(c, bit) for c in both)
            if not (one and two):
                found["moved"] = None
                break
            a, b = watched(one), watched(two)
            found["moved"] |= {f"{p} {pair[0]}{pair[1]}": b[p] - a[p] for p in a}
    return {
        "center": layout[0],
        "legs_turn": growth.angle(legs, zero) if min(abs(legs), abs(zero)) >= LEAST_LENGTH else None,
        "neighbor": layout[family.TARGET],
        "planted_off": growth.angle(planted, zero) - family.PLANTED
        if min(abs(planted), abs(zero)) >= LEAST_LENGTH
        else math.pi,
        "least_assignment": min(min(growth.right_of(counts, wire)) for wire in (0, family.TARGET)),
        "assignment_moved": float(np.max(np.ptp(right, axis=0))),
        "least_kept": least_kept(counts),
        "recovery": {
            name: recovery(list(states.values()), less) for name, less in (("as read", False), ("less waits", True))
        }
        if all(states.values())
        else None,
        "neighbor_in": states,
    }


def withheld(found: dict[str, Any]) -> str:
    """The verdict that stands before both questions, or nothing."""
    states = list(found["neighbor_in"].values())
    if abs(found["planted_off"]) > TOLERANCE or found["least_assignment"] < ASSIGNED:
        return "void"
    if found["least_kept"] < LEAST_KEPT or not all(s and s["moved"] for s in states):
        return "void"
    if found["assignment_moved"] > STRAYED or max(abs(v) for s in states for v in s["moved"].values()) > MOVED:
        return "drifts"
    heights = [list(s["along_z"].values()) for s in states]
    if max(abs(v) for z in heights for v in z) > TIPPED or max(max(z) - min(z) for z in heights) > TWISTED:
        return "tips"
    return ""


def front_of(curve: dict[int, float]) -> int | None:
    """The start at which most of the first change of D is over, if D first moves away from nothing."""
    top = max(family.STARTS, key=lambda d: abs(curve[d]))
    way = curve[top] - curve[0]
    if way * curve[top] <= 0 or abs(way) < FRONT:
        return None
    return next(d for d in family.STARTS if (curve[d] - curve[0]) / way >= SHARE)


def settled_by(curves: list[dict[int, float]], bound: float) -> int | None:
    """The first start from which D stays under the bound in both states."""
    late = [d for d in family.STARTS if max(abs(c[d]) for c in curves) >= bound]
    return next((d for d in family.STARTS if not late or d > late[-1]), None)


def phase_of(found: dict[str, Any]) -> str:
    states = list(found["neighbor_in"].values())
    if max(abs(s["misfit"]) for s in states) > MISFIT:
        return "not additive"
    curves = [s["phase"] for s in states]
    if settled_by(curves, LEAST) == family.STARTS[0]:
        return "flat"
    fronts = [front_of(c) for c in curves]
    seen = sorted({a for a in fronts if a is not None})
    front = f"front by {' or '.join(map(str, seen))}" if seen else "no front"
    if seen and None in fronts:
        front += " in one state"
    ends = {settled_by(curves, bound) for bound in (LEAST - ERROR, LEAST, LEAST + ERROR)}
    named = [str(b) for b in sorted(b for b in ends if b is not None)]
    if not named:
        return f"{front}, not settled"
    return f"{front}, settled by {' or '.join([*named, *(['not'] if None in ends else [])])}"


def gate_of(found: dict[str, Any]) -> str:
    states = list(found["neighbor_in"].values())
    if max(abs(v) for s in states for v in s["phase"].values()) >= LEAST:
        return "phase moves"
    if max(abs(s["gate"][family.LONG]) for s in states) < COUNTS:
        return "nothing added"
    both = [recovery(states, less_waits) for less_waits in (False, True)]
    if min(back["chi2"] for back in both) > MOST_CHI2:
        return "uneven"
    rests = sorted({r for back in both for r in back["rests"]})
    return f"back by {' or '.join(map(str, rests))}"


def verdicts(found: dict[str, Any]) -> dict[str, str]:
    held = withheld(found)
    return {"phase": held or phase_of(found), "gate": held or gate_of(found)}


def written(found: dict[str, Any]) -> dict[str, Any]:
    """A site as the record holds it; the last digits of a turn differ between processors."""
    out = before.rounded({**found, "verdicts": verdicts(found)})
    for s in filter(None, out["neighbor_in"].values()):
        s["plain"] = {rest: [round(v, 4) for v in turn] for rest, turn in s["plain"].items()}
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
        "schema": "kernel-cz-settling-v1",
        "run": run.name,
        "collect_sha256": hashlib.sha256(data).hexdigest(),
        "verdicts": {str(s["center"]): verdicts(s)[SUBJECTS[s["center"]]] for s in sites if s["center"] in SUBJECTS},
        "sites": [written(s) for s in sites],
    }


class Law(NamedTuple):
    """What a cz does to the center with the neighbor in one state."""

    first: float = 0.13  # rad of a gate that stands alone
    losses: tuple[tuple[float, float], ...] = ()  # rad that a gate loses at once behind another, and dt by 1/e
    step: float = 0.0  # dt; if set, the losses last whole up to this rest and are gone from there on
    fades: tuple[tuple[float, float], ...] = ()  # rad in all and dt, by 1/e, of each shift behind a gate
    axis: float = 0.0  # rad by which the axis of a pulse is off that starts as the gate ends
    outlasts: float = 0.0  # dt in which that fades with the start of the pulse, by 1/e; 0 for only at once
    tilt: tuple[float, float] = (0.0, 0.0)  # rad of a gate about x and y


class Fault(NamedTuple):
    laws: tuple[Law, Law] = (Law(), Law())
    offset: float = 0.0  # rad per dt at all times
    drift: float = 0.0  # rad per dt by which that rises over the job
    bend: float = 0.0  # rad per dt by which it is greater at both ends than in the middle
    twist: float = 0.0  # rad per dt of a cubic drift at the end, less at the start
    after: float = 0.0  # rad by which the axis is off for a pulse that starts as another ends behind a cz
    over: float = 0.0  # share by which a pulse on the center turns too far
    stays: float = 250.0  # us in which the neighbor leaves 1, by 1/e
    scale: float = 1.0  # of the planted angle


def lost(law: Law, rest: int) -> float:
    """What a gate lacks after a rest."""
    if law.step:
        return sum(size for size, _ in law.losses) if rest < law.step else 0.0
    return sum(size * math.exp(-rest / time) for size, time in law.losses)


def center(fault: Fault, kind: str, bit: int, repeats: int, rest: int, offset: float) -> before.Vector:
    """Bloch vector of the center before it is read, with pulses of their real length and relaxation in the waits."""
    law, size = fault.laws[bit], family.SX_DT
    v: before.Vector = (0.95, 0.0, 0.0)
    if kind in ("start", "planted", "legs"):
        return before.about_z(v, family.PLANTED * fault.scale) if kind == "planted" else v

    def idle(v: before.Vector, since: float, till: float) -> before.Vector:
        turn = offset * (till - since)
        if repeats:
            turn += sum(a * (math.exp(-since / t) - math.exp(-till / t)) for a, t in law.fades)
        v = before.about_z(v, turn)
        flat, up = math.exp((since - till) / before.T2), math.exp((since - till) / before.T1)
        return flat * v[0], flat * v[1], 1 + up * (v[2] - 1)

    def pulse(v: before.Vector, since: int, sign: int, follows: bool) -> before.Vector:
        off = 0.0
        if repeats:
            off = law.axis * (math.exp(-since / law.outlasts) if law.outlasts else float(since == 0))
            off += fault.after if follows else 0.0
        push = sign * math.pi * (1 + fault.over) / size
        for n in range(size):
            v = idle(v, since + n, since + n + 0.5)
            v = before.about(v, push * math.cos(off), push * math.sin(off), 0.0)
            v = idle(v, since + n + 0.5, since + n + 1)
        return v

    starts = family.starts_of(kind.removeprefix(family.STILL))
    for n in range(family.MANY):
        if repeats:
            turn = law.first - (lost(law, rest) if n else 0.0) + offset * before.GATE
            v = before.about_z(before.about(v, *law.tilt, turn), math.pi * bit)
        now, till = 0, rest if n < family.MANY - 1 else family.LONG
        for start, sign in zip(starts or (), (1, -1), strict=False):
            v = pulse(idle(v, now, start), start, sign, follows=sign < 0 and start == now)
            now = start + size
        v = idle(v, now, till)
    return v


@functools.cache
def lengths() -> dict[str, int]:
    """Time of each circuit on the center, which never stands idle without a delay, in dt."""
    times = {"cz": before.GATE, "x": family.SX_DT, "sx": family.SX_DT}
    out = {}
    for circuit in family.design():
        steps = [step.operation for step in circuit.data if step.qubits[0] == circuit.qubits[0]]
        out[circuit.name] = sum(int(s.params[0]) if s.name == "delay" else times.get(s.name, 0) for s in steps)
    return out


def laws_of(fault: Fault) -> dict[str, Array]:
    """Law of the readings of one site for each circuit as sent, with errors of the readout of 0.01 and 0.02."""

    def law_of(values: dict[int, float]) -> Array:
        law = np.ones(len(INDEX))
        for wire in range(family.WIRES):
            one = 0.01 + values.get(wire, 0.0) * 0.97
            law = law * np.where(INDEX >> wire & 1, one, 1 - one)
        return np.asarray(law / law.sum())

    place = {c.name: n / (len(family.design()) - 1) - 0.5 for n, c in enumerate(family.design())}
    reads = {(bit, n): f"{family.READ}-{bit}-c{n}" for bit in (0, 1) for n in family.PASSES}
    out = {name: law_of(dict.fromkeys(range(family.WIRES), bit)) for (bit, _), name in reads.items()}
    for kind, bit, repeats, rest, axes in family.rows():
        moves = fault.drift or fault.bend or fault.twist
        fixed = None if moves else center(fault, kind, bit, repeats, rest, fault.offset)
        for axis in axes:
            for n in family.PASSES:
                name = family.sent_as(family.name_of(kind, bit, repeats, rest, axis), n)
                at = 2 * place[name]
                now = fault.offset + fault.drift * at / 2 + fault.bend * at**2 + fault.twist * at**3
                seen = fixed or center(fault, kind, bit, repeats, rest, now)
                held = math.exp(-lengths()[name] * first_rule.DT * 1e6 / fault.stays) if bit else 0.0
                out[name] = law_of({0: (1 - seen["xyz".index(axis)]) / 2, family.TARGET: held})
    return out


KHZ = before.KHZ
EDGE = (Law(0.15, fades=((0.45 / 7, 16),), axis=-0.043), Law(0.11, fades=((0.31 / 7, 49),), axis=-0.027))
SHIFTS = (Law(0.0, fades=((7.63 / 7, 81), (-0.982, 1.7))), Law(0.0, fades=((58.89 / 7, 19), (-8.419, 18.9))))
GATES = (0.37 / 6, 0.18 / 6)


# The same axis when it fades with the start of the pulse, each set to D(0) and D(8) of the job of 2026-12-31.
FADED_2 = (
    Law(0.15, fades=((0.478 / 7, 16),), axis=-0.0446, outlasts=2),
    Law(0.11, fades=((0.317 / 7, 49),), axis=-0.0275, outlasts=2),
)
FADED_5 = (
    Law(0.15, fades=((0.661 / 7, 16),), axis=-0.065, outlasts=5),
    Law(0.11, fades=((0.377 / 7, 49),), axis=-0.0354, outlasts=5),
)


def regained(time: float, sizes: tuple[float, float] = GATES) -> tuple[Law, Law]:
    return Law(0.03, ((sizes[0], time),)), Law(0.01, ((sizes[1], time),))


def shaped(*parts: tuple[float, float], step: float = 0.0) -> tuple[Law, Law]:
    """The sizes read at 109, in parts of a share and a time."""
    one, two = (Law(0.03, tuple((share * size, time) for share, time in parts), step) for size in GATES)
    return one, two


def with_waits(laws: tuple[Law, Law], turn: float, time: float) -> tuple[Law, Law]:
    """The same with waits of turn rad in all behind seven gates."""
    one, two = (law._replace(fades=((turn / 7, time),)) for law in laws)
    return one, two


def among(values: tuple[int, ...], must: tuple[int, ...]) -> list[str]:
    """Every list of values, as a verdict writes it, that holds one of must."""
    lists = [c for n in range(1, len(values) + 1) for c in itertools.combinations(values, n) if set(c) & set(must)]
    return [" or ".join(map(str, c)) for c in lists]


def named(*rests: int) -> set[str]:
    """Every verdict of the gate that names one of the rests, alone or beside others."""
    return {f"back by {r}" for r in among(family.RESTS[1:], rests)}


def settled(ends: int, *fronts: int, one_state: bool = False, beside: int | None = None) -> set[str]:
    """Every verdict of the phase that names the end, or one beside it within an error of the bound, and one of the
    fronts, or no front where none is given."""
    first = [f"front by {a}" for a in among(family.STARTS[1:], fronts)] if fronts else ["no front"]
    if one_state:
        first = [f"{a} in one state" for a in first]
    last = among(family.STARTS, (ends,) if beside is None else (ends, beside))
    return {f"{a}, settled by {b}{c}" for a in first for b in last for c in ("", " or not")}


Right = tuple[set[str], set[str]]
MIXED = {"phase moves"}
GUARDED = {"flat"}.union(*(settled(d) for d in family.STARTS))
# The rule misreads this one: the errors do not tell two times from one. It stands in the record as a limit.
BLIND = "109, half back in 4 dt, half in 100 dt"
CASES: dict[str, tuple[Fault, Right]] = {
    "151 as fitted, the axis off only at once": (
        Fault(EDGE),
        (settled(120, 2), MIXED),
    ),
    "151, the axis off by a share that fades in 2 dt": (
        Fault(FADED_2),
        (settled(120, 2, 4), MIXED),
    ),
    "151, the axis off by a share that fades in 5 dt": (
        Fault(FADED_5),
        (settled(120, 4, 8), MIXED),
    ),
    "151 as fitted, two shifts": (Fault(SHIFTS), ({"tips"}, {"tips"})),
    "151, waits alone, faded in 16 and 49 dt": (
        Fault((EDGE[0]._replace(axis=0), EDGE[1]._replace(axis=0))),
        (settled(120), MIXED),
    ),
    "a front with the neighbor in 0 alone, the other state the other way": (
        Fault(
            (
                EDGE[0]._replace(fades=((0.25 / 7, 20),), axis=-0.025),
                EDGE[1]._replace(fades=((0.25 / 7, 20),), axis=0.01),
            )
        ),
        (settled(16, 2, one_state=True, beside=40), MIXED),
    ),
    "a pulse that follows a pulse is off by 0.03": (Fault(after=0.03), ({"not additive"}, {"nothing added"})),
    "nothing": (Fault(), ({"flat"}, {"nothing added"})),
    "nothing, 20 kHz": (Fault(offset=20 * KHZ), ({"flat"}, {"nothing added"})),
    **{
        f"109 as read, regained in {time} dt": (Fault(regained(time)), ({"flat"}, named(right)))
        for time, right in ((2, 8), (8, 17), (16, 34), (35, 70), (150, 310))
    },
    "109, regained in 8 dt, waits of -0.034 in all": (
        Fault(with_waits(regained(8), -0.034, 30)),
        ({"flat"}, named(17)),
    ),
    "109, regained in 8 dt, waits of 0.08 in all": (
        Fault(with_waits(regained(8), 0.08, 40)),
        (GUARDED, named(17) | MIXED),
    ),
    "109, regained in 8 dt, waits of -0.08 in all": (
        Fault(with_waits(regained(8), -0.08, 40)),
        (GUARDED, named(17) | MIXED),
    ),
    "waits of 0.08 in all, no change of the gate": (
        Fault(with_waits((Law(), Law()), 0.08, 40)),
        (GUARDED, {"nothing added"} | MIXED),
    ),
    # No gate changes here; what a rest adds is there after the first 4 dt, and no pulse sees it.
    "a phase of 0.30 and 0.15 rad within 1 dt behind the gates": (
        Fault((Law(fades=((0.05, 0.5),)), Law(fades=((0.025, 0.5),)))),
        ({"flat"}, named(8)),
    ),
    "109, back in one step at 12 dt": (Fault(shaped((1, 1), step=12)), ({"flat"}, named(17))),
    BLIND: (
        Fault(shaped((0.5, 4), (0.5, 100))),
        ({"flat"}, named(310) | {"uneven"}),
    ),
    "109, back in 5 dt, then 0.3 too far, gone in 40 dt": (
        Fault(shaped((1.3, 5), (-0.3, 40))),
        ({"flat"}, named(8, 17) | {"uneven"}),
    ),
    "109, regained in 8 dt, 5 kHz of drift": (Fault(regained(8), drift=5 * KHZ), ({"flat"}, named(17))),
    "109, regained in 8 dt, 25 kHz more at both ends of the job": (
        Fault(regained(8), bend=25 * KHZ),
        ({"flat", "drifts"}, named(17) | {"drifts"}),
    ),
    "109, regained in 8 dt, 15 kHz of cubic drift": (
        Fault(regained(8), twist=15 * KHZ),
        (GUARDED | {"drifts"}, named(17) | MIXED | {"drifts", "uneven"}),
    ),
    "30 kHz of drift": (Fault(drift=30 * KHZ), ({"flat", "drifts"}, {"nothing added", "drifts"})),
    "109, regained in 8 dt, pulses 2 percent too far": (Fault(regained(8), over=0.02), ({"flat"}, named(17))),
    "a tilt of 0.24 rad at 6 kHz": (
        Fault((Law(tilt=(0.24, 0.0)), Law(tilt=(0.24, 0.0))), offset=6 * KHZ),
        ({"tips", "flat"}, {"tips", "nothing added"}),
    ),
    "the neighbor leaves 1 in 15 us": (Fault(regained(8), stays=15), ({"void"}, {"void"})),
    "a planted angle played at 0.8 of its size": (Fault(scale=0.8), ({"void"}, {"void"})),
}
LAYOUT = [151, 150, 152, 138, 149, 153]


def numbers(found: dict[str, Any]) -> dict[str, float]:
    """The readings whose scatter the bounds of the rule are held against, with the neighbor in 0."""
    one, two = found["neighbor_in"].values()
    if not (one and two and one["moved"]):
        return {}
    curve = one["phase"]
    return {
        "D(0)": curve[0],
        "D(2)": curve[2],
        "G(310)": one["gate"][family.LONG],
        "misfit": one["misfit"],
        "S(2) - S(0)": sum(s["phase"][2] - s["phase"][0] for s in (one, two)),
        "D(0) moved": one["moved"]["D(0) 01"],
        "G(310) moved": one["moved"]["G(310) 01"],
        "along z": one["along_z"]["flip0 310"],
        "t80 as read": found["recovery"]["as read"]["t80_dt"],
        "t80 less waits": found["recovery"]["less waits"]["t80_dt"],
    }


def trials(item: tuple[Fault, int, int]) -> list[tuple[str, str, dict[str, float]]]:
    fault, seed, count = item
    draws, laws = np.random.default_rng(seed), laws_of(fault)
    found = [site(drawn(laws, draws), LAYOUT) for _ in range(count)]
    return [(verdicts(f)["phase"], verdicts(f)["gate"], numbers(f)) for f in found]


def drawn(laws: dict[str, Array], draws: np.random.Generator) -> dict[str, Array]:
    return {name: draws.multinomial(family.SHOTS, law) for name, law in laws.items()}


def expected(fault: Fault) -> dict[str, Any]:
    """The readings of a fault without the noise of shots."""
    found = site({name: 1e7 * law for name, law in laws_of(fault).items()}, LAYOUT)
    keep = ("phase", "pair_adds", "misfit", "gate", "along_z")
    return {bit: before.rounded({k: s[k] for k in keep}) if s else None for bit, s in found["neighbor_in"].items()}


def named_fronts(curves: list[list[float]]) -> list[int | None]:
    return [front_of(dict(zip(family.STARTS, curve, strict=True))) for curve in curves]


def fronts(draws: np.random.Generator) -> dict[str, dict[str, float]]:
    """For a real first change of each size in D, the share of curves that name each front, or none.

    The errors are steady and drawn for each start alone; a drift over the job is in CASES."""
    rise = np.array((0, 1, 1, 0.9, 0.6, 0, 0))
    rest = np.array((-0.1, -0.1, -0.1, -0.1, -0.1, -0.05, 0))
    batches = [(rest - c * rise + draws.normal(0, ERROR, (CURVES, len(family.STARTS)))).tolist() for c in CHANGES]
    shares = {}
    for change, named in zip(CHANGES, parallel.ordered_map(named_fronts, batches, min_items=1), strict=True):
        shares[str(change)] = {
            str(a): round(named.count(a) / CURVES, 4) for a in (None, *family.STARTS[1:]) if a in named
        }
    return shares


def simulate(count: int = TRIALS) -> dict[str, Any]:
    draws = np.random.default_rng(qrng_seeds.resolve(SIM_SEED)[0])
    seeds = draws.integers(2**31, size=len(CASES))
    items = [(fault, int(seed), count) for (fault, _), seed in zip(CASES.values(), seeds, strict=True)]
    out = {}
    for label, read in zip(CASES, parallel.ordered_map(trials, items, min_items=1), strict=True):
        out[label] = {"expected": expected(CASES[label][0])}
        seen = [r[2] for r in read if r[2]]
        out[label]["scatter"] = {k: round(float(np.std([s[k] for s in seen])), 3) for k in (seen[0] if seen else ())}
        for n, question in enumerate(("phase", "gate")):
            names = [r[n] for r in read]
            out[label][question] = {
                "right": round(sum(v in CASES[label][1][n] for v in names) / count, 3),
                "verdicts": {v: round(names.count(v) / count, 3) for v in sorted(set(names))},
            }
    return {"schema": "kernel-cz-settling-simulation-v3", "trials": count, "cases": out, "fronts": fronts(draws)}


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
