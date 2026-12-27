"""IQM Garnet case: what a CZ costs the center QB8 while it is in 1, leaf by leaf, and where the lost shots go.

In the Z-basis circuits of the coupler check of 2026-12-25 the wrong readings of QB8 follow its own history (seen, by
looking): a CZ that finds QB8 in 1 costs 0.02 of the shots with QB13, 0.02 with QB9 and 0.01 with QB3, and one that
finds it in 0 costs nothing that shows. T1 gives 0.003 over the 72 ns that a gate and its pulses take.

QB8 starts in 1 and takes 16 cycles of two half turns and a CZ with one leaf. A leak that keeps its phase adds up or
cancels over the gates. With the sign s_k that the half turns have given level 1 before gate k and the unknown phase t
of one cycle, level 2 holds r |sum_k s_k exp(i k t)|^2 for a small share r a gate. The signs of two trains, a and b,
form a complementary (Golay) pair, for which the two sums add to 2 * 16 at every t. The mean of both trains thus holds
16 r whether the leak keeps its phase or not. An idle train holds a wait in place of the CZ, a bare one the CZ alone.
Every train is read as it stands and after a half turn (swap01), which exchanges the readings of the levels 0 and 1 and
keeps that of level 2:

  y(as-is)  = p0 r0 + p1 r1 + p2 r2
  y(swap01) = p0 r1 + p1 r0 + p2 r2

The sum gives p2 and the difference p0 - p1. r1 and r0 come from the start in 1 with both readings, and r2 from a start
that prx_12 moved to level 2, whose two readings also give the share it moved.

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
SIGMAS = 4.0  # standard errors
READ_CONTRAST = 0.92  # least 1 - e01 - e10 of QB8 in the calibration set
LEAKAGE = 0.05  # greatest leakage of its readout in the calibration set
CONTRAST = 0.8  # least difference of the two readings of the start in 1
MOVED = 0.5  # least share that prx_12 moves
APART = 0.6  # least 2 r2 - r1 - r0, on which p2 divides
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
    """Names ARM-READING-cN. Arms: zero, one, again (one once more), two, LEAF-tT-S, idle-S, LEAF-zero, LEAF-bare, with
    the state T of the leaf and the sequence S of signs."""
    center, leaves = patch[CENTER], [patch[n] for n in model.LEAVES]
    draws = np.random.default_rng(seed)
    # One list of phases serves all trains, so the idle trains hold the errors of the same pulses.
    phases = [float(p) for p in draws.uniform(0, 2 * math.pi, CYCLES)]

    def train(start: int, leaf: str, state: int, kind: str, sequence: str = "a") -> list[dict[str, Any]]:
        out = [star.prx(center, 1.0, 0.0)] * start + [star.prx(leaf, 1.0, 0.0)] * state
        before = 1
        for phase, sign in zip(phases, signs()[sequence], strict=True):
            if kind != "bare":
                # Half turns of phases p and q take level 1 to -exp(i (q - p)) times itself and leave level 2.
                out += [star.prx(center, 1.0, phase), star.prx(center, 1.0, phase + math.pi * (sign != before))]
                before = sign
            if kind == "idle":
                out.append({"name": "delay", "locus": [center], "args": {"duration": CZ_SECONDS}})
            else:
                out.append({"name": "cz", "locus": [center, leaf], "args": {}})
        return out

    begin = [star.prx(center, 1.0, 0.0)]
    arms = {"one": begin, "again": begin, "two": [*begin, level2.swap12(center, 0.0)]}
    for leaf, state, s in itertools.product(leaves, (0, 1), PAIR):
        arms[f"{leaf}-t{state}-{s}"] = train(1, leaf, state, "framed", s)
    arms |= {f"idle-{s}": train(1, leaves[0], 0, "idle", s) for s in PAIR}
    arms |= {f"{leaf}-zero": train(0, leaf, 1, "framed") for leaf in leaves}
    arms |= {f"{leaf}-bare": train(1, leaf, 1, "bare") for leaf in leaves}
    rows = {"zero-as-is": [star.measure(patch)]}
    for (name, steps), reading in itertools.product(arms.items(), READINGS):
        rows[f"{name}-{reading}"] = [*steps, *begin * (reading == "swap01"), star.measure(patch)]
    for name, steps in rows.items():
        if name.startswith("two"):
            continue
        acting = [s for s in steps if s["name"] != "delay"]
        bit = link_check.ideal_bits({"name": name, "instructions": acting}, patch)[CENTER]
        if bit != (name == "zero-as-is" or "-zero-" in name) ^ name.endswith("as-is"):
            raise ValueError(f"{name}: the noiseless reading of {center} is not the planned one")
    names = list(rows)
    order = [names[n] for n in draws.permutation(len(names))]
    if len(order) * COPIES > base.MAX_CIRCUITS:
        raise ValueError(f"{len(order) * COPIES} circuits, more than {base.MAX_CIRCUITS}")
    # The second block runs backward, so a linear drift leaves the mean of every circuit alike.
    return [
        {"name": f"{name}-c{n}", "instructions": rows[name]}
        for n, block in enumerate((order, order[::-1]))
        for name in block
    ]


def as_priced(circuit: dict[str, Any]) -> dict[str, Any]:
    """The circuit in gates that the sizing model holds, with a CZ for a wait of its length."""
    patch = star.source_patch()
    swap = {"name": "cz", "locus": [patch[CENTER], patch[0]], "args": {}}
    steps = [swap if s["name"] == "delay" else s for s in circuit["instructions"]]
    return level2.as_priced({**circuit, "instructions": steps})


def readout_faults(calibration_dir: Path, qubit: str) -> list[str]:
    """What makes the readout of a qubit in a calibration set worse than the plan allows."""
    metrics = json.loads((calibration_dir / "metrics.json").read_text(encoding="utf-8"))
    values = {o["dut_field"]: float(o["value"]) for o in metrics["observations"]}
    head, tail = f"metrics.ssro.measure.constant.{qubit}", ":herald=measure.constant"
    contrast = 1 - values[f"{head}.error_0_to_1{tail}"] - values[f"{head}.error_1_to_0{tail}"]
    leakage = values[f"metrics.rrc.measure.constant.{qubit}.leakage"]
    out = []
    if contrast < READ_CONTRAST:
        out.append(f"{qubit}: contrast {contrast:.3f} of the readout, below {READ_CONTRAST}")
    if leakage > LEAKAGE:
        out.append(f"{qubit}: leakage {leakage:.3f} of the readout, above {LEAKAGE}")
    return out


def solved(mean: dict[str, float], leaves: tuple[str, ...]) -> dict[str, float]:
    """Everything the job estimates, from the mean share of ones of each circuit of QB8 and, under NAME/LEAF, the mean
    share of wrong readings of a leaf."""
    high, low = ((mean[f"one-{r}"] + mean[f"again-{r}"]) / 2 for r in READINGS)
    stayed = (mean["two-as-is"] - mean["two-swap01"]) / (high - low)
    third = (mean["two-as-is"] - stayed * high) / (1 - stayed)
    out = {"contrast": high - low, "moved": 1 - stayed, "third": third, "apart": 2 * third - high - low}
    out["missed by a half turn"] = low - mean["zero-as-is"]

    def levels(arm: str) -> tuple[float, float]:
        """Shares in level 0 and level 2 at the end of a train that starts in 1."""
        a, b = (mean[f"{arm}-{r}"] for r in READINGS)
        left = (a + b - high - low) / out["apart"]
        return (1 - left + (b - a) / out["contrast"]) / 2, left

    def rates(arm: str) -> Array:
        """Fall and leak a cycle, the mean of the complementary trains."""
        return np.array([levels(f"{arm}-{s}") for s in PAIR]).mean(0) / CYCLES

    idle = rates("idle")
    out |= {"idle fall": idle[0], "idle leak": idle[1]}
    for leaf in leaves:
        for state in (0, 1):
            arm, name = f"{leaf}-t{state}", f"{leaf} in {state}"
            fall, leak = rates(arm) - idle
            out |= {f"{name} fall": fall, f"{name} leak": leak, f"{name} lost": fall + leak}
            out[f"{name}: train a leaves more than b"] = levels(f"{arm}-a")[1] - levels(f"{arm}-b")[1]
        fall, leak = levels(f"{leaf}-bare")
        out |= {f"{leaf} bare fall": fall / CYCLES, f"{leaf} bare leak": leak / CYCLES}
        rise, left = levels(f"{leaf}-zero")
        out |= {f"{leaf} from 0 rise": (1 - rise - left) / CYCLES, f"{leaf} from 0 leak": left / CYCLES}

        def wrong(arm: str, trains: tuple[str, ...], leaf: str = leaf) -> float:
            return float(np.mean([mean[f"{arm}{s}-{r}/{leaf}"] for s in trains for r in READINGS]))

        both = ("-a", "-b")
        out[f"{leaf} loses its own 1"] = (wrong(f"{leaf}-t1", both) - wrong(f"{leaf}-zero", ("",))) / CYCLES
        out[f"{leaf} gains a 1"] = (wrong(f"{leaf}-t0", both) - wrong("idle", both)) / CYCLES
    out[f"{leaves[0]} over {leaves[1]}"] = out[f"{leaves[0]} in 1 lost"] - out[f"{leaves[1]} in 1 lost"]
    return {k: float(x) for k, x in out.items()}


def scatter(ones: dict[str, list[float]]) -> float:
    """Standard deviation of one circuit, shots included, from the copies after the step between the blocks."""
    if len(ones) < 2 * len(READINGS):
        raise ValueError("too few circuits for a scatter")
    total, freedom = 0.0, 0
    for reading in READINGS:
        gaps = np.array([row[0] - row[1] for name, row in ones.items() if name.split("/")[0].endswith(reading)])
        total += float(np.square(gaps - gaps.mean()).sum()) / 2
        freedom += len(gaps) - 1
    return math.sqrt(total / freedom)


def state_of(rate: float, error: float) -> str:
    if rate - SIGMAS * error > 0 and rate >= LEAST:
        return "present"
    return "absent" if rate + SIGMAS * error < LEAST else "undecided"


def assess(ones: dict[str, list[float]], leaves: tuple[str, ...]) -> dict[str, Any]:
    """The estimates with their errors, from one entry a copy. The errors of QB8 and of a partner are pooled apart."""
    mean = {k: float(np.mean(row)) for k, row in ones.items()}
    found = solved(mean, leaves)
    # A leak that keeps its phase follows a drift of that phase, so the trains with both qubits in 1 have a scatter of
    # their own; no circuit takes less than the pooled one.
    center = {k: row for k, row in ones.items() if "/" not in k}
    own = scatter(center)
    pairs = max(own, scatter({k: row for k, row in center.items() if "-t1-" in k or "-bare-" in k}))
    partner = scatter({k: row for k, row in ones.items() if "/" in k})
    variance = dict.fromkeys(found, 0.0)
    for name in mean:
        moved = solved({**mean, name: mean[name] + 1e-6}, leaves)
        size = partner if "/" in name else pairs if "-t1-" in name or "-bare-" in name else own
        for k in found:
            variance[k] += ((moved[k] - found[k]) / 1e-6 * size) ** 2 / COPIES
    values = {k: [round(found[k], 5), round(math.sqrt(variance[k]), 5)] for k in found}
    states = {
        k: state_of(found[k], math.sqrt(variance[k]))
        for k in found
        if " in " in k and k.endswith(("fall", "leak", "lost"))
    }
    if found["contrast"] < CONTRAST:
        outcome = "void: the readout of the job is too poor"
    elif found["moved"] < MOVED or found["apart"] < APART:
        outcome = "void: level 2 is not told from level 0"
    else:
        outcome = "read"
    first, second = leaves[0], leaves[1]
    order, gap = found[f"{first} over {second}"], math.sqrt(variance[f"{first} over {second}"])
    own_loss = f"{first} loses its own 1"
    return {
        "outcome": outcome,
        "predictions": {
            "leak_with_the_first_leaf_in_1": states[f"{first} in 1 leak"],
            "the_first_leaf_costs_more_than_the_second": state_of(order, gap),
            "the_first_leaf_in_1_loses_more_beside_qb8_in_1": state_of(found[own_loss], math.sqrt(variance[own_loss])),
        },
        "states": states,
        "values": values,
        "scatter_of_a_circuit": {
            "QB8": round(own, 5),
            "QB8_with_both_in_1": round(pairs, 5),
            "leaves": round(partner, 5),
        },
    }


# Planted devices: share a gate that falls to 0, that leaves the levels, and that comes back, by leaf and its state.
PLANTED = {
    "a t0": (0.015, 0.0, 0.0),
    "a t1": (0.0, 0.02, 0.0),
    "b t0": (0.0, 0.0, 0.0),
    "b t1": (0.006, 0.006, 0.0),
    "c t0": (0.0, 0.005, 0.0),
    "c t1": (0.0, 0.024, 0.17),
}
DECAY = 0.0031  # T1 of QB8 over one cycle


def planned(item: tuple[float, float, bool, tuple[int, ...]]) -> list[str]:
    """Verdicts of one simulated job in which every pair has another device; third is the reading of level 2, spread the
    scatter of a circuit beyond its shots. With phased, a leak keeps its phase: every gate turns level 1 into level 2 by
    one angle, with a phase of its own for every pair."""
    third, spread, phased, seed = item
    draws, kept = np.random.default_rng(seed), int(SHOTS * KEPT)
    read = np.array([0.006, 0.97, third])
    rise = 0.001  # share a cycle that heats from 0 to 1

    def noisy(law: float) -> list[float]:
        return [float(x) for x in draws.binomial(kept, np.clip(law + draws.normal(0, spread, COPIES), 0, 1)) / kept]

    def ends(level: int, device: tuple[float, float, float], turns: Array | None = None) -> Array:
        """Shares of the levels after a train; turns holds the phase that level 1 takes in each cycle."""
        fall, leave, back = device
        fall += DECAY
        if turns is None:
            step = np.array([[1 - rise, fall, 0], [rise, 1 - fall - leave, back], [0, leave, 1 - back]])
            return np.asarray(np.linalg.matrix_power(step, CYCLES)[:, level])
        c, s, one, two = math.sqrt(1 - leave), math.sqrt(leave), 1.0 + 0.0j, 0.0j
        for turn in turns:
            one, two = c * one * turn - s * two, s * one * turn + c * two
        left = abs(two) ** 2
        stays = (1 - left) * (1 - fall) ** CYCLES
        return np.array([1 - left - stays, stays, left])

    ones: dict[str, list[float]] = {"zero-as-is": noisy(read[0])}

    def add(arm: str, law: Array) -> None:
        ones[f"{arm}-as-is"], ones[f"{arm}-swap01"] = noisy(float(law @ read)), noisy(float(law @ read[[1, 0, 2]]))

    still = (0.0, 0.0, 0.0)
    for arm, law in {"one": [0, 1, 0], "again": [0, 1, 0], "two": [0, 0.22, 0.78]}.items():
        add(arm, np.array(law))
    for s in PAIR:
        add(f"idle-{s}", ends(1, still))
    for leaf in "abc":
        for state in (0, 1):
            device, own = PLANTED[f"{leaf} t{state}"], np.exp(1j * draws.uniform(0, 2 * math.pi))
            for s, row in signs().items():
                turns = own * row * np.concatenate([[1], row[:-1]])
                add(f"{leaf}-t{state}-{s}", ends(1, device, turns if phased and device[1] else None))
        add(f"{leaf}-bare", ends(1, PLANTED[f"{leaf} t1"]))
        add(f"{leaf}-zero", ends(0, still))
    for leaf, reading in itertools.product("abc", READINGS):
        for arm, lost in ((f"{leaf}-t1-a", 0.4), (f"{leaf}-t1-b", 0.4), (f"{leaf}-zero", 0.1)):
            ones[f"{arm}-{reading}/{leaf}"] = noisy(lost)
        for arm in (f"{leaf}-t0-a", f"{leaf}-t0-b", "idle-a", "idle-b"):
            ones[f"{arm}-{reading}/{leaf}"] = noisy(0.02)
    found = assess(ones, ("a", "b", "c"))
    if found["outcome"] != "read":
        return [found["outcome"]]
    return [f"{k}: {found['states'][k]}" for k in found["states"] if not k.endswith("lost")]


def plan() -> dict[str, Any]:
    seed = qrng_seeds.resolve(PLAN_SEED)[0]
    settings = [(*row, False) for row in itertools.product((0.92, 0.81, 0.99), (0.0, 0.015, 0.03))]
    settings += [(0.92, 0.0, True), (0.92, 0.015, True)]
    items = [(*row, (seed, n, trial)) for n, row in enumerate(settings) for trial in range(TRIALS)]
    outcomes = parallel.ordered_map(planned, items)
    rates = {}
    for n, (third, spread, phased) in enumerate(settings):
        found = collections.Counter(itertools.chain.from_iterable(outcomes[n * TRIALS : (n + 1) * TRIALS]))
        rates[f"level 2 reads 1 in {third}; scatter {spread}{'; leaks keep their phase' if phased else ''}"] = {
            k: round(c / TRIALS, 3) for k, c in sorted(found.items())
        }
    return {
        "schema": "iqm-gate-loss-plan-v2",
        "seed_source": qrng_seeds.seed_record("scripts/iqm_gate_loss_case.py", "PLAN_SEED", CASE, PLAN_SEED),
        "trials": TRIALS,
        "kept": KEPT,
        "planted_fall_leak_return": {k: list(row) for k, row in PLANTED.items()},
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
        "schema": "iqm-gate-loss-seen-v2",
        "runs": list(CHECKS),
        "circuits": len(rows),
        "QB8": {
            "leaves alike": fitted({"QB8 in 1": gates(every, (1,), both), **zero, **ends}, center),
            "by leaf": fitted({f"QB8 in 1, {patch[n]}": gates((n,), (1,), both) for n in every} | zero | ends, center),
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
    wanted = {"prx_12": [[patch[CENTER]]], "cz": [[patch[CENTER], patch[n]] for n in model.LEAVES]}
    for gate, loci in wanted.items():
        row = architecture["gates"][gate]
        offered = row["implementations"][row["default_implementation"]]["loci"]
        for locus in loci:
            if locus not in offered:
                raise ValueError(f"the calibration set offers no {gate} on {locus}")
    faults = readout_faults(calibration_dir, patch[CENTER])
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
            "leak_with_the_first_leaf_in_1": "present",
            "the_first_leaf_costs_more_than_the_second": "present",
            "the_first_leaf_in_1_loses_more_beside_qb8_in_1": "present",
        },
        "seed_source": qrng_seeds.seed_record("scripts/iqm_gate_loss_case.py", "SEED", CASE, SEED),
        "decision": {
            "least_share_a_gate": LEAST,
            "sigmas": SIGMAS,
            "least_contrast_of_the_readout_in_the_job": CONTRAST,
            "least_share_moved_by_prx_12": MOVED,
            "least_distance_of_level_2": APART,
            "least_contrast_of_the_readout_in_the_set": READ_CONTRAST,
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
    ones: dict[str, list[float]] = {}
    kept = []
    for row, measured in sorted(
        zip(run.row["circuits"], run.completed_measurements(), strict=True), key=lambda pair: str(pair[0]["file"])
    ):
        read = np.asarray(measured["m"])
        if read.ndim != 2 or read.shape[1] != len(patch) or not np.isin(read, (0, 1)).all():
            raise iqm_records.RecordError(f"{row['file']}: not four bits per shot")
        name = Path(row["file"]).stem[: -len("-c0")]
        ones.setdefault(name, []).append(float(read[:, CENTER].mean()))
        for n in model.LEAVES:
            leaf = patch[n]
            if name.startswith((f"{leaf}-t0-", f"{leaf}-t1-", f"{leaf}-zero-", "idle-")):
                planned_bit = name.startswith((f"{leaf}-t1-", f"{leaf}-zero-"))
                ones.setdefault(f"{name}/{leaf}", []).append(float((read[:, n] != planned_bit).mean()))
        kept.append(len(read))
    if {len(v) for v in ones.values()} != {COPIES}:
        raise iqm_records.RecordError(f"{directory.name}: a circuit lacks a copy")
    return {
        "schema": "iqm-gate-loss-analysis-v2",
        "run": directory.name,
        "billed_seconds": run.billed_seconds,
        "least_shots_kept": min(kept),
        **assess(ones, tuple(patch[n] for n in model.LEAVES)),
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
