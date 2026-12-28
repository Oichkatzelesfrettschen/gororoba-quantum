"""Case and analysis: what makes the center of an IQM Garnet star lose its excitation beside CZ gates.

The retained circuits of 2026-12-25 cost QB8 about 0.05 of its level 1 at a gate and a fixed share beside it; four bare
gates of 2026-12-27 cost 0.02 a gate. The trains of the first day had pulses between the gates and used three couplers,
the bare gates had neither, and nobody has measured fewer than four gates. This job crosses them:

  number of gates on the center   0, 1, 2, 4, 8, 16
  pulses                          none (bare) or two half turns on all four qubits before each gate (pulsed); beside
                                  them a pulsed train with waits for gates (idle) and waits alone (rest)
  couplers                        one, or three in turn
  star                            QB8 and, on qubits that touch none of its own, a second one, in the same circuits

All qubits stand in 1 at every gate. The center ends in 0 or in 1. Two half turns of phases p and q give level 1 the
phase q - p against level 0; its sign follows a complementary pair, one sequence for each end, so that the mean of both
ends holds the rate of a small loss that keeps its phase. Every circuit runs twice, the second time in reversed order.

Usage: "$PYTHON" scripts/iqm_loss_setting_case.py build DIR (--calibration DIR | --live) | check DIR |
       analyze RUN [--case-dir DIR]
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
from qiskit import QuantumCircuit
from qiskit.circuit.library import RGate

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "gororoba_quantum")]
import iqm_a5_pulse_model as model  # noqa: E402
import iqm_complex_kernel_case as base  # noqa: E402
import iqm_complex_kernel_star as star  # noqa: E402
import iqm_sim  # noqa: E402
from iqm_jobs import CASE_SCHEMA, ceiling_credits, ceiling_seconds, dump  # noqa: E402
from iqm_platform import sha256  # noqa: E402

import iqm_records  # noqa: E402
import parallel  # noqa: E402
import qrng_seeds  # noqa: E402

Array = np.ndarray[Any, np.dtype[Any]]
Step = dict[str, Any]
Shares = dict[tuple[str, int, int, int], tuple[float, float]]
CASE = "loss-by-setting-garnet"
CASE_DIR = ROOT / "results/iqm/cases" / CASE
JOB = "settings"
CENTER = model.CENTER
SECOND_CENTER = "QB16"  # the center of the second star of 2026-12-24
SHOTS, COPIES, KEPT = 4000, 2, 0.45  # KEPT: share of the shots that the zeros herald keeps on eight qubits
PULSE_SECONDS, CZ_SECONDS = 32e-9, 40e-9  # two half turns, and a gate
ENDS = (0, 1)
# setting -> numbers of gates; bare and pulsed play CZ gates, idle and rest play waits of their length
GRID = {
    ("bare", 1): (1, 2, 4, 8, 16),
    ("pulsed", 1): (1, 2, 4, 8, 16),
    ("bare", 3): (8, 16),
    ("pulsed", 3): (8, 16),
    ("idle", 1): (4, 16),
    ("rest", 1): (4, 16),
}
DEEP, BOTH = (8, 16), (4, 16)
# setting and number of gates -> circuits a block, for the cells that carry the step at the first gate
REPEATS = {("zero", 0): 3, ("pulsed", 1): 3, ("pulsed", 2): 2}
ALONE = (("pulsed", 3, 16),)  # played on one star with the other at rest
# contrast -> least size, in loss, that a verdict speaks of
LEAST = {"first gate": 0.03, "gates": 0.05, "pulses": 0.05, "pulses beside a gate": 0.05, "couplers": 0.05}
LOST_READS_ONE = 0.75  # reading of a shot lost at once, from docs/evidence/iqm-garnet-center-dropout
SIGMAS = 3.0
SEQUENCE_ERRORS = 3.5  # least gap between the sign sequences, the greatest of three
OFFSET = 0.02  # standard deviation of a circuit about its cell, which copies share: 0.012 on 2026-12-27, 0.022 before
SPAN = 0.6  # least difference of the readings of the center in 1 and in 0 within the job
LEAF_CONTRAST, CENTER_CONTRAST = 0.85, 0.8  # for the leaves and the second center in the set
MOST_CREDITS, OVERRUN = 7.0, 1.5
DRAW = "qrng:docs/evidence/anu_qrng/draw-2026-12-25T163723Z.json"
SEED, PLAN_SEED = f"{DRAW}#908", f"{DRAW}#909"
TRIALS = 400
QUESTION = (
    "Does the center of a Garnet star lose more beside CZ gates than its published errors give, at the first gate, at "
    "every gate, through pulses beside a gate or through several couplers, and does a second star do the same?"
)
LADDER = ("bare", "pulsed")


def signs(length: int) -> dict[int, Array]:
    """A complementary pair of sign sequences, one for each end."""
    a, b = np.array([1]), np.array([1])
    while len(a) < length:
        a, b = np.concatenate([a, b]), np.concatenate([a, -b])
    return dict(zip(ENDS, (a, b), strict=True))


def train(
    patch: tuple[str, ...], pulses: str, couplers: int, gates: int, end: int, phases: dict[str, Any]
) -> list[Step]:
    """All four qubits to 1, the gates, the leaves back to 0 and the center to its end."""
    center, leaves = patch[CENTER], [patch[n] for n in model.LEAVES]
    out, before = [star.prx(q, 1.0, 0.0) for q in patch], 1
    for k in range(gates):
        sign = int(signs(gates)[end][k])
        if pulses in ("pulsed", "idle"):
            for q in patch:
                out += [star.prx(q, 1.0, phases[q][k]), star.prx(q, 1.0, phases[q][k] + math.pi * (sign != before))]
            before = sign
        elif pulses == "rest":
            out.append({"name": "delay", "locus": list(patch), "args": {"duration": PULSE_SECONDS}})
        if pulses in ("idle", "rest"):
            out.append({"name": "delay", "locus": list(patch), "args": {"duration": CZ_SECONDS}})
        else:
            out.append({"name": "cz", "locus": [center, leaves[k % couplers]], "args": {}})
    return [*out, *(star.prx(q, 1.0, 0.0) for q in patch if q != center or not end)]


def cells() -> list[tuple[str, int, int]]:
    return [("zero", 1, 0), *((p, c, n) for (p, c), numbers in GRID.items() for n in numbers)]


def circuits(stars: tuple[tuple[str, ...], ...], seed: int) -> list[Step]:
    """Names PULSES-COUPLERS-GATES-eEND-WHERE-cCOPY with WHERE both (again, third) or first or second."""
    draws = np.random.default_rng(seed)
    qubits = tuple(q for patch in stars for q in patch)
    phases = {q: [float(p) for p in draws.uniform(0, 2 * math.pi, 16)] for q in qubits}
    rows = {}
    for (pulses, couplers, gates), end in itertools.product(cells(), ENDS):
        steps = [s for patch in stars for s in train(patch, pulses, couplers, gates, end, phases)]
        for where in ("both", "again", "third")[: REPEATS.get((pulses, gates), 1)]:
            rows[f"{pulses}-{couplers}-{gates}-e{end}-{where}"] = steps
    for (pulses, couplers, gates), (where, patch) in itertools.product(
        ALONE, zip(("first", "second"), stars, strict=True)
    ):
        rows[f"{pulses}-{couplers}-{gates}-e0-{where}"] = train(patch, pulses, couplers, gates, 0, phases)
    names = list(rows)
    order = [names[n] for n in draws.permutation(len(names))]
    if len(order) * COPIES > base.MAX_CIRCUITS:
        raise ValueError(f"{len(order) * COPIES} circuits, more than {base.MAX_CIRCUITS}")
    # Reversed, so a linear drift leaves the mean of every circuit alike.
    return [
        {"name": f"{name}-c{n}", "instructions": [*rows[name], star.measure(qubits)]}
        for n, block in enumerate((order, order[::-1]))
        for name in block
    ]


def verdict(value: float, error: float, least: float) -> str:
    if value > least and value > SIGMAS * error:
        return "present"
    return "absent" if value + SIGMAS * error < 2 * least else "undecided"


def contrasts() -> dict[str, dict[tuple[str, int, int], float]]:
    """Weights of the cells in each contrast. rest lasts as long as a cycle with pulses, so a part of it is the T1 of
    the gates alone. gates, pulses and pulses beside a gate add up to the cost of a train with both."""
    gate = CZ_SECONDS / (PULSE_SECONDS + CZ_SECONDS)
    # The line through the loss at 1, 2, 4 and 8 gates, read at 0. Trains with pulses alone: in a bare train a loss
    # that keeps its phase adds up or cancels and can bend the line.
    x = np.array([1.0, 2.0, 4.0, 8.0])
    w = np.array([REPEATS.get(("pulsed", int(n)), 1) for n in x], dtype=float)
    middle = float(w @ x / w.sum())
    line = w / w.sum() - w * (x - middle) * middle / float(w @ np.square(x - middle))
    rows = {
        "first gate": {("pulsed", 1, int(n)): float(v) for n, v in zip(x, line, strict=True)},
        "gates": {("bare", 1, n): 0.5 for n in BOTH} | {("rest", 1, n): -0.5 * gate for n in BOTH},
        "pulses": {("idle", 1, n): 0.5 for n in BOTH} | {("rest", 1, n): -0.5 for n in BOTH},
        "pulses beside a gate": {
            (p, 1, n): 0.5 * v
            for p, v in (("pulsed", 1.0), ("bare", -1.0), ("idle", -1.0), ("rest", gate))
            for n in BOTH
        },
        "couplers": {(p, c, n): 0.25 * v for p in LADDER for c, v in ((3, 1.0), (1, -1.0)) for n in DEEP},
    }
    return {name: rows[name] for name in LEAST}


def losses(shares: Shares) -> tuple[float, dict[tuple[str, int, int], tuple[float, float]], float]:
    """The span of the reading, the loss of each cell with its variance, and the variance of the reading without gates.

    The excess of a cell is its wrong share, the mean of both ends, less that without gates, over the span. Its loss is
    -log(1 - excess), in which independent losses add."""
    mean = {
        cell: (
            float(np.mean([shares[(*cell, end)][0] for end in ENDS])),
            sum(shares[(*cell, end)][1] for end in ENDS) / 4,
        )
        for cell in cells()
    }
    none, noise = mean[("zero", 1, 0)]
    span = 1 - 2 * none
    out = {}
    for cell, (wrong, error) in mean.items():
        left = max(1 - (wrong - none) / span, 0.05) if span > 0 else 1.0
        out[cell] = (-math.log(left), error / (span * left) ** 2 if span > 0 else 1.0)
    return span, out, noise


def sequences(shares: Shares) -> dict[str, Any]:
    """Whether the two sign sequences of the trains with pulses lose alike.

    A loss without phase does. One that keeps its phase adds up in one sequence and cancels in the other, unless its
    phase happens to treat both alike."""
    # At one gate both sequences are the same, so what a lost shot reads at each end drops out.
    zero = {end: shares[("pulsed", 1, 1, end)] for end in ENDS}
    rows = {}
    for n in (4, 8, 16):
        parts = [shares[("pulsed", 1, n, end)] for end in ENDS]
        gap = (parts[0][0] - zero[0][0]) - (parts[1][0] - zero[1][0])
        rows[n] = round(gap / math.sqrt(sum(v for _, v in parts) + zero[0][1] + zero[1][1]), 2)
    return {"gap_in_errors": rows, "differ": max(abs(v) for v in rows.values()) > SEQUENCE_ERRORS}


def assess(shares: Shares, published: dict[str, float]) -> dict[str, Any]:
    """Verdicts on one star from the wrong share of its center by cell and end, each with its variance: each contrast
    less the one that the published errors give."""
    span, loss, noise = losses(shares)
    if span < SPAN:
        return {"void": f"the reading of the center spans {span:.2f}, below {SPAN}"}
    out = {}
    for name, weights in contrasts().items():
        value = sum(w * loss[cell][0] for cell, w in weights.items())
        # The reading without gates enters the excess and the span: d loss / d none = (exp(loss) - 2) / span.
        common = sum(w * (math.exp(loss[cell][0]) - 2) for cell, w in weights.items()) / span
        error = math.sqrt(sum(w * w * loss[cell][1] for cell, w in weights.items()) + common**2 * noise)
        beyond = value - published[name]
        out[name] = [round(value, 4), round(beyond, 4), round(error, 4), verdict(beyond, error, LEAST[name])]
    return {"span": round(span, 3), "contrasts": out, "sequences": sequences(shares)}


def bound(circuit: Step, patch: tuple[str, ...]) -> QuantumCircuit:
    """The steps of one star on local qubits, with its waits."""
    out = QuantumCircuit(4, 4)
    for step in circuit["instructions"]:
        qubits = [patch.index(q) for q in step["locus"] if q in patch]
        if step["name"] == "measure" or not qubits:
            continue
        if step["name"] == "prx":
            out.append(RGate(step["args"]["angle"], step["args"]["phase"]), qubits)
        elif step["name"] == "cz":
            out.cz(*qubits)
        else:
            out.delay(step["args"]["duration"], qubits, unit="s")
    out.measure(range(4), range(4))
    return out


def published_share(item: tuple[Step, tuple[str, ...], str]) -> float:
    """Wrong share of the center under the published errors: PRX, CZ, T1, T2 and readout of the calibration set."""
    circuit, patch, directory = item
    law = base.exact_law(bound(circuit, patch), iqm_sim.Calibration.from_directory(Path(directory)), patch)
    one = float(law.reshape((2,) * 4)[:, 1].sum())  # bit c of the index is axis 3 - c
    return 1 - one if "-e1-" in circuit["name"] else one


def published(rows: list[Step], stars: tuple[tuple[str, ...], ...], directory: Path) -> list[dict[str, Any]]:
    """By star, the wrong shares and contrasts of the published errors."""
    chosen = [c for c in rows if c["name"].endswith("-both-c0")]
    items = [(c, patch, str(directory)) for patch in stars for c in chosen]
    values = iter(parallel.ordered_map(published_share, items, min_items=1))
    out = []
    for _ in stars:
        shares: Shares = {}
        for circuit in chosen:
            pulses, couplers, gates, end, *_ = circuit["name"].split("-")
            shares[(pulses, int(couplers), int(gates), int(end[1]))] = (next(values), 0.0)
        _, loss, _ = losses(shares)
        out.append(
            {
                "wrong_share": {"-".join(map(str, key)): round(v, 4) for key, (v, _) in shares.items()},
                "contrasts": {
                    name: round(sum(w * loss[cell][0] for cell, w in weights.items()), 4)
                    for name, weights in contrasts().items()
                },
            }
        )
    return out


def wrong_by(cause: dict[str, float], pulses: str, couplers: int, gates: int, end: int) -> float:
    """Wrong share that a cause adds: a share lost at the first gate, and a loss of level 1 at every gate."""
    if pulses in ("zero", "rest"):
        return 0.0
    played = pulses in LADDER
    rate = cause.get("gate", 0.0) * played + cause.get("pulse", 0.0) * (pulses != "bare")
    rate += cause.get("pulse beside a gate", 0.0) * (pulses == "pulsed")
    rate += cause.get("coupler", 0.0) * (couplers == 3)
    stays = (1 - rate) ** gates
    if angle := cause.get("angle", 0.0) * played:
        # A turn out of level 1 by one angle a gate, with a phase of 0.9 rad between equal gates.
        row = np.ones(gates) if pulses == "bare" else signs(gates)[end][:gates]
        turned = float(abs(row @ np.exp(0.9j * np.arange(gates)))) * angle
        stays *= math.cos(min(turned, math.pi / 2)) ** 2
    first = cause.get("first", 0.0) * played
    return float(first * (0.25 if end else LOST_READS_ONE) + (1 - first) * (1 - stays))


CAUSES: dict[str, dict[str, float]] = {
    "the published errors": {},
    "each gate": {"gate": 0.02},
    "first gate": {"gate": 0.015, "first": 0.14},
    "pulses beside a gate": {"gate": 0.015, "pulse beside a gate": 0.03},
    "couplers": {"gate": 0.015, "coupler": 0.03},
    "pulses": {"gate": 0.015, "pulse": 0.03},
    "a loss that keeps its phase": {"angle": 0.2},
}
TRUE = {
    "the published errors": set[str](),
    "each gate": {"gates"},
    "first gate": {"first gate", "gates"},
    "pulses beside a gate": {"pulses beside a gate", "gates"},
    "couplers": {"couplers", "gates"},
    "pulses": {"pulses", "gates"},
    "a loss that keeps its phase": {"pulses beside a gate", "gates", "sequences differ"},
}


def planned(item: tuple[str, float, dict[str, Any], tuple[int, ...]]) -> dict[str, str]:
    """Verdicts of one simulated job on one star: a cause on top of the published errors."""
    cause, offset, known, seed = item
    draws, kept = np.random.default_rng(seed), int(SHOTS * KEPT)
    shares: Shares = {}
    for cell, end in itertools.product(cells(), ENDS):
        low = known["wrong_share"]["-".join(map(str, (*cell, end)))]
        law = low + (known["span"] - 2 * (low - known["none"][end])) * wrong_by(CAUSES[cause], *cell, end)
        repeats = REPEATS.get((cell[0], cell[2]), 1)
        seen = [
            draws.binomial(kept, float(np.clip(law + shift, 0, 1))) / kept
            for shift in draws.normal(0, offset, repeats)
            for _ in range(COPIES)
        ]
        shares[(*cell, end)] = (float(np.mean(seen)), (OFFSET**2 + 0.25 / kept / COPIES) / repeats)
    made = assess(shares, known["contrasts"])
    if "contrasts" not in made:
        return dict.fromkeys(LEAST, "void")
    return {k: row[3] for k, row in made["contrasts"].items()} | {
        "sequences differ": "present" if made["sequences"]["differ"] else "absent"
    }


def plan(known: dict[str, Any]) -> dict[str, Any]:
    """Share of the simulated jobs with the verdict present, by planted cause and offset, on the first star."""
    entropy = qrng_seeds.resolve(PLAN_SEED)[0]
    zero = [known["wrong_share"][f"zero-1-0-{end}"] for end in ENDS]
    known = known | {"none": zero, "span": 1 - sum(zero)}
    items = [
        (c, o, known, (entropy, k, int(1000 * o), t))
        for k, c in enumerate(CAUSES)
        for o in (0.015, 0.02, 0.03)
        for t in range(TRIALS)
    ]
    counts: dict[str, collections.Counter[str]] = collections.defaultdict(collections.Counter)
    for (cause, offset, _, _), made in zip(items, parallel.ordered_map(planned, items), strict=True):
        key = f"{cause}; offset {offset}"
        counts[key].update(name for name, state in made.items() if state == "present")
        counts[key]["all as planted"] += {n for n, s in made.items() if s == "present"} == TRUE[cause]
    return {
        "trials": TRIALS,
        "present": {
            k: {n: c[n] / TRIALS for n in (*LEAST, "sequences differ", "all as planted")} for k, c in counts.items()
        },
        "planted": {k: sorted(v) for k, v in TRUE.items()},
    }


def as_priced(circuit: Step) -> Step:
    """The gates of the first star in the terms of the sizing model, a wait as the gates of its length. The second star
    plays the same at the same time."""
    patch = star.source_patch()
    gate = {"name": "cz", "locus": [patch[CENTER], patch[0]], "args": {}}
    steps: list[Step] = []
    for step in circuit["instructions"]:
        if step["name"] == "measure":
            steps.append(star.measure(patch))
        elif set(step["locus"]) <= set(patch):
            long = step["name"] == "delay" and step["args"]["duration"] > CZ_SECONDS
            steps += [gate] * (2 if long else 1) if step["name"] == "delay" else [step]
    return {**circuit, "instructions": steps}


def second_star(calibration: iqm_sim.Calibration, directory: Path) -> tuple[str, ...]:
    """The star of SECOND_CENTER with the best CZ product whose leaves read well and touch no qubit of the first."""
    first = star.source_patch()
    near = {q for pair in calibration.cz for q in pair if set(pair) & set(first)}
    linearity, _ = base.parallel_train_linearity()
    rows = [
        tuple(row["patch"])
        for row in sorted(base.rank_stars(calibration, linearity), key=lambda r: -r["cz_product"])
        if row["patch"][CENTER] == SECOND_CENTER
        and not set(row["patch"]) & near
        and not faults(directory, tuple(row["patch"]))
    ]
    if not rows:
        raise ValueError(f"no star of {SECOND_CENTER} reads well enough and stands apart from the first")
    return rows[0]


def faults(directory: Path, patch: tuple[str, ...]) -> list[str]:
    values = iqm_sim.Calibration.from_directory(directory).values
    out = []
    for n, q in enumerate(patch):
        e01, e10 = (
            values[iqm_sim.READOUT_FIELD.format(q=q, kind=k) + iqm_sim.HERALD_SUFFIX]
            for k in ("error_0_to_1", "error_1_to_0")
        )
        least = CENTER_CONTRAST if n == CENTER else LEAF_CONTRAST
        if 1 - e01 - e10 < least:
            out.append(f"{q}: contrast {1 - e01 - e10:.3f}, below {least}")
    return out


def build_from(calibration_dir: Path) -> tuple[dict[str, str], dict[str, Any]]:
    calibration = iqm_sim.Calibration.from_directory(calibration_dir)
    first = star.source_patch()
    if poor := faults(calibration_dir, first):
        raise ValueError("; ".join(poor))
    stars = (first, second_star(calibration, calibration_dir))
    price = float(base.sizing.load_inputs()["price_garnet"])
    rows = circuits(stars, qrng_seeds.resolve(SEED)[0])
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
    known = published(rows, stars, calibration_dir)
    prediction = {
        "calibration_set": calibration.set_id,
        "stars": [list(patch) for patch in stars],
        "expected_runtime": round(runtime, 3),
        "expected": {"QB8": {"pulses beside a gate": "present"}},
        "published": known,
        "seed_source": qrng_seeds.seed_record("scripts/iqm_loss_setting_case.py", "SEED", CASE, SEED),
        "decision": {
            "least_loss": LEAST,
            "sigmas": SIGMAS,
            "offset_fixed_by_circuit": OFFSET,
            "least_span": SPAN,
        },
        "plan": plan(known[0]),
        "cost": {"adopted": {"max_credits": credits}},
    }
    files["prediction.json"] = dump(prediction)
    files["cases.json"] = dump(
        {
            "schema": CASE_SCHEMA,
            "case": CASE,
            "prediction_sha256": sha256(files["prediction.json"].encode()),
            "question": QUESTION,
            "qcs": ["garnet:mock", "garnet"],
            "jobs": [
                {
                    "job": JOB,
                    "circuits": listed,
                    "shots": SHOTS,
                    "options": {**base.OPTIONS, "calibration_set_id": {"garnet": calibration.set_id}},
                    "expected_seconds": expected,
                    "max_credits": {"garnet:mock": 0.0, "garnet": credits},
                }
            ],
        }
    )
    return files, prediction


def covariance(wrong: Array) -> Array:
    """Covariance of the errors of the qubits of one circuit."""
    return np.asarray(np.cov(wrong.T))


def joint(tables: list[Array]) -> dict[str, float]:
    """Mean covariance of two errors within the first star, within the second and between them.

    The mean has a sign: pairs that go wrong together and pairs that avoid each other cancel in it."""
    parts = {"first": [], "second": [], "between": []}  # type: dict[str, list[float]]
    for c in tables:
        for a, b in itertools.combinations(range(8), 2):
            parts["first" if b < 4 else "second" if a >= 4 else "between"].append(float(c[a, b]))
    return {k: round(float(np.mean(v)), 5) for k, v in parts.items()}


def read_shots(names: list[str], shots: list[Any], stars: list[list[str]], known: list[Any]) -> dict[str, Any]:
    """Wrong shares and verdicts by star."""
    shares: dict[int, dict[tuple[str, int, int, int], list[tuple[float, int]]]] = {
        0: collections.defaultdict(list),
        1: collections.defaultdict(list),
    }
    alone: dict[str, list[float]] = collections.defaultdict(list)
    circuit_shares: list[dict[str, list[float]]] = [collections.defaultdict(list), collections.defaultdict(list)]
    wrong_of: dict[str, list[Array]] = collections.defaultdict(list)
    for name, measured in zip(names, shots, strict=True):
        pulses, couplers, gates, end, where, _ = name.split("-")
        bits = np.zeros(8, dtype=int)
        bits[[CENTER, 4 + CENTER]] = int(end[1])
        wrong = (np.asarray(measured["m"]) != bits).astype(int)
        for n, patch in enumerate(stars):
            share = float(wrong[:, 4 * n + CENTER].mean())
            if where in ("both", "again", "third"):
                shares[n][(pulses, int(couplers), int(gates), int(end[1]))].append((share, len(wrong)))
                circuit_shares[n][name[: -len("-c0")]].append(share)
            elif where == ("first", "second")[n]:
                alone[f"{patch[CENTER]}, {pulses}-{couplers}-{gates}"].append(round(share, 4))
        if where in ("both", "again", "third"):
            wrong_of[f"{pulses}-{couplers}-{gates}"].append(wrong)
    out: dict[str, Any] = {"stars": {}, "alone, end 0": dict(sorted(alone.items()))}
    for n, patch in enumerate(stars):
        table = {
            key: (
                float(np.mean([v for v, _ in row])),
                (OFFSET**2 + 0.25 / min(m for _, m in row) / COPIES) / (len(row) / COPIES),
            )
            for key, row in shares[n].items()
        }
        # The entries of a cell play one circuit, so its offset is common to them and only the shots average down. The
        # rule fixed before the run divided both by the number of entries.
        common = {key: (v, OFFSET**2 + 0.25 / sum(m for _, m in shares[n][key])) for key, (v, _) in table.items()}
        pairs = [a - b for a, b in circuit_shares[n].values()]
        repeats = collections.defaultdict(list)
        for name, row in circuit_shares[n].items():
            repeats[name.rsplit("-", 1)[0]].append(float(np.mean(row)))
        scatter = [float(np.var(row, ddof=1)) for row in repeats.values() if len(row) > 1]
        out["stars"][patch[CENTER]] = {
            **assess(table, known[n]["contrasts"]),
            "one offset a circuit": assess(common, known[n]["contrasts"]),
            "wrong_share": {"-".join(map(str, key)): round(v, 4) for key, (v, _) in sorted(table.items())},
            "rms_between_copies": round(float(np.sqrt(np.mean(np.square(pairs)) / 2)), 4),
            "rms_between_circuits_of_a_cell": round(float(np.sqrt(np.mean(scatter))), 4),
        }
    cells_of = [cell for cell, rows in wrong_of.items() for _ in rows]
    tables: dict[str, list[Array]] = collections.defaultdict(list)
    flat = [w for rows in wrong_of.values() for w in rows]
    for cell, table_of in zip(cells_of, parallel.ordered_map(covariance, flat), strict=True):
        tables[cell].append(table_of)
    out["joint_errors"] = {k: joint(v) for k, v in sorted(tables.items())}
    return out


def analyze(run_dir: Path) -> dict[str, Any]:
    run = iqm_records.read_run(run_dir)  # checks the digest of the prediction that the submitted case binds
    prediction = json.loads((run_dir / "prediction.json").read_text(encoding="utf-8"))
    names = [Path(row["file"]).stem for row in run.row["circuits"]]
    return {
        "schema": "iqm-loss-by-setting-v1",
        "run": run_dir.name,
        **read_shots(names, run.completed_measurements(), prediction["stars"], prediction["published"]),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)
    build = sub.add_parser("build")
    build.add_argument("directory", type=Path)
    group = build.add_mutually_exclusive_group(required=True)
    group.add_argument("--calibration", type=Path)
    group.add_argument("--live", action="store_true")
    sub.add_parser("check").add_argument("directory", type=Path)
    reader = sub.add_parser("analyze")
    reader.add_argument("run_dir", type=Path)
    reader.add_argument("--out", type=Path)
    args = parser.parse_args()
    if args.command == "build":
        base.write(args.directory, args.calibration, args.live, build_from)
        return 0
    if args.command == "check":
        base.check(args.directory, build_from)
        return 0
    text = json.dumps(analyze(args.run_dir), indent=1) + "\n"
    if getattr(args, "out", None):
        args.out.write_text(text, encoding="utf-8")
    else:
        sys.stdout.write(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
