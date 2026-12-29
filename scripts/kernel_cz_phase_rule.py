"""Whether the cz of qubits 151 and 138 of ibm_kingston turns qubit 151, and by how much.

The circuits are those of gororoba_quantum/kernel_cz_phase.py. For a center and one of its neighbors, the angle of the
mean along x and y after 16 cz, against no cz, divided by 16, is the turn of one gate; 4 cz name the whole turns. The
mean over the neighbor in 0 and 1 is the Z phase of the center, half the difference the ZZ phase. The wait reads the
turn by the frequencies at rest, which is taken off for the length of the gates: z_gate and zz_gate. The readout of the
center is taken off each mean by the two readout circuits. The verdict rests on the cz of the center 151 with 138 and
is the first that applies:

  void      the planted angle comes back more than TOLERANCE off at 151, a mean is shorter than LEAST_LENGTH, 4 cz turn
            by more than LARGEST_TURN, so that the whole turns of 16 are not sure, or a qubit of the star at 151 reads a
            prepared bit right in less than ASSIGNED of the shots;
  mixed     z_gate or zz_gate at least FOUND in size, and zz_gate more than MIXED of z_gate: a cz that turns too far
            has both of one size, and an rz takes off z_gate alone;
  found     z_gate at least FOUND;
  other sign  z_gate at most -FOUND;
  absent    z_gate within ABSENT of zero;
  small     else.

Usage: "$PYTHON" scripts/kernel_cz_phase_rule.py RUN [--out FILE | --check FILE]
       "$PYTHON" scripts/kernel_cz_phase_rule.py --simulate [--out FILE | --check FILE]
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
import kernel_echo_frames_rule as first_rule  # noqa: E402

import kernel_cz_phase as family  # noqa: E402
import qrng_seeds  # noqa: E402

Array = np.ndarray[Any, np.dtype[Any]]
LEAD = 0.12  # rad at each cz, from the search of the jobs of 2026-11-30
FOUND, ABSENT = 0.06, 0.03
TOLERANCE = 0.01
LEAST_LENGTH = 0.1
LARGEST_TURN = 2.6  # rad after 4 cz; at pi the count of whole turns jumps
MIXED = 0.5
ASSIGNED = first_rule.ASSIGNED
SIM_SEED = "qrng:docs/evidence/anu_qrng/draw-2026-12-25T163723Z.json#962"
TRIALS = 400
MANY = family.MANY
INDEX = np.arange(2**family.WIRES)


def right_of(counts: dict[str, Array], wire: int) -> tuple[float, float]:
    """Share of right readings of wire prepared in 0 and in 1."""
    laws = [counts[f"{family.READ}-{bit}-c0"] for bit in (0, 1)]
    zero, one = (float(law[INDEX >> wire & 1 == bit].sum() / law.sum()) for bit, law in enumerate(laws))
    return zero, one


def mean_of(counts: dict[str, Array], kind: str, wire: int, bit: int, repeats: int) -> tuple[complex, float]:
    """The mean of the center along x and y, over the shots whose neighbor reads as prepared and with the readout of the
    center taken off, and the standard error of its angle."""
    zero, one = right_of(counts, 0)
    scale = max(zero + one - 1, 1e-9)
    sides, kept = [], []
    for axis in "xy":
        # The circuits without a neighbor in 1 are shared by the three neighbors.
        shared = kind in ("zero", "wait") and not bit
        law = counts[family.name_of(kind, 0 if shared else wire, bit, repeats, axis)]
        law = np.where(INDEX >> wire & 1 == bit, law, 0)
        kept.append(max(float(law.sum()), 1.0))
        sides.append((float((law * (1 - 2 * (INDEX & 1))).sum()) / kept[-1] - (zero - one)) / scale)
    point = complex(*sides)
    return point, 1 / (scale * max(abs(point), 1e-9) * math.sqrt(min(kept)))


def coupler(counts: dict[str, Array], wire: int, cz_dt: int) -> dict[str, Any]:
    """Z and ZZ phase of one cz between the center and the neighbor on wire."""
    gate, rest, errors, lengths = [], [], [], []
    for bit in (0, 1):
        zero, few, many, wait = (
            mean_of(counts, kind, wire, bit, n)
            for kind, n in (("zero", 0), ("gate", family.FEW), ("gate", MANY), ("wait", 0))
        )
        lengths.append(round(min(abs(p[0]) for p in (zero, few, many, wait)), 4))
        if lengths[-1] < LEAST_LENGTH:
            return {"z_gate": None, "length": lengths}
        angle, turn = (float(np.angle(p[0] / zero[0])) for p in (many, few))
        if abs(turn) > LARGEST_TURN:
            return {"z_gate": None, "length": lengths}
        guess = turn * MANY / family.FEW
        gate.append((angle + 2 * math.pi * round((guess - angle) / (2 * math.pi))) / MANY)
        share = cz_dt / family.WAIT_DT
        rest.append(float(np.angle(wait[0] / zero[0])) * share)
        errors.append(math.hypot(many[1] / MANY, wait[1] * share, zero[1] * (1 / MANY - share)))
    return {
        "z_gate": round((gate[0] + gate[1] - rest[0] - rest[1]) / 2, 5),
        "zz_gate": round((gate[0] - gate[1] - rest[0] + rest[1]) / 2, 5),
        "error": round(math.hypot(*errors) / 2, 5),
        "z_raw": round((gate[0] + gate[1]) / 2, 5),
        "zz_raw": round((gate[0] - gate[1]) / 2, 5),
        "length": lengths,
    }


def planted_off(counts: dict[str, Array]) -> float | None:
    """How far the planted angle comes back from its size, per cz, against the same gates without it."""
    with_it, plain = mean_of(counts, "planted", 1, 0, MANY)[0], mean_of(counts, "gate", 1, 0, MANY)[0]
    if min(abs(with_it), abs(plain)) < LEAST_LENGTH:
        return None
    turn = with_it / plain * np.exp(-1j * MANY * family.PLANTED)
    return round(float(np.angle(turn)) / MANY, 5)


def assignment(counts: dict[str, Array]) -> list[float]:
    """Share of right readings by wire, the lesser of the two prepared bits."""
    return [round(min(right_of(counts, wire)), 4) for wire in range(family.WIRES)]


def site(counts: dict[str, Array], layout: list[int]) -> dict[str, Any]:
    """The readings of one center, by the qubit of its neighbor."""
    lengths = [family.CZ_LENGTHS.get(frozenset((layout[0], q)), family.CZ_DT) for q in layout[1:]]
    return {
        "center": layout[0],
        "planted_off": planted_off(counts),
        "least_assignment": min(assignment(counts)),
        "couplers": {str(q): coupler(counts, w, lengths[w - 1]) for w, q in enumerate(layout) if w},
    }


def verdict(subject: dict[str, Any]) -> str:
    """The verdict of the case from the site of its subject."""
    read = subject["couplers"][str(family.SUBJECT[1])]
    planted, z = subject["planted_off"], read["z_gate"]
    if z is None or planted is None or abs(planted) > TOLERANCE or subject["least_assignment"] < ASSIGNED:
        return "void"
    if max(abs(z), abs(read["zz_gate"])) >= FOUND and abs(read["zz_gate"]) > MIXED * abs(z):
        return "mixed"
    if abs(z) >= FOUND:
        return "found" if z > 0 else "other sign"
    return "absent" if abs(z) <= ABSENT else "small"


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
        "schema": "kernel-cz-phase-v1",
        "run": run.name,
        "collect_sha256": hashlib.sha256(data).hexdigest(),
        "sites": sites,
        "verdict": verdict(sites[0]),
    }


class Fault(NamedTuple):
    z: float = 0.0  # rad on the center at each cz with wire 1
    zz: float = 0.0  # added with the neighbor in 0, taken off with it in 1
    others: float = 0.0  # rad on the center at each cz with wire 2 or 3
    rate: float = 0.0  # rad per dt on the center, by its frequency
    neighbor: float = 0.0  # rad per dt on the center while any one neighbor is in 1
    loss: float = 0.01  # of the length, at each cz
    scale: float = 1.0  # of the planted angle
    wrong: tuple[float, float] = (0.01, 0.01)  # share of wrong readings of the center in 0 and in 1


def drawn(fault: Fault, cz_dt: int, draws: np.random.Generator) -> dict[str, Array]:
    """Counts of one site with the fault, wrong readings of the center and, in 0.02 of the shots, of each neighbor, and
    shot noise."""

    def law_of(one: float, wire: int, bit: int) -> Array:
        """one: the chance of the center in 1; the neighbor on wire in bit, the others in 0."""
        seen = one * (1 - fault.wrong[1]) + (1 - one) * fault.wrong[0]
        law = np.where(INDEX & 1, seen, 1 - seen)
        for w in (1, 2, 3):
            high = 0.98 if bit and wire in (w, 0) else 0.02
            law = law * np.where(INDEX >> w & 1, high, 1 - high)
        return np.asarray(law / law.sum())

    out: dict[str, Array] = {
        f"{family.READ}-{bit}-c0": draws.multinomial(family.SHOTS, law_of(bit, 0, bit)) for bit in (0, 1)
    }
    for kind, wire, bit, repeats in family.rows():
        time = family.WAIT_DT if kind == "wait" else repeats * cz_dt
        angle = (fault.rate + fault.neighbor * bit) * time
        angle += repeats * ((fault.z if wire == 1 else fault.others) + fault.zz * (1 - 2 * bit))
        if kind == "planted":
            angle += repeats * family.PLANTED * fault.scale
        length = 0.96 * (1 - fault.loss) ** repeats
        for axis, side in (("x", math.cos(angle)), ("y", math.sin(angle))):
            law = law_of((1 - length * side) / 2, wire or 1, bit)
            out[family.name_of(kind, wire, bit, repeats, axis)] = draws.multinomial(family.SHOTS, law)
    return out


KHZ = 2 * math.pi * 1e3 * first_rule.DT  # rad per dt for an offset of 1 kHz
CASES = {
    "lead, +0.12": Fault(z=LEAD),
    "+0.12 with 20 kHz and ZZ 0.02": Fault(z=LEAD, rate=20 * KHZ, zz=0.02),
    "+0.12 with three times the loss": Fault(z=LEAD, loss=0.03),
    "no phase": Fault(),
    "no phase, 50 kHz": Fault(rate=50 * KHZ),
    "no phase, 30 kHz by a neighbor in 1": Fault(neighbor=30 * KHZ),
    "the phase at the two other couplers alone": Fault(others=LEAD),
    "ZZ alone, 0.12": Fault(zz=LEAD),
    "+0.045": Fault(z=0.045),
    "-0.12": Fault(z=-LEAD),
    "a cz that turns too far by 0.24": Fault(z=0.12, zz=-0.12),
    "a cz that turns too far by 0.12": Fault(z=0.06, zz=-0.06),
    "+0.12, center read wrong in 0.09 and 0.01": Fault(z=LEAD, wrong=(0.09, 0.01)),
    "+0.8, beyond the count of whole turns": Fault(z=0.8),
    "a planted angle played at 0.8 of its size": Fault(scale=0.8),
}


def simulate(trials: int = TRIALS) -> dict[str, Any]:
    seeds = np.random.default_rng(qrng_seeds.resolve(SIM_SEED)[0]).integers(2**31, size=len(CASES))
    layout = [family.SUBJECT[0], *family.SITES[family.SUBJECT[0]]]
    out: dict[str, Any] = {}
    for (label, fault), seed in zip(CASES.items(), seeds, strict=True):
        draws = np.random.default_rng(int(seed))
        sites = [site(drawn(fault, 20, draws), layout) for _ in range(trials)]
        names = [verdict(s) for s in sites]
        read = [s["couplers"][str(family.SUBJECT[1])] for s in sites]
        values = [r["z_gate"] for r in read if r["z_gate"] is not None]
        out[label] = {
            "verdicts": {n: round(names.count(n) / trials, 3) for n in sorted(set(names))},
            "z_gate_mean": round(float(np.mean(values)), 4) if values else None,
            "z_gate_scatter": round(float(np.std(values)), 4) if values else None,
            "stated_error": round(float(np.mean([r["error"] for r in read if "error" in r])), 4) if values else None,
        }
    return {"schema": "kernel-cz-phase-simulation-v1", "trials": trials, "cases": out}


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
