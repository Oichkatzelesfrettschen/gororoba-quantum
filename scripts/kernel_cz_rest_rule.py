"""Whether a rest behind each of seven cz turns the qubit during the wait or changes the gates.

The circuits are those of gororoba_quantum/kernel_cz_rest.py. For a rest R and an arm, T is the turn with the cz less
that of the same waits and pulses without them. B is the turn of seven cz without a wait. Then, for each state of the
neighbor,

  gates(R) = (T_plain + T_flip)/2 - B,   waits(R) = (T_plain - T_flip)/2.

A state counts when one of the two, or their sum, is at least LEAST at 310 dt. The share is |waits|/(|waits| + |gates|)
there. The verdict of a coupler is the first that applies:

  void            the planted angle comes back more than TOLERANCE off, a qubit reads a prepared bit right in less than
                  ASSIGNED of the shots, the neighbor reads as prepared in fewer than LEAST_KEPT, or a mean along x
                  and y is shorter than LEAST_LENGTH;
  drifts          gates(310) or waits(310) of a state differs by more than MOVED between two of the four passes and the
                  other two, in any of the three ways to pair them, or a share of right readings by more than
                  STRAYED between any two passes;
  tips            the center leaves the plane of x and y by more than TIPPED, or by amounts more than TWISTED apart
                  without and with the pair of pulses: a gate turns it about a tilted axis, and turns about z no
                  longer add;
  pulses disturb  in one state the pair of pulses at the start or at the end of each wait, which reverses nothing,
                  changes the turn by more than SHORTENED or SHIFTED: a pulse acts on the gate beside it, or a shift
                  fades within the pulses;
  nothing added   no state counts;
  states differ   the share is at most FEW in one counting state and at least MOST in the other, or the summed share
                  would read "waits" or "gates" while a counting state has more of the other part;
  both            in a counting state gates and waits of at least SHIFTED have opposite signs;
  waits           the share, summed over the counting states, is at least MOST: the turn is made during the wait, and
                  the pair of pulses in every second wait makes the waits cancel;
  gates, fast     that share is at most FEW, and gates(70) is at least FAST of gates(310): the rested gate has another
                  angle, and a rest of 0.28 us brings most of it;
  gates, slow     that share is at most FEW, and gates(70) is at most SLOW of gates(310);
  gates           that share is at most FEW, and gates(70) lies between;
  both            else.

Beside the verdict stands filled_adds: what seven cz turn more when the gates of the other couplers fill the time
between them, with the turn of those gates taken off.

Usage: "$PYTHON" scripts/kernel_cz_rest_rule.py RUN [--out FILE | --check FILE]
       "$PYTHON" scripts/kernel_cz_rest_rule.py --simulate [--out FILE | --check FILE]
"""

from __future__ import annotations

import argparse
import functools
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
import kernel_echo_frames_rule as first_rule  # noqa: E402

import kernel_cz_rest as family  # noqa: E402
import parallel  # noqa: E402
import qrng_seeds  # noqa: E402

Array = growth.Array
TOLERANCE, LEAST_LENGTH, LEAST_KEPT = growth.TOLERANCE, growth.LEAST_LENGTH, growth.LEAST_KEPT
ASSIGNED = first_rule.ASSIGNED
LEAST = SHIFTED = 0.15  # rad, 4 errors of a state's sum of both parts and of the change by the pulses
SHORTENED = 0.2  # rad, for the pair at the start of a wait, which takes 0.07 from a shift that fades in 100 dt
MOVED = 0.3  # rad, 5 errors of the part of the gates in two passes less that in the other two
STRAYED = 0.05  # of the readings, 5 errors of the spread of four passes
PAIRS = ((0, 1), (0, 2), (0, 3))  # each against the two passes that it leaves
TIPPED = 0.2  # of a length of 1; a mean along z has an error of 0.02, and relaxation moves it by 0.03
TWISTED = 0.25  # 11 errors; a tilt that feigns waits of LEAST sets the two apart by 0.38, a shift or a gate by 0.09
FEW, MOST = 0.3, 0.7
FAST, SLOW = 0.8, 0.5
INDEX = growth.INDEX
SIM_SEED = "qrng:docs/evidence/anu_qrng/draw-2026-12-25T163723Z.json#975"
TRIALS = 200
SUBJECTS = (151, 109)


def pooled(sent: dict[str, Array], passes: tuple[int, ...] = family.PASSES) -> dict[str, Array]:
    """Counts by the name of a circuit, summed over the named passes, each with its own readout."""
    out = {f"{family.READ}-{bit}-c0": sum(sent[f"{family.READ}-{bit}-c{n}"] for n in passes) for bit in (0, 1)}
    for kind, bit, repeats, rest, axes in family.rows():
        for axis in axes:
            name = family.name_of(kind, bit, repeats, rest, axis)
            out[name] = sum(sent[family.sent_as(name, n)] for n in passes)
    return {name: np.asarray(law) for name, law in out.items()}


def least_kept(counts: dict[str, Array], filled: bool = False) -> float:
    """Least share of shots whose neighbor reads as prepared, over the circuits of the verdict or those beside it."""
    shares = []
    for kind, bit, repeats, rest, axes in family.rows():
        if (kind in ("filled", "filler")) != filled:
            continue
        for axis in axes:
            law = counts[family.name_of(kind, bit, repeats, rest, axis)]
            shares.append(float(law[INDEX >> family.TARGET & 1 == bit].sum() / max(law.sum(), 1)))
    return min(shares)


def state(counts: dict[str, Array], bit: int) -> dict[str, Any] | None:
    """The turns of a site with its neighbor in bit, or None where a mean has no length."""
    seen = {
        (kind, rest): growth.plane(counts, kind, bit, repeats, rest)[0]
        for kind, b, repeats, rest, _ in family.rows()
        if b == bit and kind not in ("row", "planted")
    }
    zero, row = (growth.plane(counts, "row", bit, n)[0] for n in (0, family.MANY))
    lengths = [abs(zero), abs(row), *map(abs, seen.values())]
    if min(lengths) < LEAST_LENGTH:
        return None
    base = growth.angle(row, zero)
    turns: dict[str, dict[int, float]] = {}
    still: dict[str, dict[int, float]] = {}
    for arm, rests in family.ARMS.items():
        turns[arm], still[arm] = {}, {}
        # Turns are followed from rest to rest, the turn at rest by its time, which the pair of pulses reverses.
        near = turns["plain"].get(family.PAIRED, base) if arm in ("early", "late") else base
        for rest in rests:
            bare, full = seen[family.STILL + arm, rest], seen[arm, rest]
            shorter = family.RESTS[0] if rest > family.RESTS[0] or arm != "plain" else rest
            rate = still["plain"].get(shorter, 0.0) / shorter
            guess = rate * rest if arm == "plain" else (-rate if arm == "flip" else rate) * (rest - 2 * family.SX_DT)
            still[arm][rest] = growth.angle(bare, zero, guess)
            near = turns[arm][rest] = growth.angle(full / bare, 1.0, near)
    rest = family.PAIRED
    tips = {"row": growth.mean(counts, "row", bit, family.MANY, 0, "z")[0]}
    tips |= {arm: growth.mean(counts, arm, bit, family.MANY, rest, "z")[0] for arm in ("plain", "flip")}
    return {
        "seven_in_a_row": base,
        "gates": {r: (turns["plain"][r] + turns["flip"][r]) / 2 - base for r in family.RESTS},
        "waits": {r: (turns["plain"][r] - turns["flip"][r]) / 2 for r in family.RESTS},
        "pulses": {arm: turns[arm][rest] - turns["plain"][rest] for arm in ("early", "late")},
        "filled_adds": growth.angle(seen["filled", 0] / seen["filler", 0], 1.0, base) - base,
        "at_rest": still,
        "along_z": tips,
        "least_length": min(lengths),
    }


def site(sent: dict[str, Array], layout: list[int]) -> dict[str, Any]:
    counts = pooled(sent)
    zero = growth.plane(counts, "row", 0, 0)[0]
    planted = growth.plane(counts, "planted", 0, 0)[0]
    rest = family.PAIRED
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
            found["moved"] |= {f"{p} {pair[0]}{pair[1]}": two[p][rest] - one[p][rest] for p in ("gates", "waits")}
    return {
        "center": layout[0],
        "neighbor": layout[family.TARGET],
        "planted_off": growth.angle(planted, zero) - family.PLANTED
        if min(abs(planted), abs(zero)) >= LEAST_LENGTH
        else math.pi,
        "least_assignment": min(min(growth.right_of(counts, wire)) for wire in (0, family.TARGET)),
        "assignment_moved": float(np.max(np.ptp(right, axis=0))),
        "least_kept": least_kept(counts),
        "least_kept_when_filled": least_kept(counts, filled=True),
        "neighbor_in": states,
    }


def verdict(found: dict[str, Any]) -> str:
    states = list(found["neighbor_in"].values())
    if abs(found["planted_off"]) > TOLERANCE or found["least_assignment"] < ASSIGNED:
        return "void"
    if found["least_kept"] < LEAST_KEPT or not all(s and s["moved"] for s in states):
        return "void"
    if found["assignment_moved"] > STRAYED:
        return "drifts"
    if max(abs(v) for s in states for v in s["moved"].values()) > MOVED:
        return "drifts"
    heights = [s["along_z"] for s in states]
    if max(abs(v) for z in heights for v in z.values()) > TIPPED:
        return "tips"
    if max(abs(z["plain"] - z["flip"]) for z in heights) > TWISTED:
        return "tips"
    if any(abs(s["pulses"]["early"]) > SHORTENED or abs(s["pulses"]["late"]) > SHIFTED for s in states):
        return "pulses disturb"
    parts = [(s["gates"][family.PAIRED], s["waits"][family.PAIRED], s["gates"][family.RESTS[0]]) for s in states]
    parts = [p for p in parts if max(abs(p[0]), abs(p[1]), abs(p[0] + p[1])) >= LEAST]
    if not parts:
        return "nothing added"
    shares = [abs(w) / (abs(w) + abs(g)) for g, w, _ in parts]
    if min(shares) <= FEW and max(shares) >= MOST:
        return "states differ"
    if any(g * w < 0 and min(abs(g), abs(w)) >= SHIFTED for g, w, _ in parts):
        return "both"
    gates, waits = (sum(abs(p[n]) for p in parts) for n in (0, 1))
    share = waits / (waits + gates)
    if FEW < share < MOST:
        return "both"
    if any((s > 0.5) != (share > 0.5) for s in shares):
        return "states differ"
    if share >= MOST:
        return "waits"
    early = sum(math.copysign(1, g) * short for g, _, short in parts) / gates
    return "gates, fast" if early >= FAST else "gates, slow" if early <= SLOW else "gates"


def rounded(value: Any) -> Any:
    if isinstance(value, dict):
        return {str(k): rounded(v) for k, v in value.items()}
    return round(value, 4) if isinstance(value, float) else value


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
    record = whole["groups"][0]
    layouts = [r["initial_layout"] for r in record["replicas"]]
    index = family.placed(layouts)
    if index is None:
        raise ValueError(f"void: placements {layouts}")
    counts = first_rule.collected(groups[0], {c.name for c in family.design()}, family.SHOTS)
    sites = [site(counts[n], layouts[n]) for n in index]
    return {
        "schema": "kernel-cz-rest-v1",
        "run": run.name,
        "collect_sha256": hashlib.sha256(data).hexdigest(),
        "verdicts": {str(s["center"]): verdict(s) for s in sites if s["center"] in SUBJECTS},
        "sites": [rounded({**s, "verdict": verdict(s)}) for s in sites],
    }


class Fault(NamedTuple):
    first: float = 0.23  # rad of a gate that stands alone
    lost: float = 0.0  # rad that a gate loses when it follows another at once
    regain: float = 30.0  # dt in which the loss is made good, by 1/e
    shift: float = 0.0  # rad that a wait adds in all behind a gate
    fade: float = 100.0  # dt in which that shift fades, by 1/e
    offset: float = 0.0  # rad per dt at all times
    pulse: float = 0.0  # rad that a gate gains from a pulse that ends at its start
    behind: float = 0.0  # rad that a pulse adds which starts at the end of a gate
    scale: float = 1.0  # of the planted angle
    sizes: tuple[tuple[float, float], tuple[float, float]] = ((1, 1), (1, 1))  # of lost and shift, by the neighbor
    tilts: tuple[tuple[float, float], tuple[float, float]] = (
        (0, 0),
        (0, 0),
    )  # rad of a gate about x and y, by the state
    over: float = 0.0  # share by which a pulse on the center turns too far
    drift: float = 0.0  # rad per dt by which the offset rises over the job
    slip: float = 0.0  # rad by which the angle of every gate rises over the job
    bend: float = 0.0  # rad per dt by which it is greater at both ends than in the middle
    stays: float = 250.0  # us in which the neighbor leaves 1, by 1/e
    apart: float = 0.0  # rad per dt by which the offset is greater with the neighbor in 1
    start: float = 0.0  # mean along z behind the first pulse
    misread: float = 0.0  # by which a 1 is read wrong more often in the middle 0.6 of the job
    by_length: bool = False  # the machine plays short circuits first, equal ones as sent


T1, T2 = 250e-6 / first_rule.DT, 170e-6 / first_rule.DT  # near the medians of the machine
GATE = 20
Vector = tuple[float, float, float]


def about_z(v: Vector, turn: float) -> Vector:
    c, s = math.cos(turn), math.sin(turn)
    return c * v[0] - s * v[1], s * v[0] + c * v[1], v[2]


def about(v: Vector, x: float, y: float, z: float) -> Vector:
    """v turned about the vector (x, y, z) by its length, after Rodrigues."""
    size = math.sqrt(x * x + y * y + z * z)
    if size < 1e-15:
        return v
    a, b, k = x / size, y / size, z / size
    c, s = math.cos(size), math.sin(size)
    along = (a * v[0] + b * v[1] + k * v[2]) * (1 - c)
    return (
        c * v[0] + s * (b * v[2] - k * v[1]) + along * a,
        c * v[1] + s * (k * v[0] - a * v[2]) + along * b,
        c * v[2] + s * (a * v[1] - b * v[0]) + along * k,
    )


def center(fault: Fault, kind: str, bit: int, repeats: int, rest: int, offset: float) -> Vector:
    """Bloch vector of the center before it is read, with pulses of their real length and relaxation in the waits."""
    lost, shift = (size * part for size, part in zip(fault.sizes[bit], (fault.lost, fault.shift), strict=True))
    v: Vector = (0.95, 0.0, fault.start)
    arm = kind.removeprefix(family.STILL)
    busy = 2 * family.CZ_DT
    gap = rest if arm in family.ARMS else busy if kind in ("filled", "filler") else 0

    def relaxed(v: Vector, time: float) -> Vector:
        flat, up = math.exp(-time / T2), math.exp(-time / T1)
        return flat * v[0], flat * v[1], 1 + up * (v[2] - 1)

    def idle(v: Vector, since: float, till: float) -> Vector:
        turn = offset * (till - since)
        if repeats:
            turn += shift * (math.exp(-since / fault.fade) - math.exp(-till / fault.fade))
        return relaxed(about_z(v, turn), till - since)

    def pulse(v: Vector, since: float, sign: int) -> Vector:
        # Steps of 1 dt, the drive between two halves of the free turn.
        for n in range(family.SX_DT):
            v = idle(v, since + n, since + n + 0.5)
            v = about(v, sign * math.pi * (1 + fault.over) / family.SX_DT, 0.0, 0.0)
            v = idle(v, since + n + 0.5, since + n + 1)
        return v

    size = family.SX_DT
    starts = {"flip": (0, rest - size), "early": (0, size), "late": (rest - 2 * size, rest - size)}.get(arm)
    for n in range(family.MANY if gap else repeats):
        if repeats:
            turn = fault.first - (lost * math.exp(-gap / fault.regain) if n else 0.0) + offset * GATE
            turn += fault.pulse if n and arm in ("flip", "late") else 0.0
            turn += fault.behind if arm in ("flip", "early") else 0.0
            v = relaxed(about_z(about(v, *fault.tilts[bit], turn), math.pi * bit), GATE)
        if starts:
            v = pulse(idle(v, 0, starts[0]), starts[0], 1)
            v = pulse(idle(v, starts[0] + size, starts[1]), starts[1], -1)
            v = idle(v, starts[1] + size, rest)
        elif gap:
            v = idle(v, 0, gap)
            if gap == busy and kind in ("filled", "filler"):
                v = about_z(v, 0.03)
    return about_z(v, family.PLANTED * fault.scale) if kind == "planted" else v


@functools.cache
def lengths() -> dict[str, int]:
    """Time of each circuit on the center, which never stands idle without a delay, in dt.

    The loss of the neighbor counts the wait before the first pulse too, 0.6 us in which it still stands in 0."""
    times = {"cz": GATE, "x": family.SX_DT, "sx": family.SX_DT}
    out = {}
    for circuit in family.design():
        steps = [step.operation for step in circuit.data if step.qubits[0] == circuit.qubits[0]]
        out[circuit.name] = sum(int(s.params[0]) if s.name == "delay" else times.get(s.name, 0) for s in steps)
    return out


def laws_of(fault: Fault) -> dict[str, Array]:
    """Law of the readings of one site for each circuit as played, with errors of the readout of 0.01 and 0.02."""

    def law_of(values: dict[int, float], place: float) -> Array:
        law, wrong = np.ones(len(INDEX)), 0.02 + (fault.misread if abs(place) < 0.3 else 0.0)
        for wire in range(family.WIRES):
            one = 0.01 + values.get(wire, 0.0) * (0.99 - wrong)
            law = law * np.where(INDEX >> wire & 1, one, 1 - one)
        return np.asarray(law / law.sum())

    names = [c.name for c in family.design()]
    if fault.by_length:
        names.sort(key=lengths().__getitem__)
    place = {name: n / (len(names) - 1) - 0.5 for n, name in enumerate(names)}
    reads = {(bit, n): f"{family.READ}-{bit}-c{n}" for bit in (0, 1) for n in family.PASSES}
    out = {name: law_of(dict.fromkeys(range(family.WIRES), bit), place[name]) for (bit, _), name in reads.items()}
    for kind, bit, repeats, rest, axes in family.rows():
        for axis in axes:
            for n in family.PASSES:
                name = family.sent_as(family.name_of(kind, bit, repeats, rest, axis), n)
                offset = fault.offset + fault.drift * place[name] + fault.bend * (2 * place[name]) ** 2
                now = fault._replace(first=fault.first + fault.slip * place[name])
                seen = center(now, kind, bit, repeats, rest, offset + bit * fault.apart)
                held = math.exp(-lengths()[name] * first_rule.DT * 1e6 / fault.stays) if bit else 0.0
                out[name] = law_of({0: (1 - seen["xyz".index(axis)]) / 2, family.TARGET: held}, place[name])
    return out


def drawn(laws: dict[str, Array], draws: np.random.Generator) -> dict[str, Array]:
    return {name: draws.multinomial(family.SHOTS, law) for name, law in laws.items()}


KHZ = 2 * math.pi * 1e3 * first_rule.DT
CASES: dict[str, tuple[Fault, set[str]]] = {
    "no rest counts": (Fault(first=0.1), {"nothing added"}),
    "no rest counts, 20 kHz": (Fault(first=0.1, offset=20 * KHZ), {"nothing added"}),
    "waits, 0.44 rad in all, faded in 100 dt": (Fault(first=0.14, shift=0.0657), {"waits"}),
    "waits, 0.31 rad in all, faded in 100 dt": (Fault(first=-0.03, shift=0.0464), {"waits"}),
    "waits, 0.44 rad in all, faded in 1000 dt": (Fault(first=0.14, shift=0.235, fade=1000), {"waits"}),
    "waits, 0.31 rad in all, 20 kHz": (Fault(first=-0.03, shift=0.0464, offset=20 * KHZ), {"waits"}),
    "waits, 0.31 rad in all, faded in 50 dt": (Fault(first=-0.03, shift=0.0444, fade=50), {"waits"}),
    "gates, 0.44 rad in all, regained in 20 dt": (Fault(lost=0.0725, regain=20), {"gates, fast"}),
    "gates, 0.31 rad in all, regained in 20 dt": (Fault(first=0.01, lost=0.0517, regain=20), {"gates, fast"}),
    "gates, 0.44 rad in all, regained in 200 dt": (Fault(lost=0.092, regain=200), {"gates, slow"}),
    "gates, 0.31 rad in all, 20 kHz": (Fault(first=0.01, lost=0.0517, regain=20, offset=20 * KHZ), {"gates, fast"}),
    "half by the waits, half by the gates": (Fault(lost=0.036, regain=20, shift=0.0329), {"both"}),
    "gates 0.44 against waits -0.20": (Fault(lost=0.0725, regain=20, shift=-0.03), {"both"}),
    "waits, 0.58 and 0.29 rad": (Fault(first=0.13, shift=0.0868, sizes=((1, 1), (1, 0.5))), {"waits"}),
    "gates, 0.58 and 0.29 rad, regained in 20 dt": (
        Fault(lost=0.0967, regain=20, sizes=((1, 1), (0.5, 1))),
        {"gates, fast"},
    ),
    "gates, 0.44 rad with the neighbor in 0 alone": (
        Fault(lost=0.0725, regain=20, sizes=((1, 1), (0, 1))),
        {"gates, fast"},
    ),
    "waits, 0.44 rad with the neighbor in 0 alone": (Fault(shift=0.0657, sizes=((1, 1), (1, 0))), {"waits"}),
    "waits, 0.44 and -0.44 rad": (Fault(shift=0.0657, sizes=((1, 1), (1, -1))), {"waits"}),
    "waits with the neighbor in 0, gates in 1": (
        Fault(lost=0.0725, regain=20, shift=0.0657, sizes=((0, 1), (1, 0))),
        {"states differ"},
    ),
    "a shift faded in 5 dt": (Fault(first=0.1, shift=0.0629, fade=5), {"pulses disturb", "tips"}),
    "a pulse before a gate adds 0.05": (Fault(lost=0.0725, regain=20, pulse=0.05), {"pulses disturb"}),
    "gates, 0.31 rad, tilted as at 109, pulses 0.02 rad too far": (
        Fault(0.01, 0.0517, 20, offset=-8 * KHZ, tilts=((0.016, -0.009), (-0.126, 0.027)), over=0.0064),
        {"gates, fast"},
    ),
    "waits, 0.44 rad, tilted as at 151": (
        Fault(0.14, shift=0.0657, offset=-8.8 * KHZ, tilts=((0.014, 0.008), (0.087, 0.048))),
        {"waits"},
    ),
    "no rest counts, tilted as at 67, 30 kHz": (Fault(0.007, offset=30 * KHZ, tilts=((0.24, 0), (0.24, 0))), {"tips"}),
    "no rest counts, a tilt of 0.24 rad at 5 kHz": (
        Fault(0.01, offset=5 * KHZ, tilts=((0.24, 0), (0.24, 0))),
        {"tips", "nothing added"},
    ),
    "no rest counts, a tilt of 0.28 rad at 6 kHz whose heights stay under 0.2": (
        Fault(0.1, offset=6 * KHZ, tilts=((0.24, 0.14), (0.24, 0.14))),
        {"tips", "nothing added"},
    ),
    "every gate turns 0.11 rad more at the end of the job, gates 0.44 rad": (
        Fault(lost=0.0725, regain=20, slip=0.11),
        {"gates, fast"},
    ),
    "the offset rises by 5 kHz over the job, gates 0.44 rad": (
        Fault(lost=0.0725, regain=20, drift=5 * KHZ),
        {"gates, fast"},
    ),
    "the offset rises by 30 kHz over the job": (Fault(drift=30 * KHZ), {"nothing added", "drifts"}),
    "the offset is 25 kHz greater at both ends of the job": (Fault(bend=25 * KHZ), {"nothing added", "drifts"}),
    "the same, gates 0.44 rad": (Fault(lost=0.0725, regain=20, bend=25 * KHZ), {"gates, fast", "drifts"}),
    "the offset rises by 30 kHz, short circuits first": (
        Fault(drift=30 * KHZ, by_length=True),
        {"nothing added", "drifts"},
    ),
    "the offset rises by 5 kHz, short circuits first, gates 0.44 rad": (
        Fault(lost=0.0725, regain=20, drift=5 * KHZ, by_length=True),
        {"gates, fast"},
    ),
    "a 1 is misread by 0.08 more in the middle of the job, 20 kHz": (
        Fault(first=0.1, offset=20 * KHZ, misread=0.08),
        {"drifts"},
    ),
    "a 1 is misread by 0.03 more in the middle of the job, 20 kHz": (
        Fault(first=0.1, offset=20 * KHZ, misread=0.03),
        {"nothing added"},
    ),
    "a pulse behind a gate takes 0.05": (Fault(lost=0.0725, regain=20, behind=-0.05), {"pulses disturb"}),
    "waits, 0.44 rad, 8 kHz between the states, first pulse 0.03 off": (
        Fault(first=0.14, shift=0.0657, apart=-8 * KHZ, start=0.03),
        {"waits"},
    ),
    "gates 0.58 with the neighbor in 0, mostly waits 0.24 in 1": (
        Fault(lost=0.0967, regain=20, shift=0.0226, sizes=((1, 0), (0.135, 1))),
        {"states differ", "both"},
    ),
    "the neighbor leaves 1 in 15 us, as at 66": (Fault(lost=0.0725, regain=20, stays=15), {"void"}),
    "a planted angle played at 0.8 of its size": (Fault(scale=0.8), {"void"}),
}
LAYOUT = [151, 150, 152, 138, 149, 153]


def trials(item: tuple[Fault, int, int]) -> list[str]:
    fault, seed, count = item
    draws, laws = np.random.default_rng(seed), laws_of(fault)
    return [verdict(site(drawn(laws, draws), LAYOUT)) for _ in range(count)]


def simulate(count: int = TRIALS) -> dict[str, Any]:
    seeds = np.random.default_rng(qrng_seeds.resolve(SIM_SEED)[0]).integers(2**31, size=len(CASES))
    items = [(fault, int(seed), count) for (fault, _), seed in zip(CASES.values(), seeds, strict=True)]
    out = {}
    for label, names in zip(CASES, parallel.ordered_map(trials, items, min_items=1), strict=True):
        right = round(sum(n in CASES[label][1] for n in names) / count, 3)
        out[label] = {"right": right, "verdicts": {n: round(names.count(n) / count, 3) for n in sorted(set(names))}}
    return {"schema": "kernel-cz-rest-simulation-v1", "trials": count, "cases": out}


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
