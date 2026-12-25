"""IQM Garnet case: the couplers of the first star and the A_5 kernel circuits in the same two jobs.

On 2026-12-25 the Pauli frames of the kernel circuits kept 0.38 (s124) and 0.61 (s808) of their contrast where the
published calibration predicts 0.65 and 0.87. A loss in the couplers and a loss that does not grow with the number of CZ
gates both fit those two numbers. Each job therefore holds, in one shuffled order:

kernel   two copies of the eight compiled circuits and the first five frames that job first-a of the earlier case sent;
         both jobs send the same frames, so a frame effect has to repeat in another order
links    per coupler a train of 2 or 16 CZ gates in random Pauli frames, from inputs on the equator and in the Z basis;
         two CZ gates on each other coupler before and after the train hold the other leaves in wait during it
star     the three couplers in turn, 2 or 6 gates each, as a check that no fit sees
readout  four bit patterns

analyze reads per coupler a loss that acts on every Pauli operator and three kinds of dephasing, per leaf the decay
while it waits, and the readout errors. The noise model with those numbers and no other change predicts the contrast of
the kernel frames. No kernel circuit enters a fit.

Usage: "$PYTHON" scripts/iqm_link_check.py build DIR (--calibration SRC | --live)
       "$PYTHON" scripts/iqm_link_check.py check DIR
       "$PYTHON" scripts/iqm_link_check.py simulate [--out FILE]
       "$PYTHON" scripts/iqm_link_check.py (analyze | spread) RUN_DIR RUN_DIR [--case-dir DIR] [--out FILE [--replay]]
"""

from __future__ import annotations

import argparse
import copy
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
import iqm_kernel_contrast as contrast  # noqa: E402
import iqm_kernel_frames as earlier  # noqa: E402
import iqm_sim  # noqa: E402
import pauli_frame_plan as plan  # noqa: E402
import pauli_frames as frames  # noqa: E402
from iqm_jobs import CASE_SCHEMA, ceiling_credits, ceiling_seconds, dump  # noqa: E402
from iqm_platform import sha256  # noqa: E402

import a5_complex_kernel_decision as decision  # noqa: E402
import iqm_records  # noqa: E402
import parallel  # noqa: E402
import qrng_seeds  # noqa: E402

CASE = "a5-kernel-link-check-garnet"
CASE_DIR = ROOT / "results/iqm/cases" / CASE
SEED_FILE = "docs/evidence/anu_qrng/draw-2026-12-25T163723Z.json"
JOBS = {"check-a": 0, "check-b": 1}  # job -> index of its seed in SEED_FILE
PERMUTATION_SEED = 5707  # index 41 of SEED_FILE; the readers of the review drew from 6 to 40
SIMULATION_SEED = 39632  # index 2 of SEED_FILE
KEYS = contrast.KEYS
COPIES, FRAMES = 2, 5
DEPTHS, INPUTS = (2, 16), ("eq", "zz")
STAR_ROUNDS = (2, 6)
PATTERNS = ("0000", "1111", "0101", "1010")
SHOTS = 4800
MAX_CREDITS = 6.5
OVERRUN = 1.5
RECOVERED, EXPLAINED = 0.15, 0.15  # log contrast; the runs of November lie 0.00 to 0.08 from the published figures
KERNEL_GATES = 29  # CZ gates of an s124 circuit, which scale the loss per gate that the star circuits show in excess
UNSTABLE = 0.2  # difference of the log loss between the jobs
VISIBLE = 5.0  # standard errors below which a correlator or a contrast is not read
REDRAWN = 16
REPEAT_LEVEL, PERMUTATIONS = 0.005, 20000
ROUNDS = 2  # of the fit of the link circuits
ANOMALY_SET = "7e0a2ceb-14e5-4a6f-aa82-072e9751a054"  # the calibration set of the runs that lost contrast
QUESTION = (
    "Do the losses of the three couplers and of the readout, measured in the same job, account for the contrast that "
    "the A_5 kernel circuits lose on the first Garnet star, and do the differences between Pauli frames repeat?"
)
Circuit = dict[str, Any]
Table = dict[str, np.ndarray[Any, Any]]


def seed_refs() -> list[str]:
    return [f"qrng:{SEED_FILE}#{index}" for index in JOBS.values()]


def kernel_circuits() -> list[Circuit]:
    """The compiled circuits in copies, and frames f00 to f04 of job first-a byte for byte."""
    listed = json.loads((earlier.CASE_DIR / "cases.json").read_text(encoding="utf-8"))["jobs"][0]
    digests = {row["file"]: row["sha256"] for row in listed["circuits"]}
    out = []
    for key in KEYS:
        for old, new in [("c0", f"c{n}") for n in range(COPIES)] + [(f"f{n:02d}", f"f{n:02d}") for n in range(FRAMES)]:
            file = f"circuits/first-a/{'-'.join((*key, old))}.json"
            data = (earlier.CASE_DIR / file).read_bytes()
            if sha256(data) != digests[file]:
                raise ValueError(f"{file} differs from the digest of the earlier case")
            out.append({**json.loads(data), "name": "-".join((*key, new))})
    return out


def probe(
    patch: tuple[str, ...], order: list[int], kind: str, flips: Any, inverted: int, draws: np.random.Generator
) -> Circuit:
    """All four qubits in a product state, CZ gates between the center and the leaves in the given order, an even number
    on each, and the inverse preparation, after which qubit n reads flips[n] without noise. inverted turns every input
    of the Z basis into its complement."""
    steps: frames.Instructions = []
    ends = []
    for qubit, flip in zip(patch, flips, strict=True):
        if kind == "eq":
            phase = math.pi / 2 * int(draws.integers(4))
            steps.append(star.prx(qubit, 0.5, phase))
            ends.append(star.prx(qubit, 0.5, phase + math.pi * (1 - int(flip))))
            continue
        excited = int(draws.integers(2)) ^ inverted
        steps += [star.prx(qubit, 1.0, 0.0)] * excited
        ends += [star.prx(qubit, 1.0, 0.0)] * (excited ^ int(flip))
    steps += [{"name": "cz", "locus": [patch[model.CENTER], patch[leaf]], "args": {}} for leaf in order]
    return {"instructions": earlier.rounded(frames.frame([*steps, *ends, star.measure(patch)], patch, draws))}


def train(leaf: int, depth: int) -> list[int]:
    guard = [other for other in model.LEAVES if other != leaf for _ in range(2)]
    return [*guard, *[leaf] * depth, *guard]


def probe_circuits(patch: tuple[str, ...], draws: np.random.Generator) -> list[Circuit]:
    """Every cell holds two random frames whose noiseless outcomes are complements of each other, so an offset of the
    readout cancels in a correlator of one qubit."""
    cells = [(f"link{leaf}", kind, d, train(leaf, d)) for leaf in model.LEAVES for kind in INPUTS for d in DEPTHS]
    cells += [("star", kind, n, list(model.LEAVES) * n) for kind in INPUTS for n in STAR_ROUNDS]
    out = []
    for part, kind, depth, order in cells:
        flips = draws.integers(2, size=len(patch))
        seeds = [int(v) for v in draws.integers(2**31, size=2)]
        for n, bits in enumerate((flips, 1 - flips)):
            # In the Z basis both frames take the same Paulis on complementary inputs, so a waiting qubit is as often in
            # 1 as in 0 and its relaxation multiplies the mean correlator.
            own = np.random.default_rng(seeds[0 if kind == "zz" else n])
            circuit = {"name": f"{part}-{kind}-{depth}-{n}", **probe(patch, order, kind, bits, n, own)}
            if ideal_bits(circuit, patch) != list(bits):
                raise ValueError(f"{circuit['name']}: the noiseless outcome is not the planned one")
            out.append(circuit)
    for pattern in PATTERNS:
        steps = [star.prx(q, 1.0, 0.0) for q, bit in zip(patch, pattern, strict=True) if bit == "1"]
        out += [{"name": f"read-{pattern}-{n}", "instructions": [*steps, star.measure(patch)]} for n in range(2)]
    return out


def ideal_bits(circuit: Circuit, patch: tuple[str, ...]) -> list[int]:
    """The outcome of a probe circuit without noise; it is one string."""
    law = star.noiseless_law(star.on_patch(circuit, patch))
    index = int(np.argmax(law))
    if law[index] < 1 - 1e-8:
        raise ValueError(f"{circuit['name']}: the noiseless outcome is not one string")
    return [index >> n & 1 for n in range(len(patch))]


def job_circuits(patch: tuple[str, ...], seed: int) -> list[Circuit]:
    draws = np.random.default_rng(seed)
    rows = kernel_circuits() + probe_circuits(patch, draws)
    if len(rows) > base.MAX_CIRCUITS:
        raise ValueError(f"{len(rows)} circuits, more than {base.MAX_CIRCUITS}")
    return [rows[n] for n in draws.permutation(len(rows))]


def device_of(calibration_parent: Path) -> model.Device:
    """The noise model with the published figures of the calibration/ folder under the given directory."""
    return contrast.calibrated_device(str(calibration_parent.resolve()))


def laws_of(item: tuple[model.Device, list[Circuit], model.Array]) -> dict[str, model.Array]:
    device, circuits, x = item
    out = {}
    for circuit in circuits:
        device.circuits[("job", circuit["name"], "")] = circuit["instructions"]
        out[circuit["name"]] = device.law(("job", circuit["name"], ""), x, "compiler")
    return out


def is_kernel(name: str) -> bool:
    return name.startswith(tuple(plan.EXACT))


Readout = list[tuple[float, float]]
Cells = dict[tuple[str, str], tuple[float, float]]


class Unread(Exception):
    """A signal too small for the number that the analysis needs from it."""


def corrected(law: model.Array, readout: Readout) -> model.Array:
    """Per qubit the expected Z, then its product with that of the center per leaf, without the readout errors."""
    index, share = np.arange(len(law)), law / law.sum()
    z = []
    for n, (one, zero) in enumerate(readout):
        scale, offset = 1 - one - zero, zero - one
        z.append((1 - 2.0 * (index >> n & 1) - offset) / scale)
    return np.array([float(share @ v) for v in (*z, *(z[leaf] * z[model.CENTER] for leaf in model.LEAVES))])


def signs(bits: list[int]) -> model.Array:
    z = [1 - 2 * b for b in bits]
    return np.array([*z, *(z[leaf] * z[model.CENTER] for leaf in model.LEAVES)])


def cell(shares: Table, bits: dict[str, list[int]], readout: Readout, prefix: str) -> model.Array:
    """The corrected and signed correlators of every circuit of a cell, one row a circuit."""
    return np.array(
        [corrected(law, readout) * signs(bits[name]) for name, law in shares.items() if name.startswith(prefix)]
    )


def slopes_of(shares: Table, bits: dict[str, list[int]], readout: Readout) -> Cells:
    """Log decay per CZ gate of the train, with its error from the scatter over frames. Keys: (link, operator), where
    the operator is the input with L, C or P for the leaf, the center and their product, or a waiting leaf's number."""
    out: Cells = {}
    for n, leaf in enumerate(model.LEAVES):
        places = {"L": leaf, "C": model.CENTER, "P": 4 + n} | {str(o): o for o in model.LEAVES if o != leaf}
        for kind in INPUTS:
            near, far = (cell(shares, bits, readout, f"link{leaf}-{kind}-{d}-") for d in DEPTHS)
            for mark, at in places.items():
                level = [float(rows[:, at].mean()) for rows in (near, far)]
                error = [float(rows[:, at].std(ddof=1)) / math.sqrt(len(rows)) for rows in (near, far)]
                if any(v <= max(0.02, VISIBLE * 0.008) for v in level):
                    raise Unread(f"link{leaf}-{kind}: a correlator of {min(level):.3f}")
                span = DEPTHS[1] - DEPTHS[0]
                out[(str(leaf), kind + mark)] = (
                    math.log(level[0] / level[1]) / span,
                    math.hypot(error[0] / level[0], error[1] / level[1]) / span,
                )
    return out


def readout_of(shares: Table, width: int) -> Readout:
    out = []
    for n in range(width):
        one = {"0": list[float](), "1": list[float]()}
        for name, law in shares.items():
            if name.startswith("read-"):
                one[name.split("-")[1][n]].append(float(law[np.arange(len(law)) >> n & 1 == 1].sum() / law.sum()))
        out.append((float(np.mean(one["0"])), 1 - float(np.mean(one["1"]))))
    return out


def fitted(device: model.Device, probes: list[Circuit], bits: dict[str, list[int]], measured: Cells) -> model.Device:
    """The device with the coupler losses and the leaves' T1 and T2 at which its link circuits repeat the measured
    slopes.

    A Pauli error multiplies each correlator, so the measured slope less the modeled one is the log of the factor that
    the model lacks. In the Z basis all three operators of a pair lose the depolarizing share alone. On the equator the
    leaf, the center and their product lose, besides, two of the three dephasing factors each. The step is exact for
    such errors, and the further rounds take up what relaxation in the guard gates adds to it."""
    out = copy.copy(device)
    out.cz, out.t1, out.t2 = dict(device.cz), list(device.t1), list(device.t2)
    out.dephasing = dict.fromkeys(model.LEAVES, (1.0, 1.0, 1.0))
    links = [c for c in probes if c["name"].startswith("link")]
    cycle = 2 * device.quarter + device.cz_time
    for _ in range(ROUNDS):
        now = slopes_of(laws_of((out, links, np.zeros(model.PARAMETERS))), bits, out.readout)
        excess = {key: value[0] - now[key][0] for key, value in measured.items()}
        for leaf in model.LEAVES:
            own = {mark: excess[(str(leaf), mark)] for mark in ("eqL", "eqC", "eqP", "zzL", "zzC", "zzP")}
            common = (own["zzL"] + own["zzC"] + own["zzP"]) / 3
            out.cz[leaf] = 1 - (1 - out.cz[leaf]) * math.exp(-common)
            a, b, c = (own[k] - common for k in ("eqL", "eqC", "eqP"))
            more = ((a + c - b) / 2, (b + c - a) / 2, (a + b - c) / 2)
            old = out.dephasing[leaf]
            out.dephasing[leaf] = tuple(k * math.exp(-m) for k, m in zip(old, more, strict=True))  # type: ignore[assignment]
            for kind, times in (("zz", out.t1), ("eq", out.t2)):
                rate = float(np.mean([excess[(str(o), f"{kind}{leaf}")] for o in model.LEAVES if o != leaf])) / cycle
                times[leaf] = 1 / max(1 / times[leaf] + rate, 1.0)
    return out


def linked(device: model.Device, full: model.Device, readout: Readout) -> dict[str, model.Device]:
    """Copies of the device with the measured errors in the couplers, in the waiting leaves, in both of these (what
    grows with the circuit), in the readout, and all."""
    couplers, waiting, reading = (copy.copy(device) for _ in range(3))
    couplers.cz, couplers.dephasing = full.cz, full.dephasing
    waiting.t1, waiting.t2 = full.t1, full.t2
    reading.readout = list(readout)
    every = copy.copy(full)
    every.readout = reading.readout
    return {"couplers": couplers, "waiting": waiting, "growing": full, "readout": reading, "all": every}


def selector_zero(law: model.Array) -> float:
    return float(law[: len(law) // 2].sum() / law.sum())


def kernel_contrast(shares: Table, letter: str) -> dict[str, float]:
    out = {}
    for operand in plan.EXACT:
        p = [
            np.mean([selector_zero(v) for k, v in shares.items() if k.startswith("-".join(key) + "-" + letter)])
            for key in KEYS
            if key[0] == operand
        ]
        out[operand] = float(plan.contrast(np.array(p)))
    return out


def repeat_test(tables: list[Table], expected: Table, permutations: int = PERMUTATIONS) -> dict[str, dict[str, float]]:
    """Whether the frames of a circuit differ in the same way in both jobs, beyond what the model with the measured
    errors gives them. The statistic is the sum over circuits of the product of the two jobs' deviations over the
    binomial variance. A scatter that does not repeat gets three null laws, and the largest level counts: one permutes
    the frame labels of the second job within each circuit, and two flip the signs of the deviations of either job from
    its median, which allows frames of unequal scatter."""
    draws = np.random.default_rng(PERMUTATION_SEED)
    out: dict[str, dict[str, float]] = {}
    scores, nulls = [], []
    for operand in plan.EXACT:
        rows, scale = [], []
        for key in (k for k in KEYS if k[0] == operand):
            names = ["-".join((*key, f"f{n:02d}")) for n in range(FRAMES)]
            model_p = np.array([selector_zero(expected[f"{n}@0"]) for n in names])
            rows.append(np.array([[selector_zero(t[n]) for n in names] for t in tables]) - model_p)
            shots = float(np.mean([t[names[0]].sum() for t in tables]))
            scale.append(math.sqrt(float(model_p.mean() * (1 - model_p.mean())) / shots))
        jobs = np.array(rows).transpose(1, 0, 2) / np.array(scale)[:, None]
        first, second = jobs - jobs.mean(2, keepdims=True)
        steady = jobs - np.median(jobs, 2, keepdims=True)
        shape = (permutations, *first.shape)
        null = [(first * draws.permuted(np.broadcast_to(second, shape).copy(), axis=2)).sum((1, 2))]
        for own, other in ((first, steady[1]), (second, steady[0])):
            null.append((own * other * draws.choice((-1.0, 1.0), size=shape)).sum((1, 2)))
        score = float((first * second).sum())
        scores.append(score)
        nulls.append(np.array(null))
        shared = float(np.mean([(r[0] - r[0].mean()) @ (r[1] - r[1].mean()) / (FRAMES - 1) for r in rows]))
        out[operand] = _repeat(score, nulls[-1]) | {"spread": round(math.copysign(math.sqrt(abs(shared)), shared), 4)}
    out["both"] = _repeat(sum(scores), np.sum(nulls, axis=0))
    return out


def _repeat(score: float, null: model.Array) -> dict[str, float]:
    level = (1 + int((null >= score - 1e-9).sum(1).max())) / (1 + null.shape[1])
    return {"score": round(score, 1), "level": float(f"{level:.3g}")}


def outcome(
    published: dict[str, float],
    measured: dict[str, float],
    start: dict[str, float],
    jobs: float,
    turns: tuple[float, float] = (0.0, 0.0),
) -> str:
    """The registered reading of the log losses per operand: against the published figures, against the model with every
    measured error, against the one that puts the excess of read ones into the start state, and the largest change of
    the first between the jobs; turns is the loss per gate of the star circuits beyond the model, with its error."""
    if jobs > UNSTABLE:
        return "unstable"
    if max(published.values()) < RECOVERED:
        return "recovered"
    if min(measured.values()) < -EXPLAINED:
        return "overpredicted"
    if max(measured.values()) < EXPLAINED:
        return "measured errors explain"
    if turns[0] * KERNEL_GATES >= EXPLAINED and turns[0] >= 3 * turns[1]:
        return "couplers in turn lose more"
    return "start state explains" if max(abs(v) for v in start.values()) < EXPLAINED else "not explained"


def turning(shares: Table, every: Table, bits: dict[str, list[int]], readout: Readout) -> tuple[float, float]:
    """Loss per CZ gate of the star circuits, whose couplers play in turn, beyond that of the model with every measured
    error, and its standard error from the scatter over circuits."""
    span = len(model.LEAVES) * (STAR_ROUNDS[1] - STAR_ROUNDS[0])
    excess, variance = 0.0, 0.0
    for kind in INPUTS:
        for rounds, side in zip(STAR_ROUNDS, (1, -1), strict=True):
            prefix = f"star-{kind}-{rounds}-"
            seen, known = (cell(table, bits, readout, prefix)[:, :4].mean(1) for table in (shares, every))
            if seen.mean() <= 0.04:
                raise Unread(f"{prefix[:-1]}: a correlator of {seen.mean():.3f}")
            excess += side * math.log(float(seen.mean() / known.mean()))
            variance += float((seen - known).var(ddof=1)) / len(seen) / float(seen.mean()) ** 2
    return excess / len(INPUTS) / span, math.sqrt(variance) / len(INPUTS) / span


def log_loss(predicted: dict[str, float], seen: dict[str, float]) -> dict[str, float]:
    return {o: round(math.log(predicted[o] / seen[o]), 3) for o in plan.EXACT}


def excited_start(device: model.Device, circuits: list[Circuit], readout: Readout, listed: Readout) -> Table:
    """Kernel laws when the ones read from an empty register beyond the published error sit in the start state."""
    still = np.zeros(model.PARAMETERS)
    share = [max(0.0, seen[0] - known[0]) for seen, known in zip(readout, listed, strict=True)]
    changed = copy.copy(device)
    changed.readout = [
        (min(seen[0], known[0]), max(0.0, seen[1] - extra))
        for seen, known, extra in zip(readout, listed, share, strict=True)
    ]
    if sum(share) > 0.9:
        raise Unread(f"the start state holds {sum(share):.2f} of excited qubits, beyond one at a time")
    total = {name: (1 - sum(share)) * law for name, law in laws_of((changed, circuits, still)).items()}
    for qubit, weight in enumerate(share):
        if weight > 0:
            changed.start = 1 << qubit
            for name, law in laws_of((changed, circuits, still)).items():
                total[name] = total[name] + weight * law
    return total


PARTS = ("couplers", "waiting", "growing", "readout")


def assess(
    tables: list[Table], jobs: list[list[Circuit]], device: model.Device, parts: tuple[str, ...] = PARTS
) -> dict[str, Any]:
    """tables: outcome counts per circuit name and job; jobs: the circuits of those jobs; parts: the measured errors
    whose share alone is reported beside the prediction with all of them."""
    still = np.zeros(model.PARAMETERS)
    shares = {f"{k}@{n}": v / v.sum() for n, t in enumerate(tables) for k, v in t.items()}
    circuits = [{**c, "name": f"{c['name']}@{n}"} for n, rows in enumerate(jobs) for c in rows]
    # Both jobs send the same kernel circuits, so one copy of each law serves both.
    kernel = [c for c in circuits if is_kernel(c["name"]) and c["name"].endswith("@0") and "-c1@" not in c["name"]]
    probes = [c for c in circuits if not is_kernel(c["name"]) and not c["name"].startswith("read")]
    bits = {c["name"]: ideal_bits(c, device.patch) for c in probes}
    expected = laws_of((device, kernel + probes, still))
    published = {letter: kernel_contrast(expected, letter) for letter in "cf"}
    seen = {letter: kernel_contrast(shares, letter) for letter in "cf"}
    apart = [kernel_contrast({f"{k}@{n}": v / v.sum() for k, v in t.items()}, "f") for n, t in enumerate(tables)]
    kept = float(np.mean([v.sum() for t in tables for v in t.values()]))
    result: dict[str, Any] = {
        "contrast": {"frames": _rounded(seen["f"]), "compiled": _rounded(seen["c"])}
        | {"frames_published": _rounded(published["f"]), "compiled_published": _rounded(published["c"])},
        "compiled_offset": _offsets(shares, COPIES * len(tables) * kept),
    }
    # A contrast sums four frequencies, so 1 / shots bounds its variance before the factor on the noise.
    held = [(v, FRAMES) for row in apart for v in row.values()]
    held += [(v, FRAMES * len(tables)) for v in seen["f"].values()] + [
        (v, COPIES * len(tables)) for v in seen["c"].values()
    ]
    if any(v < VISIBLE * math.sqrt(decision.PHI / (count * kept)) for v, count in held):
        return {"outcome": "unread", "reason": "a kernel contrast lies below five standard errors"} | result
    readout = readout_of(shares, len(device.patch))
    try:
        measured = slopes_of(shares, bits, readout)
        listed = slopes_of(expected, bits, device.readout)
        full = fitted(device, probes, bits, measured)
    except Unread as reason:
        names = sorted({n[: n.rindex("-")] for n in shares if n.startswith("link")})
        levels = {n: [round(float(v), 3) for v in cell(shares, bits, readout, n + "-").mean(0)] for n in names}
        return {"outcome": "unread", "reason": str(reason), "levels": levels} | result
    devices = linked(device, full, readout)
    laws = {name: laws_of((changed, kernel, still)) for name, changed in devices.items() if name in (*parts, "all")}
    losses = {"published": log_loss(published["f"], seen["f"])}
    losses |= {name: log_loss(kernel_contrast(law, "f"), seen["f"]) for name, law in laws.items()}
    every = laws_of((devices["all"], probes, still))
    try:
        turns = turning(shares, every, bits, readout)
        start = kernel_contrast(excited_start(devices["all"], kernel, readout, device.readout), "f")
    except Unread as reason:
        return {"outcome": "unread", "reason": str(reason)} | result
    losses["start"] = log_loss(start, seen["f"])
    by_job = [log_loss(published["f"], row) for row in apart]
    change = max(abs(by_job[0][o] - by_job[1][o]) for o in plan.EXACT)
    checks = {}
    for part, depths in [(f"link{leaf}", DEPTHS) for leaf in model.LEAVES] + [("star", STAR_ROUNDS)]:
        for kind in INPUTS:
            for depth in depths:
                prefix = f"{part}-{kind}-{depth}-"
                pair = [float(cell(table, bits, readout, prefix)[:, :4].mean()) for table in (shares, every)]
                checks[prefix[:-1]] = [round(v, 4) for v in pair]
    return {
        "outcome": outcome(losses["published"], losses["all"], losses["start"], change, turns),
        "turns": [round(v, 5) for v in turns],
        **result,
        "log_loss": losses | {"compiled_all": log_loss(kernel_contrast(laws["all"], "c"), seen["c"])},
        "log_loss_by_job": by_job,
        "slopes": {
            f"{device.patch[int(leaf)]} {mark}": [
                round(v, 5) for v in (*measured[(leaf, mark)], listed[(leaf, mark)][0])
            ]
            for leaf, mark in measured
        },
        "cz_loss": {device.patch[k]: [round(devices["all"].cz[k], 5), round(v, 5)] for k, v in device.cz.items()},
        "dephasing": {device.patch[k]: [round(v, 5) for v in row] for k, row in devices["all"].dephasing.items()},
        "microseconds": {
            device.patch[k]: [round(1e6 * v[k], 1) for d in (devices["all"], device) for v in (d.t1, d.t2)]
            for k in model.LEAVES
        },
        "readout": {
            q: [round(v, 4) for v in (*pair, *known)]
            for q, pair, known in zip(device.patch, readout, device.readout, strict=True)
        },
        "probe_levels": checks,
        "frames_repeat": repeat_test(tables, laws["all"]),
    }


def _rounded(table: dict[str, float]) -> dict[str, float]:
    return {k: round(v, 3) for k, v in table.items()}


def _offsets(shares: Table, kept: float) -> dict[str, dict[str, float]]:
    """Reading of the compiled circuits less the exact value, with its error at 1.54 times shot noise."""
    out = {}
    for operand, exact in plan.EXACT.items():
        heads = ["-".join(key) + "-c" for key in KEYS if key[0] == operand]
        p = np.array([np.mean([selector_zero(v) for k, v in shares.items() if k.startswith(h)]) for h in heads])
        error = 8 * math.sqrt(float(plan.ratio_variance(p, kept)))
        out[operand] = {"offset": round(float(8 + 8 * plan.ratio(p)) - exact, 3), "error": round(error, 3)}
    return out


def build_from(calibration_dir: Path) -> tuple[dict[str, str], dict[str, Any]]:
    calibration = iqm_sim.Calibration.from_directory(calibration_dir)
    linearity, _ = base.parallel_train_linearity()
    patch = star.source_patch()
    if frozenset(patch) not in {frozenset(row["patch"]) for row in base.rank_stars(calibration, linearity)}:
        raise ValueError("the first star is not among the usable stars of this calibration set")
    price = float(base.sizing.load_inputs()["price_garnet"])
    files, jobs, orders = dict[str, str](), [], {}
    for name, index in JOBS.items():
        seed = qrng_seeds.resolve(f"qrng:{SEED_FILE}#{index}")[0]
        circuits = job_circuits(patch, seed)
        sized = base.size_job(circuits, SHOTS)["adopted"]
        runtime, expected = sized["expected_runtime_seconds"], round(sized["expected_execution_seconds"], 3)
        if ceiling_credits(expected, price) > MAX_CREDITS:
            raise ValueError(f"{name}: the expected runtime prices above {MAX_CREDITS} credits")
        if OVERRUN * runtime > ceiling_seconds(MAX_CREDITS, price) - base.CANCEL_MARGIN:
            raise ValueError(f"{name}: an overrun of {OVERRUN} times {runtime:.2f} s reaches the cancel threshold")
        listed = []
        for circuit in circuits:
            file = f"circuits/{name}/{circuit['name']}.json"
            files[file] = dump(circuit)
            listed.append({"file": file, "sha256": sha256(files[file].encode())})
        orders[name] = {"seed": seed, "expected_runtime": round(runtime, 3)}
        jobs.append(
            {
                "job": name,
                "circuits": listed,
                "shots": SHOTS,
                "options": {**base.OPTIONS, "calibration_set_id": {"garnet": calibration.set_id}},
                "expected_seconds": expected,
                "max_credits": {"garnet": MAX_CREDITS, "garnet:mock": 0.0},
            }
        )
    prediction = {
        "calibration_set": calibration.set_id,
        "same_set_as_the_lost_contrast": calibration.set_id == ANOMALY_SET,
        "patch": list(patch),
        "frames_from": {
            "case": earlier.CASE_DIR.relative_to(ROOT).as_posix(),
            "cases_sha256": sha256((earlier.CASE_DIR / "cases.json").read_bytes()),
            "job": "first-a",
        },
        "jobs": orders,
        "seed_source": qrng_seeds.seed_record("scripts/iqm_link_check.py", "JOBS", CASE, seed_refs()),
        "decision": {
            "log_loss_recovered_below": RECOVERED,
            "log_loss_explained_within": EXPLAINED,
            "log_loss_unstable_above": UNSTABLE,
            "visible_standard_errors": VISIBLE,
            "frames_repeat_level": REPEAT_LEVEL,
            "phi": decision.PHI,
        },
        "cost": {"adopted": {"max_credits_per_job": MAX_CREDITS, "max_credits": MAX_CREDITS * len(JOBS)}},
    }
    files["prediction.json"] = dump(prediction)
    files["cases.json"] = dump(
        {
            "schema": CASE_SCHEMA,
            "case": CASE,
            "prediction_sha256": sha256(files["prediction.json"].encode()),
            "question": QUESTION,
            "qcs": base.QCS,
            "jobs": jobs,
        }
    )
    return files, prediction


# Planted devices. cz: factor on the published losses, or the losses of the day before; fixed: log share of the kernel
# shots that read at random; phase: size of the coherent phases of a coupler; dephasing: kept coherence of leaf, center
# and parity per CZ gate; readout: errors of every qubit; relax: factor on T1 and T2; leakage and crosstalk: the last
# entries of x in iqm_a5_pulse_model.Device.law; excited: share of a start in 1 per qubit; second: cz in the second job.
PLANTED: dict[str, dict[str, Any]] = {
    "published figures": {},
    "couplers of the day before": {"cz": "day before"},
    "couplers at 3 times the loss": {"cz": 3.0},
    "dephasing of 0.03 a gate": {"dephasing": (0.97, 0.97, 1.0)},
    "parity dephasing of 0.05 a gate": {"dephasing": (1.0, 1.0, 0.95)},
    "T1 and T2 at a third": {"relax": 1 / 3},
    "T1 and T2 at a tenth": {"relax": 0.1},
    "readout errors of 0.02 and 0.20": {"readout": (0.02, 0.20)},
    "readout errors of 0.12 and 0.15": {"readout": (0.12, 0.15)},
    "center starts in 1 at 0.15": {"excited": (0, 0, 0.15, 0)},
    "every qubit starts in 1 at 0.10": {"excited": (0.1,) * 4},
    "fixed loss of 0.35": {"fixed": 0.35},
    "fixed loss of 0.27, couplers at 2 times": {"fixed": 0.27, "cz": 2.0},
    "leakage of 0.04 a gate": {"leakage": 0.04},
    "phase of 0.15 between the leaves": {"crosstalk": 0.15},
    "coherent coupler phases of 0.1": {"phase": 0.1},
    "couplers at 5 times in the second job": {"second": 5.0},
    "loss of 0.02 when the coupler changes": {"switching": 0.02},
    "the device as measured": {"measured": True},
    "the device as measured, fixed loss of 0.17": {"measured": True, "fixed": 0.17},
}
MEASURED = contrast.RUNS / "2026-12-25T183907Z-garnet-a5-kernel-link-check-garnet-check-b/analysis.json"
KEPT = 0.78


def planted_laws(device: model.Device, circuits: list[Circuit], cause: dict[str, Any], x: model.Array) -> Table:
    share = cause.get("excited", (0.0,) * 4)
    laws = {name: (1 - sum(share)) * law for name, law in laws_of((device, circuits, x)).items()}
    for qubit, weight in enumerate(share):
        if weight:
            started = copy.copy(device)
            started.start = 1 << qubit
            for name, law in laws_of((started, circuits, x)).items():
                laws[name] = laws[name] + weight * law
    keep = math.exp(-cause.get("fixed", 0.0))
    return {name: keep * law + (1 - keep) / len(law) if is_kernel(name) else law for name, law in laws.items()}


def trial(item: tuple[str, int], parts: tuple[str, ...] = PARTS) -> dict[str, Any]:
    """One planted device, two sampled jobs, and the analysis with the published figures of the last calibration."""
    name, number = item
    cause = PLANTED[name]
    draws = np.random.default_rng([SIMULATION_SEED, list(PLANTED).index(name), number])
    source = contrast.RUNS / contrast.NAMES["2026-12-25 first-a"]
    planted, analyst = device_of(source), device_of(source)
    if cause.get("cz") == "day before":
        planted.cz = device_of(contrast.RUNS / contrast.DAY_BEFORE).cz
    else:
        planted.cz = {k: v * cause.get("cz", 1.0) for k, v in planted.cz.items()}
    if "dephasing" in cause:
        planted.dephasing = dict.fromkeys(model.LEAVES, cause["dephasing"])
    if "readout" in cause:
        planted.readout = [cause["readout"]] * 4
    planted.switching = cause.get("switching", 0.0)
    if "measured" in cause:
        seen = json.loads(MEASURED.read_text(encoding="utf-8"))
        for leaf in model.LEAVES:
            qubit = planted.patch[leaf]
            planted.cz[leaf] = seen["cz_loss"][qubit][0]
            one, two, three = (min(1.0, v) for v in seen["dephasing"][qubit])
            planted.dephasing = planted.dephasing | {leaf: (one, two, three)}
            planted.t1[leaf], planted.t2[leaf] = (1e-6 * v for v in seen["microseconds"][qubit][:2])
        planted.readout = [(row[0], row[1]) for row in (seen["readout"][q] for q in planted.patch)]
    planted.t1, planted.t2 = ([v * cause.get("relax", 1.0) for v in row] for row in (planted.t1, planted.t2))
    x = np.zeros(model.PARAMETERS + 4)
    x[4:13] = cause.get("phase", 0.0) * draws.normal(size=9)
    x[model.PARAMETERS :] = [cause.get("leakage", 0.0)] * 3 + [cause.get("crosstalk", 0.0)]
    jobs = [job_circuits(planted.patch, int(draws.integers(2**31))) for _ in JOBS]
    tables: list[Table] = []
    laws: Table = {}
    for n, rows in enumerate(jobs):
        device = copy.copy(planted)
        device.cz = {k: v * (cause.get("second", 1.0) if n else 1.0) for k, v in planted.cz.items()}
        again = {k: v for k, v in laws.items() if is_kernel(k) and "second" not in cause}  # one circuit in both jobs
        laws = planted_laws(device, [c for c in rows if c["name"] not in again], cause, x) | again
        tables.append({k: draws.multinomial(round(KEPT * SHOTS), v / v.sum()).astype(float) for k, v in laws.items()})
    return assess(tables, jobs, analyst, parts)


SCATTER = {"one loud frame": (0.008, 0.008, 0.008, 0.008, 0.05), "ramp": (0.008, 0.016, 0.032, 0.064, 0.128)}
NULLS = 400


def null_table(name: str, number: int) -> tuple[list[Table], Table]:
    """Two jobs whose frames scatter around 0.5 by the listed standard deviations and share no difference."""
    draws = np.random.default_rng([SIMULATION_SEED, 1000 + list(SCATTER).index(name), number])
    names = [("-".join((*key, f"f{n:02d}")), sd) for key in KEYS for n, sd in enumerate(SCATTER[name])]
    out = []
    for _ in JOBS:
        zero = {k: float(np.clip(0.5 + sd * draws.normal(), 0.01, 0.99)) for k, sd in names}
        out.append({k: draws.multinomial(round(KEPT * SHOTS), (p, 1 - p)).astype(float) for k, p in zero.items()})
    return out, {f"{k}@0": np.array([0.5, 0.5]) for k, _ in names}


def null_hit(item: tuple[str, int]) -> bool:
    return repeat_test(*null_table(*item), permutations=2000)["both"]["level"] < REPEAT_LEVEL


def relaxed_hits(number: int) -> int:
    """Frame tests below the level among 50 samples of the kernel frames at a tenth of T1 and T2, with the model's
    expectation from the link circuits of one simulated run."""
    draws = np.random.default_rng([SIMULATION_SEED, 2000, number])
    source = contrast.RUNS / contrast.NAMES["2026-12-25 first-a"]
    planted, analyst = device_of(source), device_of(source)
    planted.t1, planted.t2 = [0.1 * v for v in planted.t1], [0.1 * v for v in planted.t2]
    still = np.zeros(model.PARAMETERS)
    jobs = [job_circuits(planted.patch, int(draws.integers(2**31))) for _ in JOBS]
    rows = [{**c, "name": f"{c['name']}@{n}"} for n, job in enumerate(jobs) for c in job]
    probes = [c for c in rows if c["name"].startswith("link")]
    reads = [c for c in rows if c["name"].startswith("read")]
    framed = [c for c in rows if is_kernel(c["name"]) and "-f" in c["name"] and c["name"].endswith("@0")]
    laws = laws_of((planted, probes + reads + framed, still))
    shares = {k: draws.multinomial(round(KEPT * SHOTS), v / v.sum()) / round(KEPT * SHOTS) for k, v in laws.items()}
    bits = {c["name"]: ideal_bits(c, planted.patch) for c in probes}
    readout = readout_of(shares, len(planted.patch))
    full = fitted(analyst, probes, bits, slopes_of(shares, bits, readout))
    full.readout = readout
    expected = laws_of((full, framed, still))
    hits = 0
    for _ in range(50):
        tables = [
            {
                c["name"][:-2]: draws.multinomial(round(KEPT * SHOTS), laws[c["name"]] / laws[c["name"]].sum()).astype(
                    float
                )
                for c in framed
            }
            for _ in JOBS
        ]
        hits += repeat_test(tables, expected, permutations=2000)["both"]["level"] < REPEAT_LEVEL
    return hits


def null_rates() -> dict[str, list[int]]:
    """Runs without a frame effect in which the frame test fires, of NULLS."""
    out = {}
    for name in SCATTER:
        out[name] = [sum(parallel.ordered_map(null_hit, [(name, n) for n in range(NULLS)], min_items=1)), NULLS]
    out["T1 and T2 at a tenth"] = [sum(parallel.ordered_map(relaxed_hits, range(NULLS // 50), min_items=1)), NULLS]
    return out


def simulate(trials: int = 16) -> dict[str, Any]:
    items = [(name, n) for name in PLANTED for n in range(trials)]
    found = parallel.ordered_map(trial, items, min_items=1)
    out = {}
    for name in PLANTED:
        rows = [row for (planted, _), row in zip(items, found, strict=True) if planted == name]
        named = [r["outcome"] for r in rows]
        read = [r for r in rows if "log_loss" in r]
        out[name] = {
            "outcomes": {k: named.count(k) for k in sorted(set(named))},
            "frames_repeat": sum(r["frames_repeat"]["both"]["level"] < REPEAT_LEVEL for r in read),
            "log_loss": {
                cause: {o: round(float(np.mean([r["log_loss"][cause][o] for r in read])), 3) for o in plan.EXACT}
                for cause in ("published", *PARTS, "all", "start")
                if read
            },
            "scatter_all": {
                o: round(float(np.std([r["log_loss"]["all"][o] for r in read])), 3) for o in plan.EXACT if read
            },
        }
    return {"schema": "iqm-link-check-simulation-v1", "trials": trials, "devices": out, "null_rates": null_rates()}


def counts_of(run: iqm_records.Run) -> Table:
    out: Table = {}
    for row, circuit in zip(run.row["circuits"], run.completed_measurements(), strict=True):
        name, shots = Path(row["file"]).stem, np.asarray(circuit["m"])
        if shots.ndim != 2 or not len(shots) or not np.isin(shots, (0, 1)).all():
            raise iqm_records.RecordError(f"{row['file']}: the shots are not bits")
        width = shots.shape[1]
        out[name] = np.bincount(shots @ (1 << np.arange(width)), minlength=2**width).astype(float)
    return out


def read_runs(run_dirs: list[Path], case_dir: Path) -> dict[str, tuple[Table, list[Circuit], dict[str, Any]]]:
    prediction = json.loads((case_dir / "prediction.json").read_text(encoding="utf-8"))
    found: dict[str, tuple[Table, list[Circuit], dict[str, Any]]] = {}
    for directory in run_dirs:
        run = iqm_records.read_run(directory)
        name = run.submission["job"]
        if run.submission["qc"] != "garnet" or name in found or run.results["status"] != "completed":
            raise iqm_records.RecordError(f"{directory.name}: not one completed Garnet run of an unread job")
        for file in ("cases.json", "prediction.json"):
            if (directory / file).read_bytes() != (case_dir / file).read_bytes():
                raise iqm_records.RecordError(f"{directory.name}/{file} differs from the case")
        if run.job["compilation"]["calibration_set_id"] != prediction["calibration_set"]:
            raise iqm_records.RecordError(f"{directory.name}: compiled against another calibration set")
        circuits = [json.loads((case_dir / r["file"]).read_text(encoding="utf-8")) for r in run.row["circuits"]]
        facts = {"run": directory.name, "job_id": run.submission["job_id"], "billed_seconds": run.billed_seconds}
        found[name] = counts_of(run), circuits, facts
    if set(found) != set(JOBS):
        raise iqm_records.RecordError(f"the jobs read are {sorted(found)}, not {sorted(JOBS)}")
    return found


def analyze_runs(run_dirs: list[Path], case_dir: Path) -> dict[str, Any]:
    found = read_runs(run_dirs, case_dir)
    rows = [found[name] for name in JOBS]
    result = assess([r[0] for r in rows], [r[1] for r in rows], device_of(case_dir))
    kept = {name: round(float(np.mean([v.sum() for v in found[name][0].values()])) / SHOTS, 4) for name in JOBS}
    runs = {name: found[name][2] for name in JOBS}
    return {"schema": "iqm-link-check-analysis-v1", "runs": runs, "kept": kept, **result}


def losses_of(item: tuple[list[Table], list[list[Circuit]], Path]) -> dict[str, Any]:
    tables, jobs, case_dir = item
    row = assess(tables, jobs, device_of(case_dir), ("growing",))
    return {"outcome": row["outcome"], "cz_loss": row.get("cz_loss")} | row.get("log_loss", {})


SETS = [s for size in (1, 2, 3, 4) for s in itertools.combinations(range(4), size)]


def products(law: model.Array, readout: Readout, bits: list[int]) -> model.Array:
    """Expected product of the signed Z of each set of qubits in SETS, without the readout errors."""
    index, share = np.arange(len(law)), law / law.sum()
    z = [
        (1 - 2.0 * (index >> n & 1) - (zero - one)) / (1 - one - zero) * (1 - 2 * bits[n])
        for n, (one, zero) in enumerate(readout)
    ]
    return np.array([float(share @ math.prod(z[n] for n in s)) for s in SETS])


def fixed_loss(tables: list[Table], jobs: list[list[Circuit]], device: model.Device) -> dict[str, Any]:
    """Log deficit of the correlators of the link and star circuits against the model with every measured error, mean
    over the eight cells of an input with its error. The fit reads slopes alone, so a loss that does not grow with the
    train stays here. overlap is the sum of the deficits of the single qubits of a set less that of their product: 0 for
    losses that strike each qubit by itself, positive for losses that strike them in the same shots."""
    shares = {f"{k}@{n}": v / v.sum() for n, t in enumerate(tables) for k, v in t.items()}
    probes = [
        {**c, "name": f"{c['name']}@{n}"}
        for n, rows in enumerate(jobs)
        for c in rows
        if c["name"].startswith(("link", "star"))
    ]
    bits = {c["name"]: ideal_bits(c, device.patch) for c in probes}
    readout = readout_of(shares, len(device.patch))
    full = fitted(device, probes, bits, slopes_of(shares, bits, readout))
    full.readout = readout
    every = laws_of((full, probes, np.zeros(model.PARAMETERS)))
    out: dict[str, Any] = {}
    for kind in INPUTS:
        rows = []
        for cell_name in sorted({n[: n.rindex("-")] for n in bits if f"-{kind}-" in n}):
            names = [n for n in bits if n.startswith(cell_name + "-")]
            seen, known = (np.mean([products(t[n], readout, bits[n]) for n in names], 0) for t in (shares, every))
            rows.append(np.log(known / seen))
        mean, error = np.mean(rows, 0), np.std(rows, 0, ddof=1) / math.sqrt(len(rows))
        single = {s[0]: v for s, v in zip(SETS, mean, strict=True) if len(s) == 1}
        out[kind] = {
            " ".join(device.patch[n] for n in s): {"deficit": round(float(v), 3), "error": round(float(e), 3)}
            | ({"overlap": round(float(sum(single[n] for n in s) - v), 3)} if len(s) > 1 else {})
            for s, v, e in zip(SETS, mean, error, strict=True)
        }
    return out


def neighbors(run_dirs: list[Path], circuits: list[list[Circuit]], patch: tuple[str, ...]) -> dict[str, list[float]]:
    """Correlation per qubit of a wrong bit with one in the next kept shot, mean over the equator circuits, and its
    error for independent shots."""
    found, kept = [], 0
    for directory, rows in zip(run_dirs, circuits, strict=True):
        run = iqm_records.read_run(directory)
        ideal = {c["name"]: ideal_bits(c, patch) for c in rows if "-eq-" in c["name"]}
        for row, measured in zip(run.row["circuits"], run.completed_measurements(), strict=True):
            if Path(row["file"]).stem in ideal:
                wrong = np.asarray(measured["m"]) != np.array(ideal[Path(row["file"]).stem])
                centered = wrong - wrong.mean(0)
                found.append((centered[1:] * centered[:-1]).mean(0) / centered.var(0))
                kept += len(wrong)
    return {"correlation": [round(float(v), 4) for v in np.mean(found, 0)], "error": [round(1 / math.sqrt(kept), 4)]}


def spread(run_dirs: list[Path], case_dir: Path) -> dict[str, Any]:
    """Exploratory, chosen after the result: the verdict with the coupler, star and readout circuits of one job alone,
    the scatter of the log losses over counts redrawn from the measured frequencies, the contrast that the same frames
    had in job first-a of the earlier case, and the loss of the link circuits that does not grow with the train."""
    found = read_runs(run_dirs, case_dir)
    tables, jobs = [found[n][0] for n in JOBS], [found[n][1] for n in JOBS]
    items = []
    for table, circuits in zip(tables, jobs, strict=True):
        probes = {k: v for k, v in table.items() if not is_kernel(k)}
        listed = [c for c in circuits if not is_kernel(c["name"])]
        mixed = [{k: v for k, v in t.items() if is_kernel(k)} | probes for t in tables]
        items.append((mixed, [[c for c in job if is_kernel(c["name"])] + listed for job in jobs], case_dir))
    draws = np.random.default_rng([SIMULATION_SEED, 4000])
    for _ in range(REDRAWN):
        again = [{k: draws.multinomial(int(v.sum()), v / v.sum()).astype(float) for k, v in t.items()} for t in tables]
        items.append((again, jobs, case_dir))
    rows = parallel.ordered_map(losses_of, items, min_items=1)
    before = iqm_records.read_run(contrast.RUNS / contrast.NAMES["2026-12-25 first-a"])
    names = {f"{'-'.join(key)}-f{n:02d}" for key in KEYS for n in range(FRAMES)}
    same = {k: v / v.sum() for k, v in counts_of(before).items() if k in names}
    if set(same) != names:
        raise iqm_records.RecordError("job first-a lacks a frame of this case")
    return {
        "schema": "iqm-link-check-spread-v1",
        "one_job": dict(zip(JOBS, rows, strict=False)),
        "redrawn": {
            "runs": REDRAWN,
            "outcomes": {o: sum(r["outcome"] == o for r in rows[2:]) for o in sorted({r["outcome"] for r in rows[2:]})},
            "deviation": {
                part: {o: round(float(np.std([r[part][o] for r in rows[2:]], ddof=1)), 3) for o in plan.EXACT}
                for part in ("growing", "all", "start")
            },
        },
        "earlier_contrast_of_these_frames": _rounded(kernel_contrast(same, "f")),
        "loss_that_does_not_grow": fixed_loss(tables, jobs, device_of(case_dir)),
        "wrong_bits_of_neighboring_shots": neighbors(run_dirs, jobs, device_of(case_dir).patch),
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
    planned = sub.add_parser("simulate")
    planned.add_argument("--out", type=Path)
    for name in ("analyze", "spread"):
        reader = sub.add_parser(name)
        reader.add_argument("run_dirs", type=Path, nargs=2)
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
    if args.command == "simulate":
        result = simulate()
    else:
        result = (spread if args.command == "spread" else analyze_runs)(args.run_dirs, args.case_dir)
    text = json.dumps(result, indent=1, sort_keys=True) + "\n"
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
