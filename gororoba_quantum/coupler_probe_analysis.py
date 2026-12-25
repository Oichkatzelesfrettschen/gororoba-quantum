"""Losses of three couplers, of the waiting leaves and of the readout, read from probe circuits of a star, and the
contrast that the noise model with those numbers predicts for kernel circuits of the same jobs.

The probes are, per coupler, trains of CZ gates of two lengths from inputs on the equator and in the Z basis, circuits
that play the three couplers in turn, and four bit patterns. Names say what a circuit is:

link{leaf}-{input}-{depth}-{n}, star-{input}-{rounds}-{n}, read-{pattern}-{n}
{operand}-{kind}-{sign}-c{n}    compiled copy of a kernel circuit
{operand}-{kind}-{sign}-f{nn}   Pauli frame of a kernel circuit

assess takes the counts and the circuits of the jobs and a device with the published figures. No kernel circuit enters
a fit.
"""

from __future__ import annotations

import copy
import itertools
import math
import sys
from pathlib import Path
from typing import Any

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "gororoba_quantum")]
import iqm_a5_pulse_model as model  # noqa: E402
import iqm_complex_kernel_star as star  # noqa: E402
import iqm_kernel_contrast as contrast  # noqa: E402
import pauli_frame_plan as plan  # noqa: E402

import a5_complex_kernel_decision as decision  # noqa: E402
import parallel  # noqa: E402

KEYS = contrast.KEYS
COPIES, FRAMES = 2, 5
DEPTHS, INPUTS = (2, 16), ("eq", "zz")
STAR_ROUNDS = (2, 6)
RECOVERED, EXPLAINED = 0.15, 0.15  # log contrast; the runs of November lie 0.00 to 0.08 from the published figures
KERNEL_GATES = 29  # CZ gates of an s124 circuit, which scale the loss per gate that the star circuits show in excess
UNSTABLE = 0.2  # difference of the log loss between the jobs
VISIBLE = 5.0  # standard errors below which a correlator or a contrast is not read
REPEAT_LEVEL, PERMUTATIONS = 0.005, 20000
PERMUTATION_SEED = 5707  # index 41 of docs/evidence/anu_qrng/draw-2026-12-25T163723Z.json
ROUNDS = 2  # of the fit of the link circuits
Circuit = dict[str, Any]
Table = dict[str, np.ndarray[Any, Any]]


def ideal_bits(circuit: Circuit, patch: tuple[str, ...]) -> list[int]:
    """The outcome of a probe circuit without noise; it is one string."""
    law = star.noiseless_law(star.on_patch(circuit, patch))
    index = int(np.argmax(law))
    if law[index] < 1 - 1e-8:
        raise ValueError(f"{circuit['name']}: the noiseless outcome is not one string")
    return [index >> n & 1 for n in range(len(patch))]


def law_of(item: tuple[model.Device, Circuit, model.Array]) -> model.Array:
    device, circuit, x = item
    device.circuits = {("job", circuit["name"], ""): circuit["instructions"]}
    return device.law(("job", circuit["name"], ""), x, "compiler")


def laws_of(item: tuple[model.Device, list[Circuit], model.Array]) -> dict[str, model.Array]:
    """Outcome law per circuit name on the device under the errors x."""
    device, circuits, x = item
    bare = copy.copy(device)
    bare.circuits = {}
    laws = parallel.ordered_map(law_of, [(bare, circuit, x) for circuit in circuits])
    return {circuit["name"]: law for circuit, law in zip(circuits, laws, strict=True)}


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
