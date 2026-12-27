"""IQM Garnet case: what a CZ costs the center QB8 while it is in 1, leaf by leaf, and where the lost shots go.

In the Z-basis circuits of the coupler check of 2026-12-25 the wrong readings of QB8 follow its own history (seen, by
looking): a CZ that finds QB8 in 1 costs 0.02 of the shots with QB13, 0.02 with QB9 and 0.01 with QB3, and one that
finds it in 0 costs nothing that shows. T1 gives 0.003 over the 72 ns that a gate and its pulses take.

QB8 starts in 1 and takes 16 cycles of half turns and a CZ with one leaf. A loss that keeps its phase adds up or
cancels over the gates. Let s_k be the sign that the half turns have given the state before the loss against the one
after it, before gate k, and t the unknown phase of one cycle. A small loss r a gate has then moved
r |sum_k s_k exp(i k t)|^2. The signs of two trains, a and b, form a complementary (Golay) pair, for which the two sums
add to 2 * 16 at every t. The mean of both trains thus holds 16 r whether the loss keeps its phase or not. Two half
turns before each gate give the signs to every way out of level 1:

  QB8 to level 2              level 1 of QB8 against its level 2, by half turns whose phases differ by 0 or pi
  leaf to level 2, QB8 to 0   the same on the leaf, which is in 1
  exchange with the leaf      level 0 of the leaf against its level 1, by half turns whose phases differ by 0 or pi/2

An idle train holds a wait in place of the CZ, a bare one the CZ alone. Every circuit is read as it stands and after a
half turn (swap01), which exchanges the readings of the levels 0 and 1 and keeps that of level 2:

  y(as-is)  = p0 r0 + p1 r1 + p2 r2
  y(swap01) = p0 r1 + p1 r0 + p2 r2

The sum gives p2 and the difference p0 - p1, for QB8 and for the leaf. r1 and r0 come from starts in 1 with both
readings, and r2 from a start that prx_12 moved to level 2, whose two readings also give the share it moved.

Usage: "$PYTHON" scripts/iqm_gate_loss_case.py build DIR (--calibration SRC | --live)
       "$PYTHON" scripts/iqm_gate_loss_case.py check DIR
       "$PYTHON" scripts/iqm_gate_loss_case.py (plan | seen) [--out FILE]
       "$PYTHON" scripts/iqm_gate_loss_case.py analyze RUN_DIR [--case-dir DIR] [--out FILE [--replay]]
"""

from __future__ import annotations

import argparse
import collections
import itertools
import json
import math
import sys
from pathlib import Path
from typing import Any

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "gororoba_quantum")]
import iqm_a5_pulse_model as model  # noqa: E402
import iqm_complex_kernel_case as base  # noqa: E402
import iqm_complex_kernel_star as star  # noqa: E402
import iqm_level2_case as level2  # noqa: E402
import iqm_link_check as link_check  # noqa: E402
import iqm_sim  # noqa: E402
from iqm_jobs import CASE_SCHEMA, ceiling_credits, ceiling_seconds, dump  # noqa: E402
from iqm_platform import sha256  # noqa: E402

import iqm_records  # noqa: E402
import parallel  # noqa: E402
import qrng_seeds  # noqa: E402

Array = np.ndarray[Any, np.dtype[Any]]
CASE = "qb8-gate-loss-garnet"
CASE_DIR = ROOT / "results/iqm/cases" / CASE
JOB = "loss"
CENTER = model.CENTER  # QB8 in the patch QB13, QB3, QB8, QB9
SHOTS = 4000
KEPT = 0.6  # share that the zeros herald keeps
MOST_CREDITS = 7.0  # the ceiling of the job is the sized one and at most this
OVERRUN = 1.5
COPIES = 2
CYCLES = 16
PAIR = ("a", "b")
READINGS = ("as-is", "swap01")
CZ_SECONDS = 40e-9
LEAST = 0.003  # least share a gate that a verdict speaks of
SIGMAS = 3.0  # standard errors, beside the offset that every error grants
READ_CONTRAST = 0.92  # least 1 - e01 - e10 of QB8 in the calibration set
LEAKAGE = 0.05  # greatest leakage of its readout in the calibration set
CONTRAST = 0.8  # least difference of the two readings of the start in 1
MOVED = 0.5  # least share that prx_12 moves
APART = 0.6  # least 2 r2 - r1 - r0, on which p2 divides
OFFSET = 0.02  # standard deviation that every error grants an offset fixed by circuit, which copies cannot show
READ_CONTRAST_LEAF = 0.88  # as READ_CONTRAST, for the leaves
DRAW = "qrng:docs/evidence/anu_qrng/draw-2026-12-25T163723Z.json"
SEED, PLAN_SEED = f"{DRAW}#906", f"{DRAW}#907"
TRIALS = 1000
CHECKS = (
    "2026-12-25T183454Z-garnet-a5-kernel-link-check-garnet-check-a",
    "2026-12-25T183907Z-garnet-a5-kernel-link-check-garnet-check-b",
)
QUESTION = (
    "How much of level 1 does the center QB8 of the first Garnet star lose at a CZ gate with each of its leaves, and "
    "does it fall to level 0 or leave its two levels?"
)


def signs() -> dict[str, Array]:
    """A complementary pair of sign sequences: |A(t)|^2 + |B(t)|^2 = 2 CYCLES for the two Fourier sums at every t."""
    a, b = np.array([1]), np.array([1])
    while len(a) < CYCLES:
        a, b = np.concatenate([a, b]), np.concatenate([a, -b])
    return dict(zip(PAIR, (a, b), strict=True))


def circuits(patch: tuple[str, ...], seed: int) -> list[dict[str, Any]]:
    """Names ARM-READING-cN. Arms: zero, one, once, two and twice (all four qubits in that level), alone (QB8 in 1),
    LEAF-tT-S and idleT-S with the state T of the leaves and the sequence S of signs, and for the first leaf zero-S (QB8
    in 0) and bare."""
    center, leaves = patch[CENTER], tuple(patch[n] for n in model.LEAVES)
    draws = np.random.default_rng(seed)
    half = {q: star.prx(q, 1.0, 0.0) for q in patch}

    def rows() -> dict[str, list[dict[str, Any]]]:
        # One list of phases serves all trains of a block, so the idle trains hold the errors of the same pulses.
        phases = {q: [float(p) for p in draws.uniform(0, 2 * math.pi, CYCLES)] for q in patch}

        def train(starts: tuple[str, ...], partners: tuple[str, ...], kind: str, s: str = "a") -> list[dict[str, Any]]:
            out, before = [half[q] for q in starts], 1
            for k, sign in enumerate(signs()[s]):
                if kind != "bare":
                    for q in (center, *partners):
                        # Half turns of phases p and q take level 1 to -exp(i (q - p)) times itself, level 0 to
                        # -exp(-i (q - p)) times itself, and leave level 2.
                        step = math.pi if q in starts else math.pi / 2
                        out += [
                            star.prx(q, 1.0, phases[q][k]),
                            star.prx(q, 1.0, phases[q][k] + step * (sign != before)),
                        ]
                    before = sign
                if kind == "idle":
                    out.append({"name": "delay", "locus": list(patch), "args": {"duration": CZ_SECONDS}})
                else:
                    out.append({"name": "cz", "locus": [center, partners[0]], "args": {}})
            return out

        every = [half[q] for q in patch]
        # Each arm with the qubits that take the last half turn of swap01.
        arms: dict[str, tuple[list[dict[str, Any]], tuple[str, ...]]] = {"alone": ([half[center]], (center,))}
        arms |= {name: (every, patch) for name in ("one", "once")}
        arms |= {name: ([*every, *(level2.swap12(q, 0.0) for q in patch)], patch) for name in ("two", "twice")}
        for s in PAIR:
            arms[f"idle0-{s}"] = (train((center,), leaves, "idle", s), patch)
            arms[f"idle1-{s}"] = (train(patch, leaves, "idle", s), patch)
            for leaf in leaves:
                arms[f"{leaf}-t0-{s}"] = (train((center,), (leaf,), "framed", s), (center, leaf))
                arms[f"{leaf}-t1-{s}"] = (train((center, leaf), (leaf,), "framed", s), (center, leaf))
            arms[f"{leaves[0]}-zero-{s}"] = (train((leaves[0],), leaves[:1], "framed", s), (center, leaves[0]))
        arms[f"{leaves[0]}-bare"] = (train((center, leaves[0]), leaves[:1], "bare"), (center, leaves[0]))
        out = {"zero-as-is": [star.measure(patch)]}
        for (name, (steps, turned)), reading in itertools.product(arms.items(), READINGS):
            last = [half[q] for q in turned] if reading == "swap01" else []
            out[f"{name}-{reading}"] = [*steps, *last, star.measure(patch)]
        return out

    copies = [rows() for _ in range(COPIES)]
    names = list(copies[0])
    order = [names[n] for n in draws.permutation(len(names))]
    if len(order) * COPIES > base.MAX_CIRCUITS:
        raise ValueError(f"{len(order) * COPIES} circuits, more than {base.MAX_CIRCUITS}")
    # The second block runs backward, so a linear drift leaves the mean of every circuit alike.
    return [
        {"name": f"{name}-c{n}", "instructions": copies[n][name]}
        for n, block in enumerate((order, order[::-1]))
        for name in block
    ]


def as_priced(circuit: dict[str, Any]) -> dict[str, Any]:
    """The circuit in gates that the sizing model holds, with a CZ for a wait of its length."""
    patch = star.source_patch()
    swap = {"name": "cz", "locus": [patch[CENTER], patch[0]], "args": {}}
    steps = [swap if s["name"] == "delay" else s for s in circuit["instructions"]]
    return level2.as_priced({**circuit, "instructions": steps})


def readout_faults(calibration_dir: Path, qubit: str, least: float = READ_CONTRAST) -> list[str]:
    """What makes the readout of a qubit in a calibration set worse than the plan allows."""
    metrics = json.loads((calibration_dir / "metrics.json").read_text(encoding="utf-8"))
    values = {o["dut_field"]: float(o["value"]) for o in metrics["observations"]}
    head, tail = f"metrics.ssro.measure.constant.{qubit}", ":herald=measure.constant"
    contrast = 1 - values[f"{head}.error_0_to_1{tail}"] - values[f"{head}.error_1_to_0{tail}"]
    leakage = values[f"metrics.rrc.measure.constant.{qubit}.leakage"]
    out = []
    if contrast < least:
        out.append(f"{qubit}: contrast {contrast:.3f} of the readout, below {least}")
    if leakage > LEAKAGE:
        out.append(f"{qubit}: leakage {leakage:.3f} of the readout, above {LEAKAGE}")
    return out


def solved(mean: dict[str, Any], center: str, leaves: tuple[str, ...]) -> dict[str, Any]:
    """Everything the job estimates, from the mean share of ones of each circuit and qubit, ARM-READING/QUBIT.
    The shares may be numbers or arrays of one length, which hold one case an entry."""
    out: dict[str, Any] = {}

    def reading_of(arm: str, r: str) -> Any:
        return mean[f"{arm}-{r}/{center}"]

    for q in (center, *leaves):

        def reading(arms: tuple[str, ...], r: str, q: str = q) -> Any:
            return np.mean([mean[f"{arm}-{r}/{q}"] for arm in arms], axis=0)

        high, low = (reading(("one", "once", "alone") if q == center else ("one", "once"), r) for r in READINGS)
        a, b = (reading(("two", "twice"), r) for r in READINGS)
        # A dead prx_12 gives 0 here; the floor keeps the division finite, and assess refuses the qubit.
        moved = np.maximum(1 - (a - b) / (high - low), 0.01)
        third = (a - (1 - moved) * high) / moved
        out |= {f"{q} contrast": high - low, f"{q} moved to level 2": moved, f"{q} reading of level 2": third}
        out |= {f"{q} apart": 2 * third - high - low, f"{q} both readings": high + low}
        out[f"{q} missed by a half turn"] = low - mean[f"zero-as-is/{q}"]
    # Crosstalk of the readout between four qubits in 1 and QB8 alone.
    lone = [reading_of("alone", r) - (reading_of("one", r) + reading_of("once", r)) / 2 for r in READINGS]
    out |= {f"{center} alone less beside three, {r}": gap for r, gap in zip(READINGS, lone, strict=True)}

    def levels(arm: str, q: str) -> Array:
        """Shares of the three levels of a qubit at the end of an arm."""
        a, b = (mean[f"{arm}-{r}/{q}"] for r in READINGS)
        left = (a + b - out[f"{q} both readings"]) / out[f"{q} apart"]
        fell = (1 - left + (b - a) / out[f"{q} contrast"]) / 2
        return np.array([fell, 1 - fell - left, left])

    def rates(arm: str, q: str) -> Array:
        """Shares of the three levels a cycle, the mean of the complementary trains."""
        return np.mean([levels(f"{arm}-{s}", q) for s in PAIR], axis=0) / CYCLES

    idle = [rates(f"idle{state}", center) for state in (0, 1)]
    for state, row in enumerate(idle):
        out |= {f"idle fall beside leaves at {state}": row[0], f"idle leak beside leaves at {state}": row[2]}
    for leaf in leaves:
        for state in (0, 1):
            arm, name = f"{leaf}-t{state}", f"{leaf} in {state}"
            fall, _, leak = rates(arm, center) - idle[state]
            # The partner takes the excitation: from 0 to 1, or from 1 to 2.
            given = (rates(arm, leaf) - rates(f"idle{state}", leaf))[state + 1]
            out |= {f"{name} leak": leak, f"{name} given": given, f"{name} decay": fall - given}
            out[f"{name} lost"] = fall + leak
            ends = [levels(f"{arm}-{s}", center) for s in PAIR]
            out[f"{name}: lost in train a less that in b"] = ends[1][1] - ends[0][1]
        out[f"{leaf} in 1 out"] = out[f"{leaf} in 1 leak"] + out[f"{leaf} in 1 given"]
    first, second = leaves[:2]
    bare, zero = levels(f"{first}-bare", center) / CYCLES, rates(f"{first}-zero", center)
    out |= {f"{first} bare fall": bare[0], f"{first} bare leak": bare[2]}
    out |= {f"{first} from 0 rise": zero[1], f"{first} from 0 leak": zero[2]}
    # What the leaf keeps in 1 beside QB8 starting in 0, less what it keeps beside QB8 starting in 1.
    out[f"{first} loses its own 1"] = rates(f"{first}-zero", first)[1] - rates(f"{first}-t1", first)[1]
    out[f"{first} over {second}"] = out[f"{first} in 1 lost"] - out[f"{second} in 1 lost"]
    return out


def scatter(ones: dict[str, list[float]]) -> float:
    """Standard deviation of one circuit, shots included, from the copies after the step between the blocks."""
    if len(ones) < 2 * len(READINGS):
        raise ValueError("too few circuits for a scatter")
    total, freedom = 0.0, 0
    for reading in READINGS:
        gaps = np.array([row[0] - row[1] for name, row in ones.items() if f"-{reading}/" in name])
        total += float(np.square(gaps - gaps.mean()).sum()) / 2
        freedom += len(gaps) - 1
    return math.sqrt(total / freedom)


def state_of(rate: float, error: float) -> str:
    if rate - SIGMAS * error > 0 and rate >= LEAST:
        return "present"
    return "absent" if rate + SIGMAS * error < LEAST else "undecided"


VERDICTS = ("leak", "given", "decay", "out")


def assess(ones: dict[str, list[float]], center: str, leaves: tuple[str, ...]) -> dict[str, Any]:
    """The estimates with their errors, from one entry a copy."""
    # Entry 0 holds the means, entry n the same with the share of circuit n moved by a small step.
    step, names = 1e-6, list(ones)
    moved = np.array([[float(np.mean(ones[k]))] * (len(names) + 1) for k in names])
    moved[:, 1:] += step * np.eye(len(names))
    solutions = {k: np.asarray(row) for k, row in solved(dict(zip(names, moved, strict=True)), center, leaves).items()}
    found = {k: float(row[0]) for k, row in solutions.items()}
    # The errors of QB8 and of the leaves are pooled apart. A loss that keeps its phase follows a drift of that phase,
    # so the trains with both qubits in 1 have a scatter of their own; no circuit takes less than the pooled one.
    middle = {k: row for k, row in ones.items() if k.endswith(f"/{center}")}
    own = scatter(middle)
    pairs = max(own, scatter({k: row for k, row in middle.items() if "-t1-" in k or "-bare-" in k}))
    partner = scatter({k: row for k, row in ones.items() if k not in middle})
    sizes = [partner if k not in middle else pairs if "-t1-" in k or "-bare-" in k else own for k in names]
    weights = np.square(sizes) / COPIES + OFFSET**2
    errors = {k: math.sqrt(float(np.square((row[1:] - row[0]) / step) @ weights)) for k, row in solutions.items()}
    states = {k: state_of(found[k], errors[k]) for k in found if " in " in k and k.endswith(VERDICTS)}
    outcome = "read"
    for q in (center, *leaves):
        poor = found[f"{q} contrast"] < CONTRAST
        blind = found[f"{q} moved to level 2"] < MOVED or found[f"{q} apart"] < APART
        if (poor or blind) and q == center:
            outcome = "void: " + ("the readout of the job is too poor" if poor else "level 2 is not told from level 0")
        elif poor or blind:
            states |= {k: "unread" for k in states if k.startswith(f"{q} in") and not k.endswith("leak")}
    order, own_loss = f"{leaves[0]} over {leaves[1]}", f"{leaves[0]} loses its own 1"
    unread = states[f"{leaves[0]} in 1 out"] == "unread"
    return {
        "outcome": outcome,
        "predictions": {
            "the_pair_with_the_first_leaf_leaves_its_levels": states[f"{leaves[0]} in 1 out"],
            "the_first_leaf_costs_more_than_the_second": state_of(found[order], errors[order]),
            "the_first_leaf_in_1_loses_more_beside_qb8_in_1": (
                "unread" if unread else state_of(found[own_loss], errors[own_loss])
            ),
        },
        "states": states,
        "values": {k: [round(found[k], 5), round(errors[k], 5)] for k in found},
        "scatter_of_a_circuit": {
            "QB8": round(own, 5),
            "QB8_with_both_in_1": round(pairs, 5),
            "leaves": round(partner, 5),
        },
    }


# Planted devices by leaf and its state: share a gate that QB8 loses to level 2 (leak), to the leaf (given), and to
# level 0 alone (decay).
Loss = tuple[float, float, float]
PLANTED: dict[str, dict[str, Loss]] = {
    "mixed": {
        "a t0": (0.0, 0.015, 0.0),
        "a t1": (0.012, 0.012, 0.0),
        "b t0": (0.0, 0.0, 0.0),
        "b t1": (0.006, 0.0, 0.006),
        "c t0": (0.0, 0.0, 0.015),
        "c t1": (0.0, 0.02, 0.0),
    },
    # The costs by leaf and state that seen() finds, less T1; with both in 1 in equal parts to both level 2.
    "2026-12-25": {
        "a t0": (0.0, 0.0, 0.015),
        "a t1": (0.014, 0.014, 0.0),
        "b t0": (0.0, 0.0, 0.007),
        "b t1": (0.0025, 0.0025, 0.0),
        "c t0": (0.0, 0.0, 0.009),
        "c t1": (0.0105, 0.0105, 0.0),
    },
    "none": dict.fromkeys(("a t0", "a t1", "b t0", "b t1", "c t0", "c t1"), (0.0, 0.0, 0.0)),
}
DECAY = 0.0031  # T1 of a qubit over one cycle
HEAT = 0.001  # share a cycle that rises from 0 to 1


def planned(item: tuple[str, float, float, float, bool, tuple[int, ...]]) -> list[str]:
    """Verdicts of one simulated job on a planted device. third is the reading of level 2, spread the
    scatter of a circuit between its copies beyond the shots, fixed that of an offset both copies share. With phased, a
    loss to level 2 or to the leaf keeps its phase: every gate turns level 1 into the other state by one angle, with a
    phase of its own for every pair and way."""
    device, third, spread, fixed, phased, seed = item
    draws, kept = np.random.default_rng(seed), int(SHOTS * KEPT)
    read = np.array([0.006, 0.97, third])
    ones: dict[str, list[float]] = {}

    def add(arm: str, q: str, law: Array, readings: tuple[str, ...] = READINGS) -> None:
        for r in readings:
            level = float(law @ (read if r == "as-is" else read[[1, 0, 2]]))
            shares = np.clip(level + draws.normal(0, fixed) + draws.normal(0, spread, COPIES), 0, 1)
            ones[f"{arm}-{r}/{q}"] = [float(x) for x in draws.binomial(kept, shares) / kept]

    def ways(loss: Loss, own: Array, row: Array) -> Array:
        """Shares that stay, leave to level 2, go to the leaf and decay in a train."""
        leak, given, decay = loss
        decay += DECAY
        if phased:
            state = np.array([1, 0, 0], dtype=complex)
            for turn in row * np.concatenate([[1], row[:-1]]):
                state[0] *= turn
                for way, rate in ((1, leak), (2, given)):
                    c, s = math.sqrt(1 - rate), math.sqrt(rate)
                    state[0], state[way] = c * state[0] - s * state[way], s * state[0] + c * state[way]
                state[1:] *= own
            shares = np.abs(state) ** 2
            stays = shares[0] * (1 - decay) ** CYCLES
            return np.array([stays, shares[1], shares[2], shares[0] - stays])
        total = leak + given + decay
        gone = 1 - (1 - total) ** CYCLES
        return np.array([1 - gone, *(gone * x / total for x in (leak, given, decay))])

    leaves = ("a", "b", "c")
    relaxed, risen = 1 - (1 - DECAY) ** CYCLES, HEAT * CYCLES
    in_1, in_0 = np.array([relaxed, 1 - relaxed, 0]), np.array([1 - risen, risen, 0])
    for q in ("m", *leaves):
        add("zero", q, np.array([1, 0, 0]), ("as-is",))
        for arm in ("one", "once", *["alone"] * (q == "m")):
            add(arm, q, np.array([0, 1, 0]))
        for arm in ("two", "twice"):
            add(arm, q, np.array([0, 0.22, 0.78]))
        for s in PAIR:
            add(f"idle0-{s}", q, in_1 if q == "m" else in_0)
            add(f"idle1-{s}", q, in_1)
    for leaf in leaves:
        for state in (0, 1):
            own = np.exp(1j * draws.uniform(0, 2 * math.pi, 2))
            rows = {f"{leaf}-t{state}-{s}": row for s, row in signs().items()}
            if state and leaf == leaves[0]:
                rows[f"{leaf}-bare"] = np.ones(CYCLES)
            for arm, row in rows.items():
                stays, leak, given, decay = ways(PLANTED[device][f"{leaf} t{state}"], own, row)
                add(arm, "m", np.array([given + decay, stays, leak]))
                kept_1, up = (1 - leak - given) * (1 - relaxed), given + (1 - given) * risen
                add(arm, leaf, np.array([1 - kept_1 - given, kept_1, given] if state else [1 - up, up, 0]))
    for s in PAIR:
        add(f"{leaves[0]}-zero-{s}", "m", in_0)
        add(f"{leaves[0]}-zero-{s}", leaves[0], in_1)
    found = assess(ones, "m", leaves)
    if found["outcome"] != "read":
        return [found["outcome"]]
    out = [f"{k}: {v}" for k, v in (found["states"] | found["predictions"]).items()]
    truth: dict[str, float] = {}
    for key, (leak, given, decay) in PLANTED[device].items():
        name = f"{key[0]} in {key[-1]}"
        truth |= {f"{name} leak": leak, f"{name} given": given, f"{name} decay": decay, f"{name} out": leak + given}
    wrong = any(state == "present" and not truth[k] for k, state in found["states"].items())
    return out + ["any verdict present for a loss that is not there"] * wrong


def plan() -> dict[str, Any]:
    seed = qrng_seeds.resolve(PLAN_SEED)[0]
    settings = [
        *(
            ("mixed", 0.92, *row)
            for row in ((0.0, 0.0, False), (0.015, 0.01, True), (0.015, 0.02, True), (0.015, 0.03, True))
        ),
        *((device, 0.92, 0.015, fixed, True) for device in ("2026-12-25", "none") for fixed in (0.02, 0.03)),
        *(("mixed", third, 0.015, 0.02, True) for third in (0.81, 0.99)),
    ]
    items = [(*row, (seed, n, trial)) for n, row in enumerate(settings) for trial in range(TRIALS)]
    outcomes = parallel.ordered_map(planned, items)
    rates = {}
    for n, (device, third, spread, fixed, phased) in enumerate(settings):
        found = collections.Counter(itertools.chain.from_iterable(outcomes[n * TRIALS : (n + 1) * TRIALS]))
        name = f"device {device}; level 2 reads 1 in {third}; scatter {spread} between copies, {fixed} fixed"
        rates[name + "; losses keep their phase" * phased] = {k: round(c / TRIALS, 3) for k, c in sorted(found.items())}
    return {
        "schema": "iqm-gate-loss-plan-v4",
        "seed_source": qrng_seeds.seed_record("scripts/iqm_gate_loss_case.py", "PLAN_SEED", CASE, PLAN_SEED),
        "trials": TRIALS,
        "kept": KEPT,
        "planted_leak_given_decay": {
            device: {k: list(row) for k, row in rows.items()} for device, rows in PLANTED.items()
        },
        "rates": rates,
    }


def bits_before_gates(circuit: dict[str, Any], patch: tuple[str, ...]) -> list[tuple[int, int, int]]:
    """Place of the partner in the patch, bit of the center and bit of the partner before each CZ of a circuit on basis
    states."""
    state = {q: np.array([1, 0], dtype=complex) for q in patch}
    out = []
    for step in circuit["instructions"]:
        if step["name"] == "prx":
            angle, phase = step["args"]["angle"], step["args"]["phase"]
            c, s = math.cos(angle / 2), -1j * math.sin(angle / 2)
            turn = np.array([[c, s * np.exp(-1j * phase)], [s * np.exp(1j * phase), c]])
            state[step["locus"][0]] = turn @ state[step["locus"][0]]
        elif step["name"] == "cz":
            partner = next(q for q in step["locus"] if q != patch[CENTER])
            ones = [float(abs(state[q][1]) ** 2) for q in (patch[CENTER], partner)]
            if any(min(p, 1 - p) > 1e-3 for p in ones):
                raise ValueError("a qubit is in no basis state before a CZ gate")
            out.append((patch.index(partner), round(ones[0]), round(ones[1])))
    return out


def fitted(columns: dict[str, list[float]], wrong: list[float]) -> dict[str, Any]:
    """Least squares with a constant."""
    x, y = np.column_stack([*columns.values(), np.ones(len(wrong))]), np.array(wrong)
    values = np.linalg.lstsq(x, y, rcond=None)[0]
    rest = y - x @ values
    error = np.sqrt(np.diag(np.linalg.inv(x.T @ x)) * (rest @ rest) / (len(y) - x.shape[1]))
    return {
        "share_of_the_variance": round(float(1 - (rest @ rest) / np.square(y - y.mean()).sum()), 2),
        "wrong_share_per_unit": {
            k: [round(float(a), 4), round(float(e), 4)]
            for k, a, e in zip([*columns, "constant"], values, error, strict=True)
        },
    }


def seen() -> dict[str, Any]:
    """The regularities in the 32 circuits on basis states of the retained coupler check that led to this case: lines
    for the wrong share of QB8, and of each leaf, in the number of CZ gates by the bits before the gate."""
    patch = star.source_patch()
    rows, wrong = [], []
    for name in CHECKS:
        run = iqm_records.read_run(ROOT / "results/iqm/runs" / name)
        for row, measured in zip(run.row["circuits"], run.completed_measurements(), strict=True):
            if "-zz-" not in Path(row["file"]).stem:
                continue
            circuit = json.loads((ROOT / "results/iqm/runs" / name / row["file"]).read_text(encoding="utf-8"))
            bits = link_check.ideal_bits(circuit, patch)
            rows.append((collections.Counter(bits_before_gates(circuit, patch)), bits))
            wrong.append((np.asarray(measured["m"]) != np.array(bits)).mean(0))

    def gates(leaves: tuple[int, ...], center: tuple[int, ...], partner: tuple[int, ...]) -> list[float]:
        return [float(sum(n[key] for key in itertools.product(leaves, center, partner))) for n, _ in rows]

    every, both = tuple(model.LEAVES), (0, 1)
    ends = {"QB8 ends in 1": [float(bits[CENTER]) for _, bits in rows]}
    center = [float(w[CENTER]) for w in wrong]
    zero = {"QB8 in 0": gates(every, (0,), both)}
    return {
        "schema": "iqm-gate-loss-seen-v3",
        "runs": list(CHECKS),
        "circuits": len(rows),
        "QB8": {
            "leaves alike": fitted({"QB8 in 1": gates(every, (1,), both), **zero, **ends}, center),
            "by leaf": fitted({f"QB8 in 1, {patch[n]}": gates((n,), (1,), both) for n in every} | zero | ends, center),
            "by leaf and its state": fitted(
                {f"QB8 in 1, {patch[n]} in {b}": gates((n,), (1,), (b,)) for n in every for b in both} | zero | ends,
                center,
            ),
            "by leaf, blind to the bits": fitted(
                {f"{patch[n]}": gates((n,), both, both) for n in every}
                | {f"{q} ends in 1": [float(bits[k]) for _, bits in rows] for k, q in ((0, patch[0]), (CENTER, "QB8"))},
                center,
            ),
        },
        "leaves": {
            patch[n]: fitted(
                {
                    f"QB8 in {a}, {patch[n]} in {b}": gates((n,), (a,), (b,))
                    for a, b in itertools.product((1, 0), (1, 0))
                }
                | {f"{patch[n]} ends in 1": [float(bits[n]) for _, bits in rows]},
                [float(w[n]) for w in wrong],
            )
            for n in every
        },
    }


def build_from(calibration_dir: Path) -> tuple[dict[str, str], dict[str, Any]]:
    calibration = iqm_sim.Calibration.from_directory(calibration_dir)
    patch = star.source_patch()
    linearity, _ = base.parallel_train_linearity()
    if frozenset(patch) not in {frozenset(row["patch"]) for row in base.rank_stars(calibration, linearity)}:
        raise ValueError("the first star is not among the usable stars of this calibration set")
    architecture = json.loads((calibration_dir / "dynamic-quantum-architecture.json").read_text(encoding="utf-8"))
    wanted = {"prx_12": [[q] for q in patch], "cz": [[patch[CENTER], patch[n]] for n in model.LEAVES]}
    for gate, loci in wanted.items():
        row = architecture["gates"][gate]
        offered = row["implementations"][row["default_implementation"]]["loci"]
        for locus in loci:
            if locus not in offered:
                raise ValueError(f"the calibration set offers no {gate} on {locus}")
    faults = [
        fault
        for n, qubit in enumerate(patch)
        for fault in readout_faults(calibration_dir, qubit, READ_CONTRAST if n == CENTER else READ_CONTRAST_LEAF)
    ]
    if faults:
        raise ValueError("; ".join(faults))
    price = float(base.sizing.load_inputs()["price_garnet"])
    rows = circuits(patch, qrng_seeds.resolve(SEED)[0])
    sized = base.size_job([as_priced(c) for c in rows], SHOTS)["adopted"]
    runtime, expected = sized["expected_runtime_seconds"], round(sized["expected_execution_seconds"], 3)
    credits = float(sized["max_credits"])
    if max(credits, ceiling_credits(expected, price)) > MOST_CREDITS:
        raise ValueError(f"the ceiling of the job, {credits} credits, is above {MOST_CREDITS}")
    if OVERRUN * runtime > ceiling_seconds(credits, price) - base.CANCEL_MARGIN:
        raise ValueError(f"an overrun of {OVERRUN} times {runtime:.2f} s reaches the cancel threshold")
    files, listed = dict[str, str](), []
    for circuit in rows:
        file = f"circuits/{circuit['name']}.json"
        files[file] = dump(circuit)
        listed.append({"file": file, "sha256": sha256(files[file].encode())})
    prediction = {
        "calibration_set": calibration.set_id,
        "patch": list(patch),
        "expected_runtime": round(runtime, 3),
        "expected": {
            "the_pair_with_the_first_leaf_leaves_its_levels": "present",
            "the_first_leaf_costs_more_than_the_second": "present",
            "the_first_leaf_in_1_loses_more_beside_qb8_in_1": "present",
        },
        "seed_source": qrng_seeds.seed_record("scripts/iqm_gate_loss_case.py", "SEED", CASE, SEED),
        "decision": {
            "least_share_a_gate": LEAST,
            "sigmas": SIGMAS,
            "offset_fixed_by_circuit": OFFSET,
            "least_contrast_of_the_readout_in_the_job": CONTRAST,
            "least_share_moved_by_prx_12": MOVED,
            "least_distance_of_level_2": APART,
            "least_contrast_of_the_readout_in_the_set": {"QB8": READ_CONTRAST, "leaves": READ_CONTRAST_LEAF},
            "greatest_leakage_in_the_set": LEAKAGE,
        },
        "seen": seen(),
        "plan": plan(),
        "cost": {"adopted": {"max_credits": credits}},
    }
    files["prediction.json"] = dump(prediction)
    files["cases.json"] = dump(
        {
            "schema": CASE_SCHEMA,
            "case": CASE,
            "prediction_sha256": sha256(files["prediction.json"].encode()),
            "question": QUESTION,
            "qcs": ["garnet"],  # the mock calibrates no prx_12
            "jobs": [
                {
                    "job": JOB,
                    "circuits": listed,
                    "shots": SHOTS,
                    "options": {**base.OPTIONS, "calibration_set_id": {"garnet": calibration.set_id}},
                    "expected_seconds": expected,
                    "max_credits": {"garnet": credits},
                }
            ],
        }
    )
    return files, prediction


def shares_of(names: list[str], shots: list[Any], patch: tuple[str, ...]) -> tuple[dict[str, list[float]], int]:
    """Shares of ones by ARM-READING/QUBIT, one entry a copy, and the least number of shots kept."""
    ones: dict[str, list[float]] = {}
    kept = []
    for stem, rows in sorted(zip(names, shots, strict=True), key=lambda pair: pair[0]):
        read = np.asarray(rows)
        if read.ndim != 2 or read.shape[1] != len(patch) or not np.isin(read, (0, 1)).all():
            raise iqm_records.RecordError(f"{stem}: not four bits per shot")
        name = stem[: -len("-c0")]
        for n, qubit in enumerate(patch):
            # A leaf counts in the arms of its own pair and in those that treat all leaves alike.
            own = name.startswith((f"{qubit}-", "zero-", "one-", "once-", "two-", "twice-", "idle"))
            if n == CENTER or own:
                ones.setdefault(f"{name}/{qubit}", []).append(float(read[:, n].mean()))
        kept.append(len(read))
    if {len(row) for row in ones.values()} != {COPIES}:
        raise iqm_records.RecordError("a circuit lacks a copy")
    return ones, min(kept)


def analyze(directory: Path, case_dir: Path) -> dict[str, Any]:
    run = iqm_records.read_run(directory)
    if run.submission["qc"] != "garnet" or run.results["status"] != "completed":
        raise iqm_records.RecordError(f"{directory.name}: not a completed Garnet run")
    for file in ("cases.json", "prediction.json"):
        if (directory / file).read_bytes() != (case_dir / file).read_bytes():
            raise iqm_records.RecordError(f"{directory.name}/{file} differs from the case")
    if run.job["compilation"]["calibration_set_id"] != run.row["options"]["calibration_set_id"]["garnet"]:
        raise iqm_records.RecordError(f"{directory.name}: the job ran on another calibration set")
    patch = star.source_patch()
    ones, kept = shares_of(
        [Path(row["file"]).stem for row in run.row["circuits"]], [m["m"] for m in run.completed_measurements()], patch
    )
    return {
        "schema": "iqm-gate-loss-analysis-v4",
        "run": directory.name,
        "billed_seconds": run.billed_seconds,
        "least_shots_kept": kept,
        **assess(ones, patch[CENTER], tuple(patch[n] for n in model.LEAVES)),
        "shares": {k: [round(v, 4) for v in row] for k, row in sorted(ones.items())},
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    build = sub.add_parser("build")
    build.add_argument("directory", type=Path)
    group = build.add_mutually_exclusive_group(required=True)
    group.add_argument("--calibration", type=Path)
    group.add_argument("--live", action="store_true")
    sub.add_parser("check").add_argument("directory", type=Path)
    for name in ("plan", "seen"):
        sub.add_parser(name).add_argument("--out", type=Path)
    reader = sub.add_parser("analyze")
    reader.add_argument("run_dir", type=Path)
    reader.add_argument("--case-dir", type=Path, default=CASE_DIR)
    reader.add_argument("--out", type=Path)
    reader.add_argument("--replay", action="store_true", help="compare with --out instead of writing it")
    args = parser.parse_args()
    if args.command == "build":
        base.write(args.directory, args.calibration, args.live, build_from)
        return 0
    if args.command == "check":
        base.check(args.directory, build_from)
        return 0
    made = (
        {"plan": plan, "seen": seen}[args.command]()
        if args.command != "analyze"
        else analyze(args.run_dir, args.case_dir)
    )
    text = json.dumps(made, indent=1) + "\n"
    if getattr(args, "replay", False):
        if args.out is None or args.out.read_text(encoding="utf-8") != text:
            raise SystemExit("the analysis differs from the record named by --out")
    elif args.out:
        args.out.write_text(text, encoding="utf-8")
    else:
        sys.stdout.write(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
