"""Whether a rest behind each of seven cz turns the qubit during the wait or changes the gates.

The circuits are those of gororoba_quantum/kernel_cz_rest.py. For a rest R and an arm, T is the turn with the cz less
that of the same waits and pulses without them. B is the turn of seven cz without a wait. Then

  gates(R) = (T_plain + T_flip)/2 - B,   waits(R) = (T_plain - T_flip)/2,   added(R) = gates(R) + waits(R),

each a mean over the two states of the neighbor. The verdict of a coupler is the first that applies:

  void            the planted angle comes back more than TOLERANCE off, a qubit reads a prepared bit right in less than
                  ASSIGNED of the shots, the neighbor reads as prepared in fewer than LEAST_KEPT, or a mean along x
                  and y is shorter than LEAST_LENGTH;
  nothing added   added(310) is below LEAST;
  pulses disturb  the pair of pulses at the start or at the end of each wait, which reverses nothing, changes the turn
                  by more than SHIFTED: a pulse acts on the gate beside it, or a shift fades within the pulses;
  states differ   the share waits/added at 310 dt lies at most FEW in one state of the neighbor and at least MOST in the
                  other;
  waits           the share is at least MOST: the turn is made during the wait, and an echo in the wait takes it off;
  gates, fast     the share is at most FEW, and gates(70) is at least FAST of gates(310): the rested gate has another
                  angle, and a rest of 0.28 us brings most of it;
  gates, slow     the share is at most FEW, and gates(70) is at most SLOW of gates(310);
  gates           the share is at most FEW, and gates(70) lies between;
  both            else.

Beside the verdict stands filled_adds: what seven cz turn more when the gates of the other couplers fill the time
between them, with the turn of those gates taken off.

Usage: "$PYTHON" scripts/kernel_cz_rest_rule.py RUN [--out FILE | --check FILE]
       "$PYTHON" scripts/kernel_cz_rest_rule.py --simulate [--out FILE | --check FILE]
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
import kernel_echo_frames_rule as first_rule  # noqa: E402

import kernel_cz_rest as family  # noqa: E402
import parallel  # noqa: E402
import qrng_seeds  # noqa: E402

Array = growth.Array
TOLERANCE, LEAST_LENGTH, LEAST_KEPT = growth.TOLERANCE, growth.LEAST_LENGTH, growth.LEAST_KEPT
ASSIGNED = first_rule.ASSIGNED
LEAST, SHIFTED = 0.15, 0.12  # rad
FEW, MOST = 0.3, 0.7
FAST, SLOW = 0.8, 0.7
INDEX = growth.INDEX
SIM_SEED = "qrng:docs/evidence/anu_qrng/draw-2026-12-25T163723Z.json#975"
TRIALS = 200
SUBJECTS = (151, 109)


def least_kept(counts: dict[str, Array]) -> float:
    """Least share of shots whose neighbor reads as prepared, over all circuits."""
    shares = []
    for kind, bit, repeats, rest in family.rows():
        for axis in "xy":
            law = counts[family.name_of(kind, bit, repeats, rest, axis)]
            shares.append(float(law[INDEX >> family.TARGET & 1 == bit].sum() / max(law.sum(), 1)))
    return min(shares)


def state(counts: dict[str, Array], bit: int) -> dict[str, Any] | None:
    """The turns of a site with its neighbor in bit, or None where a mean has no length."""
    zero = growth.plane(counts, "row", bit, 0)
    row = growth.plane(counts, "row", bit, family.MANY)
    base = growth.angle(row[0], zero[0])
    errors, lengths = [zero[1], row[1]], [abs(zero[0]), abs(row[0])]
    turns: dict[str, dict[int, float]] = {}
    still: dict[str, dict[int, float]] = {}
    for arm, rests in family.ARMS.items():
        # The rests grow, so each turn is followed from the last one, and the turn of the waits by their time.
        near, rate = base, 0.0
        turns[arm], still[arm] = {}, {}
        for rest in rests:
            bare = growth.plane(counts, family.STILL + arm, bit, 0, rest)
            full = growth.plane(counts, arm, bit, family.MANY, rest)
            idle = growth.angle(bare[0], zero[0], rate * rest)
            rate = idle / rest
            near = growth.angle(full[0] / bare[0], 1.0, near)
            turns[arm][rest], still[arm][rest] = near, idle
            errors += [bare[1], full[1]]
            lengths += [abs(bare[0]), abs(full[0])]
    if min(lengths) < LEAST_LENGTH:
        return None
    out: dict[str, Any] = {"seven_in_a_row": round(base, 4), "greatest_error_of_a_turn": round(max(errors), 4)}
    out["gates"] = {r: (turns["plain"][r] + turns["flip"][r]) / 2 - base for r in family.RESTS}
    out["waits"] = {r: (turns["plain"][r] - turns["flip"][r]) / 2 for r in family.RESTS}
    out["pulses"] = {arm: turns[arm][family.PAIRED] - turns["plain"][family.PAIRED] for arm in ("early", "late")}
    filler = growth.plane(counts, "filler", bit, 0)[0]
    filled = growth.plane(counts, "filled", bit, family.MANY)[0]
    lengths += [abs(filler), abs(filled)]
    if min(lengths) < LEAST_LENGTH:
        return None
    out["filled_adds"] = growth.angle(filled / filler, 1.0, base) - base
    out["at_rest"] = still
    out["least_length"] = min(lengths)
    return out


def site(counts: dict[str, Array], layout: list[int]) -> dict[str, Any]:
    zero = growth.plane(counts, "row", 0, 0)[0]
    planted = growth.plane(counts, "planted", 0, 0)[0]
    states = {str(bit): state(counts, bit) for bit in (0, 1)}
    out: dict[str, Any] = {
        "center": layout[0],
        "neighbor": layout[family.TARGET],
        "planted_off": growth.angle(planted, zero) - family.PLANTED,
        "least_assignment": min(min(growth.right_of(counts, wire)) for wire in (0, family.TARGET)),
        "least_kept": least_kept(counts),
        "neighbor_in": states,
        "mean": None,
    }
    if all(states.values()):
        pair = [s for s in states.values() if s]
        out["mean"] = {
            part: {key: sum(s[part][key] for s in pair) / 2 for key in pair[0][part]}
            for part in ("gates", "waits", "pulses")
        }
    return out


def verdict(found: dict[str, Any]) -> str:
    if abs(found["planted_off"]) > TOLERANCE or found["least_assignment"] < ASSIGNED:
        return "void"
    if found["least_kept"] < LEAST_KEPT or found["mean"] is None:
        return "void"
    mean, rest = found["mean"], family.PAIRED

    def share(part: dict[str, Any]) -> float:
        return float(part["waits"][rest] / (part["waits"][rest] + part["gates"][rest]))

    if abs(mean["gates"][rest] + mean["waits"][rest]) < LEAST:
        return "nothing added"
    if max(map(abs, mean["pulses"].values())) > SHIFTED:
        return "pulses disturb"
    each = sorted(share(s) for s in found["neighbor_in"].values())
    if each[0] <= FEW and each[1] >= MOST:
        return "states differ"
    if share(mean) >= MOST:
        return "waits"
    if share(mean) > FEW:
        return "both"
    early = mean["gates"][family.RESTS[0]] / mean["gates"][rest]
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
    record = json.loads((run / "record.json").read_text(encoding="utf-8"))["groups"][0]
    layouts = [r["initial_layout"] for r in record["replicas"]]
    index = family.placed(layouts)
    if index is None:
        raise ValueError(f"void: placements {layouts}")
    counts = first_rule.collected(groups[0], {c.name for c in family.design()})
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
    scale: float = 1.0  # of the planted angle
    sizes: tuple[tuple[float, float], tuple[float, float]] = ((1, 1), (1, 1))  # of lost and shift, by the neighbor


def drawn(fault: Fault, draws: np.random.Generator) -> dict[str, Array]:
    """Counts of one site with 0.05 of the length lost at once, readout and shot noise."""

    def law_of(values: dict[int, float]) -> Array:
        law = np.ones(len(INDEX))
        for wire in range(family.WIRES):
            one = values.get(wire, 0.0) * 0.97 + 0.01
            law = law * np.where(INDEX >> wire & 1, one, 1 - one)
        return np.asarray(law / law.sum())

    out: dict[str, Array] = {
        f"{family.READ}-{bit}-c0": draws.multinomial(family.SHOTS, law_of(dict.fromkeys(range(family.WIRES), bit)))
        for bit in (0, 1)
    }
    pulse, gate = family.SX_DT, 20
    for kind, bit, repeats, rest in family.rows():
        arm, turn = kind.removeprefix(family.STILL), 0.0
        lost, shift = (size * part for size, part in zip(fault.sizes[bit], (fault.lost, fault.shift), strict=True))
        if arm in family.ARMS:
            for n in range(family.MANY):
                if repeats:
                    turn += fault.first - (lost * math.exp(-rest / fault.regain) if n else 0.0)
                    turn += fault.pulse if n and arm in ("flip", "late") else 0.0
                    turn += fault.offset * gate

                def made(since: float, till: float, size: float = shift if repeats else 0.0) -> float:
                    decay = math.exp(-since / fault.fade) - math.exp(-till / fault.fade)
                    return fault.offset * (till - since) + size * decay

                # A pulse turns the sign half way through.
                middles = {
                    "plain": (0.0, 0.0),
                    "flip": (pulse / 2, rest - pulse / 2),
                    "early": (pulse / 2, 3 * pulse / 2),
                    "late": (rest - 3 * pulse / 2, rest - pulse / 2),
                }[arm]
                turn += made(0, rest) - 2 * made(*middles)
        elif kind in ("filled", "filler"):
            time = 2 * family.CZ_DT
            for n in range(repeats):
                turn += fault.first - (lost * math.exp(-time / fault.regain) if n else 0.0) + fault.offset * gate
                turn += shift * (1 - math.exp(-time / fault.fade))
            turn += family.MANY * (0.03 + fault.offset * time)
        else:
            for n in range(repeats):
                turn += fault.first - (lost if n else 0.0) + fault.offset * gate
        if kind == "planted":
            turn += family.PLANTED * fault.scale
        turn += math.pi * (bit * repeats % 2)
        for axis, mean in (("x", math.cos(turn)), ("y", math.sin(turn))):
            values = {0: (1 - 0.95 * mean) / 2, family.TARGET: float(bit)}
            out[family.name_of(kind, bit, repeats, rest, axis)] = draws.multinomial(family.SHOTS, law_of(values))
    return out


KHZ = 2 * math.pi * 1e3 * first_rule.DT
CASES: dict[str, tuple[Fault, set[str]]] = {
    "no rest counts": (Fault(first=0.1), {"nothing added"}),
    "no rest counts, 20 kHz": (Fault(first=0.1, offset=20 * KHZ), {"nothing added"}),
    "waits, 0.44 rad in all, faded in 100 dt": (Fault(first=0.14, shift=0.0657), {"waits"}),
    "waits, 0.31 rad in all, faded in 100 dt": (Fault(first=-0.03, shift=0.0464), {"waits"}),
    "waits, 0.44 rad in all, faded in 1000 dt": (Fault(first=0.14, shift=0.235, fade=1000), {"waits"}),
    "waits, 0.31 rad in all, 20 kHz": (Fault(first=-0.03, shift=0.0464, offset=20 * KHZ), {"waits"}),
    "gates, 0.44 rad in all, regained in 20 dt": (Fault(lost=0.0725, regain=20), {"gates, fast"}),
    "gates, 0.31 rad in all, regained in 20 dt": (Fault(first=0.01, lost=0.0517, regain=20), {"gates, fast"}),
    "gates, 0.44 rad in all, regained in 200 dt": (Fault(lost=0.092, regain=200), {"gates, slow"}),
    "gates, 0.31 rad in all, 20 kHz": (Fault(first=0.01, lost=0.0517, regain=20, offset=20 * KHZ), {"gates, fast"}),
    "half by the waits, half by the gates": (Fault(lost=0.036, regain=20, shift=0.0329), {"both"}),
    "waits, 0.58 and 0.29 rad": (Fault(first=0.13, shift=0.0868, sizes=((1, 1), (1, 0.5))), {"waits"}),
    "gates, 0.58 and 0.29 rad, regained in 20 dt": (
        Fault(lost=0.0967, regain=20, sizes=((1, 1), (0.5, 1))),
        {"gates, fast"},
    ),
    "waits with the neighbor in 0, gates in 1": (
        Fault(lost=0.0725, regain=20, shift=0.0657, sizes=((0, 1), (1, 0))),
        {"states differ"},
    ),
    "a shift faded in 5 dt": (Fault(first=0.1, shift=0.0629, fade=5), {"pulses disturb"}),
    "a pulse before a gate adds 0.05": (Fault(lost=0.0725, regain=20, pulse=0.05), {"pulses disturb"}),
    "a planted angle played at 0.8 of its size": (Fault(scale=0.8), {"void"}),
}
LAYOUT = [151, 150, 152, 138, 149, 153]


def trials(item: tuple[Fault, int, int]) -> list[str]:
    fault, seed, count = item
    draws = np.random.default_rng(seed)
    return [verdict(site(drawn(fault, draws), LAYOUT)) for _ in range(count)]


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
